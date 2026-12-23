"""تنظيف أرقام التليفون العربية والتحقق منها وتنسيقها."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from .countries import CODE_TO_COUNTRY, COUNTRIES, DEFAULT_COUNTRY

ARABIC_INDIC = "٠١٢٣٤٥٦٧٨٩"
EASTERN_ARABIC = "۰۱۲۳۴۵۶۷۸۹"
_TO_DIGITS = {ord(ch): str(i) for i, ch in enumerate(ARABIC_INDIC)}
_TO_DIGITS.update({ord(ch): str(i) for i, ch in enumerate(EASTERN_ARABIC)})
#: علامات تُشطب من الرقم: مسافات، شرطات، أقواس، نقاط، شرطة سفلية، علامات اتجاه
_JUNK = re.compile(r"[\s\-()._/\u00a0\u200b-\u200f\u202a-\u202e\u2066-\u2069]")


@dataclass
class PhoneInfo:
    """نتيجة تحليل رقم تليفون."""

    raw: str
    valid: bool
    country: str | None = None
    country_name: str | None = None
    kind: str = "unknown"          # mobile | landline | unknown
    operator: str | None = None
    area: str | None = None
    e164: str | None = None        # +201012345678
    national: str | None = None    # 01012345678
    international: str | None = None  # +20 10 1234 5678
    reason: str | None = None
    notes: list = field(default_factory=list)

    def as_dict(self) -> dict:
        return {
            "raw": self.raw,
            "valid": self.valid,
            "country": self.country,
            "country_name": self.country_name,
            "kind": self.kind,
            "operator": self.operator,
            "area": self.area,
            "e164": self.e164,
            "national": self.national,
            "international": self.international,
            "reason": self.reason,
            "notes": self.notes,
        }


def clean(text: str) -> str:
    """توحيد الأرقام وإزالة كل الرموز، وإرجاع الأرقام فقط مع + في الأول لو موجودة."""
    if text is None:
        return ""
    value = str(text).translate(_TO_DIGITS)
    value = _JUNK.sub("", value)
    value = value.replace("＋", "+")
    return value


def detect_country(digits: str, default: str = DEFAULT_COUNTRY):
    """معرفة الدولة من كود الاتصال في أول الرقم. يرجّع (الدولة، باقي الرقم)."""
    for code, country in CODE_TO_COUNTRY:
        if digits.startswith(code):
            return country, digits[len(code):]
    return None, digits


def parse(text: str, country: str | None = None) -> PhoneInfo:
    """تحليل رقم تليفون عربي وإرجاع كل التفاصيل عنه.

    >>> parse("0100 123 4567").e164
    '+201001234567'
    """
    raw = "" if text is None else str(text)
    cleaned = clean(raw)
    info = PhoneInfo(raw=raw, valid=False)

    if not cleaned:
        info.reason = "الرقم فاضي"
        return info

    plus = cleaned.startswith("+")
    digits = cleaned.lstrip("+")
    if not digits.isdigit():
        info.reason = "الرقم فيه رموز مش أرقام"
        return info

    chosen = (country or "").upper() or None
    data = COUNTRIES.get(chosen) if chosen else None
    if chosen and data is None:
        info.reason = f"دولة غير مدعومة: {country}"
        return info

    # 1) رقم دولي: +20... أو 0020...
    nsn = None
    if plus:
        found, nsn = detect_country(digits)
        if not found:
            info.reason = "كود الدولة غير معروف"
            return info
        data = COUNTRIES[found]
        chosen = found
    elif digits.startswith("00"):
        found, nsn = detect_country(digits[2:])
        if not found:
            info.reason = "كود الدولة غير معروف"
            return info
        data = COUNTRIES[found]
        chosen = found
    else:
        # 2) رقم محلي: 0100... أو 100... مع دولة محددة
        if data is None:
            found, nsn = detect_country(digits)
            if found and len(digits) > len(COUNTRIES[found]["code"]) + 6:
                data = COUNTRIES[found]
                chosen = found
            else:
                data = COUNTRIES[DEFAULT_COUNTRY]
                chosen = DEFAULT_COUNTRY
                nsn = digits
        else:
            nsn = digits

    # 3) شيل صفر البداية (trunk) لو موجود
    trunk = data["trunk"]
    if trunk and nsn.startswith(trunk):
        nsn = nsn[len(trunk):]

    info.country = chosen
    info.country_name = data["name"]

    # 4) موبايل؟
    mobile_prefix = next((p for p in data["mobile_prefixes"] if nsn.startswith(p)), None)
    if mobile_prefix and len(nsn) == data["mobile_length"]:
        info.valid = True
        info.kind = "mobile"
        info.operator = data["mobile_prefixes"][mobile_prefix]
    elif mobile_prefix and len(nsn) != data["mobile_length"]:
        expected = data["mobile_length"] + len(trunk)
        info.reason = f"طول رقم الموبايل لازم يكون {expected} رقمًا، والموجود {len(nsn) + len(trunk)}"
        return info
    else:
        # 5) أرضي؟ نجرّب أكواد المحافظات من الأطول للأقصر
        area = None
        for code in sorted(data["landline_area_codes"], key=len, reverse=True):
            if nsn.startswith(code):
                area = code
                break
        if area:
            if not 7 <= len(nsn) <= 9:
                info.reason = f"طول الرقم الأرضي غير صحيح ({len(nsn)} رقم)"
                return info
            info.valid = True
            info.kind = "landline"
            info.area = data["landline_area_codes"][area]
        else:
            info.reason = "البادئة مش معروفة لموبايل ولا لأرضي"
            return info

    info.national = f"{trunk}{nsn}"
    info.e164 = f"+{data['code']}{nsn}"
    info.international = _format_international(data["code"], nsn, info.kind)
    return info


def _format_international(code: str, nsn: str, kind: str) -> str:
    """تنسيق مقروء: +20 10 1234 5678."""
    if kind == "mobile":
        if len(nsn) == 10:
            groups = [nsn[:2], nsn[2:6], nsn[6:]]
        elif len(nsn) == 9:
            groups = [nsn[:2], nsn[2:5], nsn[5:]]
        else:
            groups = [nsn]
    else:
        groups = [nsn[:2], nsn[2:]]
    return f"+{code} " + " ".join(groups)


def normalize(text: str, country: str | None = None) -> str:
    """إرجاع الرقم بصيغة دولية موحّدة، أو رفع ValueError لو مش صالح."""
    info = parse(text, country)
    if not info.valid:
        raise ValueError(info.reason or "رقم غير صالح")
    return info.e164


def is_valid(text: str, country: str | None = None) -> bool:
    return parse(text, country).valid


def format_national(text: str, country: str | None = None) -> str:
    """تنسيق محلي مقروء: 0100 123 4567."""
    info = parse(text, country)
    if not info.valid:
        raise ValueError(info.reason or "رقم غير صالح")
    nsn = info.national[1:] if info.national.startswith("0") else info.national
    trunk = "0" if info.national.startswith("0") else ""
    if info.kind == "mobile" and len(nsn) == 10:
        return f"{trunk}{nsn[:2]} {nsn[2:6]} {nsn[6:]}"
    return f"{trunk}{nsn[:2]} {nsn[2:]}"
