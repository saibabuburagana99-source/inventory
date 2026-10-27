from django.urls import path
from . import views

urlpatterns = [

    path('', views.home, name='home'),
    path("manager-login/", views.manager_login, name="manager_login"),
    path("staff-login/", views.staff_login, name="staff_login"),
    path('admin-login/', views.admin_login, name='admin_login'),
    path("login/", views.login_view, name="login"),
    path('register/', views.register, name='register'),
    path('forgot-password/', views.forgot_password, name='forgot_password'),
    path('logout/', views.logout_view, name='logout'),
    path("users/", views.user_list, name="user_list"),
    path("approve-user/<int:user_id>/", views.approve_user, name="approve_user"),
    path("delete-user/<int:user_id>/", views.delete_user, name="delete_user"),

]