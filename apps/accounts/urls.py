from django.urls import path
from . import views


app_name = "accounts"

urlpatterns = [
    path("login/", views.AccountLoginView.as_view(), name="login"),
    path("register/", views.register, name="register"),
    path("logout/", views.logout_view, name="logout"),
    path("favourites/", views.favourite_list, name="favourite_list"),
    path("favourites/add/", views.add_favourite, name="add_favourite"),
    path("favourites/<int:favourite_id>/edit/", views.edit_favourite, name="edit_favourite"),
    path("favourites/<int:favourite_id>/delete/", views.delete_favourite, name="delete_favourite"),
    path("notifications/", views.notification_list, name="notification_list"),
    path("notifications/read-all/", views.mark_all_notifications_read, name="mark_all_notifications_read"),
    path("notifications/<int:notification_id>/read/", views.mark_notification_read, name="mark_notification_read"),
]
