from django.contrib import admin
from .models import Comment, Follow, Post, Profile

admin.site.register([Profile, Post, Comment, Follow])
