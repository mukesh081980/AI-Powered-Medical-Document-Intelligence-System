"""Language helpers for MediSimplify AI."""

_LANGUAGES = ["English", "Tamil", "Telugu", "Hindi", "Malayalam", "Kannada"]
_TRANSLATION_CACHE = {}


def get_language_names():
    return _LANGUAGES.copy()


def get_language_instruction(language="English"):
    language = (language or "English").strip()
    if language not in _LANGUAGES:
        language = "English"
    return (
        f"OUTPUT LANGUAGE REQUIREMENT: Write the entire response in {language}, "
        f"including headings, section titles, explanations, bullet points and the "
        f"educational disclaimer. Use natural, easy-to-understand {language}. Keep "
        "medicine names, medical test names, abbreviations, units, numerical values "
        "and reference ranges accurate. Where helpful, include the original English "
        "medical term in parentheses after its translation. Do not change, convert, "
        "omit or invent any medical value. Use English only for standard medical "
        "terms that are clearer when shown in their original form."
    )


def translate_ui_text(text, language="English", client=None, model="gemini-2.5-flash"):
    """Translate interface text with an in-memory cache and safe English fallback.

    Uploaded/OCR text and stored patient data should not be sent to this helper.
    """
    if not isinstance(text, str) or not text.strip() or language == "English":
        return text
    if language not in _LANGUAGES or client is None:
        return text
    key = (language, text)
    if key in _TRANSLATION_CACHE:
        return _TRANSLATION_CACHE[key]

    prompt = f"""Translate the following MediSimplify user-interface text from English to {language}.
Preserve HTML tags, CSS, Markdown structure, emojis, numbers, URLs and placeholders.
Do not alter medicine names, test names, abbreviations, units, numeric values or identifiers.
Return only the translated text.

TEXT:\n{text}"""
    try:
        result = client.models.generate_content(model=model, contents=prompt)
        translated = (result.text or "").strip() or text
    except Exception:
        translated = text
    _TRANSLATION_CACHE[key] = translated
    return translated


def translate_medical_text(text, language="English", client=None, model="gemini-2.5-flash"):
    """Translate AI-generated medical explanations without changing clinical facts."""
    if not isinstance(text, str) or not text.strip() or language == "English":
        return text
    if language not in _LANGUAGES or client is None:
        return text
    key = ("medical", language, text)
    if key in _TRANSLATION_CACHE:
        return _TRANSLATION_CACHE[key]

    prompt = f"""Translate the following AI-generated medical explanation from English to {language}.

STRICT REQUIREMENTS:
- Translate all headings, section titles, paragraphs, bullet points and disclaimers.
- Preserve every medicine name, active ingredient, test name, abbreviation, number, date, dosage, unit and reference range exactly.
- Do not add, remove, reinterpret, diagnose, recommend treatment or introduce new medical facts.
- Preserve the original meaning, uncertainty, warnings and distinctions between report findings and general information.
- Keep Markdown structure and lists readable.
- If a medical term is clearer in English, retain it in parentheses after its translation.
- Return only the translated text.

TEXT TO TRANSLATE:
{text}"""
    try:
        result = client.models.generate_content(model=model, contents=prompt)
        translated = (result.text or "").strip() or text
    except Exception:
        translated = text
    _TRANSLATION_CACHE[key] = translated
    return translated
