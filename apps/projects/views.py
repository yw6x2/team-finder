from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.contrib import messages
from .models import Project, Favorite
from .forms import ProjectForm


def project_list(request):
    projects = Project.objects.select_related('author').all()
    paginator = Paginator(projects, 12)
    page = paginator.get_page(request.GET.get('page'))

    favorites = set()
    if request.user.is_authenticated:
        favorites = set(
            request.user.favorites.values_list('project_id', flat=True)
        )

    return render(request, 'projects/project_list.html', {
        'page_obj': page,
        'favorites': favorites,
    })


def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)
    is_favorite = False
    is_member = False
    if request.user.is_authenticated:
        is_favorite = Favorite.objects.filter(user=request.user, project=project).exists()
        is_member = project.members.filter(pk=request.user.pk).exists()
    return render(request, 'projects/project_detail.html', {
        'project': project,
        'is_favorite': is_favorite,
        'is_member': is_member,
    })


@login_required
def project_create(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.author = request.user
            project.save()
            messages.success(request, 'Проект создан!')
            return redirect('projects:detail', pk=project.pk)
    else:
        form = ProjectForm()
    return render(request, 'projects/project_form.html', {'form': form, 'title': 'Создать проект'})


@login_required
def project_edit(request, pk):
    project = get_object_or_404(Project, pk=pk, author=request.user)
    if request.method == 'POST':
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, 'Проект обновлён.')
            return redirect('projects:detail', pk=project.pk)
    else:
        form = ProjectForm(instance=project)
    return render(request, 'projects/project_form.html', {'form': form, 'title': 'Редактировать проект', 'project': project})


@login_required
def project_finish(request, pk):
    project = get_object_or_404(Project, pk=pk, author=request.user)
    project.status = Project.STATUS_DONE
    project.save()
    messages.success(request, 'Проект завершён.')
    return redirect('projects:detail', pk=project.pk)


@login_required
def project_join(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.author != request.user:
        project.members.add(request.user)
        messages.success(request, 'Вы присоединились к проекту!')
    return redirect('projects:detail', pk=project.pk)


@login_required
def favorite_toggle(request, pk):
    project = get_object_or_404(Project, pk=pk)
    fav, created = Favorite.objects.get_or_create(user=request.user, project=project)
    if not created:
        fav.delete()
        is_fav = False
    else:
        is_fav = True

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'is_favorite': is_fav})
    return redirect(request.META.get('HTTP_REFERER', '/'))


@login_required
def favorites_list(request):
    favorites = Favorite.objects.filter(user=request.user).select_related('project')
    projects = [f.project for f in favorites]
    fav_ids = {p.pk for p in projects}
    return render(request, 'projects/favorites.html', {
        'projects': projects,
        'favorites': fav_ids,
    })
