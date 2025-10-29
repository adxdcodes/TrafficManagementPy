from django.contrib import admin
from .models import VideoJob


@admin.register(VideoJob)
class VideoJobAdmin(admin.ModelAdmin):
    list_display = ('id', 'status', 'progress', 'created_at')
    readonly_fields = ('created_at', 'started_at', 'finished_at')
