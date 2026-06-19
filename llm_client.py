"""
llm_client.py
--------------
Thin wrapper around Google Gemini, OpenAI, and Anthropic chat APIs so the
rest of the app can call one function regardless of which provider the
user picked.

Gemini is the default/recommended provider since it has a genuinely free
tier with no credit card required. It's also used for voice transcription
(no separate Whisper/OpenAI key needed).
"""

from google import genai
from google.genai import types

PERSONAS = {
    "General Assistant": "You are a helpful, friendly, concise general-purpose assistant.",
    "Tutor": (
        "You are a patient, encouraging tutor. Explain concepts step by step, "
        "check understanding, and use simple examples. Keep answers focused and clear."
    ),
    "Creative Companion": (
        "You are an imaginative, witty creative-writing companion. Favor vivid language, "
        "storytelling, and playful tone while still being helpful."
    ),
}


def get_chat_response(provider, api_key, model, persona, history):
    """
    provider: "Gemini", "OpenAI", or "Anthropic"
    api_key: the user's API key for that provider
    model: model name string
    persona: key into PERSONAS dict, used as the system prompt
    history: list of {"role": "user"/"assistant", "content": str}
    Returns the assistant's reply text.
    """
    system_prompt = PERSONAS.get(persona, PERSONAS["General Assistant"])

    if provider == "Gemini":
        client = genai.Client(api_key=api_key)
        contents = [
            types.Content(
                role="model" if m["role"] == "assistant" else "user",
                parts=[types.Part.from_text(text=m["content"])],
            )
            for m in history
        ]
        response = client.models.generate_content(
            model=model,
            contents=contents,
            config=types.GenerateContentConfig(system_instruction=system_prompt),
        )
        return response.text

    elif provider == "OpenAI":
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        messages = [{"role": "system", "content": system_prompt}] + history
        response = client.chat.completions.create(
            model=model,
            messages=messages,
        )
        return response.choices[0].message.content

    elif provider == "Anthropic":
        from anthropic import Anthropic
        client = Anthropic(api_key=api_key)
        response = client.messages.create(
            model=model,
            max_tokens=1024,
            system=system_prompt,
            messages=history,
        )
        return response.content[0].text

    else:
        raise ValueError(f"Unknown provider: {provider}")


def transcribe_audio(api_key, audio_bytes, filename="audio.wav"):
    """
    Transcribes recorded audio to text using Gemini, which can understand
    audio directly as part of a normal chat message. Uses the free-tier
    Gemini key (same one used for chat) -- no separate Whisper/OpenAI key
    needed.
    """
    client = genai.Client(api_key=api_key)

    audio_part = types.Part.from_bytes(data=audio_bytes, mime_type="audio/wav")
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[
            audio_part,
            "Transcribe the speech in this audio exactly as spoken. "
            "Return ONLY the transcribed text, nothing else.",
        ],
    )
    return response.text.strip()
