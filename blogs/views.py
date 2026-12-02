from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BlogPostForm
from .models import BlogPost


def index(request):
    """Главная: все публикации, новые первыми."""
    posts = BlogPost.objects.select_related("owner").order_by("-date_added", "-id")
    return render(request, "blogs/index.html", {"posts": posts})


def post_detail(request, post_id):
    post = get_object_or_404(BlogPost.objects.select_related("owner"), id=post_id)
    return render(request, "blogs/post_detail.html", {"post": post})


@login_required
def new_post(request):
    if request.method != "POST":
        form = BlogPostForm()
    else:
        form = BlogPostForm(data=request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.owner = request.user
            post.save()
            return redirect("blogs:index")
    return render(request, "blogs/new_post.html", {"form": form})


@login_required
def edit_post(request, post_id):
    # Проверка автора выполняется в представлении: чужая запись -> 404.
    post = get_object_or_404(BlogPost, id=post_id, owner=request.user)
    if request.method != "POST":
        form = BlogPostForm(instance=post)
    else:
        form = BlogPostForm(instance=post, data=request.POST)
        if form.is_valid():
            form.save()
            return redirect("blogs:index")
    return render(request, "blogs/edit_post.html", {"form": form, "post": post})
