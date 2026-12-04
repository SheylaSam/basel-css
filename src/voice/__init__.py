"""Local, swappable speech adapters. No insurance decisions live here."""

from .asr import transcribe

__all__ = ["transcribe"]
