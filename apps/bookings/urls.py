from django.urls import path

from . import views


app_name = "bookings"

urlpatterns = [
    path("applications/", views.application_list, name="application_list"),
    path("applications/new/", views.application_create, name="application_create"),
    path("applications/<int:application_id>/", views.application_detail, name="application_detail"),
    path("applications/<int:application_id>/edit/", views.application_update, name="application_update"),
    path("applications/<int:application_id>/submit/", views.application_submit, name="application_submit"),
    path("applications/<int:application_id>/review/", views.application_review, name="application_review"),
    path("applications/<int:application_id>/choices/add/", views.application_choice_add, name="application_choice_add"),
    path("applications/<int:application_id>/choices/<int:choice_id>/edit/", views.application_choice_update, name="application_choice_update"),
    path("applications/<int:application_id>/choices/<int:choice_id>/delete/", views.application_choice_delete, name="application_choice_delete"),
    path("applications/<int:application_id>/guarantors/add/", views.application_guarantor_add, name="application_guarantor_add"),
    path("applications/<int:application_id>/guarantors/link/", views.application_guarantor_attach, name="application_guarantor_attach"),
    path("applications/<int:application_id>/guarantors/<int:link_id>/review/", views.application_guarantor_review, name="application_guarantor_review"),
    path("", views.booking_list, name="booking_list"),
    path("<int:booking_id>/", views.booking_detail, name="booking_detail"),
]
