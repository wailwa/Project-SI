from pathlib import Path

from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from apps.accounts.decorators import roles_required
from apps.accounts.models import User

from .forms import (
    DocumentReviewForm,
    DocumentUploadForm,
    GuarantorForm,
    StudentProfileForm,
    UniversityForm,
)
from .models import Document, Guarantor, StudentProfile, University


STUDENT_ROLE = (User.Role.STUDENT,)
STUDENT_STAFF_ROLES = (User.Role.MANAGER, User.Role.ACCOMMODATION_OFFICER)


def _get_student_profile(user):
    profile, _ = StudentProfile.objects.get_or_create(user=user)
    return profile


@roles_required(*STUDENT_ROLE)
def profile_detail(request):
    profile = _get_student_profile(request.user)
    return render(request, "students/profile_detail.html", {"profile": profile})


@roles_required(*STUDENT_ROLE)
def profile_update(request):
    profile = _get_student_profile(request.user)
    form = StudentProfileForm(request.POST or None, instance=profile)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your profile was saved.")
        return redirect("students:profile_detail")
    return render(request, "students/form.html", {"form": form, "title": "Update your profile"})


@roles_required(*STUDENT_STAFF_ROLES)
def student_list(request):
    students = StudentProfile.objects.select_related("user", "university").order_by("user__last_name", "user__first_name")
    query = request.GET.get("q", "").strip()
    if query:
        from django.db.models import Q
        students = students.filter(
            Q(user__first_name__icontains=query)
            | Q(user__last_name__icontains=query)
            | Q(user__email__icontains=query)
            | Q(student_number__icontains=query)
        )
    return render(request, "students/student_list.html", {"students": students, "query": query})


@roles_required(*STUDENT_STAFF_ROLES)
def student_detail(request, profile_id):
    profile = get_object_or_404(
        StudentProfile.objects.select_related("user", "university").prefetch_related("documents", "applications"),
        pk=profile_id,
    )
    return render(request, "students/student_detail.html", {"profile": profile})


@roles_required(*STUDENT_ROLE)
def document_list(request):
    profile = _get_student_profile(request.user)
    documents = profile.documents.order_by("-uploaded_at")
    return render(request, "students/document_list.html", {"documents": documents})


@roles_required(*STUDENT_ROLE)
def document_upload(request):
    profile = _get_student_profile(request.user)
    form = DocumentUploadForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        document = form.save(commit=False)
        document.student = profile
        document.guarantor = None
        document.save()
        messages.success(request, "Your document was uploaded for review.")
        return redirect("students:document_list")
    return render(request, "students/form.html", {"form": form, "title": "Upload a document", "multipart": True})


@roles_required(*STUDENT_STAFF_ROLES)
def document_queue(request):
    documents = Document.objects.select_related("student__user", "guarantor").order_by("status", "-uploaded_at")
    return render(request, "students/document_queue.html", {"documents": documents})


@roles_required(*STUDENT_STAFF_ROLES)
def document_review(request, document_id):
    document = get_object_or_404(Document, pk=document_id)
    form = DocumentReviewForm(request.POST or None, instance=document)
    if request.method == "POST" and form.is_valid():
        document = form.save(commit=False)
        document.reviewed_by = request.user
        document.reviewed_at = timezone.now()
        document.save()
        messages.success(request, "Document review saved.")
        return redirect("students:document_queue")
    return render(request, "students/form.html", {"form": form, "title": "Review document"})


@roles_required(*STUDENT_ROLE, *STUDENT_STAFF_ROLES)
def document_download(request, document_id):
    document = get_object_or_404(Document, pk=document_id)
    is_owner = document.student_id and document.student.user_id == request.user.pk
    is_staff = request.user.is_superuser or request.user.role in STUDENT_STAFF_ROLES
    if not (is_owner or is_staff):
        raise PermissionDenied
    if not document.file:
        raise Http404("The document file is missing.")
    try:
        file_handle = document.file.open("rb")
    except OSError as error:
        raise Http404("The document file is unavailable.") from error
    return FileResponse(file_handle, as_attachment=True, filename=Path(document.file.name).name)


@roles_required(*STUDENT_STAFF_ROLES)
def university_list(request):
    universities = University.objects.order_by("name")
    return render(request, "students/university_list.html", {"universities": universities})


@roles_required(*STUDENT_STAFF_ROLES)
def university_create(request):
    form = UniversityForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "University added.")
        return redirect("students:university_list")
    return render(request, "students/form.html", {"form": form, "title": "Add university"})


@roles_required(*STUDENT_STAFF_ROLES)
def university_update(request, university_id):
    university = get_object_or_404(University, pk=university_id)
    form = UniversityForm(request.POST or None, instance=university)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "University updated.")
        return redirect("students:university_list")
    return render(request, "students/form.html", {"form": form, "title": "Edit university"})


@roles_required(*STUDENT_STAFF_ROLES)
def guarantor_list(request):
    guarantors = Guarantor.objects.order_by("name")
    return render(request, "students/guarantor_list.html", {"guarantors": guarantors})


@roles_required(*STUDENT_STAFF_ROLES)
def guarantor_create(request):
    form = GuarantorForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Guarantor contact added.")
        return redirect("students:guarantor_list")
    return render(request, "students/form.html", {"form": form, "title": "Add guarantor contact"})


@roles_required(*STUDENT_STAFF_ROLES)
def guarantor_update(request, guarantor_id):
    guarantor = get_object_or_404(Guarantor, pk=guarantor_id)
    form = GuarantorForm(request.POST or None, instance=guarantor)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Guarantor contact updated.")
        return redirect("students:guarantor_list")
    return render(request, "students/form.html", {"form": form, "title": "Edit guarantor contact"})
