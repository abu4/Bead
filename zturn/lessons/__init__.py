"""Versioned teaching fixtures built on the Zturn domain core."""

from .catalog import Lesson, get_lesson, list_lessons
from .verify import VerificationResult, verify_lesson

__all__ = ["Lesson", "VerificationResult", "get_lesson", "list_lessons", "verify_lesson"]