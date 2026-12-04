from django.conf import settings
from django.db import models
from django.db.models import F, Q

from apps.students.models import Guarantor, StudentProfile


class Application(models.Model):
    class Status(models.TextChoices):
        INCOMPLETE = "INCOMPLETE", "Incomplete"
        UNDER_REVIEW = "UNDER_REVIEW", "Under review"
        ACCEPTED = "ACCEPTED", "Accepted"
        REJECTED = "REJECTED", "Rejected"
        WAITLISTED = "WAITLISTED", "Wait-listed"
        WITHDRAWN = "WITHDRAWN", "Withdrawn"

    student = models.ForeignKey(
        StudentProfile,
        on_delete=models.PROTECT,
        related_name="applications",
    )
    submitted_at = models.DateTimeField(auto_now_add=True)
    arrival_date = models.DateField()
    start_date = models.DateField()
    end_date = models.DateField()
    budget = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    preferences = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.INCOMPLETE)
    comment = models.TextField(blank=True)
    decision_date = models.DateField(null=True, blank=True)
    decision_reason = models.TextField(blank=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="reviewed_applications",
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ("-submitted_at",)
        constraints = [
            models.CheckConstraint(
                condition=Q(end_date__gt=F("start_date")),
                name="application_end_after_start",
            ),
        ]

    def __str__(self):
        return f"Application {self.pk} - {self.student}"


class ApplicationChoice(models.Model):
    application = models.ForeignKey(
        Application,
        on_delete=models.CASCADE,
        related_name="choices",
    )
    rank = models.PositiveSmallIntegerField()
    preference = models.CharField(max_length=200)

    class Meta:
        ordering = ("rank",)
        constraints = [
            models.UniqueConstraint(fields=("application", "rank"), name="unique_application_choice_rank"),
        ]

    def __str__(self):
        return f"Choice {self.rank}: {self.preference}"


class ApplicationStatusHistory(models.Model):
    application = models.ForeignKey(
        Application,
        on_delete=models.CASCADE,
        related_name="status_history",
    )
    old_status = models.CharField(max_length=20, blank=True)
    new_status = models.CharField(max_length=20, choices=Application.Status.choices)
    changed_at = models.DateTimeField(auto_now_add=True)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="application_status_changes",
        null=True,
        blank=True,
    )
    comment = models.TextField(blank=True)

    class Meta:
        ordering = ("-changed_at",)


class ApplicationGuarantor(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        UNDER_REVIEW = "UNDER_REVIEW", "Under review"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"
        REQUIRES_UPDATE = "REQUIRES_UPDATE", "Requires update"

    class Relationship(models.TextChoices):
        PARENT = "parent", "Parent"
        SIBLING = "sibling", "Sibling"
        CLOSE_RELATIVE = "close_relative", "Close relative"
        DISTANT_RELATIVE = "distant_relative", "Distant relative"
        FRIEND = "friend", "Friend"

    application = models.ForeignKey(
        Application,
        on_delete=models.CASCADE,
        related_name="guarantor_links",
    )
    guarantor = models.ForeignKey(
        Guarantor,
        on_delete=models.PROTECT,
        related_name="application_links",
    )
    relationship = models.CharField(max_length=30, choices=Relationship.choices)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="reviewed_application_guarantors",
        null=True,
        blank=True,
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    review_notes = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("application", "guarantor"),
                name="unique_guarantor_per_application",
            ),
        ]


class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING_CONFIRMATION = "PENDING_CONFIRMATION", "Pending confirmation"
        CONFIRMED = "CONFIRMED", "Confirmed"
        CANCELLED = "CANCELLED", "Cancelled"
        EXPIRED = "EXPIRED", "Expired"

    application = models.OneToOneField(
        Application,
        on_delete=models.PROTECT,
        related_name="booking",
    )
    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(max_length=24, choices=Status.choices, default=Status.PENDING_CONFIRMATION)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)
        constraints = [
            models.CheckConstraint(
                condition=Q(end_date__gt=F("start_date")),
                name="booking_end_after_start",
            ),
        ]

    def __str__(self):
        return f"Booking for application {self.application_id}"


class BookingStatusHistory(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name="status_history")
    old_status = models.CharField(max_length=24, blank=True)
    new_status = models.CharField(max_length=24, choices=Booking.Status.choices)
    changed_at = models.DateTimeField(auto_now_add=True)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="booking_status_changes",
        null=True,
        blank=True,
    )
    comment = models.TextField(blank=True)

    class Meta:
        ordering = ("-changed_at",)
