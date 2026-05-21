from django import forms
from .models import FoundItem, ClaimRequest, Category, Location


class FoundItemForm(forms.ModelForm):
    """Form for students to post a found item."""

    class Meta:
        model = FoundItem
        fields = ['item_name', 'category', 'description', 'location_found',
                  'date_found', 'image', 'contact_info']
        widgets = {
            'item_name': forms.TextInput(attrs={
                'placeholder': 'e.g. Blue Backpack, iPhone 15, Textbook...',
                'id': 'item-name',
            }),
            'category': forms.Select(attrs={'id': 'item-category'}),
            'description': forms.Textarea(attrs={
                'placeholder': 'Describe the item in detail — color, brand, distinguishing features...',
                'rows': 4,
                'id': 'item-description',
            }),
            'location_found': forms.Select(attrs={'id': 'item-location'}),
            'date_found': forms.DateInput(attrs={
                'type': 'date',
                'id': 'item-date',
            }),
            'image': forms.ClearableFileInput(attrs={
                'accept': 'image/*',
                'id': 'item-image',
            }),
            'contact_info': forms.TextInput(attrs={
                'placeholder': 'How can the owner reach you? (phone, email, etc.)',
                'id': 'item-contact',
            }),
        }


class ClaimRequestForm(forms.ModelForm):
    """Form for students to submit a claim for a found item."""

    class Meta:
        model = ClaimRequest
        fields = ['proof_description', 'proof_image']
        widgets = {
            'proof_description': forms.Textarea(attrs={
                'placeholder': 'Describe how you can prove this item is yours. '
                               'Include details like purchase date, distinctive marks, contents, serial number, etc.',
                'rows': 5,
                'id': 'claim-proof',
            }),
            'proof_image': forms.ClearableFileInput(attrs={
                'accept': 'image/*',
                'id': 'claim-image',
            }),
        }
        labels = {
            'proof_description': 'Proof of Ownership',
            'proof_image': 'Supporting Photo (optional)',
        }


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'Category name',
                'id': 'category-name',
            }),
        }


class LocationForm(forms.ModelForm):
    class Meta:
        model = Location
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'Location name',
                'id': 'location-name',
            }),
        }
