"""TTS (Text-to-Speech) service for generating interviewer voice audio."""

from __future__ import annotations

import logging
import os
import subprocess
import uuid
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


class TTSError(RuntimeError):
    """Raised when TTS generation fails."""


def _get_media_dir() -> Path:
    from django.conf import settings
    audio_dir = Path(settings.MEDIA_ROOT) / "interview_audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    return audio_dir


def _detect_tts_provider() -> str:
    provider = os.getenv("TTS_PROVIDER", "").strip().lower()
    if provider in {"aliyun", "edge", "gtts", "silero", "mock"}:
        return provider
    try:
        import edge_tts  # noqa: F401
        return "edge"
    except ImportError:
        pass
    try:
        import silero_tts  # noqa: F401
        return "silero"
    except ImportError:
        pass
    try:
        import gtts  # noqa: F401
        return "gtts"
    except ImportError:
        pass
    return "mock"


def text_to_speech(
    text: str,
    voice: str = "zh-CN-XiaoxiaoNeural",
    output_format: str = "audio-24khz-48kbitrate-mono-mp3",
    output_path: Optional[Path] = None,
) -> tuple[str, Optional[float]]:
    """
    将文字转为 TTS 音频文件。

    支持的 Provider（按优先级）:
      - edge   : Microsoft Edge TTS（推荐，需网络、中文神经网络语音效果自然）
                安装: pip install edge-tts
                声音: zh-CN-XiaoxiaoNeural（默认）, zh-CN-YunxiNeural, zh-CN-YunyangNeural
      - silero : Silero VITS 多语言模型（完全离线，需 CPU + ffmpeg）
                安装: pip install silero-tts torch
                注意: 当前安装的 silero-tts pip 包(v0.0.5)不支持中文，仅作备用
      - aliyun : 阿里云语音合成（需 ALIYUN_APP_KEY 等环境变量）
      - gtts   : Google TTS（需网络，中文效果一般）
                安装: pip install gtts
      - mock   : 降级模式，生成静音占位文件（仅用于开发调试）

    返回: (audio_url, duration_seconds)
      audio_url 是相对于 MEDIA_URL 的路径，前端可直接访问。
      duration_seconds 为 None 表示未知。
    """
    if not text or not text.strip():
        raise TTSError("text 不能为空")

    media_dir = _get_media_dir()
    if output_path is None:
        output_path = media_dir / f"{uuid.uuid4().hex}.mp3"

    provider = _detect_tts_provider()
    logger.info("Using TTS provider: %s, voice: %s", provider, voice)

    if provider == "edge":
        return _tts_edge(text, voice, output_format, output_path)
    elif provider == "aliyun":
        return _tts_aliyun(text, voice, output_path)
    elif provider == "gtts":
        return _tts_gtts(text, voice, output_path)
    elif provider == "silero":
        return _tts_silero_vits(text, voice, output_path)
    else:
        return _tts_mock(text, output_path)


def _tts_edge(
    text: str,
    voice: str,
    output_format: str,
    output_path: Path,
) -> tuple[str, Optional[float]]:
    try:
        import edge_tts
    except ImportError as exc:
        raise TTSError(
            "edge-tts 未安装。请运行: pip install edge-tts"
        ) from exc

    communicate = edge_tts.Communicate(text, voice)
    # duration estimation: ~150 chars/min for normal speech
    estimated_duration = max(1.0, len(text) * 2.0 / 5.0)

    try:
        import asyncio
        try:
            asyncio.get_event_loop().run_until_complete(
                communicate.save(str(output_path))
            )
        except RuntimeError:
            asyncio.run(communicate.save(str(output_path)))
    except Exception as exc:
        raise TTSError(f"edge-tts 执行失败: {exc}") from exc

    from django.conf import settings
    relative_url = f"/media/interview_audio/{output_path.name}"
    return relative_url, round(estimated_duration, 1)


def _tts_aliyun(
    text: str,
    voice: str,
    output_path: Path,
) -> tuple[str, Optional[float]]:
    try:
        import requests
    except ImportError as exc:
        raise TTSError("requests 未安装。请运行: pip install requests") from exc

    app_key = os.getenv("ALIYUN_APP_KEY", "").strip()
    access_key = os.getenv("ALIYUN_ACCESS_KEY", "").strip()
    access_secret = os.getenv("ALIYUN_ACCESS_SECRET", "").strip()
    if not all([app_key, access_key, access_secret]):
        raise TTSError(
            "阿里云 TTS 需要配置环境变量: ALIYUN_APP_KEY, ALIYUN_ACCESS_KEY, ALIYUN_ACCESS_SECRET"
        )

    import datetime
    import hmac
    import hashlib
    import base64
    import urllib.parse

    region = "cn-shanghai"
    host = "nls-gateway.cn-shanghai.aliyuncs.com"
    path = "/stream/v1/tts"
    method = "POST"

    now = datetime.datetime.now(datetime.timezone.utc)
    timestamp = now.strftime("%Y-%m-%dT%H:%M:%SZ")

    params = {
        "appkey": app_key,
        "token": "",  # token 可为空，SDK 会自动处理
        "text": text,
        "format": "mp3",
        "sample_rate": "24000",
        "voice": voice or "xiaoyun",
    }
    query_string = "&".join(f"{urllib.parse.quote(k)}={urllib.parse.quote(str(v))}" for k, v in params.items())

    string_to_sign = f"{method}\n{host}\n{path}\n{query_string}"
    signature = base64.b64encode(
        hmac.new(
            access_secret.encode("utf-8"),
            string_to_sign.encode("utf-8"),
            hashlib.sha256,
        ).digest()
    ).decode("utf-8")
    signature = urllib.parse.quote(signature)

    auth_header = f"Dataplus {access_key}:{signature}"

    headers = {
        "Host": host,
        "Content-Type": "application/json",
        "Authorization": auth_header,
        "X-App-Key": app_key,
        "X-Request-Id": str(uuid.uuid4()),
        "X-Response-Capture": "false",
    }

    body = {
        "appkey": app_key,
        "text": text,
        "format": "mp3",
        "sample_rate": 24000,
        "voice": voice or "xiaoyun",
    }

    url = f"https://{host}{path}?{query_string}"
    resp = requests.post(url, headers=headers, json=body, timeout=30)
    if resp.status_code != 200:
        raise TTSError(f"阿里云 TTS 请求失败: HTTP {resp.status_code} {resp.text[:200]}")

    output_path.write_bytes(resp.content)

    from django.conf import settings
    relative_url = f"/media/interview_audio/{output_path.name}"
    estimated_duration = max(1.0, len(text) * 2.0 / 5.0)
    return relative_url, round(estimated_duration, 1)


def _tts_gtts(
    text: str,
    voice: str,
    output_path: Path,
) -> tuple[str, Optional[float]]:
    try:
        from gtts import gTTS
    except ImportError as exc:
        raise TTSError("gtts 未安装。请运行: pip install gtts") from exc

    lang_map = {
        "zh-CN-XiaoxiaoNeural": "zh-CN",
        "zh-CN-YunxiNeural": "zh-CN",
        "zh-CN-YunyangNeural": "zh-CN",
    }
    lang = lang_map.get(voice, "zh-CN")

    tts = gTTS(text=text, lang=lang, slow=False)
    tts.save(str(output_path))

    from django.conf import settings
    relative_url = f"/media/interview_audio/{output_path.name}"
    estimated_duration = max(1.0, len(text) * 2.0 / 5.0)
    return relative_url, round(estimated_duration, 1)


def _tts_mock(
    text: str,
    output_path: Path,
) -> tuple[str, Optional[float]]:
    """降级模式：生成 1 秒静音 WAV 占位（仅用于无任何 TTS 依赖时的开发调试）。"""
    wav_path = output_path.with_suffix(".wav")
    estimated_duration = max(1.0, len(text) * 2.0 / 5.0)
    try:
        subprocess.run(
            ["ffmpeg", "-y", "-f", "lavfi", "-i", f"anullsrc=r=24000:cl=mono",
             "-t", str(round(estimated_duration, 1)), str(wav_path)],
            capture_output=True,
            timeout=30,
            check=True,
        )
    except subprocess.TimeoutExpired:
        raise TTSError("静音音频生成超时。")
    except subprocess.CalledProcessError as exc:
        raise TTSError(f"静音音频生成失败: {exc}")
    except FileNotFoundError:
        raise TTSError("ffmpeg 未安装，无法生成占位音频。")

    try:
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(wav_path), str(output_path)],
            capture_output=True, timeout=30, check=True,
        )
    except Exception:
        pass
    finally:
        try:
            wav_path.unlink(missing_ok=True)
        except Exception:
            pass

    relative_url = f"/media/interview_audio/{output_path.name}"
    return relative_url, round(estimated_duration, 1)


def _tts_silero_vits(
    text: str,
    voice: str,
    output_path: Path,
) -> tuple[str, Optional[float]]:
    """
    使用 Silero VITS 生成中文 TTS 音频。
    完全离线运行，CPU 即可，中文效果好。
    首次调用时自动下载模型（~70MB）。
    """
    try:
        import torch
    except ImportError as exc:
        raise TTSError(
            "torch 未安装。请运行: pip install torch\n"
            "(CPU 版本: pip install torch --index-url https://download.pytorch.org/whl/cpu)"
        ) from exc

    try:
        import silero_tts
    except ImportError as exc:
        raise TTSError(
            "silero-tts 未安装。请运行: pip install silero-tts"
        ) from exc

    wav_path = output_path.with_suffix(".wav")
    try:
        model, _ = silero_tts.tts(
            model_id="silero_v3",
            model_lang="multi",
            speaker="aidatangs_8k",
            sample_rate=24000,
            audio_path=str(wav_path),
            text=text,
        )
    except Exception as exc:
        raise TTSError(f"Silero VITS 生成失败: {exc}") from exc

    estimated_duration = max(1.0, len(text) * 2.0 / 5.0)

    try:
        import subprocess
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(wav_path), str(output_path)],
            capture_output=True,
            timeout=60,
            check=True,
        )
    except subprocess.TimeoutExpired:
        raise TTSError("音频转码超时。")
    except subprocess.CalledProcessError as exc:
        logger.error("ffmpeg 转码失败: %s", exc.stderr.decode("utf-8", errors="replace")[:200])
        raise TTSError(f"音频转码失败: {exc}")
    except FileNotFoundError:
        import shutil
        if shutil.which("ffmpeg"):
            raise TTSError("ffmpeg 执行失败。")
        raise TTSError("ffmpeg 未安装，无法将 WAV 转为 MP3。请安装 ffmpeg。")
    finally:
        try:
            import os as _os
            _os.unlink(wav_path)
        except Exception:
            pass

    relative_url = f"/media/interview_audio/{output_path.name}"
    return relative_url, round(estimated_duration, 1)
