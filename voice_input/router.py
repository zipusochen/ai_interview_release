"""Compatibility layer for the voice input module.

The active HTTP endpoints now live in Django under `interview_api.views`.
This file keeps a tiny import surface so older references to `voice_input.router`
do not break local tooling.
"""

from .service import VoiceInputError, transcribe_file, transcribe_uploaded_audio

__all__ = ["VoiceInputError", "transcribe_file", "transcribe_uploaded_audio"]
