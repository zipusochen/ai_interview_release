"""Whisper-based voice input service for interview answers."""

from __future__ import annotations

import logging
import os
import tempfile
import threading
from pathlib import Path
from typing import Optional

try:
    import ctranslate2
except ImportError:  # pragma: no cover - optional until dependency is installed
    ctranslate2 = None


logger = logging.getLogger(__name__)

_model = None
_model_lock = threading.Lock()

DEFAULT_MODEL_SIZE = os.getenv("WHISPER_MODEL_SIZE", "base")
DEFAULT_LANGUAGE = os.getenv("WHISPER_LANGUAGE", "")


class VoiceInputError(RuntimeError):
    """Raised when voice transcription cannot be completed."""


def _pick_device() -> str:
    forced = os.getenv("WHISPER_DEVICE", "").strip().lower()
    if forced:
        return forced
    return "cpu"


def _pick_compute_type(device: str) -> str:
    forced = os.getenv("WHISPER_COMPUTE_TYPE", "").strip().lower()
    if forced:
        return forced
    return "float16" if device == "cuda" else "int8"


def get_model():
    """Lazily load the Whisper model so Django can boot without ASR usage."""
    global _model

    if _model is not None:
        return _model

    with _model_lock:
        if _model is not None:
            return _model

        try:
            from faster_whisper import WhisperModel
        except ImportError as exc:  # pragma: no cover - depends on runtime env
            raise VoiceInputError(
                "语音识别依赖未安装，请执行 `pip install faster-whisper numpy`。"
            ) from exc

        device = _pick_device()
        compute_type = _pick_compute_type(device)
        logger.info(
            "Loading Whisper model",
            extra={
                "model_size": DEFAULT_MODEL_SIZE,
                "device": device,
                "compute_type": compute_type,
            },
        )
        _model = WhisperModel(DEFAULT_MODEL_SIZE, device=device, compute_type=compute_type)
        logger.info("Whisper model loaded")
        return _model


def _audio_suffix(uploaded_file) -> str:
    """
    根据上传的文件类型，返回文件的扩展名
    """
    suffix = Path(getattr(uploaded_file, "name", "") or "").suffix.lower()
    if suffix:
        return suffix

    content_type = getattr(uploaded_file, "content_type", "") or ""
    guessed = {
        "audio/webm": ".webm",
        "audio/ogg": ".ogg",
        "audio/mp4": ".m4a",
        "audio/mpeg": ".mp3",
        "audio/wav": ".wav",
        "audio/x-wav": ".wav",
    }.get(content_type)
    return guessed or ".webm"


def _persist_uploaded_audio(uploaded_file) -> str:
    """
    创建临时文件保存上传的音频数据
    """
    suffix = _audio_suffix(uploaded_file)
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        for chunk in uploaded_file.chunks():
            tmp.write(chunk)
        return tmp.name


def transcribe_file(file_path: str, language: Optional[str] = None) -> str:
    """
    Transcribe a recorded audio file into text.
    调用 faster-whisper 的转写方法 model.transcribe
    """
    model = get_model()
    segments, info = model.transcribe(
        file_path,
        language=language or DEFAULT_LANGUAGE or None,
        beam_size=5,
        vad_filter=True,
        initial_prompt=(
            "这是一段中文技术面试回答，可能包含英文技术术语，"
            "例如 Python、Django、REST API、ONNX、TensorFlow、RTOS。"
        ),
    )

    text = "".join(segment.text for segment in segments).strip()
    logger.info(
        "Voice transcription finished",
        extra={
            "language": getattr(info, "language", None),
            "probability": getattr(info, "language_probability", None),
            "text_length": len(text),
        },
    )
    return text


def transcribe_uploaded_audio(uploaded_file, language: Optional[str] = None) -> str:
    """Persist an uploaded audio file, transcribe it, and clean it up."""
    if uploaded_file is None or getattr(uploaded_file, "size", 0) == 0:
        return ""

    temp_path = _persist_uploaded_audio(uploaded_file)
    try:
        return transcribe_file(temp_path, language=language)
    finally:
        try:
            os.remove(temp_path)
        except OSError:
            logger.debug("Temporary audio cleanup failed: %s", temp_path, exc_info=True)
