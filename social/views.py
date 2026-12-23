import json

from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST

from .models import Comment, Follow, Post, Profile


def error(message, status=400):
    return JsonResponse({"error": message}, status=status)


@ensure_csrf_cookie
def index(request):
    return render(request, "index.html")


@require_POST
def register(request):
    data = json.loads(request.body)
    password = data.get("password", "")
    form = UserCreationForm({
        "username": data.get("username", ""),
        "password1": password,
        "password2": password,
    })
    if not form.is_valid():
        return error(" ".join(e for errors in form.errors.values() for e in errors))
    user = form.save()
    login(request, user)
    return JsonResponse({"username": user.username}, status=201)


@require_POST
def login_view(request):
    form = AuthenticationForm(request, data=json.loads(request.body))
    if not form.is_valid():
        return error("Wrong username or password.")
    login(request, form.get_user())
    return JsonResponse({"username": form.get_user().username})


@require_POST
def logout_view(request):
    logout(request)
    return JsonResponse({"ok": True})


def me(request):
    name = request.user.username if request.user.is_authenticated else None
    return JsonResponse({"username": name})


def posts(request):
    user = request.user
    if request.method == "POST":
        if not user.is_authenticated:
            return error("Log in first.", 401)
        content = json.loads(request.body).get("content", "").strip()
        if not content or len(content) > 500:
            return error("Write 1 to 500 characters.")
        Post.objects.create(author=user, content=content)
        return JsonResponse({"ok": True}, status=201)

    followed = set()
    if user.is_authenticated:
        followed = set(user.following.values_list("following_id", flat=True))

    data = [{
        "id": p.id,
        "author": p.author.username,
        "author_id": p.author_id,
        "content": p.content,
        "likes": p.likes.count(),
        "liked": p.likes.filter(id=user.id).exists(),
        "following": p.author_id in followed,
        "mine": p.author_id == user.id,
        "comments": [{"author": c.author.username, "text": c.text}
                     for c in p.comments.all()],
    } for p in Post.objects.all()]
    return JsonResponse({"posts": data})


@require_POST
def add_comment(request, post_id):
    if not request.user.is_authenticated:
        return error("Log in first.", 401)
    post = get_object_or_404(Post, id=post_id)
    text = json.loads(request.body).get("text", "").strip()
    if not text or len(text) > 300:
        return error("Write 1 to 300 characters.")
    Comment.objects.create(post=post, author=request.user, text=text)
    return JsonResponse({"ok": True}, status=201)


@require_POST
def toggle_like(request, post_id):
    if not request.user.is_authenticated:
        return error("Log in first.", 401)
    post = get_object_or_404(Post, id=post_id)
    if post.likes.filter(id=request.user.id).exists():
        post.likes.remove(request.user)
    else:
        post.likes.add(request.user)
    return JsonResponse({"ok": True})


@require_POST
def toggle_follow(request, user_id):
    if not request.user.is_authenticated:
        return error("Log in first.", 401)
    target = get_object_or_404(User, id=user_id)
    if target == request.user:
        return error("You can't follow yourself.")
    follow, created = Follow.objects.get_or_create(follower=request.user, following=target)
    if not created:
        follow.delete()
    return JsonResponse({"ok": True})


def user_profile(request, user_id):
    person = get_object_or_404(User, id=user_id)
    profile, _ = Profile.objects.get_or_create(user=person)
    if request.method == "POST":
        if request.user != person:
            return error("You can edit only your own profile.", 403)
        profile.bio = json.loads(request.body).get("bio", "").strip()[:200]
        profile.save()
    return JsonResponse({
        "username": person.username,
        "bio": profile.bio,
        "followers": person.followers.count(),
        "following": person.following.count(),
        "posts": person.posts.count(),
        "mine": request.user == person,
    })
