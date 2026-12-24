"""Turn OCR text from a Sri Lankan driving licence into fields.

Pure Python (no Tesseract), so it can be unit-tested. Field numbers follow the
card layout: 1,2 = name, 3 = date of birth, 4d = NIC, 5 = licence number, 8 = address.
"""
from __future__ import annotations

import re
from typing import Dict, Optional

NAME_RE = re.compile(r"^\s*1\s*[,.]\s*2\s*[.,]?\s*(.+)$", re.MULTILINE)
DOB_RE = re.compile(r"^\s*3\s*[.,]\s*(\d{2}[./-]\d{2}[./-]\d{4})", re.MULTILINE)
NIC_RE = re.compile(r"4\s*d\s*[.,:]?\s*(\d{12}|\d{9}\s*[vx])", re.IGNORECASE)
DL_RE = re.compile(r"^\s*5\s*[.,]\s*b\s*([a-z0-9]{5,12})", re.MULTILINE | re.IGNORECASE)
ADDRESS_RE = re.compile(r"^\s*8\s*[.,]\s*(.+)$", re.MULTILINE)


def _first(pattern: re.Pattern, text: str) -> Optional[str]:
    m = pattern.search(text)
    return m.group(1).strip() if m else None


def parse_licence_text(text: str) -> Dict[str, Optional[str]]:
    """Return name, licence number, NIC, date of birth and address (None when not found).

    Fixes over the first version: the address only matches a line that starts
    with field '8.' (before, the first '8' anywhere, e.g. in a birth year,
    was taken as the address), old 9-digit NICs keep their V/X letter, and
    small OCR spacing differences such as '5.B 123' are tolerated.
    """
    text = text or ""
    name = _first(NAME_RE, text)
    dl = _first(DL_RE, text)
    nic = _first(NIC_RE, text)
    dob = _first(DOB_RE, text)
    address = _first(ADDRESS_RE, text)
    return {
        "name": name.upper() if name else None,
        "dl_id": ("B" + dl.upper()) if dl else None,
        "nic": re.sub(r"\s+", "", nic).upper() if nic else None,
        "dob": re.sub(r"[/-]", ".", dob) if dob else None,
        "address": address.upper() if address else None,
    }


def tesseract_config(available: set[str], wanted=("eng", "sin", "typew")) -> str:
    """Build the Tesseract config from the language packs that are really installed.

    Asking for a missing pack (e.g. 'typew' or 'sin' on Streamlit Cloud) makes
    Tesseract fail on every image, so missing ones are skipped.
    """
    langs = [lang for lang in wanted if lang in available] or ["eng"]
    return f"-l {'+'.join(langs)} --oem 1 --psm 3"
