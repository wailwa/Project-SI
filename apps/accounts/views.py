from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.db import IntegrityError
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST, require_http_methods

from .forms import FavouriteForm, StudentRegistrationForm
from .models import AuditLog, Favourite


class AccountLoginView(LoginView):
    template_name = "login.html"
    redirect_authenticated_user = True

    def form_valid(self, form):
        response = super().form_valid(form)
        AuditLog.create_log(self.request.user, AuditLog.Action.LOGIN, self.request.user)
        return response


def register(request):
    if request.user.is_authenticated:
        return redirect("accounts:favourite_list")
    form = StudentRegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            user = form.save()
        except IntegrityError:
            form.add_error("email", "An account with this email address already exists.")
        else:
            AuditLog.create_log(user, AuditLog.Action.CREATE, user, {"source": "student_registration"})
            login(request, user)
            AuditLog.create_log(user, AuditLog.Action.LOGIN, user, {"source": "student_registration"})
            messages.success(request, "Your student account has been created.")
            return redirect("accounts:favourite_list")
    return render(request, "register.html", {"form": form})


@login_required
@require_POST
def logout_view(request):
    user = request.user
    AuditLog.create_log(user, AuditLog.Action.LOGOUT, user)
    logout(request)
    messages.success(request, "You have been signed out.")
    return redirect("accounts:login")


@login_required
def favourite_list(request):
    favourites = request.user.favourites.all()
    return render(request, "favourites.html", {"favourites": favourites})


@login_required
@require_http_methods(["GET", "POST"])
def add_favourite(request):
    form = FavouriteForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        favourite = form.save(commit=False)
        favourite.user = request.user
        try:
            favourite.save()
        except IntegrityError:
            form.add_error("url", "That shortcut is already in your list.")
        else:
            messages.success(request, "Shortcut added.")
            return redirect("accounts:favourite_list")
    return render(request, "favourite_form.html", {"form": form, "title": "Add a shortcut"})


@login_required
@require_http_methods(["GET", "POST"])
def edit_favourite(request, favourite_id):
    favourite = get_object_or_404(Favourite, pk=favourite_id, user=request.user)
    form = FavouriteForm(request.POST or None, instance=favourite)
    if request.method == "POST" and form.is_valid():
        try:
            form.save()
        except IntegrityError:
            form.add_error("url", "That shortcut is already in your list.")
        else:
            messages.success(request, "Shortcut updated.")
            return redirect("accounts:favourite_list")
    return render(request, "favourite_form.html", {"form": form, "title": "Edit shortcut"})

@login_required
@require_POST
def delete_favourite(request, favourite_id):
    favourite = get_object_or_404(Favourite, pk=favourite_id, user=request.user)
    favourite.delete()
    messages.success(request, "Shortcut removed.")
    return redirect("accounts:favourite_list")


@login_required
def notification_list(request):
    notifications = request.user.notifications.all()
    return render(request, "notifications.html", {"notifications": notifications})


@login_required
@require_POST
def mark_notification_read(request, notification_id):
    notification = get_object_or_404(request.user.notifications, pk=notification_id)
    notification.mark_read()
    return redirect("accounts:notification_list")


@login_required
@require_POST
def mark_all_notifications_read(request):
    request.user.notifications.filter(is_read=False).update(is_read=True, read_at=timezone.now())
    messages.success(request, "Unread notifications marked as read.")
    return redirect("accounts:notification_list")


