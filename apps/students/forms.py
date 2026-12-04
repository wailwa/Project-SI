from django import forms

from .models import Document, Guarantor, StudentProfile, University


class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = StudentProfile
        exclude = ("user",)
        widgets = {
            "course_start": forms.DateInput(attrs={"type": "date"}),
            "intended_arrival": forms.DateInput(attrs={"type": "date"}),
            "address": forms.Textarea(attrs={"rows": 3}),
        }


class UniversityForm(forms.ModelForm):
    class Meta:
        model = University
        fields = ("name", "address", "website")
        widgets = {"address": forms.Textarea(attrs={"rows": 3})}


class GuarantorForm(forms.ModelForm):
    class Meta:
        model = Guarantor
        fields = ("name", "phone", "email", "address")
        widgets = {"address": forms.Textarea(attrs={"rows": 3})}


class DocumentUploadForm(forms.ModelForm):
    """The view must set exactly one of student or guarantor before saving."""

    class Meta:
        model = Document
        fields = ("document_type", "file")


class DocumentReviewForm(forms.ModelForm):
    class Meta:
        model = Document
        fields = ("status", "review_notes")
        widgets = {"review_notes": forms.Textarea(attrs={"rows": 3})}
