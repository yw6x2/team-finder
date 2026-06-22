from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.contrib import messages
from .models import CustomUser
from .forms import RegisterForm, LoginForm, ProfileEditForm


def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Регистрация прошла успешно! Войдите в систему.')
            return redirect('users:login')
    else:
        form = RegisterForm()
    return render(request, 'users/register.html', {'form': form})


def user_login(request):
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect(request.GET.get('next', '/'))
    else:
        form = LoginForm()
    return render(request, 'users/login.html', {'form': form})


def user_logout(request):
    logout(request)
    return redirect('/')


def user_profile(request, user_id):
    profile_user = get_object_or_404(CustomUser, pk=user_id)
    projects = profile_user.projects.all()
    return render(request, 'users/profile.html', {
        'profile_user': profile_user,
        'projects': projects,
    })


@login_required
def profile_edit(request):
    if request.method == 'POST':
        form = ProfileEditForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Профиль обновлён.')
            return redirect('users:profile', user_id=request.user.pk)
    else:
        form = ProfileEditForm(instance=request.user)
    return render(request, 'users/profile_edit.html', {'form': form})


def users_list(request):
    users = CustomUser.objects.all()

    # Вариант 1 — фильтрация
    filter_type = request.GET.get('filter')
    if request.user.is_authenticated and filter_type:
        if filter_type == 'fav_authors':
            fav_project_ids = request.user.favorites.values_list('project_id', flat=True)
            from apps.projects.models import Project
            users = CustomUser.objects.filter(
                projects__in=fav_project_ids
            ).distinct()
        elif filter_type == 'joined_authors':
            joined_projects = request.user.joined_projects.all()
            users = CustomUser.objects.filter(
                projects__in=joined_projects
            ).distinct()
        elif filter_type == 'liked_me':
            my_project_ids = request.user.projects.values_list('id', flat=True)
            users = CustomUser.objects.filter(
                favorites__project_id__in=my_project_ids
            ).distinct()
        elif filter_type == 'my_members':
            my_projects = request.user.projects.all()
            users = CustomUser.objects.filter(
                joined_projects__in=my_projects
            ).distinct()

    paginator = Paginator(users, 12)
    page = paginator.get_page(request.GET.get('page'))
    return render(request, 'users/users_list.html', {
        'page_obj': page,
        'current_filter': filter_type,
    })
