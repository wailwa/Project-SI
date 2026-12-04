from django import forms

from .models import (
    Application,
    ApplicationChoice,
    ApplicationGuarantor,
    Booking,
)
from apps.students.models import Guarantor


class ApplicationForm(forms.ModelForm):
    """Student-editable application fields; the view supplies the student and status."""

    budget = forms.DecimalField(min_value=0, max_digits=10, decimal_places=2, required=False)

    class Meta:
        model = Application
        fields = ("arrival_date", "start_date", "end_date", "budget", "preferences")
        widgets = {
            "arrival_date": forms.DateInput(attrs={"type": "date"}),
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
            "preferences": forms.Textarea(attrs={"rows": 4}),
        }

    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get("start_date")
        end_date = cleaned_data.get("end_date")
        if start_date and end_date and end_date <= start_date:
            self.add_error("end_date", "The end date must be after the start date.")
        return cleaned_data


class ApplicationChoiceForm(forms.ModelForm):
    class Meta:
        model = ApplicationChoice
        fields = ("rank", "preference")


class ApplicationReviewForm(forms.ModelForm):
    """Staff decision fields; the view/service supplies reviewer and decision date."""

    class Meta:
        model = Application
        fields = ("status", "comment", "decision_reason")
        widgets = {
            "comment": forms.Textarea(attrs={"rows": 3}),
            "decision_reason": forms.Textarea(attrs={"rows": 3}),
        }


class ApplicationGuarantorForm(forms.ModelForm):
    """Link a guarantor; application and review outcome are set separately."""

    class Meta:
        model = ApplicationGuarantor
        fields = ("guarantor", "relationship")


class NewApplicationGuarantorForm(forms.ModelForm):
    relationship = forms.ChoiceField(choices=ApplicationGuarantor.Relationship.choices)

    class Meta:
        model = Guarantor
        fields = ("name", "phone", "email", "address")
        widgets = {"address": forms.Textarea(attrs={"rows": 3})}


class ApplicationGuarantorReviewForm(forms.ModelForm):
    class Meta:
        model = ApplicationGuarantor
        fields = ("status", "review_notes")
        widgets = {"review_notes": forms.Textarea(attrs={"rows": 3})}


class BookingForm(forms.ModelForm):
    """Booking dates/application only; add the unit field after AccommodationUnit exists."""

    class Meta:
        model = Booking
        fields = ("application", "start_date", "end_date")
        widgets = {
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
        }

    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get("start_date")
        end_date = cleaned_data.get("end_date")
        if start_date and end_date and end_date <= start_date:
            self.add_error("end_date", "The end date must be after the start date.")
        return cleaned_data


class BookingStatusForm(forms.Form):
    """The view/service must record a BookingStatusHistory row when saving."""

    status = forms.ChoiceField(choices=Booking.Status.choices)
    comment = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 3}))
