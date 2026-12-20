from collections import Counter
import json
from pathlib import Path
import sys

from vocab_data.bg import BG_VOCAB
from vocab_data.de import DE_VOCAB
from vocab_data.en import EN_VOCAB
from vocab_data.fr import FR_VOCAB

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "frontend" / "src" / "data" / "vocab"

VALID_LEVELS = {"A1", "A2", "B1", "B2", "C1"}
VALID_CATEGORIES = {
    "academic",
    "phrasal",
    "idioms",
    "linkers",
    "culture",
    "society",
    "verbs",
    "daily",
    "phrases",
    "travel",
    "work",
    "food",
}

DATASETS = {
    "en": (EN_VOCAB, 400, 500),
    "de": (DE_VOCAB, 390, 460),
    "fr": (FR_VOCAB, 300, 360),
    "bg": (BG_VOCAB, 300, 360),
}


def validate_and_build(lang: str, entries: list[tuple[str, str, str, str, str]], min_count: int, max_count: int) -> list[dict[str, str]]:
    errors: list[str] = []
    seen_terms: dict[str, int] = {}
    seen_ids: set[str] = set()
    records: list[dict[str, str]] = []

    for idx, entry in enumerate(entries, start=1):
        if len(entry) != 5:
            errors.append(f"[{lang}] Entry #{idx} has {len(entry)} fields (expected 5): {entry!r}")
            continue

        term, translation, example, level, category = (s.strip() for s in entry)
        item_id = f"{lang}-v-{idx:03d}"

        if not term or not translation or not example:
            errors.append(f"[{lang}] Empty field in #{idx}: {entry!r}")
        if level not in VALID_LEVELS:
            errors.append(f"[{lang}] Invalid level '{level}' in '{term}'")
        if category not in VALID_CATEGORIES:
            errors.append(f"[{lang}] Invalid category '{category}' in '{term}'")

        norm_term = term.lower()
        if norm_term in seen_terms:
            errors.append(f"[{lang}] Duplicate term '{term}' at #{idx} (first seen at #{seen_terms[norm_term]})")
        else:
            seen_terms[norm_term] = idx

        if item_id in seen_ids:
            errors.append(f"[{lang}] Duplicate id '{item_id}'")
        seen_ids.add(item_id)

        records.append(
            {
                "id": item_id,
                "term": term,
                "translation": translation,
                "example": example,
                "level": level,
                "category": category,
            }
        )

    if len(records) < min_count or len(records) > max_count:
        errors.append(
            f"[{lang}] Count {len(records)} outside target range [{min_count}, {max_count}]"
        )

    if errors:
        print(f"VALIDATION FAILED for {lang.upper()}:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        sys.exit(1)

    return records


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for lang, (entries, min_count, max_count) in DATASETS.items():
        records = validate_and_build(lang, entries, min_count, max_count)
        out_path = OUT_DIR / f"{lang}.json"
        out_path.write_text(
            json.dumps(records, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        levels = Counter(r["level"] for r in records)
        cats = Counter(r["category"] for r in records)
        print(
            f"{lang.upper()}: {len(records)} unique entries -> {out_path.relative_to(ROOT)} "
            f"| levels={dict(sorted(levels.items()))} | categories={dict(sorted(cats.items()))}"
        )


if __name__ == "__main__":
    main()
