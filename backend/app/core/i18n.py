from typing import Dict, Optional
from babel import Locale
from babel.support import Translations
import os
from pathlib import Path

SUPPORTED_LANGUAGES = ["fr", "ar", "en"]
DEFAULT_LANGUAGE = "fr"

# Language metadata for UI
LANGUAGE_META = {
    "fr": {"name": "Français", "native": "Français", "dir": "ltr", "flag": "🇫🇷"},
    "ar": {"name": "Arabic", "native": "العربية", "dir": "rtl", "flag": "🇲🇦"},
    "en": {"name": "English", "native": "English", "dir": "ltr", "flag": "🇬🇧"},
}

CURRENCY_FORMAT = {
    "fr": {"currency": "MAD", "locale": "fr_MA", "symbol": "د.م."},
    "ar": {"currency": "MAD", "locale": "ar_MA", "symbol": "د.م."},
    "en": {"currency": "MAD", "locale": "en_MA", "symbol": "MAD"},
}

_date_formats = {
    "fr": "dd/MM/yyyy",
    "ar": "dd/MM/yyyy",
    "en": "MM/dd/yyyy",
}

_number_formats = {
    "fr": {"decimal": ",", "thousands": " "},
    "ar": {"decimal": "،", "thousands": "、"},
    "en": {"decimal": ".", "thousands": ","},
}


def get_language_meta(lang: str) -> dict:
    return LANGUAGE_META.get(lang, LANGUAGE_META[DEFAULT_LANGUAGE])


def get_currency_info(lang: str) -> dict:
    return CURRENCY_FORMAT.get(lang, CURRENCY_FORMAT[DEFAULT_LANGUAGE])


def get_date_format(lang: str) -> str:
    return _date_formats.get(lang, _date_formats[DEFAULT_LANGUAGE])


def get_number_format(lang: str) -> dict:
    return _number_formats.get(lang, _number_formats[DEFAULT_LANGUAGE])


def is_rtl(lang: str) -> bool:
    return LANGUAGE_META.get(lang, {}).get("dir") == "rtl"


def format_currency(amount: float, lang: str = DEFAULT_LANGUAGE) -> str:
    info = get_currency_info(lang)
    nf = get_number_format(lang)

    # Format with 2 decimals
    formatted = f"{amount:,.2f}".replace(",", "X").replace(".", nf["decimal"]).replace("X", nf["thousands"])
    return f"{formatted} {info['symbol']}"


def format_number(number: float, lang: str = DEFAULT_LANGUAGE, decimals: int = 2) -> str:
    nf = get_number_format(lang)
    formatted = f"{number:,.{decimals}f}".replace(",", "X").replace(".", nf["decimal"]).replace("X", nf["thousands"])
    return formatted


def format_date(date_obj, lang: str = DEFAULT_LANGUAGE) -> str:
    if date_obj is None:
        return ""
    fmt = get_date_format(lang)
    try:
        locale = Locale.parse(CURRENCY_FORMAT[lang]["locale"])
        return date_obj.strftime(fmt.replace("yyyy", "%Y").replace("MM", "%m").replace("dd", "%d"))
    except Exception:
        return date_obj.strftime("%d/%m/%Y")