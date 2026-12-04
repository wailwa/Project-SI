from django.urls import path

from . import views


app_name = "students"

urlpatterns = [
    path("profile/", views.profile_detail, name="profile_detail"),
    path("profile/edit/", views.profile_update, name="profile_update"),
    path("documents/", views.document_list, name="document_list"),
    path("documents/upload/", views.document_upload, name="document_upload"),
    path("documents/<int:document_id>/download/", views.document_download, name="document_download"),
    path("staff/documents/", views.document_queue, name="document_queue"),
    path("staff/documents/<int:document_id>/review/", views.document_review, name="document_review"),
    path("staff/", views.student_list, name="student_list"),
    path("staff/<int:profile_id>/", views.student_detail, name="student_detail"),
    path("universities/", views.university_list, name="university_list"),
    path("universities/add/", views.university_create, name="university_create"),
    path("universities/<int:university_id>/edit/", views.university_update, name="university_update"),
    path("guarantors/", views.guarantor_list, name="guarantor_list"),
    path("guarantors/add/", views.guarantor_create, name="guarantor_create"),
    path("guarantors/<int:guarantor_id>/edit/", views.guarantor_update, name="guarantor_update"),
]
