from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _

from apps.core.constants.project_constants import (
    PROJECT_NAME_MAX_LENGTH,
    PROJECT_STATUS_OPEN,
    PROJECT_STATUS_CHOICES,
)


class Project(models.Model):
    name = models.CharField(
        max_length=PROJECT_NAME_MAX_LENGTH,
        verbose_name=_('Название проекта')
    )
    description = models.TextField(
        blank=True,
        null=True,
        verbose_name=_('Описание')
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='projects',
        verbose_name=_('Автор')
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Дата создания')
    )
    github_url = models.URLField(
        blank=True,
        null=True,
        verbose_name=_('Ссылка на GitHub')
    )
    status = models.CharField(
        max_length=max(len(status[0]) for status in PROJECT_STATUS_CHOICES),
        choices=PROJECT_STATUS_CHOICES,
        default=PROJECT_STATUS_OPEN,
        verbose_name=_('Статус')
    )
    participants = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='participating_projects',
        blank=True,
        verbose_name=_('Участники')
    )

    class Meta:
        ordering = ['-created_at']
        verbose_name = _('Проект')
        verbose_name_plural = _('Проекты')

    def __str__(self):
        return self.name

    def is_participant(self, user):
        return self.participants.filter(id=user.id).exists()

    def can_join(self, user):
        return self.status == PROJECT_STATUS_OPEN and not self.is_participant(user) and user != self.owner


class FavoriteProject(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='favorite_projects',
        verbose_name=_('Пользователь')
    )
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='interested_users',
        verbose_name=_('Проект')
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Дата добавления')
    )

    class Meta:
        unique_together = ['user', 'project']
        verbose_name = _('Избранный проект')
        verbose_name_plural = _('Избранные проекты')

    def __str__(self):
        return f"{self.user.full_name} -> {self.project.name}"
