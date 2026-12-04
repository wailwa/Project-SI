from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from apps.accounts.decorators import roles_required
from apps.accounts.models import User
from apps.students.models import StudentProfile

from .forms import (
    ApplicationChoiceForm,
    ApplicationForm,
    ApplicationGuarantorForm,
    ApplicationGuarantorReviewForm,
    ApplicationReviewForm,
    NewApplicationGuarantorForm,
)
from .models import (
    Application,
    ApplicationChoice,
    ApplicationGuarantor,
    ApplicationStatusHistory,
    Booking,
    BookingStatusHistory,
)


STUDENT_ROLE = (User.Role.STUDENT,)
BOOKING_STAFF_ROLES = (User.Role.MANAGER, User.Role.ACCOMMODATION_OFFICER, User.Role.RECEPTION)


def _can_manage_bookings(user):
    return user.is_superuser or user.role in BOOKING_STAFF_ROLES


def _get_student_profile(user):
    profile, _ = StudentProfile.objects.get_or_create(user=user)
    return profile


def _get_application_for_user(request, application_id):
    application = get_object_or_404(
        Application.objects.select_related("student__user", "student__university")
        .prefetch_related("choices", "guarantor_links__guarantor", "status_history"),
        pk=application_id,
    )
    if not _can_manage_bookings(request.user) and application.student.user_id != request.user.pk:
        raise PermissionDenied
    return application


@login_required
def application_list(request):
    applications = Application.objects.select_related("student__user", "student__university")
    if not _can_manage_bookings(request.user):
        if request.user.role != User.Role.STUDENT:
            raise PermissionDenied
        applications = applications.filter(student__user=request.user)
    return render(request, "bookings/application_list.html", {"applications": applications})


@roles_required(*STUDENT_ROLE)
def application_create(request):
    profile = _get_student_profile(request.user)
    form = ApplicationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            application = form.save(commit=False)
            application.student = profile
            application.status = Application.Status.INCOMPLETE
            application.save()
            ApplicationStatusHistory.objects.create(
                application=application,
                old_status="",
                new_status=application.status,
                changed_by=request.user,
                comment="Application created.",
            )
        messages.success(request, "Draft application created. Add at least one ranked choice before submitting.")
        return redirect("bookings:application_detail", application_id=application.pk)
    return render(request, "bookings/form.html", {"form": form, "title": "Start an application"})


@login_required
def application_detail(request, application_id):
    application = _get_application_for_user(request, application_id)
    return render(request, "bookings/application_detail.html", {"application": application})


@roles_required(*STUDENT_ROLE)
def application_update(request, application_id):
    application = get_object_or_404(Application, pk=application_id, student__user=request.user)
    if application.status != Application.Status.INCOMPLETE:
        messages.error(request, "Only incomplete applications can be edited.")
        return redirect("bookings:application_detail", application_id=application.pk)
    form = ApplicationForm(request.POST or None, instance=application)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Application draft updated.")
        return redirect("bookings:application_detail", application_id=application.pk)
    return render(request, "bookings/form.html", {"form": form, "title": "Edit application"})


@roles_required(*STUDENT_ROLE)
@require_POST
def application_submit(request, application_id):
    application = get_object_or_404(Application, pk=application_id, student__user=request.user)
    profile = application.student
    missing_profile_data = [
        label for value, label in (
            (profile.university_id, "university"),
            (profile.student_number, "student number"),
            (profile.programme, "programme"),
            (profile.level_of_study, "level of study"),
            (profile.academic_period, "academic period"),
        ) if not value
    ]
    if application.status != Application.Status.INCOMPLETE:
        messages.error(request, "This application is not in a state that can be submitted.")
    elif missing_profile_data:
        messages.error(request, "Complete your profile first: " + ", ".join(missing_profile_data) + ".")
    elif not application.choices.exists():
        messages.error(request, "Add at least one ranked accommodation choice before submitting.")
    elif application.budget is None:
        messages.error(request, "Enter your indicative budget before submitting.")
    else:
        _change_application_status(
            application,
            Application.Status.UNDER_REVIEW,
            request.user,
            "Student submitted the application.",
        )
        messages.success(request, "Application submitted for review.")
    return redirect("bookings:application_detail", application_id=application.pk)


def _change_application_status(application, new_status, actor, comment="", decision_reason=""):
    allowed_transitions = {
        Application.Status.INCOMPLETE: {Application.Status.UNDER_REVIEW, Application.Status.WITHDRAWN},
        Application.Status.UNDER_REVIEW: {
            Application.Status.INCOMPLETE,
            Application.Status.ACCEPTED,
            Application.Status.REJECTED,
            Application.Status.WAITLISTED,
            Application.Status.WITHDRAWN,
        },
        Application.Status.WAITLISTED: {
            Application.Status.ACCEPTED,
            Application.Status.REJECTED,
            Application.Status.WITHDRAWN,
        },
        Application.Status.ACCEPTED: set(),
        Application.Status.REJECTED: set(),
        Application.Status.WITHDRAWN: set(),
    }
    if new_status not in allowed_transitions.get(application.status, set()):
        raise ValueError(f"Cannot change application from {application.get_status_display()} to {new_status}.")

    old_status = application.status
    application.status = new_status
    application.comment = comment
    application.decision_reason = decision_reason
    application.reviewed_by = actor
    decision_statuses = {
        Application.Status.ACCEPTED,
        Application.Status.REJECTED,
        Application.Status.WAITLISTED,
    }
    application.decision_date = timezone.localdate() if new_status in decision_statuses else None
    application.reviewed_by = actor if actor.is_superuser or actor.role != User.Role.STUDENT else None
    with transaction.atomic():
        application.save(update_fields=("status", "comment", "decision_reason", "reviewed_by", "decision_date"))
        ApplicationStatusHistory.objects.create(
            application=application,
            old_status=old_status,
            new_status=new_status,
            changed_by=actor,
            comment=comment or decision_reason,
        )


@roles_required(*BOOKING_STAFF_ROLES)
def application_review(request, application_id):
    application = get_object_or_404(Application, pk=application_id)
    form = ApplicationReviewForm(request.POST or None, instance=application)
    if request.method == "POST" and form.is_valid():
        new_status = form.cleaned_data["status"]
        reason = form.cleaned_data["decision_reason"]
        if new_status == Application.Status.REJECTED and not reason.strip():
            form.add_error("decision_reason", "Enter a reason when rejecting an application.")
        else:
            try:
                _change_application_status(
                    application,
                    new_status,
                    request.user,
                    form.cleaned_data["comment"],
                    reason,
                )
            except ValueError as error:
                form.add_error("status", str(error))
            else:
                messages.success(request, "Application decision recorded.")
                return redirect("bookings:application_detail", application_id=application.pk)
    return render(request, "bookings/form.html", {"form": form, "title": "Review application"})


@roles_required(*STUDENT_ROLE)
def application_choice_add(request, application_id):
    application = get_object_or_404(Application, pk=application_id, student__user=request.user)
    if application.status != Application.Status.INCOMPLETE:
        raise PermissionDenied
    form = ApplicationChoiceForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        choice = form.save(commit=False)
        choice.application = application
        try:
            choice.save()
        except IntegrityError:
            form.add_error("rank", "That rank is already used for this application.")
        else:
            return redirect("bookings:application_detail", application_id=application.pk)
    return render(request, "bookings/form.html", {"form": form, "title": "Add ranked choice"})


@roles_required(*STUDENT_ROLE)
def application_choice_update(request, application_id, choice_id):
    application = get_object_or_404(Application, pk=application_id, student__user=request.user)
    if application.status != Application.Status.INCOMPLETE:
        raise PermissionDenied
    choice = get_object_or_404(ApplicationChoice, pk=choice_id, application=application)
    form = ApplicationChoiceForm(request.POST or None, instance=choice)
    if request.method == "POST" and form.is_valid():
        try:
            form.save()
        except IntegrityError:
            form.add_error("rank", "That rank is already used for this application.")
        else:
            return redirect("bookings:application_detail", application_id=application.pk)
    return render(request, "bookings/form.html", {"form": form, "title": "Edit ranked choice"})


@roles_required(*STUDENT_ROLE)
@require_POST
def application_choice_delete(request, application_id, choice_id):
    application = get_object_or_404(Application, pk=application_id, student__user=request.user)
    if application.status != Application.Status.INCOMPLETE:
        raise PermissionDenied
    get_object_or_404(ApplicationChoice, pk=choice_id, application=application).delete()
    return redirect("bookings:application_detail", application_id=application.pk)


@roles_required(*STUDENT_ROLE)
def application_guarantor_add(request, application_id):
    application = get_object_or_404(Application, pk=application_id, student__user=request.user)
    if application.status != Application.Status.INCOMPLETE:
        raise PermissionDenied
    form = NewApplicationGuarantorForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            guarantor = form.save()
            ApplicationGuarantor.objects.create(
                application=application,
                guarantor=guarantor,
                relationship=form.cleaned_data["relationship"],
            )
        return redirect("bookings:application_detail", application_id=application.pk)
    return render(request, "bookings/form.html", {"form": form, "title": "Add guarantor to application"})


@roles_required(*STUDENT_ROLE)
def application_guarantor_attach(request, application_id):
    application = get_object_or_404(Application, pk=application_id, student__user=request.user)
    if application.status != Application.Status.INCOMPLETE:
        raise PermissionDenied
    form = ApplicationGuarantorForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        link = form.save(commit=False)
        link.application = application
        try:
            link.save()
        except IntegrityError:
            form.add_error("guarantor", "That guarantor is already linked to this application.")
        else:
            return redirect("bookings:application_detail", application_id=application.pk)
    return render(request, "bookings/form.html", {"form": form, "title": "Link existing guarantor"})


@roles_required(*BOOKING_STAFF_ROLES)
def application_guarantor_review(request, application_id, link_id):
    link = get_object_or_404(ApplicationGuarantor, pk=link_id, application_id=application_id)
    form = ApplicationGuarantorReviewForm(request.POST or None, instance=link)
    if request.method == "POST" and form.is_valid():
        link = form.save(commit=False)
        link.reviewed_by = request.user
        link.reviewed_at = timezone.now()
        link.save()
        messages.success(request, "Guarantor review saved.")
        return redirect("bookings:application_detail", application_id=application_id)
    return render(request, "bookings/form.html", {"form": form, "title": "Review guarantor"})


@login_required
def booking_list(request):
    bookings = Booking.objects.select_related("application__student__user")
    if not _can_manage_bookings(request.user):
        if request.user.role != User.Role.STUDENT:
            raise PermissionDenied
        bookings = bookings.filter(application__student__user=request.user)
    return render(request, "bookings/booking_list.html", {"bookings": bookings})


@login_required
def booking_detail(request, booking_id):
    booking = get_object_or_404(
        Booking.objects.select_related("application__student__user").prefetch_related("status_history"),
        pk=booking_id,
    )
    if not _can_manage_bookings(request.user) and booking.application.student.user_id != request.user.pk:
        raise PermissionDenied
    return render(request, "bookings/booking_detail.html", {"booking": booking})
