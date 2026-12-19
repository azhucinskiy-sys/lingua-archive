from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Literal

from fastapi import FastAPI, File, Form, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from ai_service import (
    OLLAMA_MODEL,
    AIServiceUnavailableError,
    WhisperUnavailableError,
    check_ollama_health,
    evaluate_speaking,
    evaluate_writing,
    is_whisper_installed,
    transcribe_audio,
)
from db import (
    delete_error,
    init_db,
    list_errors,
    list_exam_results,
    save_exam_result,
    save_practice_submission,
    update_error,
    upsert_error,
)

LanguageCode = Literal["EN", "DE", "FR", "BG"]
ErrorSource = Literal["exams", "writing", "speaking"]


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(title="LinguaArchive API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class WritingRequest(BaseModel):
    language: LanguageCode
    taskId: str | None = None
    taskTitle: str = Field(..., min_length=1)
    taskPrompt: str = Field(..., min_length=1)
    text: str = Field(..., min_length=10)


class SpeakingEvalRequest(BaseModel):
    language: LanguageCode
    cardId: str | None = None
    question: str = Field(..., min_length=1)
    transcript: str = Field(..., min_length=3)


class ErrorCreateRequest(BaseModel):
    id: str | None = None
    language: LanguageCode
    source: ErrorSource
    category: str = Field(..., min_length=1)
    prompt: str | None = None
    userAnswer: str
    correctAnswer: str = Field(..., min_length=1)
    explanation: str = ""
    createdAt: str | None = None
    nextReviewAt: str | None = None
    intervalDays: int = 0
    mastered: bool = False


class ErrorPatchRequest(BaseModel):
    nextReviewAt: str | None = None
    intervalDays: int | None = None
    mastered: bool | None = None


class ExamResultCreateRequest(BaseModel):
    id: str | None = None
    language: LanguageCode
    trackName: str
    level: str
    mode: Literal["quick", "simulation"]
    score: int
    total: int
    durationSeconds: int
    completedAt: str | None = None


@app.get("/api/health")
async def health() -> dict[str, Any]:
    ollama_ok = await check_ollama_health()
    return {
        "status": "ok",
        "ollama": ollama_ok,
        "model": OLLAMA_MODEL,
        "whisperAvailable": is_whisper_installed(),
    }


@app.post("/api/practice/writing")
async def practice_writing(req: WritingRequest) -> dict[str, Any]:
    try:
        feedback = await evaluate_writing(
            language=req.language,
            task_title=req.taskTitle,
            task_prompt=req.taskPrompt,
            text=req.text,
        )
    except AIServiceUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    save_practice_submission(
        language=req.language,
        mode="writing",
        task_id=req.taskId,
        content=req.text,
        score_label=feedback.get("scoreLabel"),
        feedback=feedback,
    )
    return feedback


@app.post("/api/practice/speaking/transcribe")
async def practice_speaking_transcribe(
    audio: UploadFile = File(...),
    language: LanguageCode = Form("EN"),
) -> dict[str, str]:
    audio_bytes = await audio.read()
    if not audio_bytes:
        raise HTTPException(status_code=400, detail="Пустой аудиофайл")
    suffix = Path(audio.filename or "recording.webm").suffix or ".webm"
    try:
        return transcribe_audio(audio_bytes, suffix=suffix, language=language)
    except WhisperUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.post("/api/practice/speaking/evaluate")
async def practice_speaking_evaluate(req: SpeakingEvalRequest) -> dict[str, Any]:
    try:
        feedback = await evaluate_speaking(
            language=req.language,
            question=req.question,
            transcript=req.transcript,
        )
    except AIServiceUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    save_practice_submission(
        language=req.language,
        mode="speaking",
        task_id=req.cardId,
        content=req.transcript,
        score_label=feedback.get("estimatedLevel"),
        feedback=feedback,
    )
    return feedback


@app.get("/api/errors")
def get_errors(language: LanguageCode | None = Query(default=None)) -> list[dict[str, Any]]:
    return list_errors(language)


@app.post("/api/errors")
def create_error(req: ErrorCreateRequest) -> dict[str, Any]:
    return upsert_error(req.model_dump())


@app.patch("/api/errors/{error_id}")
def patch_error(error_id: str, req: ErrorPatchRequest) -> dict[str, Any]:
    updated = update_error(error_id, req.model_dump(exclude_none=True))
    if not updated:
        raise HTTPException(status_code=404, detail="Ошибка не найдена")
    return updated


@app.delete("/api/errors/{error_id}")
def remove_error(error_id: str) -> dict[str, bool]:
    deleted = delete_error(error_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Ошибка не найдена")
    return {"deleted": True}


@app.get("/api/exams/results")
def get_exam_results(language: LanguageCode | None = Query(default=None)) -> list[dict[str, Any]]:
    return list_exam_results(language)


@app.post("/api/exams/results")
def create_exam_result(req: ExamResultCreateRequest) -> dict[str, Any]:
    return save_exam_result(req.model_dump())
