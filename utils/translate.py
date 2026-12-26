import ssl
from typing import Protocol

import certifi
import argostranslate.package
import argostranslate.translate

def configure_ssl_context() -> None:
    """Use certifi CA bundle so HTTPS package downloads work on macOS."""
    ssl_context = ssl.create_default_context(cafile=certifi.where())
    ssl._create_default_https_context = lambda: ssl_context

# Language pairs for translation.
PAIRS: list[tuple[str, str]] = [("nl", "en")]


class Translator(Protocol):
    def translate(self, text: str) -> str: ...


def translate_with_status(text: str, translator: Translator | None) -> tuple[str, bool]:
    """Return translated text and whether the original was used as a fallback."""
    if not text.strip():
        return text, False
    if translator is None:
        return text, True
    try:
        translated = translator.translate(text)
        if isinstance(translated, str) and translated.strip():
            return translated, False
        print("Argos returned an empty translation; keeping original text.")
    except Exception as exc:
        print(f"Argos translation error ({exc}); keeping original text.")
    return text, True


def install_language_packages(pairs: list[tuple[str, str]]) -> None:
    """Download and install Argos Translate language packages (needs internet)."""
    configure_ssl_context()
    argostranslate.package.update_package_index()
    available = argostranslate.package.get_available_packages()

    for from_code, to_code in pairs:
        package = next(
            (
                p
                for p in available
                if p.from_code == from_code and p.to_code == to_code
            ),
            None,
        )
        if package is None:
            print(f"No package found for {from_code} -> {to_code}")
            continue

        print(f"Installing {from_code} -> {to_code}...")
        archive_path = package.download()
        argostranslate.package.install_from_path(archive_path)

def get_translator(from_lang: str, to_lang: str):
    """Return an Argos translation object, installing packages if needed."""
    try:
        translator = argostranslate.translate.get_translation_from_codes(from_lang, to_lang)
    except Exception as exc:
        print(f"Translation {from_lang} -> {to_lang} not ready: {exc}")
    else:
        if translator is not None:
            return translator

    print(f"Installing translation packages for {from_lang} -> {to_lang}...")
    install_language_packages(PAIRS)

    # Refresh installed packages and retry once after installation.
    argostranslate.package.get_installed_packages()
    try:
        translator = argostranslate.translate.get_translation_from_codes(from_lang, to_lang)
        if translator is not None:
            return translator
        print(f"Still unable to load translation {from_lang} -> {to_lang}.")
        return None
    except Exception as exc:
        print(f"Still unable to load translation {from_lang} -> {to_lang}: {exc}")
        return None


def translate_text(
    text: str, from_lang: str = "nl", to_lang: str = "en"
) -> str:
    """Translate text and fall back safely to the original string if unavailable.
        --
        Args:
            text - str - string that should be translated
            from_lang - initial language
            to_lang - destination language
    """

    if not isinstance(text, str) or not text.strip():
        return text

    translation = get_translator(from_lang, to_lang)
    if translation is None:
        print(f"Still unable to load translation {from_lang} -> {to_lang}; keeping original text.")
        return text

    translated, _ = translate_with_status(text, translation)
    return translated