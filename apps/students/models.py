from django.conf import settings
from django.db import models
from django.db.models import Q


class StudentProfile(models.Model):
    class Relation(models.TextChoices):
        PARENT = "parent", "Parent"
        SIBLING = "sibling", "Sibling"
        CLOSE_RELATIVE = "close_relative", "Close relative"
        DISTANT_RELATIVE = "distant_relative", "Distant relative"
        FRIEND = "friend", "Friend"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="student_profile",
    )
    university = models.ForeignKey(
        "students.University",
        on_delete=models.PROTECT,
        related_name="student_profiles",
        null=True,
        blank=True,
    )
    student_number = models.CharField(max_length=30, blank=True)
    programme = models.CharField(max_length=150, blank=True)
    level_of_study = models.CharField(max_length=30, blank=True)
    academic_period = models.CharField(max_length=30, blank=True)
    course_start = models.DateField(null=True, blank=True)
    intended_arrival = models.DateField(null=True, blank=True)
    address = models.TextField(blank=True)
    emergency_name = models.CharField(max_length=100, blank=True)
    emergency_phone = models.CharField(max_length=30, blank=True)
    emergency_relation = models.CharField(max_length=30, choices=Relation.choices, blank=True,)

class University(models.Model):
    name = models.CharField(max_length=150, unique=True)
    address = models.TextField()
    website = models.URLField(blank=True)

    def __str__(self):
        return self.name

class Guarantor(models.Model):
    name = models.CharField(max_length=150)
    phone = models.CharField(max_length=30)
    email = models.EmailField()
    address = models.TextField()

    def __str__(self):
        return self.name


class Document(models.Model):

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"
        REQUIRES_UPDATE = "REQUIRES_UPDATE", "Requires update"

    student = models.ForeignKey(
        StudentProfile,
        on_delete=models.CASCADE,
        related_name="documents",
        null=True,
        blank=True,
    )
    guarantor = models.ForeignKey(
        Guarantor,
        on_delete=models.CASCADE,
        related_name="documents",
        null=True,
        blank=True,
    )
    document_type = models.CharField(max_length=50)
    file = models.FileField(upload_to="student_documents/%Y/%m/")
    uploaded_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="reviewed_documents",
        null=True,
        blank=True,
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    review_notes = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(student__isnull=False, guarantor__isnull=True)
                    | Q(student__isnull=True, guarantor__isnull=False)
                ),
                name="document_has_exactly_one_owner",
            ),
        ]
