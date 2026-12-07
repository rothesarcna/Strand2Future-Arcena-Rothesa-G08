from django.contrib.auth import get_user_model
from django.shortcuts import (
    render,
    redirect,
    get_object_or_404,
)
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import (
    require_POST,
    require_safe,
    require_http_methods,
)
from django.db import IntegrityError, transaction

from accounts.decorators import student_required

from .forms import (
    StudentRegistrationForm,
    UserProfileForm,
    StudentProfileForm,
)

from .models import StudentProfile


# ==========================================
# ROLE-BASED REDIRECTION
# ==========================================

def redirect_by_role(user):

    if user.is_staff:
        return redirect("admin_dashboard")

    return redirect("dashboard")


# ==========================================
# STUDENT REGISTRATION
# ==========================================

@require_http_methods(["GET", "POST"])
def register(request):

    if request.user.is_authenticated:
        return redirect_by_role(request.user)

    if request.method == "POST":

        form = StudentRegistrationForm(request.POST)

        if form.is_valid():

            try:
                with transaction.atomic():
                    user = form.save()
            except IntegrityError:
                form.add_error(None, "Account could not be saved. The username or email may already be in use.")
            else:
                login(request, user)
                messages.success(request, "Your account was created successfully!")
                return redirect_by_role(user)

        messages.error(
            request,
            "Please correct the registration errors."
        )

    else:

        form = StudentRegistrationForm()

    return render(
        request,
        "accounts/register.html",
        {"form": form},
    )


# ==========================================
# LOGIN
# ==========================================

@require_http_methods(["GET", "POST"])
def student_login(request):

    if request.user.is_authenticated:
        return redirect_by_role(request.user)

    if request.method == "POST":

        username = request.POST.get(
            "username", ""
        ).strip()

        password = request.POST.get(
            "password", ""
        )

        if not username or not password:

            messages.error(
                request,
                "Username and password are required."
            )

        else:

            user = authenticate(
                request,
                username=username,
                password=password,
            )

            if user is not None and user.is_active:

                login(request, user)

                return redirect_by_role(user)

            messages.error(
                request,
                "Invalid username or password."
            )

    return render(
        request,
        "accounts/login.html",
    )


# ==========================================
# LOGOUT
# ==========================================

@login_required
@require_POST
def student_logout(request):

    logout(request)

    messages.success(
        request,
        "You have been logged out successfully."
    )

    return redirect("home")


# ==========================================
# STUDENT PROFILE
# ==========================================

@student_required
@require_safe
def profile(request):

    student_profile = get_object_or_404(
        StudentProfile,
        user=request.user,
    )

    context = {
        "student_profile": student_profile,
    }

    return render(
        request,
        "accounts/profile.html",
        context,
    )


# ==========================================
# EDIT STUDENT PROFILE
# ==========================================

@student_required
@require_http_methods(["GET", "POST"])
@transaction.atomic
def edit_profile(request):

    student_profile = get_object_or_404(
        StudentProfile,
        user=request.user,
    )

    if request.method == "POST":

        user_form = UserProfileForm(
            request.POST,
            instance=request.user,
        )

        student_form = StudentProfileForm(
            request.POST,
            instance=student_profile,
        )

        user_valid = user_form.is_valid()
        student_valid = student_form.is_valid()

        if user_valid and student_valid:

            try:
                with transaction.atomic():
                    user_form.save()
                    student_form.save()
            except IntegrityError:
                user_form.add_error(None, "Profile could not be saved. The email may already be in use.")
            else:
                messages.success(request, "Your profile was updated successfully!")
                return redirect("profile")

        messages.error(
            request,
            "Please correct the profile validation errors."
        )

    else:

        user_form = UserProfileForm(
            instance=request.user,
        )

        student_form = StudentProfileForm(
            instance=student_profile,
        )

    context = {
        "user_form": user_form,
        "student_form": student_form,
    }

    return render(
        request,
        "accounts/edit_profile.html",
        context,
    )

@student_required
@require_http_methods(["GET", "POST"])
def delete_account(request):
    if request.method == "POST":
        with transaction.atomic():
            user = get_object_or_404(get_user_model().objects.select_for_update(), pk=request.user.pk)
            if user.is_staff or user.is_superuser or not user.is_active:
                from django.core.exceptions import PermissionDenied
                raise PermissionDenied
            if not user.check_password(request.POST.get("password", "")):
                return render(request, "accounts/delete_account.html", {"error": "Incorrect password."}, status=400)
            user.delete()
        logout(request)
        messages.success(request, "Your account has been deleted.")
        return redirect("home")
    return render(request, "accounts/delete_account.html")
