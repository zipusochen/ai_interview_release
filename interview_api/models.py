import uuid

from django.contrib.auth.models import User
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone


def generate_public_uid() -> str:
    return f"UID-{uuid.uuid4().hex[:12].upper()}"


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    uid = models.CharField(max_length=24, unique=True, editable=False, db_index=True)
    display_name = models.CharField(max_length=80, blank=True)
    bio = models.CharField(max_length=220, blank=True)
    avatar = models.FileField(upload_to="avatars/", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.uid:
            self.uid = generate_public_uid()
        if not self.display_name:
            self.display_name = self.user.username
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.display_name} ({self.uid})"


class InterviewSessionRecord(models.Model):
    STATUS_ACTIVE = "active"
    STATUS_ENDED = "ended"
    STATUS_ABANDONED = "abandoned"
    STATUS_CHOICES = (
        (STATUS_ACTIVE, "进行中"),
        (STATUS_ENDED, "已结束"),
        (STATUS_ABANDONED, "已放弃"),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="interview_sessions")
    session_id = models.CharField(max_length=64, unique=True, db_index=True)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default=STATUS_ACTIVE, db_index=True)
    job_role = models.CharField(max_length=64, default="backend")
    role_label = models.CharField(max_length=128, blank=True)
    current_keyword = models.CharField(max_length=128, blank=True)
    session_state = models.JSONField(default=dict, blank=True)
    last_report = models.JSONField(default=dict, blank=True)
    final_report = models.JSONField(default=dict, blank=True)
    tasks_completed = models.PositiveIntegerField(default=0)
    started_at = models.DateTimeField(default=timezone.now, db_index=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at", "-started_at"]

    def __str__(self):
        return f"{self.user.username} · {self.role_label or self.job_role} · {self.status}"


class UserResume(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="resume_profile")
    data = models.JSONField(default=dict, blank=True)
    raw_text = models.TextField(blank=True)
    template = models.CharField(max_length=32, default="classic")
    uploaded_file = models.FileField(upload_to="resumes/", blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} · resume"


class StudyActivity(models.Model):
    TYPE_CHECKIN = "checkin"
    TYPE_REFLECTION = "reflection"
    TYPE_BLOG = "blog"
    TYPE_CHOICES = (
        (TYPE_CHECKIN, "学习打卡"),
        (TYPE_REFLECTION, "学习心得"),
        (TYPE_BLOG, "博客分享"),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="study_activities")
    activity_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default=TYPE_CHECKIN, db_index=True)
    title = models.CharField(max_length=120, blank=True)
    content = models.TextField(blank=True)
    link_url = models.URLField(blank=True, max_length=500)
    created_at = models.DateTimeField(default=timezone.now, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "-updated_at"]

    def __str__(self):
        return f"{self.user.username} · {self.get_activity_type_display()} · {self.title or self.created_at:%Y-%m-%d}"


class QuestionPracticeRecord(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="question_practice_records")
    question_id = models.CharField(max_length=160, db_index=True)
    role = models.CharField(max_length=64, db_index=True)
    role_label = models.CharField(max_length=128, blank=True)
    topic = models.CharField(max_length=128, blank=True, db_index=True)
    question = models.TextField()
    answer = models.TextField(blank=True)
    evaluation = models.JSONField(default=dict, blank=True)
    score_total = models.FloatField(null=True, blank=True, db_index=True)
    created_at = models.DateTimeField(default=timezone.now, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at", "-created_at"]

    def __str__(self):
        return f"{self.user.username} · {self.topic or self.role} · {self.score_total if self.score_total is not None else '--'}"


@receiver(post_save, sender=User)
def ensure_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance, display_name=instance.username)
        return

    profile, _ = UserProfile.objects.get_or_create(user=instance)
    if not profile.display_name:
        profile.display_name = instance.username
        profile.save(update_fields=["display_name", "updated_at"])
