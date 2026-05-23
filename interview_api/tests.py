import shutil
import tempfile
import json
from pathlib import Path

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings

from .models import InterviewSessionRecord, QuestionPracticeRecord, StudyActivity, UserProfile
from . import views


TEST_MEDIA_ROOT = Path(tempfile.mkdtemp(prefix="ai_interview_test_media_"))


@override_settings(MEDIA_ROOT=TEST_MEDIA_ROOT)
class UserSystemTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEST_MEDIA_ROOT, ignore_errors=True)

    def test_register_returns_profile_fields(self):
        response = self.client.post(
            "/api/auth/register/",
            data=json.dumps(
                {
                    "username": "learner01",
                    "password": "secure123",
                    "display_name": "学习同学",
                }
            ),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertTrue(payload["authenticated"])
        self.assertEqual(payload["user"]["display_name"], "学习同学")
        self.assertTrue(payload["user"]["uid"].startswith("UID-"))

        profile = UserProfile.objects.get(user__username="learner01")
        self.assertEqual(profile.display_name, "学习同学")

    def test_profile_update_supports_name_bio_and_avatar(self):
        user = User.objects.create_user(username="profileuser", password="secure123")
        self.client.force_login(user)

        avatar = SimpleUploadedFile("avatar.png", b"fake-image-bytes", content_type="image/png")
        response = self.client.post(
            "/api/auth/profile/",
            data={
                "display_name": "新的名称",
                "bio": "专注准备后端与系统设计。",
                "avatar": avatar,
            },
        )

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["user"]["display_name"], "新的名称")
        self.assertEqual(payload["user"]["bio"], "专注准备后端与系统设计。")
        self.assertIn("/media/avatars/", payload["user"]["avatar_url"])

        profile = UserProfile.objects.get(user=user)
        self.assertEqual(profile.display_name, "新的名称")
        self.assertEqual(profile.bio, "专注准备后端与系统设计。")
        self.assertTrue(profile.avatar.name.startswith("avatars/"))

    def test_auth_me_includes_active_session_and_recent_summary(self):
        user = User.objects.create_user(username="summaryuser", password="secure123")
        self.client.force_login(user)

        InterviewSessionRecord.objects.create(
            user=user,
            session_id="active-session-1",
            job_role="backend",
            role_label="后端开发工程师",
            current_keyword="Django",
            session_state={
                "session_id": "active-session-1",
                "start_time": "2026-04-14 12:00:00",
                "job_role": "backend",
                "role_label": "后端开发工程师",
                "tasks": [],
                "final_report": {},
                "current_context": "question-context",
                "current_keyword": "Django",
                "chat_history": [{"role": "assistant", "content": "请解释 Django ORM。"}],
                "stage": "clarify",
                "turn_count": 0,
            },
        )
        InterviewSessionRecord.objects.create(
            user=user,
            session_id="ended-session-1",
            status=InterviewSessionRecord.STATUS_ENDED,
            job_role="backend",
            role_label="后端开发工程师",
            current_keyword="REST APIs",
            session_state={},
            tasks_completed=2,
            final_report={"total_score": 87},
        )

        response = self.client.get("/api/auth/me/")

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["summary"]["completed_sessions"], 1)
        self.assertEqual(payload["summary"]["average_score"], 87.0)
        self.assertEqual(payload["summary"]["active_session"]["session"]["session_id"], "active-session-1")
        self.assertEqual(payload["summary"]["recent_sessions"][0]["total_score"], 87)

    def test_study_activity_can_publish_blog_post_and_appears_in_summary(self):
        user = User.objects.create_user(username="activityuser", password="secure123")
        self.client.force_login(user)

        response = self.client.post(
            "/api/study/activities/",
            data=json.dumps(
                {
                    "activity_type": "reflection",
                    "title": "索引复盘",
                    "content": "把 B+ 树和覆盖索引重新整理了一遍。",
                }
            ),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["activity"]["title"], "索引复盘")
        self.assertEqual(payload["activities"][0]["activity_type"], StudyActivity.TYPE_REFLECTION)
        self.assertEqual(StudyActivity.objects.filter(user=user).count(), 1)

        response = self.client.get("/api/auth/me/")
        self.assertEqual(response.status_code, 200)
        summary = response.json()["summary"]
        self.assertEqual(summary["study_activities"][0]["title"], "索引复盘")
        self.assertEqual(summary["latest_activity_at"], summary["study_activities"][0]["created_at"])

    def test_user_cannot_access_other_users_session(self):
        owner = User.objects.create_user(username="owner", password="secure123")
        intruder = User.objects.create_user(username="intruder", password="secure123")
        InterviewSessionRecord.objects.create(
            user=owner,
            session_id="private-session",
            job_role="backend",
            role_label="后端开发工程师",
            current_keyword="Django",
            session_state={"session_id": "private-session"},
        )

        self.client.force_login(intruder)
        response = self.client.post(
            "/api/session/private-session/message/",
            data=json.dumps({"message": "偷看一下"}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 404)

    def test_history_endpoint_lists_and_details_owned_records(self):
        user = User.objects.create_user(username="historyuser", password="secure123")
        self.client.force_login(user)
        InterviewSessionRecord.objects.create(
            user=user,
            session_id="history-session-1",
            status=InterviewSessionRecord.STATUS_ENDED,
            job_role="cs_fundamentals",
            role_label="计算机基础",
            current_keyword="MVCC",
            session_state={
                "tasks": [
                    {
                        "keyword": "MVCC",
                        "score": {"score_total": 88, "summary": "回答结构清晰。"},
                    }
                ],
                "planned_questions": 1,
            },
            tasks_completed=1,
            final_report={"total_score": 88, "headline": "事务理解较稳定"},
        )

        response = self.client.get("/api/session/history/")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["total"], 1)
        self.assertEqual(payload["history"][0]["session_id"], "history-session-1")
        self.assertEqual(payload["history"][0]["total_score"], 88)

        detail_response = self.client.get("/api/session/history/history-session-1/")
        self.assertEqual(detail_response.status_code, 200)
        detail = detail_response.json()
        self.assertEqual(detail["final_report"]["headline"], "事务理解较稳定")
        self.assertEqual(detail["tasks"][0]["keyword"], "MVCC")

    def test_practice_generate_uses_direction_and_count(self):
        user = User.objects.create_user(username="practiceuser", password="secure123")
        self.client.force_login(user)

        class FakeEngine:
            def build_practice_questions(self, role_id=None, direction=None, weaknesses=None, question_count=None):
                return {
                    "role": role_id,
                    "role_label": "计算机基础",
                    "direction": direction,
                    "matched_topics": weaknesses or [],
                    "questions": [
                        {
                            "id": "q1",
                            "topic": direction,
                            "question": "请解释 MVCC 的核心作用。",
                            "level": "medium",
                            "category": "technical",
                            "reference_points": ["多版本并发控制", "读写并发"],
                            "follow_up_angles": ["隔离级别如何影响 MVCC？"],
                            "knowledge_excerpt": "MVCC 用多版本减少读写阻塞。",
                        }
                    ],
                }

        original_engine = views.engine
        views.engine = FakeEngine()
        try:
            response = self.client.post(
                "/api/practice/generate/",
                data=json.dumps(
                    {
                        "role": "cs_fundamentals",
                        "direction": "MVCC",
                        "weaknesses": ["事务隔离"],
                        "question_count": 1,
                    }
                ),
                content_type="application/json",
            )
        finally:
            views.engine = original_engine

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["direction"], "MVCC")
        self.assertEqual(payload["questions"][0]["reference_points"][0], "多版本并发控制")

    def test_practice_generate_can_use_finished_session_record(self):
        user = User.objects.create_user(username="sessionpractice", password="secure123")
        self.client.force_login(user)
        InterviewSessionRecord.objects.create(
            user=user,
            session_id="finished-session-1",
            status=InterviewSessionRecord.STATUS_ENDED,
            job_role="cs_fundamentals",
            role_label="计算机基础",
            current_keyword="事务隔离",
            session_state={
                "tasks": [
                    {
                        "keyword": "MVCC",
                        "score": {
                            "score_total": 56,
                            "weakness": "没有讲清楚快照读与当前读的区别。",
                            "suggestion": "补充版本链和 ReadView。",
                        },
                    }
                ],
            },
            tasks_completed=1,
            final_report={"total_score": 62, "weaknesses": "事务隔离边界不清晰。"},
        )

        captured = {}

        class FakeEngine:
            def build_practice_questions(self, role_id=None, direction=None, weaknesses=None, question_count=None):
                captured.update(
                    {
                        "role_id": role_id,
                        "direction": direction,
                        "weaknesses": weaknesses,
                        "question_count": question_count,
                    }
                )
                return {
                    "role": role_id,
                    "role_label": "计算机基础",
                    "direction": direction,
                    "matched_topics": ["MVCC"],
                    "questions": [
                        {
                            "id": "q-session",
                            "topic": "MVCC",
                            "question": "MVCC 如何减少读写阻塞？",
                            "level": "medium",
                            "category": "technical",
                            "reference_points": [],
                            "follow_up_angles": [],
                            "knowledge_excerpt": "",
                        }
                    ],
                }

        original_engine = views.engine
        views.engine = FakeEngine()
        try:
            response = self.client.post(
                "/api/practice/generate/",
                data=json.dumps({"session_id": "finished-session-1", "question_count": 1}),
                content_type="application/json",
            )
        finally:
            views.engine = original_engine

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(captured["role_id"], "cs_fundamentals")
        self.assertEqual(captured["direction"], "MVCC")
        self.assertIn("快照读", "".join(captured["weaknesses"]))
        self.assertEqual(payload["source_session"]["session_id"], "finished-session-1")
        self.assertEqual(payload["training_plan"][0], "先把「MVCC」按定义、原理、场景各写 1 段。")

    def test_practice_evaluate_scores_answer(self):
        user = User.objects.create_user(username="practiceeval", password="secure123")
        self.client.force_login(user)

        class FakeEngine:
            def evaluate_practice_answer(self, role_id=None, question=None, answer=""):
                self.role_id = role_id
                self.question = question
                self.answer = answer
                return {
                    "score_total": 82,
                    "summary": "核心机制基本答对",
                    "weakness": "缺少边界条件",
                    "suggestion": "补充适用场景",
                }

        fake_engine = FakeEngine()
        original_engine = views.engine
        views.engine = fake_engine
        try:
            response = self.client.post(
                "/api/practice/evaluate/",
                data=json.dumps(
                    {
                        "role": "cs_fundamentals",
                        "question": {"question": "请解释 MVCC。", "topic": "MVCC"},
                        "answer": "MVCC 通过多版本减少读写阻塞。",
                    }
                ),
                content_type="application/json",
            )
        finally:
            views.engine = original_engine

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(fake_engine.role_id, "cs_fundamentals")
        self.assertEqual(fake_engine.question["topic"], "MVCC")
        self.assertIn("多版本", fake_engine.answer)
        self.assertEqual(payload["evaluation"]["score_total"], 82)

    def test_question_bank_evaluate_saves_record(self):
        user = User.objects.create_user(username="bankuser", password="secure123")
        self.client.force_login(user)

        class FakeEngine:
            def evaluate_practice_answer(self, role_id=None, question=None, answer=""):
                return {"score_total": "76", "summary": "答案基本覆盖", "suggestion": "补充边界"}

            def list_question_bank(self, role_id=None, topics=None):
                return {
                    "role": role_id,
                    "role_label": "计算机基础",
                    "topics": topics or [],
                    "total": 1,
                    "questions": [],
                }

        original_engine = views.engine
        views.engine = FakeEngine()
        try:
            response = self.client.post(
                "/api/question-bank/evaluate/",
                data=json.dumps(
                    {
                        "role": "cs_fundamentals",
                        "question": {"id": "qb-1", "question": "请解释 MVCC。", "topic": "MVCC"},
                        "answer": "MVCC 通过多版本减少读写阻塞。",
                    }
                ),
                content_type="application/json",
            )
        finally:
            views.engine = original_engine

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["record"]["question_id"], "qb-1")
        self.assertEqual(payload["record"]["score_total"], 76.0)
        self.assertEqual(QuestionPracticeRecord.objects.filter(user=user, question_id="qb-1").count(), 1)
