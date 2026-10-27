from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from .models import CustomUser
from django.contrib import messages
from datetime import datetime, date

# --------------------------------
# HOME PAGE
# --------------------------------
def home(request):

    if request.session.get("role"):

        role = request.session.get("role")

        if role == "manager":
            return redirect("manager_dashboard")

        elif role == "staff":
            return redirect("staff_dashboard")

        elif role == "admin":
            return redirect("admin_dashboard")

    return render(request, "home.html")


# --------------------------------
# USER REGISTRATION
# --------------------------------
def register(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        gender = request.POST.get("gender")
        dob = request.POST.get("dob")
        role = request.POST.get("role")


        if dob:
            dob_date = datetime.strptime(dob, "%Y-%m-%d").date()

        if dob_date > date.today():
            messages.error(request, "Date of birth cannot be in future.")
            return redirect("register")

        if role not in ["manager", "staff"]:
            messages.error(request, "Invalid role selection")
            return redirect("register")

        try:
            validate_email(email)

        except ValidationError:
            messages.error(request, "Invalid Email Address")
            return redirect("register")

        if CustomUser.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect("register")

        if CustomUser.objects.filter(email=email).exists():
            messages.error(request, "Email already exists")
            return redirect("register")

        CustomUser.objects.create(
            username=username,
            password=password,
            email=email,
            phone=phone,
            gender=gender,
            dob=dob,
            role=role,
            is_approved=False
        )

        messages.success(request, "Registration successful. Wait for Admin approval.")

        if role == "manager":
            return redirect("manager_login")

        else:
            return redirect("staff_login")

    return render(request, "register.html")

def manager_login(request):
    return render(request, "login.html", {"login_type": "Manager"})


def staff_login(request):
    return render(request, "login.html", {"login_type": "Staff"})
# --------------------------------
# USER LOGIN
# --------------------------------
# --------------------------------
# USER LOGIN
# --------------------------------
def login_view(request):

    message = ""

    # If already logged in
    if request.session.get("role"):

        role = request.session.get("role")

        if role == "admin":
            return redirect("admin_dashboard")

        elif role == "manager":
            return redirect("manager_dashboard")

        elif role == "staff":
            return redirect("staff_dashboard")

    # --------------------------------
    # LOGIN
    # --------------------------------
    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        # Get login page type
        login_type = request.POST.get("login_type")

        # Convert login page type to database role
        if login_type == "Manager":
            expected_role = "manager"

        elif login_type == "Staff":
            expected_role = "staff"

        else:
            expected_role = None

        try:

            user = CustomUser.objects.get(username=username)

            # --------------------------------
            # CHECK PASSWORD
            # --------------------------------
            if user.password != password:

                message = "Invalid Password"

                return render(
                    request,
                    "login.html",
                    {
                        "message": message,
                        "login_type": login_type
                    }
                )

            # --------------------------------
            # CHECK ROLE
            # --------------------------------
            if expected_role and user.role != expected_role:

                message = (
                    f"This is not a {login_type} account. "
                    f"Please use the correct login page."
                )

                return render(
                    request,
                    "login.html",
                    {
                        "message": message,
                        "login_type": login_type
                    }
                )

            # --------------------------------
            # APPROVAL CHECK
            # --------------------------------
            if user.role in ["manager", "staff"] and not user.is_approved:

                message = "Account waiting for admin approval"

                return render(
                    request,
                    "login.html",
                    {
                        "message": message,
                        "login_type": login_type
                    }
                )

            # --------------------------------
            # CREATE SESSION
            # --------------------------------
            request.session.flush()

            request.session["user_id"] = user.id
            request.session["username"] = user.username
            request.session["role"] = user.role

            # --------------------------------
            # REDIRECT BASED ON ROLE
            # --------------------------------
            if user.role == "admin":
                return redirect("admin_dashboard")

            elif user.role == "manager":
                return redirect("manager_dashboard")

            elif user.role == "staff":
                return redirect("staff_dashboard")

        except CustomUser.DoesNotExist:

            message = "Invalid Username"

    return render(
        request,
        "login.html",
        {
            "message": message,
            "login_type": request.POST.get("login_type", "Manager")
        }
    )
# def login_view(request):

#     message = ""

#     if request.session.get("role"):

#         role = request.session.get("role")

#         if role == "admin":
#             return redirect("admin_dashboard")

#         elif role == "manager":
#             return redirect("manager_dashboard")

#         elif role == "staff":
#             return redirect("staff_dashboard")

#     if request.method == "POST":

#         username = request.POST.get("username")
#         password = request.POST.get("password")

#         try:

#             user = CustomUser.objects.get(username=username)

#             if user.password == password:

#                 # Only manager and staff require approval
#                 if user.role in ["manager", "staff"] and not user.is_approved:
#                     message = "Account waiting for admin approval"
#                     return render(request, "login.html", {"message": message})

#                 request.session.flush()

#                 request.session["user_id"] = user.id
#                 request.session["username"] = user.username
#                 request.session["role"] = user.role

#                 if user.role == "admin":
#                     return redirect("admin_dashboard")

#                 elif user.role == "manager":
#                     return redirect("manager_dashboard")

#                 elif user.role == "staff":
#                     return redirect("staff_dashboard")

#             else:
#                 message = "Invalid Password"

#         except CustomUser.DoesNotExist:
#             message = "Invalid Username"

#     return render(request, "login.html", {"message": message})


# --------------------------------
# ADMIN LOGIN
# --------------------------------
def admin_login(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        if username == "admin" and password == "admin123":

            request.session.flush()

            request.session["role"] = "admin"
            request.session["username"] = "admin"

            return redirect("admin_dashboard")

        else:
            messages.error(request, "Invalid Admin Credentials")
            return redirect("admin_login")

    return render(request, "admin_login.html")


# --------------------------------
# LOGOUT
# --------------------------------
def logout_view(request):

    request.session.flush()

    return redirect("home")


# --------------------------------
# FORGOT PASSWORD
# --------------------------------
def forgot_password(request):

    message = ""

    if request.method == "POST":

        username = request.POST.get("username")
        dob = request.POST.get("dob")
        new_password = request.POST.get("new_password")

        try:

            user = CustomUser.objects.get(username=username, dob=dob)

            user.password = new_password
            user.save()

            message = "Password Reset Successful"
            return redirect("login")

        except CustomUser.DoesNotExist:
            message = "Invalid Username or DOB"

    return render(request, "forgot_password.html", {"message": message})


# --------------------------------
# ADMIN - USER LIST
# --------------------------------
def user_list(request):

    if request.session.get("role") != "admin":
        return redirect("login")

    role_filter = request.GET.get("role")

    users = CustomUser.objects.exclude(role="admin")

    if role_filter:
        users = users.filter(role=role_filter)

    return render(request,"user_list.html",{
        "users":users,
        "role_filter":role_filter
    })


# --------------------------------
# APPROVE USER
# --------------------------------
def approve_user(request, user_id):

    if request.session.get("role") != "admin":
        return redirect("login")

    user = CustomUser.objects.get(id=user_id)

    user.is_approved = True
    user.save()

    return redirect("user_list")


# --------------------------------
# DELETE USER
# --------------------------------
def delete_user(request, user_id):

    if request.session.get("role") != "admin":
        return redirect("login")

    user = CustomUser.objects.get(id=user_id)

    user.delete()

    return redirect("user_list")