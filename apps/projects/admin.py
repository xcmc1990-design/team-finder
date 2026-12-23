from django.contrib import admin

from .models import Project, FavoriteProject


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('name', 'owner__email', 'owner__name')
    raw_id_fields = ('owner', 'participants')


@admin.register(FavoriteProject)
class FavoriteProjectAdmin(admin.ModelAdmin):
    list_display = ('user', 'project', 'created_at')
    list_filter = ('created_at',)
    raw_id_fields = ('user', 'project')
