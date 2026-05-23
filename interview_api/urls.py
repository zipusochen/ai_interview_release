from django.urls import path

from . import views


urlpatterns = [
    path("health/", views.health),
    path("auth/me/", views.auth_me),
    path("auth/profile/", views.auth_profile),
    path("auth/register/", views.auth_register),
    path("auth/login/", views.auth_login),
    path("auth/logout/", views.auth_logout),
    path("resume/", views.resume_profile),
    path("resume/upload/", views.resume_upload),
    path("study/activities/", views.study_activities),
    path("study/activities/<int:activity_id>/", views.study_activity_detail),
    path("voice/transcribe/", views.voice_transcribe),
    path("session/start/", views.session_start),
    path("session/<str:session_id>/message/", views.session_message),
    path("session/<str:session_id>/voice-message/", views.session_voice_message),
    path("session/<str:session_id>/voice-transcribe/", views.session_voice_transcribe),
    path("session/<str:session_id>/next/", views.session_next),
    path("session/<str:session_id>/end/", views.session_end),
    path("session/history/", views.session_history),
    path("session/history/<str:session_id>/", views.session_history_detail),
    path("growth/insights/", views.growth_insights),
    path("job/training-plan/", views.job_training_plan),
    path("practice/generate/", views.practice_generate),
    path("practice/evaluate/", views.practice_evaluate),
    path("question-bank/list/", views.question_bank_list),
    path("question-bank/evaluate/", views.question_bank_evaluate),
    path("avatar/generate/", views.generate_talking_avatar),
    path("avatar/status/<str:video_id>/", views.talking_avatar_status),
    path("avatar/video/", views.avatar_video_stream),
    path("tts/speak/", views.tts_speak),
]
