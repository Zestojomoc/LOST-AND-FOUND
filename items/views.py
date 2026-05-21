from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q, Count
from django.core.paginator import Paginator
from accounts.decorators import student_required
from dashboard.utils import log_activity
from .models import FoundItem, ClaimRequest, Category, Location
from .forms import FoundItemForm, ClaimRequestForm


@student_required
def student_dashboard(request):
    """Student dashboard with personal stats and recent items."""
    user = request.user
    my_posts_count = FoundItem.objects.filter(finder=user).count()
    my_claims_count = ClaimRequest.objects.filter(claimant=user).count()
    available_items = FoundItem.objects.filter(status='available').count()
    returned_items = FoundItem.objects.filter(finder=user, status='returned').count()
    recent_items = FoundItem.objects.filter(status='available').order_by('-created_at')[:6]

    context = {
        'my_posts_count': my_posts_count,
        'my_claims_count': my_claims_count,
        'available_items': available_items,
        'returned_items': returned_items,
        'recent_items': recent_items,
    }
    return render(request, 'student/dashboard.html', context)


@student_required
def browse_items(request):
    """Browse, search, and filter available found items."""
    items = FoundItem.objects.filter(status__in=['available', 'pending_claim'])

    # Search
    query = request.GET.get('q', '').strip()
    if query:
        items = items.filter(
            Q(item_name__icontains=query) |
            Q(description__icontains=query)
        )

    # Filters
    category_id = request.GET.get('category')
    if category_id:
        items = items.filter(category_id=category_id)

    location_id = request.GET.get('location')
    if location_id:
        items = items.filter(location_found_id=location_id)

    status = request.GET.get('status')
    if status:
        items = items.filter(status=status)

    date_from = request.GET.get('date_from')
    if date_from:
        items = items.filter(date_found__gte=date_from)

    date_to = request.GET.get('date_to')
    if date_to:
        items = items.filter(date_found__lte=date_to)

    # Pagination
    paginator = Paginator(items, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    categories = Category.objects.all()
    locations = Location.objects.all()

    context = {
        'page_obj': page_obj,
        'categories': categories,
        'locations': locations,
        'query': query,
        'selected_category': category_id,
        'selected_location': location_id,
        'selected_status': status,
        'date_from': date_from or '',
        'date_to': date_to or '',
        'total_results': paginator.count,
    }
    return render(request, 'student/browse_items.html', context)


@student_required
def post_item(request):
    """Post a new found item."""
    form = FoundItemForm()
    if request.method == 'POST':
        form = FoundItemForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            item.finder = request.user
            item.status = 'pending_approval'
            item.save()
            log_activity(
                request.user, 'Item Posted',
                f'{request.user.full_name} posted a found item: {item.item_name}'
            )
            messages.success(request, 'Item posted successfully! It will be visible after admin approval.')
            return redirect('items:my_posts')
    return render(request, 'student/post_item.html', {'form': form})


@student_required
def item_detail(request, pk):
    """View details of a found item."""
    item = get_object_or_404(FoundItem, pk=pk)
    # Only show if available/pending_claim or if user is the finder
    if item.status not in ['available', 'pending_claim'] and item.finder != request.user:
        messages.error(request, 'This item is not currently available.')
        return redirect('items:browse_items')

    user_has_claimed = ClaimRequest.objects.filter(item=item, claimant=request.user).exists()
    claims_count = item.claims.count()

    context = {
        'item': item,
        'user_has_claimed': user_has_claimed,
        'claims_count': claims_count,
    }
    return render(request, 'student/item_detail.html', context)


@student_required
def submit_claim(request, pk):
    """Submit a claim request for a found item."""
    item = get_object_or_404(FoundItem, pk=pk, status__in=['available', 'pending_claim'])

    # Check if user already claimed this item
    if ClaimRequest.objects.filter(item=item, claimant=request.user).exists():
        messages.warning(request, 'You have already submitted a claim for this item.')
        return redirect('items:item_detail', pk=item.pk)

    # Can't claim your own item
    if item.finder == request.user:
        messages.warning(request, "You can't claim an item you posted.")
        return redirect('items:item_detail', pk=item.pk)

    form = ClaimRequestForm()
    if request.method == 'POST':
        form = ClaimRequestForm(request.POST, request.FILES)
        if form.is_valid():
            claim = form.save(commit=False)
            claim.item = item
            claim.claimant = request.user
            claim.save()
            # Update item status to pending_claim
            item.status = 'pending_claim'
            item.save()
            log_activity(
                request.user, 'Claim Submitted',
                f'{request.user.full_name} submitted a claim for: {item.item_name}'
            )
            messages.success(request, 'Claim request submitted successfully! An admin will review it.')
            return redirect('items:my_claims')

    context = {'form': form, 'item': item}
    return render(request, 'student/claim_request.html', context)


@student_required
def my_posts(request):
    """View the current user's posted items."""
    items = FoundItem.objects.filter(finder=request.user)
    paginator = Paginator(items, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'student/my_posts.html', {'page_obj': page_obj})


@student_required
def my_claims(request):
    """View the current user's claim requests."""
    claims = ClaimRequest.objects.filter(claimant=request.user).select_related('item')
    paginator = Paginator(claims, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'student/my_claims.html', {'page_obj': page_obj})
