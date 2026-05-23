import json
import logging
import re
import uuid
from collections import Counter
from datetime import timedelta
from pathlib import Path
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import models
from django.http import HttpResponse, JsonResponse, StreamingHttpResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt

from interview_core import InterviewEngine, InterviewSession
from voice_input.service import VoiceInputError, transcribe_uploaded_audio

from .models import InterviewSessionRecord, QuestionPracticeRecord, StudyActivity, UserProfile, UserResume


engine = InterviewEngine()
logger = logging.getLogger(__name__)


def json_body(request):
    if not request.body:
        return {}
    return json.loads(request.body.decode("utf-8"))


def request_data(request):
    content_type = (request.content_type or "").lower()
    if "multipart/form-data" in content_type or "application/x-www-form-urlencoded" in content_type:
        return request.POST
    return json_body(request)


def options_ok():
    return HttpResponse(status=204)


def error_response(message: str, status: int = 400):
    return JsonResponse({"error": message}, status=status)


def get_uploaded_audio(request):
    return request.FILES.get("audio") or request.FILES.get("file")


def ensure_profile(user) -> UserProfile:
    profile, _ = UserProfile.objects.get_or_create(
        user=user,
        defaults={"display_name": user.username},
    )
    if not profile.display_name:
        profile.display_name = user.username
        profile.save(update_fields=["display_name", "updated_at"])
    return profile


def avatar_url(profile: UserProfile) -> str:
    if not profile.avatar:
        return ""
    try:
        return profile.avatar.url
    except ValueError:
        return ""


DEFAULT_RESUME_DATA = {
    "basics": {"name": "", "phone": "", "email": "", "city": "", "target": "", "summary": ""},
    "education": [{"school": "", "degree": "", "major": "", "period": "", "highlights": ""}],
    "skills": {"languages": "", "frameworks": "", "tools": "", "databases": "", "others": ""},
    "projects": [{"name": "", "role": "", "period": "", "tech": "", "description": "", "highlights": ""}],
    "experience": [{"company": "", "title": "", "period": "", "description": "", "highlights": ""}],
    "awards": "",
}


def ensure_resume(user) -> UserResume:
    resume, _ = UserResume.objects.get_or_create(user=user, defaults={"data": DEFAULT_RESUME_DATA})
    if not resume.data:
        resume.data = DEFAULT_RESUME_DATA
        resume.save(update_fields=["data", "updated_at"])
    return resume


def resume_payload(resume: UserResume) -> dict:
    return {
        "data": resume.data or DEFAULT_RESUME_DATA,
        "raw_text": resume.raw_text or "",
        "template": resume.template or "classic",
        "uploaded_file_name": Path(resume.uploaded_file.name).name if resume.uploaded_file else "",
        "updated_at": resume.updated_at.isoformat() if resume.updated_at else "",
    }


def study_activity_payload(activity: StudyActivity) -> dict:
    return {
        "id": activity.id,
        "activity_type": activity.activity_type,
        "type_label": activity.get_activity_type_display(),
        "title": activity.title,
        "content": activity.content,
        "link_url": activity.link_url,
        "created_at": activity.created_at.isoformat() if activity.created_at else "",
        "updated_at": activity.updated_at.isoformat() if activity.updated_at else "",
    }


def question_practice_record_payload(record: QuestionPracticeRecord) -> dict:
    return {
        "id": record.id,
        "question_id": record.question_id,
        "role": record.role,
        "role_label": record.role_label,
        "topic": record.topic,
        "question": record.question,
        "answer": record.answer,
        "evaluation": record.evaluation or {},
        "score_total": record.score_total,
        "created_at": record.created_at.isoformat() if record.created_at else "",
        "updated_at": record.updated_at.isoformat() if record.updated_at else "",
    }


def clean_resume_text(text: str) -> str:
    text = re.sub(r"\s+", " ", str(text or "")).strip()
    return text[:6000]


def build_resume_context(user) -> str:
    try:
        resume = ensure_resume(user)
    except Exception:
        return ""
    data = resume.data or {}
    basics = data.get("basics") or {}
    skills = data.get("skills") or {}
    lines = []
    target = basics.get("target") or ""
    summary = basics.get("summary") or ""
    if target:
        lines.append(f"求职目标：{target}")
    if summary:
        lines.append(f"个人总结：{summary}")
    skill_text = "；".join(str(value).strip() for value in skills.values() if str(value).strip())
    if skill_text:
        lines.append(f"技能栈：{skill_text}")
    for project in (data.get("projects") or [])[:3]:
        if not isinstance(project, dict):
            continue
        name = project.get("name") or "项目"
        desc = "；".join(
            str(project.get(key) or "").strip()
            for key in ("role", "tech", "description", "highlights")
            if str(project.get(key) or "").strip()
        )
        if desc:
            lines.append(f"项目经历：{name} - {desc}")
    for exp in (data.get("experience") or [])[:2]:
        if not isinstance(exp, dict):
            continue
        desc = "；".join(
            str(exp.get(key) or "").strip()
            for key in ("company", "title", "description", "highlights")
            if str(exp.get(key) or "").strip()
        )
        if desc:
            lines.append(f"工作/实习：{desc}")
    if resume.raw_text:
        lines.append(f"上传简历摘要：{clean_resume_text(resume.raw_text)[:1800]}")
    return clean_resume_text("\n".join(lines))


def extract_resume_upload_text(uploaded_file) -> str:
    filename = (uploaded_file.name or "").lower()
    suffix = Path(filename).suffix
    if suffix in {".txt", ".md"}:
        return uploaded_file.read().decode("utf-8", errors="ignore")
    if suffix == ".docx":
        try:
            import docx2txt
        except Exception as exc:
            raise ValueError(f"当前环境无法解析 docx：{exc}") from exc
        temp_path = Path("/tmp") / f"resume_upload_{uuid.uuid4().hex}.docx"
        with temp_path.open("wb") as file:
            for chunk in uploaded_file.chunks():
                file.write(chunk)
        try:
            return docx2txt.process(str(temp_path)) or ""
        finally:
            temp_path.unlink(missing_ok=True)
    raise ValueError("暂时支持 txt、md、docx 简历上传，也可以直接粘贴简历文本。")


def build_initials(name: str) -> str:
    clean_name = "".join(part for part in str(name or "").strip() if not part.isspace())
    if not clean_name:
        return "ME"
    return clean_name[:2].upper()


def user_payload(user):
    profile = ensure_profile(user)
    display_name = profile.display_name or user.username
    return {
        "id": user.id,
        "uid": profile.uid,
        "username": user.username,
        "display_name": display_name,
        "bio": profile.bio,
        "avatar_url": avatar_url(profile),
        "initials": build_initials(display_name),
        "role": "admin" if user.is_staff or user.is_superuser else "user",
        "is_staff": user.is_staff,
        "is_superuser": user.is_superuser,
        "joined_at": user.date_joined.isoformat(),
    }


def session_record_payload(record: InterviewSessionRecord) -> dict:
    state = record.session_state or {}
    return {
        "session": {
            "session_id": record.session_id,
            "start_time": state.get("start_time", ""),
            "job_role": record.job_role,
            "role_label": record.role_label,
            "current_keyword": record.current_keyword,
            "turn_count": state.get("turn_count", 0),
            "tasks_completed": record.tasks_completed,
            "planned_questions": state.get("planned_questions", len(state.get("question_plan", []))),
            "current_question_number": state.get("current_question_index", 0),
            "target_focus_topics": state.get("target_focus_topics", []),
            "session_mode": state.get("session_mode", "text"),
            "delivery_metrics": state.get("delivery_metrics", []),
            "progress": state.get("progress", {}),
        },
        "messages": state.get("chat_history", []),
        "keyword": record.current_keyword,
        "role_label": record.role_label,
        "status": record.status,
        "last_report": record.last_report or None,
        "final_report": record.final_report or None,
        "updated_at": record.updated_at.isoformat(),
    }


def session_record_summary(record: InterviewSessionRecord) -> dict:
    state = record.session_state or {}
    report = record.final_report or {}
    return {
        "session_id": record.session_id,
        "status": record.status,
        "role_label": record.role_label,
        "job_role": record.job_role,
        "current_keyword": record.current_keyword,
        "tasks_completed": record.tasks_completed,
        "planned_questions": state.get("planned_questions", len(state.get("question_plan", []))),
        "session_mode": state.get("session_mode", "text"),
        "total_score": report.get("total_score"),
        "headline": report.get("headline") or report.get("strengths") or "",
        "started_at": record.started_at.isoformat() if record.started_at else "",
        "ended_at": record.ended_at.isoformat() if record.ended_at else "",
        "updated_at": record.updated_at.isoformat(),
    }


def session_record_detail(record: InterviewSessionRecord) -> dict:
    state = record.session_state or {}
    return {
        **session_record_summary(record),
        "session": {
            "session_id": record.session_id,
            "start_time": state.get("start_time", ""),
            "job_role": record.job_role,
            "role_label": record.role_label,
            "current_keyword": record.current_keyword,
            "tasks_completed": record.tasks_completed,
            "planned_questions": state.get("planned_questions", len(state.get("question_plan", []))),
            "session_mode": state.get("session_mode", "text"),
            "delivery_metrics": state.get("delivery_metrics", []),
        },
        "tasks": state.get("tasks", []),
        "last_report": record.last_report or None,
        "final_report": record.final_report or None,
    }


def clean_practice_text(value) -> str:
    text = str(value or "").replace("**", " ").strip()
    return " ".join(text.split())


def add_practice_terms(terms: list[str], value, *, limit: int = 4) -> None:
    if value is None:
        return
    if isinstance(value, dict):
        for key in ("issue", "weakness", "action", "why", "topic", "keyword", "label", "evidence", "improvement"):
            add_practice_terms(terms, value.get(key), limit=1)
        return
    if isinstance(value, (list, tuple)):
        for item in value[:limit]:
            add_practice_terms(terms, item, limit=1)
        return

    text = clean_practice_text(value)
    if not text:
        return
    chunks = []
    for part in text.replace("；", "。").replace(";", "。").split("。"):
        part = clean_practice_text(part)
        if part:
            chunks.append(part)
    for chunk in chunks[:limit] or [text]:
        if 2 <= len(chunk) <= 80 and chunk not in terms:
            terms.append(chunk)


def score_total_from_task(task: dict):
    score = (task or {}).get("score") or {}
    total = score.get("score_total")
    if isinstance(total, (int, float)):
        return float(total)
    total = score.get("total_score")
    if isinstance(total, (int, float)):
        return float(total)
    return None


def build_practice_seed_from_record(record: InterviewSessionRecord) -> dict:
    state = record.session_state or {}
    tasks = [task for task in state.get("tasks", []) if isinstance(task, dict)]
    scored_tasks = sorted(
        tasks,
        key=lambda item: score_total_from_task(item) if score_total_from_task(item) is not None else 101,
    )

    terms = []
    for task in scored_tasks[:3]:
        add_practice_terms(terms, task.get("keyword"), limit=1)
        add_practice_terms(terms, (task.get("score") or {}).get("weakness"), limit=2)
        add_practice_terms(terms, (task.get("score") or {}).get("suggestion"), limit=2)

    final_report = record.final_report or {}
    last_report = record.last_report or {}
    for field in ("priority_focus", "action_items", "path_steps", "weaknesses", "path"):
        add_practice_terms(terms, final_report.get(field), limit=3)
    for field in ("weakness", "suggestion", "diagnosis", "action_items"):
        add_practice_terms(terms, last_report.get(field), limit=3)

    direction = ""
    for task in scored_tasks:
        keyword = clean_practice_text(task.get("keyword"))
        if keyword:
            direction = keyword
            break
    direction = direction or clean_practice_text(record.current_keyword)
    if not direction and terms:
        direction = terms[0]

    weak_task = scored_tasks[0] if scored_tasks else {}
    weak_score = score_total_from_task(weak_task)
    return {
        "session_id": record.session_id,
        "role": record.job_role,
        "role_label": record.role_label,
        "direction": direction,
        "weaknesses": terms[:10],
        "summary": {
            "weakest_topic": clean_practice_text(weak_task.get("keyword")) or direction,
            "weakest_score": round(weak_score, 1) if weak_score is not None else None,
            "headline": clean_practice_text(final_report.get("headline") or final_report.get("weaknesses") or last_report.get("weakness")),
            "ended_at": record.ended_at.isoformat() if record.ended_at else "",
        },
    }


def build_user_summary(user) -> dict:
    records = InterviewSessionRecord.objects.filter(user=user)
    active_records = list(records.filter(status=InterviewSessionRecord.STATUS_ACTIVE).order_by("-updated_at"))
    active_text_record = next((record for record in active_records if (record.session_state or {}).get("session_mode", "text") != "voice"), None)
    active_voice_record = next((record for record in active_records if (record.session_state or {}).get("session_mode", "text") == "voice"), None)
    active_record = active_text_record or active_voice_record
    ended_records = list(records.filter(status=InterviewSessionRecord.STATUS_ENDED).order_by("-ended_at", "-updated_at")[:5])
    all_scored_records = records.filter(status=InterviewSessionRecord.STATUS_ENDED)
    study_activities = list(StudyActivity.objects.filter(user=user).order_by("-created_at", "-updated_at")[:5])
    now = timezone.now()
    recent_cutoff = now - timedelta(days=7)
    question_records = QuestionPracticeRecord.objects.filter(user=user)

    scores = []
    for record in all_scored_records:
        total_score = (record.final_report or {}).get("total_score")
        if isinstance(total_score, (int, float)):
            scores.append(float(total_score))

    recent_sessions = []
    for record in ended_records:
        report = record.final_report or {}
        recent_sessions.append(
            {
                "session_id": record.session_id,
                "role_label": record.role_label,
                "job_role": record.job_role,
                "current_keyword": record.current_keyword,
                "tasks_completed": record.tasks_completed,
                "total_score": report.get("total_score"),
                "ended_at": record.ended_at.isoformat() if record.ended_at else "",
            }
        )

    recent_learning_seconds = 0
    recent_learning_records = records.filter(
        models.Q(ended_at__gte=recent_cutoff)
        | models.Q(status=InterviewSessionRecord.STATUS_ACTIVE, started_at__gte=recent_cutoff)
    )
    for record in recent_learning_records:
        started_at = record.started_at or record.updated_at or now
        ended_at = record.ended_at or (now if record.status == InterviewSessionRecord.STATUS_ACTIVE else record.updated_at or now)
        effective_start = max(started_at, recent_cutoff)
        if ended_at > effective_start:
            recent_learning_seconds += (ended_at - effective_start).total_seconds()

    latest_record = active_record or (ended_records[0] if ended_records else None)
    latest_study_activity = study_activities[0] if study_activities else None
    return {
        "completed_sessions": records.filter(status=InterviewSessionRecord.STATUS_ENDED).count(),
        "average_score": round(sum(scores) / len(scores), 1) if scores else None,
        "recent_learning_minutes": round(recent_learning_seconds / 60),
        "question_practice_count": question_records.values("question_id").distinct().count(),
        "recent_sessions": recent_sessions,
        "study_activities": [study_activity_payload(activity) for activity in study_activities],
        "active_session": session_record_payload(active_text_record) if active_text_record else None,
        "active_voice_session": session_record_payload(active_voice_record) if active_voice_record else None,
        "latest_focus": latest_record.current_keyword if latest_record else "",
        "latest_role_label": latest_record.role_label if latest_record else "",
        "latest_activity_at": latest_study_activity.created_at.isoformat() if latest_study_activity else "",
    }


RESOURCE_BANK = {
    "backend": [
        {"title": "REST API 设计最佳实践", "type": "技术文章", "url": "https://martinfowler.com/articles/richardsonMaturityModel.html"},
        {"title": "数据库事务与隔离级别速查", "type": "知识卡片", "url": "https://www.postgresql.org/docs/current/transaction-iso.html"},
        {"title": "高并发系统设计清单", "type": "练习模板", "url": "https://github.com/donnemartin/system-design-primer"},
    ],
    "frontend": [
        {"title": "Web 性能优化实战", "type": "技术文章", "url": "https://web.dev/learn/performance"},
        {"title": "无障碍开发基础", "type": "知识卡片", "url": "https://developer.mozilla.org/docs/Web/Accessibility"},
        {"title": "前端工程化检查清单", "type": "练习模板", "url": "https://vite.dev/guide/"},
    ],
    "python_backend": [
        {"title": "Python 并发模型对比", "type": "技术文章", "url": "https://docs.python.org/3/library/asyncio.html"},
        {"title": "Django 性能调优指南", "type": "知识卡片", "url": "https://docs.djangoproject.com/en/stable/topics/performance/"},
        {"title": "API 异常与日志模板", "type": "练习模板", "url": "https://docs.python.org/3/howto/logging.html"},
    ],
}


def _safe_float(value):
    return float(value) if isinstance(value, (int, float)) else None


def build_growth_insights(user) -> dict:
    ended_records = list(
        InterviewSessionRecord.objects.filter(
            user=user,
            status=InterviewSessionRecord.STATUS_ENDED,
        )
        .order_by("ended_at", "updated_at")
    )

    trend_points = []
    recent_activity = []
    dimension_values = {"correctness": [], "completeness": [], "clarity": [], "role_fit": [],
                       "logic_score": [], "communication_score": [], "knowledge_score": []}
    weakness_counter = Counter()
    module_counter = Counter()
    completed_ratios = []
    scored_records = []

    for index, record in enumerate(ended_records[-12:], start=1):
        report = record.final_report or {}
        total_score = _safe_float(report.get("total_score"))
        state = record.session_state or {}
        planned_questions = state.get("planned_questions") or len(state.get("question_plan", [])) or record.tasks_completed or 0
        completed_ratio = (
            min(1, record.tasks_completed / planned_questions)
            if planned_questions
            else (1 if record.tasks_completed else 0)
        )
        completed_ratios.append(completed_ratio)
        module_name = record.current_keyword or report.get("focus_module") or record.role_label or "综合能力"
        if module_name:
            module_counter[str(module_name)[:40]] += 1

        if total_score is not None:
            scored_records.append((record, total_score))
            trend_points.append(
                {
                    "index": index,
                    "session_id": record.session_id,
                    "score": round(total_score, 1),
                    "role_label": record.role_label,
                    "keyword": record.current_keyword,
                    "ended_at": record.ended_at.isoformat() if record.ended_at else "",
                }
            )

        tasks = state.get("tasks", [])
        for task in tasks:
            score = (task or {}).get("score") or {}
            for field in dimension_values:
                numeric = _safe_float(score.get(field))
                if numeric is not None:
                    dimension_values[field].append(numeric)
            weakness_text = str(score.get("weakness", "")).strip()
            if weakness_text:
                weakness_counter[weakness_text[:36]] += 1

    for record in ended_records[-6:][::-1]:
        report = record.final_report or {}
        score = _safe_float(report.get("total_score"))
        state = record.session_state or {}
        planned = state.get("planned_questions") or len(state.get("question_plan", [])) or record.tasks_completed or 0
        ratio = min(1, record.tasks_completed / planned) if planned else (1 if record.tasks_completed else 0)
        quality_label = "有效完成"
        if score is not None and score >= 85:
            quality_label = "高质量训练"
        elif score is not None and score < 65:
            quality_label = "需要复盘"
        elif ratio < 0.8:
            quality_label = "完成度不足"
        recent_activity.append(
            {
                "session_id": record.session_id,
                "role_label": record.role_label,
                "module": record.current_keyword or "综合能力",
                "score": round(score, 1) if score is not None else None,
                "tasks_completed": record.tasks_completed,
                "planned_questions": planned,
                "completion_rate": round(ratio * 100),
                "quality_label": quality_label,
                "ended_at": record.ended_at.isoformat() if record.ended_at else "",
            }
        )

    role_counter = Counter(item.job_role for item in ended_records if item.job_role)
    dominant_role = role_counter.most_common(1)[0][0] if role_counter else "backend"
    top_weaknesses = [item[0] for item in weakness_counter.most_common(3)]

    latest = trend_points[-1]["score"] if trend_points else None
    baseline = trend_points[0]["score"] if len(trend_points) >= 2 else latest
    trend_delta = round(latest - baseline, 1) if latest is not None and baseline is not None else None
    trend_direction = "flat"
    if trend_delta is not None:
        if trend_delta > 2:
            trend_direction = "up"
        elif trend_delta < -2:
            trend_direction = "down"

    dimension_avg = {
        key: round(sum(values) / len(values), 1) if values else None
        for key, values in dimension_values.items()
    }

    trained_days = {
        (record.ended_at or record.updated_at).date()
        for record in ended_records
        if record.ended_at or record.updated_at
    }
    today = timezone.localdate()
    days_7 = sum(1 for offset in range(7) if today - timedelta(days=offset) in trained_days)
    days_14 = sum(1 for offset in range(14) if today - timedelta(days=offset) in trained_days)
    streak = 0
    cursor = today
    while cursor in trained_days:
        streak += 1
        cursor = cursor - timedelta(days=1)
    cadence_label = "训练节奏待建立"
    if days_7 >= 5:
        cadence_label = "训练很稳定"
    elif days_7 >= 3:
        cadence_label = "训练较稳定"
    elif days_7 >= 1:
        cadence_label = "本周已启动"

    latest_score = scored_records[-1][1] if scored_records else None
    previous_score = scored_records[-2][1] if len(scored_records) >= 2 else None
    improvement_delta = (
        round(latest_score - previous_score, 1)
        if latest_score is not None and previous_score is not None
        else None
    )
    improvement_label = "需要更多训练样本"
    if improvement_delta is not None:
        if improvement_delta >= 3:
            improvement_label = "近期有明显改进"
        elif improvement_delta <= -3:
            improvement_label = "近期表现回落"
        else:
            improvement_label = "近期基本稳定"

    dimension_max = {"correctness": 60, "completeness": 25, "clarity": 10, "role_fit": 5}
    normalized_dimensions = {}
    for key, value in dimension_avg.items():
        if value is None:
            continue
        normalized_dimensions[key] = (value / dimension_max[key] * 100) if key in dimension_max else value
    weakest_dimension = min(normalized_dimensions.items(), key=lambda item: item[1])[0] if normalized_dimensions else ""
    dimension_names = {
        "correctness": "知识正确性",
        "completeness": "回答完整性",
        "clarity": "表达清晰度",
        "role_fit": "岗位匹配度",
        "logic_score": "逻辑表达",
        "communication_score": "沟通互动",
        "knowledge_score": "知识深度",
    }

    target_module = top_weaknesses[0] if top_weaknesses else module_counter.most_common(1)[0][0] if module_counter else "核心基础模块"
    reason = (
        f"最近训练中「{target_module}」相关问题出现频率最高。"
        if top_weaknesses
        else f"最近主要训练集中在「{target_module}」，建议继续做专项巩固。"
    )
    if weakest_dimension:
        reason += f" 当前最低维度是{dimension_names.get(weakest_dimension, weakest_dimension)}。"

    average_completion = round(sum(completed_ratios) / len(completed_ratios) * 100) if completed_ratios else 0
    average_score = round(sum(score for _, score in scored_records) / len(scored_records), 1) if scored_records else None
    learning_quality_label = "缺少有效样本"
    if average_score is not None and average_completion >= 90 and average_score >= 80:
        learning_quality_label = "学习质量较高"
    elif average_completion >= 80:
        learning_quality_label = "训练完成度稳定"
    elif completed_ratios:
        learning_quality_label = "需要提高完整训练率"

    return {
        "total_sessions": len(ended_records),
        "trend_direction": trend_direction,
        "trend_delta": trend_delta,
        "dimension_average": dimension_avg,
        "top_weaknesses": top_weaknesses,
        "recommended_resources": RESOURCE_BANK.get(dominant_role, RESOURCE_BANK["backend"]),
        "score_trend": trend_points,
        "practice_cadence": {
            "days_trained_7": days_7,
            "days_trained_14": days_14,
            "current_streak": streak,
            "consistency_rate": round(days_7 / 7 * 100),
            "label": cadence_label,
        },
        "improvement": {
            "latest_score": round(latest_score, 1) if latest_score is not None else None,
            "previous_score": round(previous_score, 1) if previous_score is not None else None,
            "delta": improvement_delta,
            "label": improvement_label,
        },
        "learning_quality": {
            "average_score": average_score,
            "average_completion": average_completion,
            "label": learning_quality_label,
        },
        "module_plan": {
            "target": target_module,
            "reason": reason,
            "weakest_dimension": dimension_names.get(weakest_dimension, weakest_dimension),
            "actions": [
                f"围绕「{target_module}」整理 3 个定义、2 个工程场景和 1 个常见坑。",
                "下一轮面试只关注一个模块，回答时固定使用“结论-原理-例子-取舍”。",
                "训练结束后对照问题诊断，把遗漏点补成自己的复盘卡片。",
            ],
        },
        "recent_activity": recent_activity,
    }


def auth_payload(user) -> dict:
    return {
        "authenticated": True,
        "user": user_payload(user),
        "summary": build_user_summary(user),
    }


def load_owned_session_record(user, session_id: str) -> InterviewSessionRecord:
    record = (
        InterviewSessionRecord.objects.filter(
            user=user,
            session_id=session_id,
            status=InterviewSessionRecord.STATUS_ACTIVE,
        )
        .order_by("-updated_at")
        .first()
    )
    if not record:
        raise KeyError("会话不存在、已结束，或无权访问。")
    return record


def attach_record_session(record: InterviewSessionRecord) -> InterviewSession:
    session = engine.sessions.get(record.session_id)
    if session is not None:
        return session

    state = record.session_state or {}
    if not state:
        raise KeyError("会话状态缺失，无法恢复。")

    session = InterviewSession(**state)
    engine.sessions[session.session_id] = session
    return session


def persist_session_record(record: InterviewSessionRecord, session: InterviewSession, *, status=None, last_report=None, final_report=None):
    record.job_role = session.job_role
    record.role_label = session.role_label
    record.current_keyword = session.current_keyword
    record.tasks_completed = len(session.tasks)
    record.session_state = session.as_safe_dict()
    if status:
        record.status = status
    if last_report is not None:
        record.last_report = last_report or {}
    if final_report is not None:
        record.final_report = final_report or {}
    if record.status in {InterviewSessionRecord.STATUS_ENDED, InterviewSessionRecord.STATUS_ABANDONED} and not record.ended_at:
        record.ended_at = timezone.now()
    record.save()


def attach_delivery_metrics(session: InterviewSession, message: str, metrics: dict | None) -> None:
    if session.session_mode != "voice" or not isinstance(metrics, dict) or not metrics:
        return

    clean_metrics = {}
    allowed_keys = {
        "duration_seconds",
        "speech_rate_chars_per_minute",
        "filler_count",
        "fluency_score",
        "structure_score",
        "emotion_stability_score",
    }
    for key in allowed_keys:
        value = metrics.get(key)
        if isinstance(value, (int, float)) or value is None:
            clean_metrics[key] = value

    entry = {
        "message": str(message or "")[:500],
        "metrics": clean_metrics,
        "created_at": timezone.now().isoformat(),
    }
    session.delivery_metrics.append(entry)
    for chat_item in reversed(session.chat_history):
        if chat_item.get("role") == "user" and chat_item.get("content") == message:
            chat_item["delivery_metrics"] = clean_metrics
            break


def abandon_existing_active_sessions(user, session_mode="text"):
    active_records = [
        record
        for record in InterviewSessionRecord.objects.filter(
            user=user,
            status=InterviewSessionRecord.STATUS_ACTIVE,
        )
        if (record.session_state or {}).get("session_mode", "text") == session_mode
    ]
    if not active_records:
        return

    ended_at = timezone.now()
    for record in active_records:
        engine.sessions.pop(record.session_id, None)
        record.status = InterviewSessionRecord.STATUS_ABANDONED
        record.ended_at = ended_at
        record.save(update_fields=["status", "ended_at", "updated_at"])


@csrf_exempt
def health(request):
    if request.method == "OPTIONS":
        return options_ok()
    stats = engine.collection_stats()
    ready = stats["knowledge_chunks"] > 0 and stats["question_bank"] > 0
    return JsonResponse(
        {
            "status": "ok" if ready else "needs_data",
            "ready": ready,
            "collection_count": stats["legacy_chunks"] + stats["knowledge_chunks"] + stats["question_bank"],
            "model": "mimo-v2.5-pro",
            "voice_input": True,
            "tts": True,
            "roles": engine.list_roles(),
            "collections": stats,
            "setup_hint": None if ready else "请先运行 python3 scripts/ingest_question_bank.py --rebuild 导入题库。",
        }
    )


@csrf_exempt
def auth_me(request):
    if request.method == "OPTIONS":
        return options_ok()
    if not request.user.is_authenticated:
        return JsonResponse({"authenticated": False, "user": None, "summary": None})
    return JsonResponse(auth_payload(request.user))


@csrf_exempt
def auth_register(request):
    if request.method == "OPTIONS":
        return options_ok()
    if request.method != "POST":
        return error_response("仅支持 POST。", status=405)

    body = request_data(request)
    username = str(body.get("username", "")).strip()
    password = str(body.get("password", "")).strip()
    display_name = str(body.get("display_name", "")).strip()

    if len(username) < 3:
        return error_response("用户名至少需要 3 个字符。")
    if len(password) < 6:
        return error_response("密码至少需要 6 个字符。")
    if display_name and len(display_name) > 80:
        return error_response("名称最多 80 个字符。")
    if User.objects.filter(username=username).exists():
        return error_response("用户名已存在。")

    user = User.objects.create_user(username=username, password=password)
    profile = ensure_profile(user)
    if display_name:
        profile.display_name = display_name
        profile.save(update_fields=["display_name", "updated_at"])

    login(request, user)
    return JsonResponse(auth_payload(user))


@csrf_exempt
def auth_login(request):
    if request.method == "OPTIONS":
        return options_ok()
    if request.method != "POST":
        return error_response("仅支持 POST。", status=405)

    body = request_data(request)
    username = str(body.get("username", "")).strip()
    password = str(body.get("password", "")).strip()

    user = authenticate(request, username=username, password=password)
    if not user:
        return error_response("用户名或密码错误。", status=401)

    login(request, user)
    return JsonResponse(auth_payload(user))


@csrf_exempt
def auth_logout(request):
    if request.method == "OPTIONS":
        return options_ok()
    if request.method != "POST":
        return error_response("仅支持 POST。", status=405)

    logout(request)
    return JsonResponse({"authenticated": False, "user": None, "summary": None})


@csrf_exempt
@login_required
def auth_profile(request):
    if request.method == "OPTIONS":
        return options_ok()
    if request.method == "GET":
        return JsonResponse(auth_payload(request.user))
    if request.method != "POST":
        return error_response("仅支持 GET 或 POST。", status=405)

    body = request_data(request)
    profile = ensure_profile(request.user)

    display_name = str(body.get("display_name", profile.display_name)).strip()
    bio = str(body.get("bio", profile.bio)).strip()
    remove_avatar = str(body.get("remove_avatar", "")).lower() in {"1", "true", "yes", "on"}
    avatar = request.FILES.get("avatar")

    if not display_name:
        display_name = request.user.username
    if len(display_name) > 80:
        return error_response("名称最多 80 个字符。")
    if len(bio) > 220:
        return error_response("个人简介最多 220 个字符。")
    if avatar and avatar.content_type and not avatar.content_type.startswith("image/"):
        return error_response("头像文件必须是图片格式。")

    profile.display_name = display_name
    profile.bio = bio

    if remove_avatar and profile.avatar:
        profile.avatar.delete(save=False)
        profile.avatar = ""

    if avatar:
        if profile.avatar:
            profile.avatar.delete(save=False)
        profile.avatar = avatar

    profile.save()
    return JsonResponse(auth_payload(request.user))


@csrf_exempt
@login_required
def resume_profile(request):
    if request.method == "OPTIONS":
        return options_ok()
    resume = ensure_resume(request.user)
    if request.method == "GET":
        return JsonResponse({"resume": resume_payload(resume)})
    if request.method != "POST":
        return error_response("仅支持 GET/POST。", status=405)

    body = request_data(request)
    data = body.get("data") or {}
    if not isinstance(data, dict):
        return error_response("简历内容格式不正确。")
    template = str(body.get("template") or resume.template or "classic").strip()[:32]
    raw_text = str(body.get("raw_text") if body.get("raw_text") is not None else resume.raw_text or "")
    resume.data = data
    resume.template = template or "classic"
    resume.raw_text = clean_resume_text(raw_text)
    resume.save(update_fields=["data", "template", "raw_text", "updated_at"])
    return JsonResponse({"resume": resume_payload(resume), "resume_context": build_resume_context(request.user)})


@csrf_exempt
@login_required
def resume_upload(request):
    if request.method == "OPTIONS":
        return options_ok()
    if request.method != "POST":
        return error_response("仅支持 POST。", status=405)
    uploaded = request.FILES.get("resume") or request.FILES.get("file")
    if not uploaded:
        return error_response("请上传简历文件。")

    try:
        text = clean_resume_text(extract_resume_upload_text(uploaded))
    except ValueError as exc:
        return error_response(str(exc), status=400)
    if not text:
        return error_response("没有解析到有效简历文本。")

    resume = ensure_resume(request.user)
    if resume.uploaded_file:
        resume.uploaded_file.delete(save=False)
    uploaded.seek(0)
    resume.uploaded_file = uploaded
    resume.raw_text = text
    resume.save(update_fields=["uploaded_file", "raw_text", "updated_at"])
    return JsonResponse({"resume": resume_payload(resume), "resume_context": build_resume_context(request.user)})


@csrf_exempt
@login_required
def study_activities(request):
    if request.method == "OPTIONS":
        return options_ok()
    if request.method == "GET":
        activities = StudyActivity.objects.filter(user=request.user).order_by("-created_at", "-updated_at")[:20]
        return JsonResponse({"activities": [study_activity_payload(activity) for activity in activities]})
    if request.method != "POST":
        return error_response("仅支持 GET/POST。", status=405)

    body = request_data(request)
    activity_type = str(body.get("activity_type") or StudyActivity.TYPE_CHECKIN).strip()
    allowed_types = {choice[0] for choice in StudyActivity.TYPE_CHOICES}
    if activity_type not in allowed_types:
        activity_type = StudyActivity.TYPE_CHECKIN

    title = str(body.get("title") or "").strip()[:120]
    content = str(body.get("content") or "").strip()[:2000]
    link_url = str(body.get("link_url") or "").strip()[:500]
    if link_url and not re.match(r"^https?://", link_url, flags=re.IGNORECASE):
        return error_response("外链需要以 http:// 或 https:// 开头。")
    if not title and not content and not link_url:
        return error_response("先写一点博客内容，或者贴一个外链。")

    activity = StudyActivity.objects.create(
        user=request.user,
        activity_type=activity_type,
        title=title,
        content=content,
        link_url=link_url,
    )
    activities = StudyActivity.objects.filter(user=request.user).order_by("-created_at", "-updated_at")[:20]
    return JsonResponse(
        {
            "activity": study_activity_payload(activity),
            "activities": [study_activity_payload(item) for item in activities],
            "summary": build_user_summary(request.user),
        }
    )


@csrf_exempt
@login_required
def study_activity_detail(request, activity_id: int):
    if request.method == "OPTIONS":
        return options_ok()
    activity = StudyActivity.objects.filter(user=request.user, id=activity_id).first()
    if not activity:
        return error_response("学习动态不存在。", status=404)
    if request.method != "DELETE":
        return error_response("仅支持 DELETE。", status=405)
    activity.delete()
    activities = StudyActivity.objects.filter(user=request.user).order_by("-created_at", "-updated_at")[:20]
    return JsonResponse(
        {
            "activities": [study_activity_payload(item) for item in activities],
            "summary": build_user_summary(request.user),
        }
    )


@csrf_exempt
@login_required
def session_start(request):
    if request.method == "OPTIONS":
        return options_ok()
    if request.method != "POST":
        return error_response("仅支持 POST。", status=405)

    body = request_data(request)
    role_id = str(body.get("role", "")).strip() or None
    if role_id == "backend":
        role_id = "python_backend"
    question_count = body.get("question_count")
    focus_topics = body.get("focus_topics") or []
    if not isinstance(focus_topics, list):
        focus_topics = [focus_topics]
    target_role_label = str(body.get("target_role_label", "")).strip() or None
    resume_context = clean_resume_text(body.get("resume_context") or build_resume_context(request.user))
    session_mode = str(body.get("session_mode") or "text").strip()
    if session_mode not in {"text", "voice"}:
        session_mode = "text"
    try:
        abandon_existing_active_sessions(request.user, session_mode)
        payload = engine.start_session(
            role_id=role_id,
            question_count=question_count,
            focus_topics=focus_topics,
            target_role_label=target_role_label,
            resume_context=resume_context,
            session_mode=session_mode,
        )
        session = engine.get_session(payload["session"]["session_id"])
        InterviewSessionRecord.objects.create(
            user=request.user,
            session_id=session.session_id,
            job_role=session.job_role,
            role_label=session.role_label,
            current_keyword=session.current_keyword,
            session_state=session.as_safe_dict(),
            tasks_completed=len(session.tasks),
        )
        return JsonResponse(payload)
    except ValueError as exc:
        return error_response(str(exc), status=400)
    except RuntimeError as exc:
        return error_response(str(exc), status=503)


@csrf_exempt
@login_required
def session_message(request, session_id: str):
    if request.method == "OPTIONS":
        return options_ok()
    if request.method != "POST":
        return error_response("仅支持 POST。", status=405)

    try:
        body = request_data(request)
        record = load_owned_session_record(request.user, session_id)
        attach_record_session(record)
        user_message = body.get("message", "")
        payload = engine.submit_answer(session_id, user_message)
        session = engine.get_session(session_id)
        persist_session_record(record, session, last_report=payload.get("report"))
        return JsonResponse(payload)
    except KeyError as exc:
        return error_response(str(exc), status=404)
    except ValueError as exc:
        return error_response(str(exc), status=400)
    except RuntimeError as exc:
        return error_response(str(exc), status=503)
    except Exception as exc:
        logger.exception("Submit answer failed")
        return error_response(f"提交回答失败：{exc}", status=500)


@csrf_exempt
@login_required
def voice_transcribe(request):
    if request.method == "OPTIONS":
        return options_ok()
    if request.method != "POST":
        return error_response("仅支持 POST。", status=405)

    audio_file = get_uploaded_audio(request)
    if not audio_file:
        return error_response("请上传语音文件。")

    try:
        transcript = transcribe_uploaded_audio(audio_file)
    except VoiceInputError as exc:
        logger.exception("Voice transcription dependency/configuration error")
        return error_response(str(exc), status=500)
    except Exception as exc:
        logger.exception("Voice transcription failed")
        return error_response(f"语音识别失败：{exc}", status=500)

    if not transcript:
        return error_response("没有识别到清晰的语音内容，请再试一次。", status=400)

    return JsonResponse({"success": True, "transcript": transcript})


@csrf_exempt
@login_required
def session_voice_transcribe(request, session_id: str):
    """只做语音转写，返回识别结果供前端编辑确认，不直接提交给 AI。"""
    if request.method == "OPTIONS":
        return options_ok()
    if request.method != "POST":
        return error_response("仅支持 POST。", status=405)

    audio_file = get_uploaded_audio(request)
    if not audio_file:
        return error_response("请上传语音文件。")

    try:
        transcript = transcribe_uploaded_audio(audio_file)
    except VoiceInputError as exc:
        logger.exception("Voice transcription dependency/configuration error")
        return error_response(str(exc), status=500)
    except Exception as exc:
        logger.exception("Voice transcription failed")
        return error_response(f"语音识别失败：{exc}", status=500)

    if not transcript:
        return error_response("没有识别到清晰的语音内容，请再试一次。", status=400)

    return JsonResponse({"success": True, "transcript": transcript})


@csrf_exempt
@login_required
def session_voice_message(request, session_id: str):
    """
    支持两种模式：
    1. 前端已编辑确认的文字（通过 message 字段传入），直接提交给 AI。
    2. 上传音频文件（无 message 字段），自动转写后提交（向后兼容）。
    """
    if request.method == "OPTIONS":
        return options_ok()
    if request.method != "POST":
        return error_response("仅支持 POST。", status=405)

    data = request_data(request)
    pre_edited_message = (data.get("message") or "").strip()
    delivery_metrics = data.get("delivery_metrics") if isinstance(data.get("delivery_metrics"), dict) else {}

    if pre_edited_message:
        # 模式一：前端已编辑确认的文字，直接提交给 AI
        try:
            record = load_owned_session_record(request.user, session_id)
            attach_record_session(record)
            payload = engine.submit_answer(session_id, pre_edited_message)
            session = engine.get_session(session_id)
            attach_delivery_metrics(session, pre_edited_message, delivery_metrics)
            persist_session_record(record, session, last_report=payload.get("report"))
            payload["transcript"] = pre_edited_message
            return JsonResponse(payload)
        except KeyError as exc:
            return error_response(str(exc), status=404)
        except ValueError as exc:
            return error_response(str(exc), status=400)
        except Exception as exc:
            logger.exception("Voice interview message failed")
            return error_response(f"语音回答提交失败：{exc}", status=500)

    # 模式二：无 message 字段，降级为原有的音频转写逻辑（向后兼容）
    audio_file = get_uploaded_audio(request)
    if not audio_file:
        return error_response("请上传语音文件或通过 message 字段传入已编辑的文字。")

    try:
        record = load_owned_session_record(request.user, session_id)
        attach_record_session(record)
        transcript = transcribe_uploaded_audio(audio_file)
        if not transcript:
            return error_response("没有识别到清晰的语音内容，请再试一次。", status=400)
        payload = engine.submit_answer(session_id, transcript)
        session = engine.get_session(session_id)
        persist_session_record(record, session, last_report=payload.get("report"))
        payload["transcript"] = transcript
        return JsonResponse(payload)
    except VoiceInputError as exc:
        logger.exception("Voice interview dependency/configuration error")
        return error_response(str(exc), status=500)
    except KeyError as exc:
        return error_response(str(exc), status=404)
    except ValueError as exc:
        return error_response(str(exc), status=400)
    except Exception as exc:
        logger.exception("Voice interview message failed")
        return error_response(f"语音回答提交失败：{exc}", status=500)


@csrf_exempt
@login_required
def session_next(request, session_id: str):
    if request.method == "OPTIONS":
        return options_ok()
    if request.method != "POST":
        return error_response("仅支持 POST。", status=405)

    try:
        record = load_owned_session_record(request.user, session_id)
        attach_record_session(record)
        payload = engine.next_question(session_id)
        session = engine.get_session(session_id)
        persist_session_record(record, session, last_report=payload.get("report"))
        return JsonResponse(payload)
    except KeyError as exc:
        return error_response(str(exc), status=404)
    except RuntimeError as exc:
        return error_response(str(exc), status=503)
    except Exception as exc:
        logger.exception("Switch question failed")
        return error_response(f"切换题目失败：{exc}", status=500)


@csrf_exempt
@login_required
def session_end(request, session_id: str):
    if request.method == "OPTIONS":
        return options_ok()
    if request.method != "POST":
        return error_response("仅支持 POST。", status=405)

    try:
        record = load_owned_session_record(request.user, session_id)
        session = attach_record_session(record)
        payload = engine.end_session(session_id)
        persist_session_record(
            record,
            session,
            status=InterviewSessionRecord.STATUS_ENDED,
            last_report=payload.get("last_report"),
            final_report=payload.get("final_report"),
        )
        return JsonResponse(payload)
    except KeyError as exc:
        return error_response(str(exc), status=404)
    except Exception as exc:
        logger.exception("End session failed")
        return error_response(f"结束会话失败：{exc}", status=500)


@csrf_exempt
@login_required
def growth_insights(request):
    if request.method == "OPTIONS":
        return options_ok()
    if request.method != "GET":
        return error_response("仅支持 GET。", status=405)
    return JsonResponse({"insights": build_growth_insights(request.user)})


@csrf_exempt
@login_required
def job_training_plan(request):
    if request.method == "OPTIONS":
        return options_ok()
    if request.method != "POST":
        return error_response("仅支持 POST。", status=405)

    body = request_data(request)
    target_roles = body.get("target_roles") or []
    if not isinstance(target_roles, list):
        target_roles = []

    try:
        plan = engine.build_job_training_plan(
            job_description=body.get("job_description", ""),
            target_roles=target_roles,
            current_role_id=str(body.get("current_role", "")).strip() or None,
        )
        return JsonResponse({"plan": plan})
    except ValueError as exc:
        return error_response(str(exc), status=400)
    except RuntimeError as exc:
        return error_response(str(exc), status=503)
    except Exception as exc:
        logger.exception("Build job training plan failed")
        return error_response(f"训练方案生成失败：{exc}", status=500)


@csrf_exempt
@login_required
def practice_generate(request):
    if request.method == "OPTIONS":
        return options_ok()
    if request.method != "POST":
        return error_response("仅支持 POST。", status=405)

    body = request_data(request)
    direction = str(body.get("direction", "")).strip()
    weaknesses = body.get("weaknesses") or []
    if not isinstance(weaknesses, list):
        weaknesses = [weaknesses]
    role_id = str(body.get("role", "")).strip() or None
    source_seed = None

    session_id = str(body.get("session_id", "")).strip()
    if session_id:
        record = (
            InterviewSessionRecord.objects.filter(
                user=request.user,
                session_id=session_id,
                status=InterviewSessionRecord.STATUS_ENDED,
            )
            .order_by("-ended_at", "-updated_at")
            .first()
        )
        if not record:
            return error_response("未找到可用于生成专项练习的已结束面试记录。", status=404)
        source_seed = build_practice_seed_from_record(record)
        role_id = source_seed["role"]
        direction = direction or source_seed["direction"]
        weaknesses = [*source_seed["weaknesses"], *weaknesses]

    try:
        payload = engine.build_practice_questions(
            role_id=role_id,
            direction=direction,
            weaknesses=weaknesses,
            question_count=body.get("question_count"),
        )
        if source_seed:
            payload["source_session"] = source_seed["summary"] | {
                "session_id": source_seed["session_id"],
                "role_label": source_seed["role_label"],
            }
            payload["training_plan"] = [
                f"先把「{payload['direction']}」按定义、原理、场景各写 1 段。",
                "每道题先独立作答，再展开参考要点，只补遗漏点。",
                "练完后回到历史记录，对照本场诊断观察同类问题是否改善。",
            ]
        return JsonResponse(payload)
    except ValueError as exc:
        return error_response(str(exc), status=400)
    except RuntimeError as exc:
        return error_response(str(exc), status=503)
    except Exception as exc:
        logger.exception("Generate targeted practice failed")
        return error_response(f"专项练习生成失败：{exc}", status=500)


@csrf_exempt
@login_required
def practice_evaluate(request):
    if request.method == "OPTIONS":
        return options_ok()
    if request.method != "POST":
        return error_response("仅支持 POST。", status=405)

    body = request_data(request)
    question = body.get("question") or {}
    if not isinstance(question, dict):
        return error_response("题目信息格式错误。")

    try:
        evaluation = engine.evaluate_practice_answer(
            role_id=str(body.get("role", "")).strip() or None,
            question=question,
            answer=body.get("answer", ""),
        )
        return JsonResponse({"evaluation": evaluation})
    except ValueError as exc:
        return error_response(str(exc), status=400)
    except RuntimeError as exc:
        return error_response(str(exc), status=503)
    except Exception as exc:
        logger.exception("Evaluate practice answer failed")
        return error_response(f"答案评价失败：{exc}", status=500)


@csrf_exempt
@login_required
def question_bank_list(request):
    if request.method == "OPTIONS":
        return options_ok()
    if request.method != "POST":
        return error_response("仅支持 POST。", status=405)

    body = request_data(request)
    role_id = str(body.get("role", "")).strip() or None
    topics = body.get("topics") or []
    if not isinstance(topics, list):
        topics = [topics]

    try:
        payload = engine.list_question_bank(role_id=role_id, topics=topics)
    except ValueError as exc:
        return error_response(str(exc), status=400)
    except Exception as exc:
        logger.exception("List question bank failed")
        return error_response(f"题库加载失败：{exc}", status=500)

    question_ids = [str(question.get("id")) for question in payload.get("questions", []) if question.get("id")]
    records = QuestionPracticeRecord.objects.filter(user=request.user, question_id__in=question_ids)
    latest_by_question = {}
    for record in records.order_by("question_id", "-updated_at", "-created_at"):
        latest_by_question.setdefault(record.question_id, record)

    attempted_ids = set(latest_by_question.keys())
    evaluated_records = [record for record in latest_by_question.values() if record.score_total is not None]
    average_score = (
        round(sum(float(record.score_total) for record in evaluated_records) / len(evaluated_records), 1)
        if evaluated_records
        else None
    )
    return JsonResponse(
        {
            **payload,
            "records": {qid: question_practice_record_payload(record) for qid, record in latest_by_question.items()},
            "progress": {
                "total": len(question_ids),
                "attempted": len(attempted_ids),
                "evaluated": len(evaluated_records),
                "average_score": average_score,
            },
        }
    )


@csrf_exempt
@login_required
def question_bank_evaluate(request):
    if request.method == "OPTIONS":
        return options_ok()
    if request.method != "POST":
        return error_response("仅支持 POST。", status=405)

    body = request_data(request)
    question = body.get("question") or {}
    if not isinstance(question, dict):
        return error_response("题目信息格式错误。")
    role_id = str(body.get("role", "")).strip() or None
    answer = str(body.get("answer") or "").strip()
    if not answer:
        return error_response("请先写下答案，再进行评分。")

    try:
        evaluation = engine.evaluate_practice_answer(
            role_id=role_id,
            question=question,
            answer=answer,
        )
    except ValueError as exc:
        return error_response(str(exc), status=400)
    except RuntimeError as exc:
        return error_response(str(exc), status=503)
    except Exception as exc:
        logger.exception("Evaluate question bank answer failed")
        return error_response(f"刷题评分失败：{exc}", status=500)

    score_total = evaluation.get("score_total")
    try:
        numeric_score = float(score_total)
    except (TypeError, ValueError):
        numeric_score = None
    role_label = ""
    try:
        role_label = engine.list_question_bank(role_id=role_id, topics=[question.get("topic")]).get("role_label", "")
    except Exception:
        role_label = ""

    record = QuestionPracticeRecord.objects.create(
        user=request.user,
        question_id=str(question.get("id") or ""),
        role=role_id or "",
        role_label=role_label,
        topic=str(question.get("topic") or ""),
        question=str(question.get("question") or ""),
        answer=answer,
        evaluation=evaluation,
        score_total=numeric_score,
    )
    return JsonResponse({"evaluation": evaluation, "record": question_practice_record_payload(record), "summary": build_user_summary(request.user)})


@csrf_exempt
@login_required
def session_history(request):
    if request.method == "OPTIONS":
        return options_ok()
    if request.method != "GET":
        return error_response("仅支持 GET。", status=405)

    records = (
        InterviewSessionRecord.objects.filter(
            user=request.user,
            status=InterviewSessionRecord.STATUS_ENDED,
        )
        .order_by("-ended_at", "-updated_at")
    )
    return JsonResponse(
        {
            "total": records.count(),
            "history": [session_record_summary(record) for record in records[:50]],
        }
    )


@csrf_exempt
@login_required
def session_history_detail(request, session_id: str):
    if request.method == "OPTIONS":
        return options_ok()
    if request.method != "GET":
        return error_response("仅支持 GET。", status=405)

    record = (
        InterviewSessionRecord.objects.filter(
            user=request.user,
            session_id=session_id,
            status=InterviewSessionRecord.STATUS_ENDED,
        )
        .first()
    )
    if not record:
        return error_response("历史训练记录不存在。", status=404)
    return JsonResponse(session_record_detail(record))


@csrf_exempt
@login_required
def generate_talking_avatar(request):
    """
    接收面试官回复文字，生成 TTS 音频 + SadTalker 视频。
    异步流水线：音频立即生成，视频后台生成。
    """
    if request.method == "OPTIONS":
        return options_ok()
    if request.method != "POST":
        return error_response("仅支持 POST。", status=405)

    body = request_data(request)
    text = str(body.get("text", "")).strip()
    enhancer = str(body.get("enhancer", "gfpgan")).strip() or "gfpgan"

    if not text:
        return error_response("text 不能为空。")

    try:
        from voice_input.tts_service import text_to_speech, TTSError as TTSErr
        audio_url, audio_duration = text_to_speech(text)
    except TTSErr as exc:
        logger.exception("TTS generation failed")
        return error_response(f"TTS 生成失败：{exc}", status=500)

    # audio_url 是相对路径如 /media/interview_audio/xxx.mp3，需要转为文件系统路径
    from django.conf import settings
    relative = audio_url.removeprefix("/media/")
    audio_fs_path = str(Path(settings.MEDIA_ROOT) / relative)

    try:
        from voice_input.sadtalker_service import generate_video_async, SadTalkerError as SadErr
        video_id, _ = generate_video_async(
            audio_path=audio_fs_path,
            enhancer=enhancer,
        )
    except SadErr as exc:
        logger.exception("SadTalker init failed")
        return error_response(f"视频生成服务初始化失败：{exc}", status=500)

    return JsonResponse({
        "success": True,
        "audio_url": audio_url,
        "audio_duration": audio_duration,
        "video_id": video_id,
        "video_status": "processing",
    })


@csrf_exempt
@login_required
def tts_speak(request):
    """仅生成 TTS 音频，供面试官语音开关使用，不生成视频。"""
    if request.method == "OPTIONS":
        return options_ok()
    if request.method != "POST":
        return error_response("仅支持 POST。", status=405)

    body = request_data(request)
    text = str(body.get("text", "")).strip()
    if not text:
        return error_response("text 不能为空。")

    try:
        from voice_input.tts_service import text_to_speech, TTSError as TTSErr
        audio_url, audio_duration = text_to_speech(text)
        return JsonResponse({
            "success": True,
            "audio_url": audio_url,
            "audio_duration": audio_duration,
        })
    except TTSErr as exc:
        logger.exception("TTS generation failed")
        return error_response(f"TTS 生成失败：{exc}", status=500)


@csrf_exempt
@login_required
def talking_avatar_status(request, video_id: str):
    """
    轮询 SadTalker 视频生成状态。
    """
    if request.method == "OPTIONS":
        return options_ok()
    if request.method != "GET":
        return error_response("仅支持 GET。", status=405)

    try:
        from voice_input.sadtalker_service import check_video_status
        status = check_video_status(video_id)
        return JsonResponse(status)
    except Exception as exc:
        logger.exception("Video status check failed")
        return error_response(f"视频状态查询失败：{exc}", status=500)


@csrf_exempt
@login_required
def avatar_video_stream(request):
    """
    流式下载指定视频文件。

    前端通过 video_status 接口拿到 video_url（绝对路径）后，
    以 GET /api/avatar/video/?path=<绝对路径> 的方式请求此端点，
    后端直接读取文件系统并流式返回视频内容。
    """
    if request.method == "OPTIONS":
        return options_ok()
    if request.method != "GET":
        return error_response("仅支持 GET。", status=405)

    video_path = request.GET.get("path", "")
    if not video_path:
        return error_response("缺少 path 参数。", status=400)

    p = Path(video_path)
    if not p.is_file():
        logger.warning("avatar_video_stream: file not found: %s", video_path)
        return error_response("视频文件不存在或路径无效。", status=404)

    file_size = p.stat().st_size
    CHUNK_SIZE = 1024 * 1024  # 1 MB per chunk

    def file_iterator():
        with open(p, "rb") as f:
            while chunk := f.read(CHUNK_SIZE):
                yield chunk

    response = StreamingHttpResponse(file_iterator(), content_type="video/mp4")
    response["Content-Length"] = file_size
    response["Content-Disposition"] = 'inline; filename="interview_video.mp4"'
    response["Accept-Ranges"] = "bytes"
    return response
