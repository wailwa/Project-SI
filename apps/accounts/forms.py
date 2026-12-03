from urllib.parse import urlsplit

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.validators import URLValidator
from django.utils.http import url_has_allowed_host_and_scheme

from .models import Favourite


User = get_user_model()


class StudentRegistrationForm(forms.ModelForm):
    password1 = forms.CharField(label="Password", widget=forms.PasswordInput)
    password2 = forms.CharField(label="Confirm password", widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ("email", "first_name", "last_name", "phone")

    def clean_email(self):
        email = User.objects.normalize_email(self.cleaned_data["email"].strip())
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError("An account with this email address already exists.")
        return email

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get("password1")
        password2 = cleaned_data.get("password2")
        if password1 and password2 and password1 != password2:
            self.add_error("password2", "The passwords do not match.")
        if password1:
            candidate = User(email=cleaned_data.get("email", ""),
                             first_name=cleaned_data.get("first_name", ""),
                             last_name=cleaned_data.get("last_name", ""))
            try:
                validate_password(password1, candidate)
            except ValidationError as error:
                self.add_error("password1", error)
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.Role.STUDENT
        user.set_password(self.cleaned_data["password1"])
        if commit:
            user.save()
        return user


class FavouriteForm(forms.ModelForm):
    class Meta:
        model = Favourite
        fields = ("label", "url")
        widgets = {"url": forms.TextInput(attrs={"placeholder": "/accounts/notifications/"})}

    def clean_url(self):
        value = self.cleaned_data["url"].strip()
        parsed = urlsplit(value)
        if value.startswith("/"):
            if parsed.scheme or parsed.netloc or not url_has_allowed_host_and_scheme(
                value, allowed_hosts={"localhost"}
            ):
                raise ValidationError("Use a site path beginning with one slash, such as /accounts/.")
            return value
        try:
            URLValidator(schemes=("http", "https"))(value)
        except ValidationError:
            raise ValidationError("Enter a site path or a complete http/https URL.")
        return value
