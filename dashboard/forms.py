from django import forms
from .models import SiteSettings


class SiteSettingsForm(forms.ModelForm):
    """Form for the admin appearance customization page."""

    class Meta:
        model = SiteSettings
        fields = ['system_name', 'logo', 'background_color', 'primary_color',
                  'accent_color', 'text_color', 'theme_mode']
        widgets = {
            'system_name': forms.TextInput(attrs={
                'placeholder': 'System Name',
                'id': 'settings-name',
            }),
            'logo': forms.ClearableFileInput(attrs={
                'accept': 'image/*',
                'id': 'settings-logo',
            }),
            'background_color': forms.TextInput(attrs={
                'type': 'color',
                'id': 'settings-bg-color',
            }),
            'primary_color': forms.TextInput(attrs={
                'type': 'color',
                'id': 'settings-primary-color',
            }),
            'accent_color': forms.TextInput(attrs={
                'type': 'color',
                'id': 'settings-accent-color',
            }),
            'text_color': forms.TextInput(attrs={
                'type': 'color',
                'id': 'settings-text-color',
            }),
            'theme_mode': forms.Select(attrs={
                'id': 'settings-theme',
            }),
        }
