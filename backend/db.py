from __future__ import annotations

import json
import os
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "lingua_archive.db"


def get_db_path() -> Path:
    return Path(os.getenv("LINGUA_DB_PATH", str(DEFAULT_DB_PATH)))


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    db_path = get_db_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def init_db() -> None:
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS errors (
                id TEXT PRIMARY KEY,
                language TEXT NOT NULL,
                source TEXT NOT NULL,
                category TEXT NOT NULL,
                prompt TEXT,
                user_answer TEXT NOT NULL,
                correct_answer TEXT NOT NULL,
                explanation TEXT NOT NULL,
                created_at TEXT NOT NULL,
                next_review_at TEXT NOT NULL,
                interval_days INTEGER NOT NULL DEFAULT 0,
                mastered INTEGER NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS exam_results (
                id TEXT PRIMARY KEY,
                language TEXT NOT NULL,
                track_name TEXT NOT NULL,
                level TEXT NOT NULL,
                mode TEXT NOT NULL,
                score INTEGER NOT NULL,
                total INTEGER NOT NULL,
                duration_seconds INTEGER NOT NULL,
                completed_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS practice_submissions (
                id TEXT PRIMARY KEY,
                language TEXT NOT NULL,
                mode TEXT NOT NULL,
                task_id TEXT,
                content TEXT NOT NULL,
                score_label TEXT,
                feedback_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )


def _row_to_error(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": row["id"],
        "language": row["language"],
        "source": row["source"],
        "category": row["category"],
        "prompt": row["prompt"],
        "userAnswer": row["user_answer"],
        "correctAnswer": row["correct_answer"],
        "explanation": row["explanation"],
        "createdAt": row["created_at"],
        "nextReviewAt": row["next_review_at"],
        "intervalDays": row["interval_days"],
        "mastered": bool(row["mastered"]),
    }


def _row_to_exam_result(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": row["id"],
        "language": row["language"],
        "trackName": row["track_name"],
        "level": row["level"],
        "mode": row["mode"],
        "score": row["score"],
        "total": row["total"],
        "durationSeconds": row["duration_seconds"],
        "completedAt": row["completed_at"],
    }


def list_errors(language: str | None = None) -> list[dict[str, Any]]:
    with get_connection() as conn:
        if language:
            rows = conn.execute(
                "SELECT * FROM errors WHERE language = ? ORDER BY created_at DESC",
                (language,),
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM errors ORDER BY created_at DESC").fetchall()
    return [_row_to_error(row) for row in rows]


def upsert_error(payload: dict[str, Any]) -> dict[str, Any]:
    now_iso = _now_iso()
    language = payload["language"]
    correct_answer = payload["correctAnswer"].strip()
    prompt = payload.get("prompt") or ""

    with get_connection() as conn:
        existing = conn.execute(
            """
            SELECT id FROM errors
            WHERE language = ? AND lower(correct_answer) = lower(?) AND coalesce(prompt, '') = ?
            LIMIT 1
            """,
            (language, correct_answer, prompt),
        ).fetchone()

        if existing:
            error_id = existing["id"]
            conn.execute(
                """
                UPDATE errors
                SET source = ?, category = ?, user_answer = ?, explanation = ?,
                    next_review_at = ?, interval_days = 0, mastered = 0
                WHERE id = ?
                """,
                (
                    payload["source"],
                    payload["category"],
                    payload["userAnswer"],
                    payload["explanation"],
                    now_iso,
                    error_id,
                ),
            )
        else:
            error_id = payload.get("id") or f"err-{uuid.uuid4().hex[:12]}"
            conn.execute(
                """
                INSERT INTO errors (
                    id, language, source, category, prompt, user_answer,
                    correct_answer, explanation, created_at, next_review_at,
                    interval_days, mastered
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    error_id,
                    language,
                    payload["source"],
                    payload["category"],
                    prompt or None,
                    payload["userAnswer"],
                    correct_answer,
                    payload["explanation"],
                    payload.get("createdAt") or now_iso,
                    payload.get("nextReviewAt") or now_iso,
                    int(payload.get("intervalDays", 0)),
                    1 if payload.get("mastered") else 0,
                ),
            )

        row = conn.execute("SELECT * FROM errors WHERE id = ?", (error_id,)).fetchone()
        return _row_to_error(row)


def update_error(error_id: str, fields: dict[str, Any]) -> dict[str, Any] | None:
    allowed = {
        "nextReviewAt": "next_review_at",
        "intervalDays": "interval_days",
        "mastered": "mastered",
    }
    updates: list[str] = []
    values: list[Any] = []
    for key, column in allowed.items():
        if key in fields and fields[key] is not None:
            updates.append(f"{column} = ?")
            value = fields[key]
            values.append(1 if key == "mastered" and value else 0 if key == "mastered" else value)

    with get_connection() as conn:
        if updates:
            values.append(error_id)
            conn.execute(
                f"UPDATE errors SET {', '.join(updates)} WHERE id = ?",
                tuple(values),
            )
        row = conn.execute("SELECT * FROM errors WHERE id = ?", (error_id,)).fetchone()
    return _row_to_error(row) if row else None


def delete_error(error_id: str) -> bool:
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM errors WHERE id = ?", (error_id,))
        return cursor.rowcount > 0


def save_exam_result(payload: dict[str, Any]) -> dict[str, Any]:
    result_id = payload.get("id") or f"exam-{uuid.uuid4().hex[:12]}"
    completed_at = payload.get("completedAt") or _now_iso()
    with get_connection() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO exam_results (
                id, language, track_name, level, mode, score,
                total, duration_seconds, completed_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                result_id,
                payload["language"],
                payload["trackName"],
                payload["level"],
                payload["mode"],
                int(payload["score"]),
                int(payload["total"]),
                int(payload["durationSeconds"]),
                completed_at,
            ),
        )
        row = conn.execute("SELECT * FROM exam_results WHERE id = ?", (result_id,)).fetchone()
    return _row_to_exam_result(row)


def list_exam_results(language: str | None = None, limit: int = 20) -> list[dict[str, Any]]:
    with get_connection() as conn:
        if language:
            rows = conn.execute(
                "SELECT * FROM exam_results WHERE language = ? ORDER BY completed_at DESC LIMIT ?",
                (language, limit),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM exam_results ORDER BY completed_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
    return [_row_to_exam_result(row) for row in rows]


def save_practice_submission(
    language: str,
    mode: str,
    task_id: str | None,
    content: str,
    score_label: str | None,
    feedback: dict[str, Any],
) -> str:
    submission_id = f"prac-{uuid.uuid4().hex[:12]}"
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO practice_submissions (
                id, language, mode, task_id, content, score_label, feedback_json, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                submission_id,
                language,
                mode,
                task_id,
                content,
                score_label,
                json.dumps(feedback, ensure_ascii=False),
                _now_iso(),
            ),
        )
    return submission_id
