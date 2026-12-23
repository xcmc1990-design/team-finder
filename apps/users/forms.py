import re

from django import forms
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from apps.core.validators import validate_github_url

User = get_user_model()


def validate_phone(phone, instance=None):
    """Validate and normalize phone number."""
    if not phone:
        return phone

    if phone.startswith('8'):
        phone = '+7' + phone[1:]

    if not re.match(r'^\+7\d{10}$', phone):
        raise forms.ValidationError(
            'Телефон должен быть в формате 8XXXXXXXXXX или +7XXXXXXXXXX'
        )

    if instance and User.objects.exclude(id=instance.id).filter(phone=phone).exists():
        raise forms.ValidationError('Этот номер телефона уже используется')

    return phone


class RegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput, label='Пароль')

    class Meta:
        model = User
        fields = ['email', 'name', 'surname', 'phone', 'password']

    def clean_phone(self):
        return validate_phone(self.cleaned_data.get('phone'))

    def clean_password(self):
        password = self.cleaned_data['password']
        validate_password(password)
        return password

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user


class LoginForm(forms.Form):
    email = forms.EmailField(label='Email')
    password = forms.CharField(widget=forms.PasswordInput, label='Пароль')

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get('email')
        password = cleaned_data.get('password')

        if email and password:
            self.user = authenticate(email=email, password=password)
            if not self.user:
                raise ValidationError('Неверный email или пароль')
        return cleaned_data


class UserEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['name', 'surname', 'avatar', 'about', 'phone', 'github_url']

    def clean_phone(self):
        return validate_phone(self.cleaned_data.get('phone'), instance=self.instance)

    def clean_github_url(self):
        url = self.cleaned_data.get('github_url')
        return validate_github_url(url)
