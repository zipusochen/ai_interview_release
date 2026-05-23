"""SadTalker video generation service for interviewer avatar video."""

from __future__ import annotations

import cv2
import logging
import os
import shutil
import subprocess
import threading
import time
import uuid
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


class SadTalkerError(RuntimeError):
    """Raised when SadTalker video generation fails."""


def _get_sadtalker_dir() -> Path:
    path = os.getenv("SADTALKER_DIR", "").strip()
    if path:
        return Path(path)
    for candidate in [
        Path("E:/SadTalker"),
        Path("E:/sadtalker"),
        Path("C:/SadTalker"),
        Path("C:/sadtalker"),
        Path.home() / "SadTalker",
    ]:
        if candidate.exists() and (candidate / "inference.py").exists():
            return candidate
    raise SadTalkerError(
        "SadTalker 目录未找到。请在环境变量 SADTALKER_DIR 中设置 SadTalker 安装路径，"
        "或在常见位置(E:/SadTalker, C:/SadTalker)确保 inference.py 存在。"
    )


def _get_sadtalker_python() -> Path:
    path = os.getenv("SADTALKER_PYTHON", "").strip()
    if path:
        return Path(path)
    return Path("E:/miniconda/envs/sadtalker/python.exe")


def _get_media_dir() -> Path:
    from django.conf import settings
    video_dir = Path(settings.MEDIA_ROOT) / "interview_videos"
    video_dir.mkdir(parents=True, exist_ok=True)
    return video_dir


def _get_source_image() -> Path:
    path = os.getenv("INTERVIEWER_PORTRAIT", "").strip()
    if path:
        return Path(path)
    for candidate in [
        Path("E:/ai_interview/assets/interviewer_portrait.png"),
        Path("E:/2026/05/interview_new/ai_interview/assets/interviewer_portrait.png"),
        Path("assets/interviewer_portrait.png"),
        Path(__file__).parent.parent / "assets" / "interviewer_portrait.png",
    ]:
        if candidate.exists():
            return candidate
    raise SadTalkerError(
        "面试官头像图片未找到。请设置环境变量 INTERVIEWER_PORTRAIT 指向一张正面照图片路径，"
        "或将其放在 assets/interviewer_portrait.png。"
    )


def _build_command(
    audio_path: str,
    source_image: str,
    result_dir: str,
    enhancer: str = "gfpgan",
) -> list[str]:
    sadtalker_dir = _get_sadtalker_dir()
    inference_script = sadtalker_dir / "inference.py"
    if not inference_script.exists():
        raise SadTalkerError(f"SadTalker inference.py 未找到: {inference_script}")

    cmd = [
        str(_get_sadtalker_python()),
        str(inference_script),
        "--driven_audio", str(audio_path),
        "--source_image", str(source_image),
        "--result_dir", str(result_dir),
        "--enhancer", enhancer,
        "--batch_size", "1",
    ]
    return cmd


def generate_video_sync(
    audio_path: str,
    source_image: Optional[str] = None,
    enhancer: str = "gfpgan",
) -> Path:
    """
    同步模式：等待 SadTalker 生成完毕，返回视频文件路径。
    适用于测试或离线场景。
    """
    audio_path = _ensure_wav(audio_path)

    if source_image is None:
        source_image = str(_get_source_image())

    result_dir = _get_media_dir()
    cmd = _build_command(audio_path, source_image, str(result_dir), enhancer)

    logger.info("SadTalker sync call: %s", " ".join(cmd))

    try:
        completed = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            cwd=str(_get_sadtalker_dir()),
            timeout=600,
        )
        if completed.returncode != 0:
            logger.error("SadTalker stderr: %s", completed.stderr[:500])
            raise SadTalkerError(f"SadTalker 执行失败 (exit {completed.returncode})")
    except subprocess.TimeoutExpired:
        raise SadTalkerError("SadTalker 生成超时（10分钟），请检查 GPU 状态或音频长度。")

    mp4_files = sorted(result_dir.glob("*.mp4"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not mp4_files:
        raise SadTalkerError("SadTalker 未生成任何视频文件。")

    return mp4_files[0]


def _ensure_wav(audio_path: str) -> str:
    """将音频文件转为 16kHz 单声道 WAV，返回 WAV 文件路径（原文件则跳过）。"""
    p = Path(audio_path)
    if p.suffix.lower() == ".wav":
        return audio_path

    if not p.exists() or p.stat().st_size < 100:
        raise SadTalkerError(
            f"音频文件无效或为空 ({audio_path})。"
            "请确认 TTS 服务（edge-tts / silero）已正确安装并能生成音频文件。"
        )

    wav_path = str(p.with_suffix(".wav"))
    try:
        result = subprocess.run(
            ["ffmpeg", "-y", "-i", audio_path, "-ar", "16000", "-ac", "1", wav_path],
            capture_output=True,
            timeout=60,
        )
        if result.returncode != 0:
            err = result.stderr.decode("utf-8", errors="replace")[:300]
            raise SadTalkerError(f"音频转码失败 (ffmpeg exit {result.returncode}): {err}")
        logger.info("转码为 WAV: %s -> %s", audio_path, wav_path)
        return wav_path
    except FileNotFoundError:
        raise SadTalkerError("ffmpeg 未安装，无法处理非 WAV 音频。请安装 ffmpeg。")


def generate_video_async(
    audio_path: str,
    source_image: Optional[str] = None,
    enhancer: str = "gfpgan",
) -> tuple[str, Path]:
    """
    异步模式：立即返回 UUID 和输出路径，后台启动 SadTalker 进程。
    返回 (video_id, output_path)，前端可通过 video_id 轮询状态。
    自动将非 WAV 音频转码为 WAV。
    """
    audio_path = _ensure_wav(audio_path)

    if source_image is None:
        source_image = str(_get_source_image())

    video_id = uuid.uuid4().hex
    result_dir = _get_media_dir() / video_id
    result_dir.mkdir(parents=True, exist_ok=True)

    cmd = _build_command(audio_path, source_image, str(result_dir), enhancer)

    logger.info("SadTalker async call (id=%s): %s", video_id, " ".join(cmd))

    def _run():
        try:
            completed = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                cwd=str(_get_sadtalker_dir()),
                timeout=600,
            )
            if completed.returncode != 0:
                logger.error("SadTalker [%s] failed: %s", video_id, completed.stderr[:500])
                (result_dir / "_error.txt").write_text(completed.stderr[:500], encoding="utf-8")
            else:
                logger.info("SadTalker [%s] completed successfully", video_id)
                # Scan for the actual video file (SadTalker creates timestamp subdirs)
                for subdir in sorted(result_dir.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
                    if subdir.is_dir():
                        # SadTalker may generate multiple mp4 files; pick the most recently modified one
                        mp4_files = sorted(
                            (f for f in subdir.iterdir() if f.suffix == ".mp4" and f.is_file()),
                            key=lambda p: p.stat().st_mtime,
                            reverse=True,
                        )
                        if mp4_files:
                            latest = mp4_files[0]
                            # Copy to a predictable location for easier polling
                            final_path = result_dir / f"{video_id}.mp4"
                            shutil.copy2(str(latest), str(final_path))
                            logger.info("SadTalker [%s]: copied %s -> %s", video_id, latest, final_path)
                            break
                # Also check for .mp4 files directly in result_dir root
                if not (result_dir / f"{video_id}.mp4").exists():
                    root_mp4s = sorted(
                        (f for f in result_dir.glob("*.mp4") if f.is_file()),
                        key=lambda p: p.stat().st_mtime,
                        reverse=True,
                    )
                    if root_mp4s:
                        shutil.copy2(str(root_mp4s[0]), str(result_dir / f"{video_id}.mp4"))
                        logger.info("SadTalker [%s]: copied root mp4 -> %s", video_id, result_dir / f"{video_id}.mp4")
                marker = result_dir / "_done.txt"
                marker.write_text("ok", encoding="utf-8")
        except subprocess.TimeoutExpired:
            logger.error("SadTalker [%s] timed out after 10 minutes", video_id)
            (result_dir / "_error.txt").write_text(
                "timeout: SadTalker did not complete within 10 minutes. "
                "Check GPU availability and audio length.",
                encoding="utf-8",
            )
        except Exception as exc:
            logger.exception("SadTalker [%s] unexpected error", video_id)
            try:
                (result_dir / "_error.txt").write_text(str(exc), encoding="utf-8")
            except Exception:
                pass

    thread = threading.Thread(target=_run, daemon=True)
    thread.start()

    output_path = result_dir / f"{video_id}.mp4"
    return video_id, output_path


def check_video_status(video_id: str) -> dict:
    """
    检查视频生成状态。
    返回 {"status": "processing"} | {"status": "ready", "video_url": "E:\\...", "duration": 5.2} | {"status": "error", "message": "..."}

    视频文件查找优先级：
    1. 最终拷贝文件 {video_id}.mp4（可预测路径，始终可访问）
    2. result_dir 根目录的直接 .mp4 文件（SadTalker 移动后的文件）
    3. timestamp 子目录中的 .mp4 文件（仅 SadTalker 还未删除子目录时有效）

    注意：返回 video_url 为绝对文件系统路径，前端需通过流式 API 端点获取文件。
    """
    result_dir = _get_media_dir() / video_id

    if not result_dir.exists():
        logger.warning("check_video_status [%s]: result_dir not found", video_id)
        return {"status": "error", "message": "视频任务不存在"}

    error_file = result_dir / "_error.txt"
    if error_file.exists():
        msg = error_file.read_text(encoding="utf-8").strip() or "未知错误"
        logger.warning("check_video_status [%s]: error state: %s", video_id, msg)
        return {"status": "error", "message": msg}

    # If _done.txt exists, the background thread has finished — but {video_id}.mp4
    # may still be being written by shutil.copy2. Wait up to 5s for it to appear
    # before falling through to Priority 2/3 (which return unstable subdir URLs).
    done_file = result_dir / "_done.txt"
    if done_file.exists():
        for _ in range(10):
            if (result_dir / f"{video_id}.mp4").exists():
                break
            time.sleep(0.5)

    # Priority 1: final copied file {video_id}.mp4 (always accessible if it exists)
    final_file = result_dir / f"{video_id}.mp4"
    if final_file.exists():
        logger.info("check_video_status [%s]: ready (final copy) -> %s", video_id, final_file)
        duration = _get_video_duration(final_file)
        return {
            "status": "ready",
            "video_url": str(final_file.resolve()),
            "duration": duration,
            "video_id": video_id,
        }

    # Priority 2: root-level .mp4 files in result_dir (SadTalker moves its output here after generation)
    root_mp4s = sorted((f for f in result_dir.glob("*.mp4") if f.is_file()), key=lambda p: p.stat().st_mtime, reverse=True)
    if root_mp4s:
        latest = root_mp4s[-1]
        logger.info("check_video_status [%s]: ready (root mp4) -> %s", video_id, latest)
        return {
            "status": "ready",
            "video_url": str(latest.resolve()),
            "duration": None,
            "video_id": video_id,
        }

    # Priority 3: scan timestamp subdirectories (only valid if subdir still exists as a directory)
    # SadTalker deletes these subdirs via rmtree after moving the final mp4 to result_dir root,
    # so this path is only hit during generation or if --verbose is used.
    for subdir in sorted(result_dir.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
        if subdir.is_dir():
            mp4_files = sorted(
                (f for f in subdir.iterdir() if f.suffix == ".mp4" and f.is_file()),
                key=lambda p: p.stat().st_mtime,
                reverse=True,
            )
            if mp4_files:
                latest = mp4_files[0]
                logger.info("check_video_status [%s]: ready (subdir fallback) -> %s", video_id, latest)
                return {
                    "status": "ready",
                    "video_url": str(latest.resolve()),
                    "duration": None,
                    "video_id": video_id,
                }

    logger.debug("check_video_status [%s]: processing (no files ready yet)", video_id)
    return {"status": "processing"}


def _get_video_duration(file_path: Path) -> Optional[float]:
    """Extract video duration using OpenCV. Returns None if extraction fails."""
    try:
        cap = cv2.VideoCapture(str(file_path))
        if cap.isOpened():
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = cap.get(cv2.CAP_PROP_FRAME_COUNT)
            cap.release()
            if fps and fps > 0 and frame_count and frame_count > 0:
                return round(frame_count / fps, 2)
    except Exception as exc:
        logger.warning("Could not extract video duration for %s: %s", file_path, exc)
    return None
