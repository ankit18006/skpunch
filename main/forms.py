from django import forms
from django.contrib.auth.models import User
from .models import PunchOrder, ContactMessage


class RegisterForm(forms.ModelForm):
    first_name = forms.CharField(max_length=50, required=True, widget=forms.TextInput(attrs={'placeholder': 'First Name'}))
    last_name = forms.CharField(max_length=50, required=True, widget=forms.TextInput(attrs={'placeholder': 'Last Name'}))
    username = forms.CharField(max_length=150, widget=forms.TextInput(attrs={'placeholder': 'Username'}))
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'placeholder': 'Email Address'}))
    password1 = forms.CharField(label='Password', widget=forms.PasswordInput(attrs={'placeholder': 'Password'}))
    password2 = forms.CharField(label='Confirm Password', widget=forms.PasswordInput(attrs={'placeholder': 'Confirm Password'}))

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username', 'email']

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError('This username is already taken.')
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('password1')
        p2 = cleaned_data.get('password2')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', 'Passwords do not match.')
        if p1 and len(p1) < 8:
            self.add_error('password1', 'Password must be at least 8 characters.')
        return cleaned_data


class PunchOrderForm(forms.ModelForm):
    class Meta:
        model = PunchOrder
        fields = ['client_name', 'paper_type', 'quantity', 'punch_holes', 'description', 'delivery_date', 'price']
        widgets = {
            'client_name': forms.TextInput(attrs={'placeholder': 'Client / Company Name'}),
            'quantity': forms.NumberInput(attrs={'min': 1, 'placeholder': 'Number of sheets'}),
            'punch_holes': forms.Select(choices=[(2, '2 Holes'), (4, '4 Holes')]),
            'description': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Additional notes or special instructions...'}),
            'delivery_date': forms.DateInput(attrs={'type': 'date'}),
            'price': forms.NumberInput(attrs={'min': 0, 'step': '0.01', 'placeholder': '0.00'}),
        }


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'phone', 'subject', 'message']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Your Full Name'}),
            'email': forms.EmailInput(attrs={'placeholder': 'your@email.com'}),
            'phone': forms.TextInput(attrs={'placeholder': '+91 XXXXX XXXXX'}),
            'subject': forms.TextInput(attrs={'placeholder': 'Subject'}),
            'message': forms.Textarea(attrs={'rows': 5, 'placeholder': 'Tell us about your requirement...'}),
        }
