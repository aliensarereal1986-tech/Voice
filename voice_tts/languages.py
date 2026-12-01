"""Lang metadata and voice helpers for the Kokoro TTS engine."""

LANGUAGES = {
    "en-us": "English (US)",
    "en-gb": "English (UK)",
    "es": "Spanish",
    "fr-fr": "French",
    "hi": "Hindi",
    "it": "Italian",
    "pt-br": "Portuguese (Brazil)",
    "ja": "Japanese",
    "zh-cn": "Chinese (Mandarin)",
}

_PREFIX_LANG = {
    "a": "en-us",
    "b": "en-gb",
    "e": "es",
    "f": "fr-fr",
    "h": "hi",
    "i": "it",
    "p": "pt-br",
    "j": "ja",
    "z": "zh-cn",
}

_LANG_DIALECT = {
    "ja": "Japanese",
    "zh-cn": "Chinese (Mandarin)",
    "en-us": "American English",
    "en-gb": "British English",
    "es": "Spanish",
    "fr-fr": "French",
    "hi": "Hindi",
    "it": "Italian",
    "pt-br": "Portuguese (Brazil)",
}


def lang_for_voice(voice_id: str) -> str:
    prefix = voice_id[:1]
    if prefix not in _PREFIX_LANG:
        raise ValueError(f"Unknown voice '{voice_id}'")
    return _PREFIX_LANG[prefix]


def gender_for_voice(voice_id: str) -> str:
    return "Female" if voice_id[1:2] == "f" else "Male"


def language_label(lang_code: str) -> str:
    return _LANG_DIALECT.get(lang_code, lang_code)
