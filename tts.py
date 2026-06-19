"""
tts.py
-------
Converts bot text replies into speech using gTTS (Google Text-to-Speech).
No API key required. Supports multiple accent/voice variants by combining
language code + top-level domain (tld), which gTTS uses to pick an accent.
"""

from gtts import gTTS
import io

# Each entry: display name -> (lang code, tld)
VOICE_OPTIONS = {
    "English (US)": ("en", "com"),
    "English (UK)": ("en", "co.uk"),
    "English (India)": ("en", "co.in"),
    "English (Australia)": ("en", "com.au"),
}


def synthesize_speech(text: str, voice_name: str = "English (US)") -> bytes:
    """
    Converts text to speech and returns MP3 audio bytes ready for st.audio().
    """
    if not text or not text.strip():
        return b""

    lang, tld = VOICE_OPTIONS.get(voice_name, ("en", "com"))
    tts = gTTS(text=text, lang=lang, tld=tld)

    buf = io.BytesIO()
    tts.write_to_fp(buf)
    buf.seek(0)
    return buf.read()
