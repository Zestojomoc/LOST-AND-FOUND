from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.paginator import Paginator
from django.contrib.auth import get_user_model
from django.db.models import Q, Count
from accounts.decorators import admin_required
from items.models import FoundItem, ClaimRequest, Category, Location
from items.forms import CategoryForm, LocationForm
from .models import SiteSettings, ActivityLog
from .forms import SiteSettingsForm
from .utils import log_activity

User = get_user_model()


def landing_view(request):
    """Public landing page."""
    if request.user.is_authenticated:
        if request.user.role == 'admin':
            return redirect('dashboard:admin_dashboard')
        return redirect('items:student_dashboard')

    available_count = FoundItem.objects.filter(status='available').count()
    returned_count = FoundItem.objects.filter(status='returned').count()
    recent_items = FoundItem.objects.filter(status='available').order_by('-created_at')[:4]

    context = {
        'available_count': available_count,
        'returned_count': returned_count,
        'recent_items': recent_items,
    }
    return render(request, 'landing.html', context)


@admin_required
def admin_dashboard(request):
    """Admin dashboard with overview statistics."""
    total_items = FoundItem.objects.count()
    pending_items = FoundItem.objects.filter(status='pending_approval').count()
    available_items = FoundItem.objects.filter(status='available').count()
    pending_claims = ClaimRequest.objects.filter(status='pending').count()
    returned_items = FoundItem.objects.filter(status='returned').count()
    active_students = User.objects.filter(role='student', is_active=True).count()
    recent_logs = ActivityLog.objects.all()[:8]
    recent_items = FoundItem.objects.all().order_by('-created_at')[:5]

    context = {
        'total_items': total_items,
        'pending_items': pending_items,
        'available_items': available_items,
        'pending_claims': pending_claims,
        'returned_items': returned_items,
        'active_students': active_students,
        'recent_logs': recent_logs,
        'recent_items': recent_items,
    }
    return render(request, 'admin_panel/dashboard.html', context)


@admin_required
def manage_items(request):
    """Admin view to manage all found items."""
    items = FoundItem.objects.all().select_related('category', 'location_found', 'finder')

    # Search
    query = request.GET.get('q', '').strip()
    if query:
        items = items.filter(
            Q(item_name__icontains=query) | Q(description__icontains=query)
        )

    # Status filter
    status = request.GET.get('status')
    if status:
        items = items.filter(status=status)

    paginator = Paginator(items, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'query': query,
        'selected_status': status,
    }
    return render(request, 'admin_panel/manage_items.html', context)


@admin_required
def admin_item_action(request, pk, action):
    """Admin actions on items: approve, reject, mark_returned, delete."""
    item = get_object_or_404(FoundItem, pk=pk)

    if action == 'approve':
        item.status = 'available'
        item.save()
        log_activity(request.user, 'Item Approved', f'Admin approved item: {item.item_name}')
        messages.success(request, f'"{item.item_name}" has been approved and is now available.')
    elif action == 'reject':
        item.status = 'rejected'
        item.save()
        log_activity(request.user, 'Item Rejected', f'Admin rejected item: {item.item_name}')
        messages.success(request, f'"{item.item_name}" has been rejected.')
    elif action == 'mark_returned':
        item.status = 'returned'
        item.save()
        log_activity(request.user, 'Item Returned', f'Admin marked item as returned: {item.item_name}')
        messages.success(request, f'"{item.item_name}" has been marked as returned.')
    elif action == 'delete':
        name = item.item_name
        item.delete()
        log_activity(request.user, 'Item Deleted', f'Admin deleted item: {name}')
        messages.success(request, f'"{name}" has been deleted.')
    else:
        messages.error(request, 'Invalid action.')

    return redirect('dashboard:manage_items')


@admin_required
def manage_claims(request):
    """Admin view to manage all claim requests."""
    claims = ClaimRequest.objects.all().select_related('item', 'claimant')

    status = request.GET.get('status')
    if status:
        claims = claims.filter(status=status)

    paginator = Paginator(claims, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'selected_status': status,
    }
    return render(request, 'admin_panel/manage_claims.html', context)


@admin_required
def admin_claim_action(request, pk, action):
    """Admin actions on claims: approve or reject."""
    claim = get_object_or_404(ClaimRequest, pk=pk)
    remarks = request.POST.get('remarks', '')

    if action == 'approve':
        claim.status = 'approved'
        claim.admin_remarks = remarks
        claim.save()
        # Mark the item as returned
        claim.item.status = 'returned'
        claim.item.save()
        # Reject other pending claims for this item
        ClaimRequest.objects.filter(
            item=claim.item, status='pending'
        ).exclude(pk=claim.pk).update(
            status='rejected',
            admin_remarks='Another claim was approved for this item.'
        )
        log_activity(
            request.user, 'Claim Approved',
            f'Admin approved claim by {claim.claimant.full_name} for: {claim.item.item_name}'
        )
        messages.success(request, f'Claim approved. "{claim.item.item_name}" marked as returned.')
    elif action == 'reject':
        claim.status = 'rejected'
        claim.admin_remarks = remarks
        claim.save()
        # If no more pending claims, set item back to available
        if not ClaimRequest.objects.filter(item=claim.item, status='pending').exists():
            claim.item.status = 'available'
            claim.item.save()
        log_activity(
            request.user, 'Claim Rejected',
            f'Admin rejected claim by {claim.claimant.full_name} for: {claim.item.item_name}'
        )
        messages.success(request, 'Claim rejected.')
    else:
        messages.error(request, 'Invalid action.')

    return redirect('dashboard:manage_claims')


@admin_required
def manage_users(request):
    """Admin user management."""
    users = User.objects.all()

    query = request.GET.get('q', '').strip()
    if query:
        users = users.filter(
            Q(full_name__icontains=query) |
            Q(email__icontains=query) |
            Q(student_id__icontains=query)
        )

    role = request.GET.get('role')
    if role:
        users = users.filter(role=role)

    paginator = Paginator(users, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {'page_obj': page_obj, 'query': query, 'selected_role': role}
    return render(request, 'admin_panel/manage_users.html', context)


@admin_required
def toggle_user_status(request, pk):
    """Toggle a user's active status."""
    user = get_object_or_404(User, pk=pk)
    if user == request.user:
        messages.error(request, 'You cannot deactivate your own account.')
        return redirect('dashboard:manage_users')

    user.is_active = not user.is_active
    user.save()
    status_text = 'activated' if user.is_active else 'deactivated'
    log_activity(request.user, 'User Status Changed', f'Admin {status_text} user: {user.full_name}')
    messages.success(request, f'{user.full_name} has been {status_text}.')
    return redirect('dashboard:manage_users')


@admin_required
def manage_categories(request):
    """Manage item categories."""
    categories = Category.objects.annotate(item_count=Count('items'))
    form = CategoryForm()

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'add':
            form = CategoryForm(request.POST)
            if form.is_valid():
                cat = form.save()
                log_activity(request.user, 'Category Added', f'Admin added category: {cat.name}')
                messages.success(request, f'Category "{cat.name}" added.')
                return redirect('dashboard:manage_categories')
        elif action == 'delete':
            cat_id = request.POST.get('category_id')
            cat = get_object_or_404(Category, pk=cat_id)
            name = cat.name
            cat.delete()
            log_activity(request.user, 'Category Deleted', f'Admin deleted category: {name}')
            messages.success(request, f'Category "{name}" deleted.')
            return redirect('dashboard:manage_categories')

    context = {'categories': categories, 'form': form}
    return render(request, 'admin_panel/manage_categories.html', context)


@admin_required
def manage_locations(request):
    """Manage campus locations."""
    locations = Location.objects.annotate(item_count=Count('items'))
    form = LocationForm()

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'add':
            form = LocationForm(request.POST)
            if form.is_valid():
                loc = form.save()
                log_activity(request.user, 'Location Added', f'Admin added location: {loc.name}')
                messages.success(request, f'Location "{loc.name}" added.')
                return redirect('dashboard:manage_locations')
        elif action == 'delete':
            loc_id = request.POST.get('location_id')
            loc = get_object_or_404(Location, pk=loc_id)
            name = loc.name
            loc.delete()
            log_activity(request.user, 'Location Deleted', f'Admin deleted location: {name}')
            messages.success(request, f'Location "{name}" deleted.')
            return redirect('dashboard:manage_locations')

    context = {'locations': locations, 'form': form}
    return render(request, 'admin_panel/manage_locations.html', context)


@admin_required
def activity_logs(request):
    """View activity logs."""
    logs = ActivityLog.objects.all().select_related('user')

    query = request.GET.get('q', '').strip()
    if query:
        logs = logs.filter(
            Q(action__icontains=query) | Q(description__icontains=query)
        )

    paginator = Paginator(logs, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {'page_obj': page_obj, 'query': query}
    return render(request, 'admin_panel/activity_logs.html', context)


@admin_required
def appearance_settings(request):
    """Admin page to customize system appearance."""
    settings_obj = SiteSettings.load()
    form = SiteSettingsForm(instance=settings_obj)

    if request.method == 'POST':
        form = SiteSettingsForm(request.POST, request.FILES, instance=settings_obj)
        if form.is_valid():
            form.save()
            log_activity(request.user, 'Appearance Updated', 'Admin updated system appearance settings.')
            messages.success(request, 'Appearance settings saved successfully!')
            return redirect('dashboard:appearance_settings')

    context = {'form': form, 'current_settings': settings_obj}
    return render(request, 'admin_panel/appearance.html', context)
