from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponseBadRequest, HttpResponseForbidden
from django.urls import reverse
from django.views.decorators.http import require_http_methods

from .models import Project, FavoriteProject
from .forms import ProjectForm
from apps.core.pagination import paginate_items
from apps.core.constants.project_constants import PROJECT_STATUS_OPEN, PROJECT_STATUS_CLOSED


def get_favorite_ids(user):
    """Return the ids of the projects the user has added to favorites."""
    if not user.is_authenticated:
        return set()
    return set(user.favorite_projects.values_list('project_id', flat=True))


def project_list_view(request):
    projects = Project.objects.filter(
        status=PROJECT_STATUS_OPEN).select_related('owner')
    page_obj = paginate_items(request, projects)
    return render(request, 'projects/project_list.html', {
        'projects': page_obj,
        'favorite_ids': get_favorite_ids(request.user),
    })


def project_detail_view(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    user = request.user
    return render(request, 'projects/project-details.html', {
        'project': project,
        'is_owner': project.owner == user,
        'is_participant': user.is_authenticated and project.is_participant(user),
        'can_join': user.is_authenticated and project.can_join(user),
        'favorite_ids': get_favorite_ids(user),
    })


@login_required
def create_project_view(request):
    form = ProjectForm(request.POST or None)

    if request.method != 'POST' or not form.is_valid():
        return render(request, 'projects/create-project.html', {'form': form, 'is_edit': False})

    project = form.save(commit=False)
    project.owner = request.user
    project.save()
    project.participants.add(request.user)
    return redirect(reverse('projects:project_detail', args=[project.id]))


@login_required
def edit_project_view(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    if project.owner != request.user:
        return redirect(reverse('projects:project_detail', args=[project.id]))

    form = ProjectForm(request.POST or None, instance=project)

    if request.method != 'POST' or not form.is_valid():
        return render(request, 'projects/create-project.html', {
            'form': form,
            'is_edit': True,
            'project': project
        })

    form.save()
    return redirect(reverse('projects:project_detail', args=[project.id]))


@login_required
@require_http_methods(['POST'])
def toggle_favorite_view(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    favorite = FavoriteProject.objects.filter(
        user=request.user, project=project)
    already_favorited = favorite.exists()

    if already_favorited:
        favorite.delete()
    else:
        FavoriteProject.objects.create(user=request.user, project=project)

    return JsonResponse({'status': 'ok', 'favorited': not already_favorited})


@login_required
def favorite_projects_view(request):
    projects = Project.objects.filter(
        interested_users__user=request.user).select_related('owner')
    page_obj = paginate_items(request, projects)
    return render(request, 'projects/favorite_projects.html', {
        'projects': page_obj,
        'favorite_ids': get_favorite_ids(request.user),
    })


@login_required
@require_http_methods(['POST'])
def toggle_participate_view(request, project_id):
    project = get_object_or_404(Project, id=project_id)

    if project.owner == request.user:
        return JsonResponse(
            {'status': 'error', 'message': 'Владелец не может покинуть проект'},
            status=HttpResponseBadRequest.status_code
        )

    is_participant = project.is_participant(request.user)

    if not is_participant and not project.can_join(request.user):
        return JsonResponse(
            {'status': 'error', 'message': 'Проект закрыт для новых участников'},
            status=HttpResponseBadRequest.status_code
        )

    if is_participant:
        project.participants.remove(request.user)
    else:
        project.participants.add(request.user)

    return JsonResponse({'status': 'ok', 'is_participating': not is_participant})


@login_required
@require_http_methods(['POST'])
def complete_project_view(request, project_id):
    project = get_object_or_404(Project, id=project_id)

    if project.owner != request.user:
        return JsonResponse(
            {'status': 'error', 'message': 'Только владелец может завершить проект'},
            status=HttpResponseForbidden.status_code
        )

    if project.status == PROJECT_STATUS_OPEN:
        project.status = PROJECT_STATUS_CLOSED
        project.save()
        return JsonResponse({'status': 'ok', 'project_status': project.status})

    return JsonResponse(
        {'status': 'error', 'message': 'Проект уже завершён'},
        status=HttpResponseBadRequest.status_code
    )
