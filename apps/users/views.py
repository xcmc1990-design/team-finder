from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .models import User
from .forms import RegistrationForm, LoginForm, UserEditForm
from apps.core.pagination import paginate_items


def register_view(request):
    form = RegistrationForm(request.POST or None)

    if request.method != 'POST' or not form.is_valid():
        return render(request, 'users/register.html', {'form': form})

    user = form.save()
    login(request, user)
    return redirect('projects:project_list')


def login_view(request):
    form = LoginForm(request.POST or None)

    if request.method != 'POST' or not form.is_valid():
        return render(request, 'users/login.html', {'form': form})

    login(request, form.user)

    next_url = request.GET.get('next', '')
    if url_has_allowed_host_and_scheme(
            next_url, allowed_hosts={request.get_host()},
            require_https=request.is_secure()):
        return redirect(next_url)
    return redirect('projects:project_list')


@require_POST
def logout_view(request):
    logout(request)
    return redirect('projects:project_list')


def user_detail_view(request, user_id):
    user_obj = get_object_or_404(User, id=user_id)
    projects = user_obj.owned_projects
    return render(request, 'users/user-details.html', {
        'user_obj': user_obj,
        'projects': projects
    })


@login_required
def edit_profile_view(request):
    # Edit a separate copy, so an invalid form does not alter request.user.
    profile = get_object_or_404(User, id=request.user.id)
    form = UserEditForm(request.POST or None,
                        request.FILES or None, instance=profile)

    if form.is_valid():
        form.save()
        return redirect('users:user_detail', user_id=request.user.id)

    return render(request, 'users/edit_profile.html', {'form': form})


def get_user_filters(user):
    """Map each filter name to the users it selects for the given user."""
    return {
        'favorite_authors': Q(projects__interested_users__user=user),
        'participated_authors': Q(projects__participants=user),
        'liked_my_projects': Q(favorite_projects__project__owner=user),
        'my_project_participants': Q(participating_projects__owner=user),
    }


def participants_list_view(request):
    users = User.objects.filter(is_active=True)
    active_filter = ''

    if request.user.is_authenticated:
        user_filters = get_user_filters(request.user)
        requested = request.GET.get('filter', '')
        if requested in user_filters:
            active_filter = requested
            users = users.filter(user_filters[requested]).exclude(
                id=request.user.id).distinct()

    page_obj = paginate_items(request, users)
    return render(request, 'users/participants.html', {
        'participants': page_obj,
        'active_filter': active_filter,
    })
