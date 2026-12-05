"""Graftcode-exposed Udhaar domain service.

This module is intentionally small: it exposes pure parsing and reminder helpers
through Graftcode Gateway without changing the existing FastAPI app or database.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Optional

# Make `app.*` importable when Graftcode loads this file directly.
_PROJECT_ROOT = Path(__file__).resolve().parents[2]
_BACKEND_ROOT = _PROJECT_ROOT / "backend"
if str(_BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(_BACKEND_ROOT))

try:
    from app.parser import CustomerRecord as _CustomerRecord  # noqa: E402
    from app.parser import detect_lang as _detect_lang  # noqa: E402
    from app.parser import extract_amount as _extract_amount  # noqa: E402
    from app.parser import parse_utterance as _parse_utterance  # noqa: E402
    from app.reminders import Lang as _Lang  # noqa: E402
    from app.reminders import Tone as _Tone  # noqa: E402
    from app.reminders import build_message as _build_message  # noqa: E402
    from app.reminders import wa_link as _wa_link  # noqa: E402
except ImportError:  # Graftcode GMA may analyze a copied temporary module.
    _CustomerRecord = None  # type: ignore[assignment]
    _detect_lang = None  # type: ignore[assignment]
    _extract_amount = None  # type: ignore[assignment]
    _parse_utterance = None  # type: ignore[assignment]
    _build_message = None  # type: ignore[assignment]
    _wa_link = None  # type: ignore[assignment]
    _Tone = str  # type: ignore[assignment]
    _Lang = str  # type: ignore[assignment]


class UdhaarService:
    """Pure Udhaar service methods exposed by Graftcode Gateway."""

    def health(self) -> str:
        """Return service readiness."""
        return "ok"

    def parse_utterance(
        self,
        transcript: str,
        customer_names: Optional[list[str]] = None,
        confidence: Optional[float] = None,
    ) -> dict:
        """Parse a Hindi/English udhaar utterance into a safe decision."""
        customers = [
            _CustomerRecord(id=index + 1, name=name)
            for index, name in enumerate(customer_names or [])
        ]
        return _parse_utterance(
            transcript=transcript,
            customers=customers,
            confidence=confidence,
        )

    def extract_amount(self, text: str) -> dict:
        """Extract amount information from a transcript."""
        amount, amounts = _extract_amount(text)
        return {"amount": amount, "amounts": amounts}

    def detect_language(self, text: str) -> str:
        """Detect Hindi or English from text."""
        return _detect_lang(text)

    def build_reminder(
        self,
        shop_name: str,
        customer_name: str,
        balance: int,
        tone: _Tone = "gentle",
        language: _Lang = "hi",
    ) -> str:
        """Build a polite reminder message; nothing is sent."""
        return _build_message(
            shop_name=shop_name,
            customer_name=customer_name,
            balance=balance,
            tone=tone,
            language=language,
        )

    def whatsapp_link(self, phone: Optional[str], message: str) -> str:
        """Build a WhatsApp click-to-chat link; the user still taps Send."""
        return _wa_link(phone, message)

