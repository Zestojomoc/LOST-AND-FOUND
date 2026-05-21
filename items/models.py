from django.db import models
from django.conf import settings


class Category(models.Model):
    """Item category (e.g. Electronics, Clothing, Books)."""
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__(self):
        return self.name


class Location(models.Model):
    """Campus location (e.g. Library, Cafeteria, Room 101)."""
    name = models.CharField(max_length=200, unique=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class FoundItem(models.Model):
    """A found item posted by a student."""

    STATUS_CHOICES = [
        ('pending_approval', 'Pending Approval'),
        ('available', 'Available'),
        ('pending_claim', 'Pending Claim'),
        ('returned', 'Returned'),
        ('rejected', 'Rejected'),
    ]

    item_name = models.CharField(max_length=200)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='items')
    description = models.TextField()
    location_found = models.ForeignKey(Location, on_delete=models.SET_NULL, null=True, related_name='items')
    date_found = models.DateField()
    image = models.ImageField(upload_to='items/', blank=True, null=True)
    finder = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='found_items')
    contact_info = models.CharField(max_length=200, help_text='Phone number, email, or other contact info')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending_approval')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Found Item'
        verbose_name_plural = 'Found Items'

    def __str__(self):
        return self.item_name

    @property
    def status_label(self):
        return dict(self.STATUS_CHOICES).get(self.status, self.status)


class ClaimRequest(models.Model):
    """A claim request submitted by a student for a found item."""

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    item = models.ForeignKey(FoundItem, on_delete=models.CASCADE, related_name='claims')
    claimant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='claim_requests')
    proof_description = models.TextField(help_text='Describe proof of ownership')
    proof_image = models.ImageField(upload_to='claims/', blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    admin_remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Claim Request'
        verbose_name_plural = 'Claim Requests'

    def __str__(self):
        return f'Claim for "{self.item.item_name}" by {self.claimant.full_name}'
