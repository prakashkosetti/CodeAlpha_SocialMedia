from django.contrib import admin
from django.urls import path
from social import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.index),
    path("api/register/", views.register),
    path("api/login/", views.login_view),
    path("api/logout/", views.logout_view),
    path("api/me/", views.me),
    path("api/posts/", views.posts),
    path("api/posts/<int:post_id>/comments/", views.add_comment),
    path("api/posts/<int:post_id>/like/", views.toggle_like),
    path("api/users/<int:user_id>/", views.user_profile),
    path("api/users/<int:user_id>/follow/", views.toggle_follow),
]
