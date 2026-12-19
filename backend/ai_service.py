from __future__ import annotations

import importlib.util
import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any

import httpx

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:7b")
WHISPER_MODEL_SIZE = os.getenv("WHISPER_MODEL_SIZE", "small")
WHISPER_DEVICE = os.getenv("WHISPER_DEVICE", "cpu")
WHISPER_COMPUTE_TYPE = os.getenv("WHISPER_COMPUTE_TYPE", "int8")

LANGUAGE_CODES = {"EN": "en", "DE": "de", "FR": "fr", "BG": "bg"}
LANGUAGE_NAMES = {"EN": "English", "DE": "German", "FR": "French", "BG": "Bulgarian"}

_whisper_model: Any = None


class AIServiceUnavailableError(RuntimeError):
    """Raised when the local Ollama server cannot be reached or returns an invalid reply."""


class WhisperUnavailableError(RuntimeError):
    """Raised when faster-whisper is not installed in the backend environment."""


def is_whisper_installed() -> bool:
    return importlib.util.find_spec("faster_whisper") is not None


async def check_ollama_health() -> bool:
    try:
        async with httpx.AsyncClient(timeout=2.5) as client:
            resp = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
            return resp.status_code == 200
    except httpx.HTTPError:
        return False


def _extract_json(raw: str) -> dict[str, Any]:
    cleaned = raw.strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1)
    try:
        parsed = json.loads(cleaned)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end > start:
        parsed = json.loads(cleaned[start : end + 1])
        if isinstance(parsed, dict):
            return parsed
    raise AIServiceUnavailableError("Ollama returned non-JSON output")


async def _generate_json(prompt: str) -> dict[str, Any]:
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "format": "json",
        "stream": False,
        "options": {"temperature": 0.2},
    }
    try:
        async with httpx.AsyncClient(timeout=90.0) as client:
            resp = await client.post(f"{OLLAMA_BASE_URL}/api/generate", json=payload)
            resp.raise_for_status()
            data = resp.json()
    except httpx.HTTPError as exc:
        raise AIServiceUnavailableError(
            f"Не удалось подключиться к Ollama ({OLLAMA_BASE_URL}): {exc}"
        ) from exc

    raw_response = data.get("response", "")
    if not isinstance(raw_response, str) or not raw_response.strip():
        raise AIServiceUnavailableError("Ollama вернула пустой ответ")
    return _extract_json(raw_response)


def _normalize_errors(items: Any) -> list[dict[str, str]]:
    if not isinstance(items, list):
        return []
    result: list[dict[str, str]] = []
    for entry in items:
        if not isinstance(entry, dict):
            continue
        wrong = str(entry.get("wrong", "")).strip()
        right = str(entry.get("right", "")).strip()
        if not wrong or not right:
            continue
        result.append(
            {
                "wrong": wrong,
                "right": right,
                "category": str(entry.get("category", "Grammar")).strip() or "Grammar",
                "explanation": str(entry.get("explanation", "")).strip(),
            }
        )
    return result


async def evaluate_writing(
    language: str,
    task_title: str,
    task_prompt: str,
    text: str,
) -> dict[str, Any]:
    lang_name = LANGUAGE_NAMES.get(language, language)
    prompt = f"""You are a strict exam grader for {lang_name} ({task_title}).
Evaluate the student's text concisely. Explanations and summary MUST be in Russian.
Return ONLY valid JSON with this exact schema:
{{
  "estimatedLevel": "B1|B2|C1|IELTS 7.0",
  "scoreLabel": "short score label, e.g. B2 · 7.0 / 9.0",
  "summary": "2 concise sentences in Russian",
  "grammarErrors": [
    {{
      "wrong": "exact wrong fragment from text",
      "right": "corrected fragment",
      "category": "short grammar tag",
      "explanation": "1 concise sentence in Russian"
    }}
  ],
  "vocabUpgrades": [
    {{
      "weak": "basic word/phrase used in text",
      "upgraded": "more precise B2/C1 alternative",
      "reason": "short Russian note"
    }}
  ]
}}

Task: {task_prompt}

Student text:
{text}
"""
    raw = await _generate_json(prompt)
    upgrades: list[dict[str, str]] = []
    for item in raw.get("vocabUpgrades", []) if isinstance(raw.get("vocabUpgrades"), list) else []:
        if not isinstance(item, dict):
            continue
        weak = str(item.get("weak", "")).strip()
        upgraded = str(item.get("upgraded", "")).strip()
        if weak and upgraded:
            upgrades.append(
                {
                    "weak": weak,
                    "upgraded": upgraded,
                    "reason": str(item.get("reason", "")).strip(),
                }
            )

    return {
        "estimatedLevel": str(raw.get("estimatedLevel", "B1")).strip() or "B1",
        "scoreLabel": str(raw.get("scoreLabel", raw.get("estimatedLevel", "B1"))).strip(),
        "summary": str(raw.get("summary", "Разбор выполнен.")).strip(),
        "grammarErrors": _normalize_errors(raw.get("grammarErrors")),
        "vocabUpgrades": upgrades,
    }


async def evaluate_speaking(
    language: str,
    question: str,
    transcript: str,
) -> dict[str, Any]:
    lang_name = LANGUAGE_NAMES.get(language, language)
    prompt = f"""You are a concise {lang_name} speaking examiner.
Analyze the student's spoken transcript. Explanations and summary MUST be in Russian.
Return ONLY valid JSON with this exact schema:
{{
  "estimatedLevel": "A2|B1|B2|C1",
  "summary": "1-2 concise sentences in Russian",
  "fillerWords": ["uh", "like"],
  "grammarErrors": [
    {{
      "wrong": "exact wrong phrase",
      "right": "corrected phrase",
      "category": "short tag",
      "explanation": "1 concise sentence in Russian"
    }}
  ],
  "naturalVersion": "a more natural native-like version of the answer in {lang_name}"
}}

Question: {question}

Transcript:
{transcript}
"""
    raw = await _generate_json(prompt)
    fillers = [
        str(word).strip()
        for word in (raw.get("fillerWords") if isinstance(raw.get("fillerWords"), list) else [])
        if str(word).strip()
    ]
    return {
        "estimatedLevel": str(raw.get("estimatedLevel", "B1")).strip() or "B1",
        "summary": str(raw.get("summary", "Разбор речи выполнен.")).strip(),
        "fillerWords": fillers,
        "grammarErrors": _normalize_errors(raw.get("grammarErrors")),
        "naturalVersion": str(raw.get("naturalVersion", transcript)).strip() or transcript,
    }


def _get_whisper_model() -> Any:
    global _whisper_model
    if not is_whisper_installed():
        raise WhisperUnavailableError(
            "faster-whisper не установлен. Используйте встроенный Web Speech API или установите requirements.txt."
        )
    if _whisper_model is None:
        from faster_whisper import WhisperModel  # type: ignore[import-not-found]

        _whisper_model = WhisperModel(
            WHISPER_MODEL_SIZE,
            device=WHISPER_DEVICE,
            compute_type=WHISPER_COMPUTE_TYPE,
        )
    return _whisper_model


def transcribe_audio(audio_bytes: bytes, suffix: str, language: str) -> dict[str, str]:
    model = _get_whisper_model()
    lang_code = LANGUAGE_CODES.get(language)
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix or ".webm") as tmp:
            tmp.write(audio_bytes)
            tmp_path = Path(tmp.name)

        segments, _info = model.transcribe(str(tmp_path), language=lang_code)
        text = " ".join(segment.text.strip() for segment in segments if segment.text.strip())
        return {"transcript": text.strip(), "language": language}
    finally:
        if tmp_path and tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
