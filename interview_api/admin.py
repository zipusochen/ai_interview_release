from django.contrib import admin

from .models import InterviewSessionRecord, UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("uid", "user", "display_name", "updated_at")
    search_fields = ("uid", "user__username", "display_name")


@admin.register(InterviewSessionRecord)
class InterviewSessionRecordAdmin(admin.ModelAdmin):
    list_display = ("session_id", "user", "role_label", "status", "tasks_completed", "updated_at")
    list_filter = ("status", "job_role")
    search_fields = ("session_id", "user__username", "role_label", "current_keyword")
