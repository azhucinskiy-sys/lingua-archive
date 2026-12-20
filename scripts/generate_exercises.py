#!/usr/bin/env python3
"""Generate 2350 unique, exam-grade exercises (EN B1-C1, DE A2-B2+, FR A1-C1, BG A1-B2).

Outputs:
  - frontend/src/data/exams/en.json (700)
  - frontend/src/data/exams/de.json (700)
  - frontend/src/data/exams/fr.json (700)
  - frontend/src/data/exams/bg.json (250)
"""

from __future__ import annotations

import json
import random
import re
from collections import Counter
from pathlib import Path
from typing import Any

from ext_de import build_de_extra
from ext_en import build_en_extra

ROOT_DIR = Path(__file__).resolve().parent.parent
EXAMS_DIR = ROOT_DIR / "frontend" / "src" / "data" / "exams"


def _norm_token(word: str) -> str:
    return re.sub(r"\s+", " ", word.strip().lower())


def _sample_distractors(pool: list[str], target: str, rng: random.Random, k: int = 3) -> list[str]:
    candidates = [w for w in dict.fromkeys(pool) if _norm_token(w) != _norm_token(target)]
    if len(candidates) < k:
        raise ValueError(f"Not enough distractors for {target!r}: {len(candidates)} < {k}")
    picked = rng.sample(candidates, k)
    options = picked + [target]
    rng.shuffle(options)
    return options


def _make_mc(
    qid: str,
    lang: str,
    tracks: list[str],
    level: str,
    category: str,
    prompt: str,
    sentence: str | None,
    options: list[str],
    correct: str,
    hint: str,
    explanation: str,
) -> dict[str, Any]:
    item: dict[str, Any] = {
        "id": qid,
        "language": lang,
        "trackIds": tracks,
        "level": level,
        "category": category,
        "type": "multiple-choice",
        "prompt": prompt,
        "options": options,
        "correctAnswer": correct,
        "hint": hint,
        "explanation": explanation,
    }
    if sentence is not None:
        item["sentence"] = sentence
    return item


def _make_fill(
    qid: str,
    lang: str,
    tracks: list[str],
    level: str,
    category: str,
    prompt: str,
    sentence: str,
    correct: str,
    hint: str,
    explanation: str,
    accepted: list[str] | None = None,
) -> dict[str, Any]:
    item: dict[str, Any] = {
        "id": qid,
        "language": lang,
        "trackIds": tracks,
        "level": level,
        "category": category,
        "type": "fill-blank",
        "prompt": prompt,
        "sentence": sentence,
        "correctAnswer": correct,
        "hint": hint,
        "explanation": explanation,
    }
    if accepted:
        item["acceptedAnswers"] = accepted
    return item


def _make_err(
    qid: str,
    lang: str,
    tracks: list[str],
    level: str,
    category: str,
    prompt: str,
    sentence: str,
    correct: str,
    accepted: list[str],
    hint: str,
    explanation: str,
) -> dict[str, Any]:
    return {
        "id": qid,
        "language": lang,
        "trackIds": tracks,
        "level": level,
        "category": category,
        "type": "error-correction",
        "prompt": prompt,
        "sentence": sentence,
        "correctAnswer": correct,
        "acceptedAnswers": accepted,
        "hint": hint,
        "explanation": explanation,
    }


def _make_order(
    qid: str,
    lang: str,
    tracks: list[str],
    level: str,
    category: str,
    prompt: str,
    tokens: list[str],
    correct: str,
    hint: str,
    explanation: str,
    rng: random.Random,
) -> dict[str, Any]:
    shuffled = list(tokens)
    for _ in range(10):
        rng.shuffle(shuffled)
        if " ".join(shuffled) != correct:
            break
    return {
        "id": qid,
        "language": lang,
        "trackIds": tracks,
        "level": level,
        "category": category,
        "type": "word-order",
        "prompt": prompt,
        "tokens": shuffled,
        "correctAnswer": correct,
        "hint": hint,
        "explanation": explanation,
    }


def _make_tr(
    qid: str,
    lang: str,
    tracks: list[str],
    level: str,
    category: str,
    prompt: str,
    sentence: str,
    correct: str,
    hint: str,
    explanation: str,
    options: list[str] | None = None,
    accepted: list[str] | None = None,
) -> dict[str, Any]:
    item: dict[str, Any] = {
        "id": qid,
        "language": lang,
        "trackIds": tracks,
        "level": level,
        "category": category,
        "type": "translation",
        "prompt": prompt,
        "sentence": sentence,
        "correctAnswer": correct,
        "hint": hint,
        "explanation": explanation,
    }
    if options:
        item["options"] = options
    if accepted:
        item["acceptedAnswers"] = accepted
    return item


# ---------------------------------------------------------------------------
# ENGLISH (250 tasks: B2-C1 / IELTS 7.5+)
# ---------------------------------------------------------------------------

def build_en(rng: random.Random) -> dict[str, Any]:
    tracks = [
        {"id": "ielts", "name": "IELTS Academic 7.5+", "subtitle": "Band 7.5+ · Grammar, Lexis & Cohesion", "levels": ["B2", "C1"]},
        {"id": "cambridge", "name": "Cambridge B2 / C1", "subtitle": "Use of English · Precision", "levels": ["B2", "C1"]},
        {"id": "general", "name": "General B1–C1", "subtitle": "Tenses, Collocations & Translation", "levels": ["B1", "B2", "C1"]},
    ]
    q: list[dict[str, Any]] = []
    idx = 0

    def next_id() -> str:
        nonlocal idx
        idx += 1
        return f"en-q{idx:03d}"

    # 1. Academic C1 Vocabulary (45 MCQs)
    vocab_items = [
        ("The new emissions policy aims to ___ the environmental impact of long-haul aviation.", "mitigate", "C1", "смягчать, ослаблять последствия", ["aggravate", "fabricate", "prolong"]),
        ("Unregulated urban sprawl can ___ existing housing shortages across major capitals.", "exacerbate", "C1", "усугублять проблему", ["alleviate", "consolidate", "reconcile"]),
        ("Smartphones have become so ___ that few workplaces operate without instant messaging.", "ubiquitous", "C1", "вездесущий, повсеместный", ["obsolete", "scarce", "erratic"]),
        ("The central bank responded to the ___ surge in energy prices with emergency rate hikes.", "unprecedented", "C1", "беспрецедентный", ["trivial", "redundant", "lenient"]),
        ("Solar microgrids offer a financially ___ alternative for remote island communities.", "viable", "B2", "жизнеспособный, реализуемый", ["futile", "arbitrary", "dormant"]),
        ("Analysts highlighted a stark ___ in funding between urban and rural hospitals.", "disparity", "C1", "неравенство, расхождение", ["consensus", "surplus", "precedent"]),
        ("Targeted subsidies helped ___ the financial strain on low-income households.", "alleviate", "C1", "облегчать (нагрузку, боль)", ["trigger", "intensify", "neglect"]),
        ("Stricter zoning laws were introduced to ___ speculative property purchases.", "curb", "C1", "сдерживать, ограничивать", ["foster", "amplify", "endorse"]),
        ("Excessive screen exposure late at night is ___ to adolescent sleep quality.", "detrimental", "C1", "вредный, пагубный", ["conducive", "beneficial", "negligible"]),
        ("Pharmaceutical companies must satisfy ___ safety protocols before releasing vaccines.", "stringent", "C1", "строгий, жесткий", ["vague", "lax", "arbitrary"]),
        ("Statistical literacy has become ___ for evaluating modern journalism.", "indispensable", "C1", "незаменимый", ["optional", "marginal", "fragile"]),
        ("Independent lab trials failed to ___ the startup's claims about battery longevity.", "corroborate", "C1", "подтверждать (фактами)", ["undermine", "conceal", "distort"]),
        ("Frequent policy reversals ___ investor confidence in long-term infrastructure projects.", "undermine", "C1", "подрывать (доверие, позиции)", ["bolster", "validate", "streamline"]),
        ("Diversified supply chains proved remarkably ___ during the global shipping crisis.", "resilient", "B2", "устойчивый к потрясениям", ["volatile", "brittle", "biased"]),
        ("Rather than chasing perfection, the committee adopted a ___ compromise.", "pragmatic", "B2", "прагматичный, практичный", ["reckless", "utopian", "ambiguous"]),
        ("Misleading headlines tend to ___ faster than verified corrections on social platforms.", "proliferate", "C1", "быстро распространяться", ["diminish", "subside", "withdraw"]),
        ("Open-plan offices are rarely ___ to sustained analytical concentration.", "conducive", "C1", "способствующий чему-либо", ["hostile", "averse", "immune"]),
        ("Lawmakers underestimated the long-term economic ___ of abrupt tariff changes.", "ramifications", "C1", "последствия, разветвленные эффекты", ["incentives", "amenities", "anomalies"]),
        ("Tax rebates are designed to ___ homeowners to install heat pumps.", "incentivize", "C1", "стимулировать", ["deter", "penalize", "obstruct"]),
        ("Auditors will ___ every procurement contract signed during the previous quarter.", "scrutinize", "C1", "тщательно изучать, проверять", ["overlook", "postpone", "skim"]),
        ("After two years of pilot testing, the program yielded ___ reductions in waste.", "tangible", "C1", "ощутимый, реальный", ["abstract", "illusory", "tentative"]),
        ("It is ___ that coastal cities reinforce flood defenses before the next storm season.", "imperative", "C1", "крайне необходимо, обязательно", ["trivial", "accidental", "spontaneous"]),
        ("Burnout is particularly ___ among junior doctors working rotating night shifts.", "prevalent", "C1", "распространенный", ["obscure", "isolated", "extinct"]),
        ("Public broadcasters help ___ reliable health guidance during emergencies.", "disseminate", "C1", "распространять информацию", ["suppress", "monopolize", "confiscate"]),
        ("The economist proposed a ___ explanation for the sudden drop in retail turnover.", "plausible", "B2", "правдоподобный", ["implausible", "absurd", "static"]),
        ("Cryptocurrency valuations remain notoriously ___ compared with government bonds.", "volatile", "C1", "нестабильный, волатильный", ["predictable", "rigid", "uniform"]),
        ("The ministry will ___ an extra billion euros to railway modernization.", "allocate", "B2", "распределять, выделять ресурсы", ["withhold", "squander", "revoke"]),
        ("Bureaucratic delays continue to ___ the rollout of rural broadband networks.", "hamper", "C1", "препятствовать, тормозить", ["accelerate", "facilitate", "streamline"]),
        ("Strong export demand helped ___ the manufacturing sector throughout the downturn.", "bolster", "C1", "укреплять, поддерживать", ["erode", "cripple", "stifle"]),
        ("Companies purchase carbon credits to ___ emissions they cannot yet eliminate.", "offset", "C1", "компенсировать, уравновешивать", ["inflate", "replicate", "accumulate"]),
        ("The sudden resignation of the CFO could ___ a sharp sell-off in shares.", "precipitate", "C1", "спровоцировать, ускорить падение", ["avert", "postpone", "neutralize"]),
        ("Public investment in university labs often helps ___ private-sector innovation.", "catalyze", "C1", "служить катализатором", ["impede", "suspend", "curtail"]),
        ("Without regular maintenance, aging water pipes rapidly ___ underground.", "deteriorate", "B2", "ухудшаться, разрушаться", ["flourish", "stabilize", "recover"]),
        ("Seasonal tourism causes coastal employment rates to ___ dramatically.", "fluctuate", "B2", "колебаться, меняться", ["plateau", "persist", "stagnate"]),
        ("Mediators struggled to ___ the competing demands of unions and management.", "reconcile", "C1", "примирять, согласовывать", ["polarize", "provoke", "abandon"]),
        ("Historians require primary archival evidence to ___ such sweeping claims.", "substantiate", "C1", "обосновывать, доказывать", ["fabricate", "speculate", "bypass"]),
        ("Better public transit would ___ chronic congestion in historic city centers.", "ameliorate", "C1", "улучшать, смягчать ситуацию", ["compound", "worsen", "entrench"]),
        ("Software developers can ___ introduce security flaws when rushing deployments.", "inadvertently", "C1", "непреднамеренно", ["deliberately", "legitimately", "chronically"]),
        ("The panel presented a ___ argument for extending paid parental leave.", "compelling", "C1", "убедительный", ["flimsy", "redundant", "dubious"]),
        ("Critics dismissed the selection criteria as opaque and completely ___.", "arbitrary", "C1", "произвольный, необоснованный", ["coherent", "equitable", "systematic"]),
        ("Rapid automation has rendered several manual clerical tasks largely ___.", "obsolete", "C1", "устаревший", ["pivotal", "versatile", "lucrative"]),
        ("High tuition fees risk further ___ students from disadvantaged backgrounds.", "marginalizing", "C1", "оттеснять на периферию", ["empowering", "subsidizing", "integrating"]),
        ("Hydroelectric power remains the ___ source of electricity in Norway.", "predominant", "B2", "преобладающий", ["residual", "negligible", "transient"]),
        ("Wage growth began to ___ even as corporate profit margins hit record highs.", "stagnate", "C1", "застаиваться, стоять на месте", ["surge", "diversify", "escalate"]),
        ("Several startups tried to ___ the subscription model pioneered by major publishers.", "emulate", "C1", "подражать, перенимать модель", ["boycott", "dismantle", "refute"]),
    ]
    for sent, target, level, ru_gloss, distractors in vocab_items:
        opts = distractors + [target]
        rng.shuffle(opts)
        q.append(_make_mc(
            next_id(), "EN", ["ielts", "cambridge", "general"], level, "Vocabulary",
            "Выберите наиболее точное академическое слово по контексту:",
            sent, opts, target,
            f"Нужно слово со значением «{ru_gloss}».",
            f"Верно: «{target}» — {ru_gloss}.",
        ))

    # 2. Academic Collocations (25 items: 15 fill-blank + 10 MCQ)
    colloc_fill = [
        ("The board decided to ___ an end to the unproductive merger talks.", "put", "put an end to", "«положить конец»"),
        ("Remote diagnostics can ___ a pivotal role in reducing hospital waiting times.", "play", "play a pivotal role", "«играть ключевую роль»"),
        ("Researchers must ___ into account seasonal variations when modeling demand.", "take", "take into account", "«принимать во внимание»"),
        ("Overcrowding puts immense ___ on municipal waste management systems.", "strain", "put strain on", "«создавать нагрузку на»"),
        ("The new directive will ___ effect at the beginning of the fiscal year.", "take", "take effect", "«вступить в силу»"),
        ("Journalists were asked to ___ light on how public funds were distributed.", "shed", "shed light on", "«пролить свет на»"),
        ("The committee failed to ___ a consensus before the midnight deadline.", "reach", "reach a consensus", "«достичь консенсуса»"),
        ("Rapid inflation tends to ___ away at household purchasing power.", "eat", "eat away at", "«постепенно разъедать / сокращать»"),
        ("The policy aims to ___ the gap between vocational training and employer needs.", "bridge", "bridge the gap", "«сократить разрыв»"),
        ("Economists warn that tariffs could ___ rise to retaliatory trade barriers.", "give", "give rise to", "«породить, вызвать»"),
        ("Candidates should ___ emphasis on measurable outcomes in their cover letters.", "place", "place emphasis on", "«делать акцент на»"),
        ("The audit team managed to ___ a blind eye to minor clerical errors — wait, they did NOT turn a ___ eye.", "blind", "turn a blind eye", "«закрывать глаза на»"),
        ("Her report managed to ___ the foundations of the company's pricing strategy.", "shake", "shake the foundations", "«пошатнуть основы»"),
        ("Both nations agreed to ___ diplomatic ties after a decade of tension.", "restore", "restore diplomatic ties", "«восстановить отношения»"),
        ("Investing early in language skills can ___ dividends throughout one's career.", "pay", "pay dividends", "«приносить плоды / дивиденды»"),
    ]
    # Replace item 12 with a cleaner natural sentence
    colloc_fill[11] = ("Regulators were criticized for turning a ___ eye to repeated safety violations.", "blind", "turn a blind eye", "«закрывать глаза на»")
    for sent, ans, coll, ru in colloc_fill:
        q.append(_make_fill(
            next_id(), "EN", ["ielts", "cambridge"], "C1", "Vocabulary · Collocations",
            "Впишите слово, завершающее устойчивое академическое словосочетание:",
            sent, ans,
            f"Устойчивое выражение со значением {ru}.",
            f"Правильная коллокация: «{coll}» ({ru}).",
        ))

    colloc_mc = [
        ("The findings ___ serious doubts on the validity of the earlier survey.", "cast", ["throw", "drop", "push"], "cast doubts on — посеять сомнения"),
        ("Managers must strike a ___ balance between autonomy and accountability.", "delicate", ["soft", "thin", "mild"], "a delicate balance — хрупкий баланс"),
        ("The sudden ban sparked a ___ debate across academic departments.", "heated", ["warm", "boiling", "burned"], "a heated debate — жаркая дискуссия"),
        ("The agency issued a ___ warning against traveling during the typhoon.", "stark", ["blank", "clean", "mild"], "a stark warning — резкое предупреждение"),
        ("Long-term exposure poses a ___ threat to coastal biodiversity.", "grave", ["heavy", "tall", "wide"], "a grave threat — серьезная угроза"),
        ("The merger is expected to yield ___ savings over three years.", "substantial", ["spacious", "tall", "thick"], "substantial savings — значительная экономия"),
        ("The author draws a sharp ___ between correlation and causation.", "distinction", ["gap", "crack", "border"], "draw a sharp distinction — провести четкое различие"),
        ("The policy achieved only ___ success in curbing youth unemployment.", "marginal", ["shallow", "narrow", "slim"], "marginal success — незначительный успех"),
        ("She holds a ___ view that regulation stifles early-stage innovation.", "firm", ["hard", "dense", "stiff"], "hold a firm view — придерживаться твердого мнения"),
        ("The report highlights the ___ need for affordable childcare options.", "pressing", ["pushing", "crowding", "squeezing"], "a pressing need — острая необходимость"),
    ]
    for sent, correct, dist, note in colloc_mc:
        opts = dist + [correct]
        rng.shuffle(opts)
        q.append(_make_mc(
            next_id(), "EN", ["ielts", "cambridge", "general"], "C1", "Vocabulary · Collocations",
            "Выберите слово, образующее естественную коллокацию:",
            sent, opts, correct,
            "Подберите академическую связку уровня IELTS 7.5+.",
            f"Верно: {note}.",
        ))

    # 3. Dependent Prepositions (30 fill-blank)
    dep_preps = [
        ("New contractors must comply ___ all data-protection regulations.", "with", "comply with — соблюдать"),
        ("Historians attribute the rapid expansion ___ favorable trade routes.", "to", "attribute A to B — приписывать A причине B"),
        ("Older infrastructure is particularly susceptible ___ extreme weather.", "to", "susceptible to — подверженный"),
        ("A quiet library is far more conducive ___ deep reading than a cafe.", "to", "conducive to — способствующий"),
        ("Witnesses were asked to refrain ___ commenting on the ongoing trial.", "from", "refrain from — воздерживаться от"),
        ("Most contemporary plastics derive ___ refined petroleum products.", "from", "derive from — происходить из"),
        ("Months of negotiation finally culminated ___ a binding trade treaty.", "in", "culminate in — завершиться (чем)"),
        ("The institute plans to embark ___ a five-year longitudinal study.", "on", "embark on — приступить к"),
        ("Critics argue that the subsidy relies too heavily ___ short-term metrics.", "on", "rely on — полагаться на"),
        ("Access to clean water should never be contingent ___ household income.", "on", "contingent on — зависящий от"),
        ("Economists differ sharply ___ the root causes of housing inflation.", "on", "differ on — расходиться во мнении о"),
        ("The legislation aims to shield whistleblowers ___ unfair dismissal.", "from", "shield from — защищать от"),
        ("Their marketing strategy hinges ___ customer referrals and trust.", "on", "hinge on — зависеть целиком от"),
        ("The final clause is compatible ___ international maritime law.", "with", "compatible with — совместимый с"),
        ("Investors remain wary ___ overly optimistic revenue forecasts.", "of", "wary of — настороженный по отношению к"),
        ("The agency is accountable ___ parliament for every budget overrun.", "to", "accountable to — подотчетный (кому)"),
        ("Her speech resonated ___ younger voters disillusioned by politics.", "with", "resonate with — находить отклик у"),
        ("Some rural clinics are deprived ___ reliable diagnostic equipment.", "of", "deprived of — лишенный"),
        ("The team is adept ___ translating dense data into clear visuals.", "at", "adept at — искусный в"),
        ("The proposal is fraught ___ legal and logistical complications.", "with", "fraught with — чреватый, полный"),
        ("Several cities are committed ___ achieving net-zero transit by 2040.", "to", "committed to + V-ing — приверженный"),
        ("The report warns against becoming complacent ___ cybersecurity risks.", "about", "complacent about — самоуспокоенный насчет"),
        ("Their conclusions are inconsistent ___ the official census figures.", "with", "inconsistent with — противоречащий"),
        ("Residents objected ___ the construction of a freight depot nearby.", "to", "object to + N/V-ing — возражать против"),
        ("Few scholars are exempt ___ occasional confirmation bias.", "from", "exempt from — освобожденный от"),
        ("The CEO apologized for presiding ___ a turbulent restructuring.", "over", "preside over — руководить / возглавлять"),
        ("High interest rates tend to deter buyers ___ taking out mortgages.", "from", "deter from — удерживать / отпугивать от"),
        ("Strict oversight ensures the charity adheres ___ ethical standards.", "to", "adhere to — придерживаться"),
        ("Many startups succumb ___ cash-flow pressure within two years.", "to", "succumb to — поддаться, пасть жертвой"),
        ("The seminar equipped students ___ practical research methods.", "with", "equip with — оснащать / вооружать"),
    ]
    for sent, ans, note in dep_preps:
        q.append(_make_fill(
            next_id(), "EN", ["cambridge", "ielts", "general"], "B2", "Grammar · Prepositions",
            "Вставьте правильный зависимый предлог:",
            sent, ans,
            "Вспомните фиксированное управление слова.",
            f"Верно: {note}.",
        ))

    # 4. B2-C1 Grammar MCQs (40 items)
    grammar_mc = [
        ("Had the warning arrived earlier, residents ___ the coastal zone in time.", "would have evacuated", ["would evacuate", "evacuated", "had evacuated"], "C1", "Conditionals", "Инвертированный Type 3: Had + S + V3 → would have + V3."),
        ("Were the minister to resign today, an interim cabinet ___ immediately.", "would be appointed", ["will be appointed", "was appointed", "had been appointed"], "C1", "Conditionals", "Инвертированный Type 2: Were + S + to V → would + V."),
        ("If she hadn't studied economics, she ___ as a senior analyst now.", "wouldn't be working", ["wouldn't have worked", "won't work", "hadn't worked"], "C1", "Conditionals", "Смешанное условие (прошлое → настоящее): wouldn't be working."),
        ("Rarely ___ such remarkable consensus across competing parties.", "have we witnessed", ["we have witnessed", "we witnessed", "had witnessed we"], "C1", "Syntax · Inversion", "Отрицательное наречие Rarely в начале требует инверсии have we witnessed."),
        ("Little ___ that the draft memo would leak within an hour.", "did the director realize", ["the director realized", "realized the director", "the director had realized"], "C1", "Syntax · Inversion", "Little в начале предложения запускает инверсию: did + S + V1."),
        ("Only after the audit finished ___ the scale of the deficit.", "did the board grasp", ["the board grasped", "the board did grasp", "grasped the board"], "C1", "Syntax · Inversion", "После Only after ... нужна инверсия в главном предложении."),
        ("No sooner had the server restarted ___ traffic spiked again.", "than", ["when", "then", "that"], "C1", "Syntax · Inversion", "Устойчивая пара: No sooner ... than ..."),
        ("Scarcely had he begun his presentation ___ the projector failed.", "when", ["than", "while", "as"], "C1", "Syntax · Inversion", "Устойчивая пара: Scarcely / Hardly ... when ..."),
        ("The tribunal recommended that the contract ___ suspended pending review.", "be", ["is", "was", "would be"], "C1", "Grammar · Subjunctive", "Mandative subjunctive после recommend that: базовая форма be."),
        ("It is vital that every applicant ___ proof of residency.", "submit", ["submits", "submitted", "will submit"], "C1", "Grammar · Subjunctive", "После It is vital that употребляется инфинитив без to (submit)."),
        ("___ thoroughly revised, the manuscript still contained two citation errors.", "Although", ["Despite", "In spite of", "Because of"], "B2", "Grammar · Connectors", "Although работает перед сокращенным причастным оборотом (Although revised)."),
        ("___ the steep upfront cost, geothermal heating reduces bills long term.", "Despite", ["Although", "Even though", "Whereas"], "B2", "Grammar · Connectors", "Перед именной группой (the steep upfront cost) нужен предлог Despite."),
        ("She took detailed notes ___ miss any technical specification.", "so as not to", ["in order that not", "for not to", "so that not"], "B2", "Grammar · Purpose", "Отрицательная цель с инфинитивом: so as not to + V1."),
        ("It was the chief engineer ___ spotted the anomaly during testing.", "who", ["which", "whom", "whose"], "B2", "Syntax · Cleft", "Cleft sentence для одушевленного подлежащего: It was X who..."),
        ("What the proposal lacks ___ a realistic implementation timeline.", "is", ["are", "were", "have"], "C1", "Syntax · Cleft", "Wh-cleft (What + clause) согласуется с глаголом в ед. числе (is)."),
        ("___ in 1998, the archive now holds over two million scanned letters.", "Founded", ["Founding", "Having founded", "To found"], "C1", "Grammar · Participles", "Страдательное причастие Founded (= which was founded)."),
        ("___ finished the pilot, the team published its preliminary findings.", "Having", ["Being", "Had", "To have"], "C1", "Grammar · Participles", "Перфектное причастие Having finished подчеркивает предшествование."),
        ("The policy is widely believed ___ inflation over the past year.", "to have eased", ["to ease", "having eased", "eased"], "C1", "Grammar · Passive Reporting", "Пассивный оборот о прошлом: is believed to have + V3."),
        ("He is thought ___ in Zurich when the patent was filed.", "to have been living", ["to live", "living", "have lived"], "C1", "Grammar · Passive Reporting", "Процесс в прошлом после is thought: to have been V-ing."),
        ("You ___ left the confidential folder on the train — it's right here in my bag.", "can't have", ["mustn't have", "shouldn't have", "needn't have"], "B2", "Modals", "Отрицательное предположение о прошлом: can't have + V3."),
        ("She ___ forgotten the deadline; her report arrived ten minutes ago.", "couldn't have", ["mustn't have", "ought to have", "would have"], "B2", "Modals", "Невозможность события в прошлом: couldn't have + V3."),
        ("We ___ booked a taxi; the metro was running every three minutes.", "needn't have", ["mustn't have", "couldn't have", "had better not"], "C1", "Modals", "needn't have + V3 — действие совершили, но оно оказалось ненужным."),
        ("I wish the city council ___ more cycle lanes last year.", "had built", ["built", "would build", "has built"], "B2", "Grammar · Wish", "Сожаление о прошлом после I wish: Past Perfect (had built)."),
        ("It's high time the company ___ its outdated onboarding process.", "updated", ["updates", "has updated", "will update"], "C1", "Grammar · Unreal Past", "После It's high time всегда используется Past Simple (updated)."),
        ("I'd rather you ___ the budget figures before Friday's meeting.", "didn't share", ["don't share", "won't share", "haven't shared"], "C1", "Grammar · Unreal Past", "I'd rather + другое лицо требует Past Simple (didn't share)."),
        ("The harder the negotiations became, ___ flexible both sides grew.", "the more", ["more", "most", "the most"], "B2", "Grammar · Comparatives", "Двойной сравнительный оборот: The + comp., the + comp."),
        ("Electric ferries are ___ as noisy as diesel vessels.", "nowhere near", ["much less", "far not", "almost not"], "C1", "Grammar · Comparatives", "Усиление сравнения перед as...as: nowhere near as noisy as."),
        ("He denied ___ any confidential client records to third parties.", "leaking", ["to leak", "leak", "to have leak"], "B2", "Grammar · Gerund/Infinitive", "После deny всегда используется герундий (V-ing)."),
        ("The firm was reluctant ___ additional staff until demand stabilized.", "to recruit", ["recruiting", "recruit", "in recruiting"], "B2", "Grammar · Gerund/Infinitive", "После reluctant ставится to-infinitive."),
        ("Residents are strongly opposed to ___ the park into a parking lot.", "turning", ["turn", "to turn", "turned"], "B2", "Grammar · Gerund/Infinitive", "В opposed to «to» — предлог, поэтому далее нужен герундий (turning)."),
        ("She looked forward to ___ her thesis findings in Vienna.", "presenting", ["present", "be presented", "have present"], "B2", "Grammar · Gerund/Infinitive", "look forward to + V-ing."),
        ("The committee interviewed five candidates, none of ___ had prior export experience.", "whom", ["who", "which", "whose"], "C1", "Grammar · Relative Clauses", "После предлога of для людей обязательно используется whom."),
        ("We visited a research hub ___ patents power three renewable grids.", "whose", ["which", "where", "whom"], "B2", "Grammar · Relative Clauses", "Притяжательная связь (patents belonging to the hub) требует whose."),
        ("By December, the engineers ___ the bridge inspection for six months.", "will have been conducting", ["will conduct", "are conducting", "have conducted"], "C1", "Tenses", "Future Perfect Continuous: длительность к моменту в будущем."),
        ("The fewer assumptions a model relies on, the ___ it is to audit.", "easier", ["easy", "more easy", "easiest"], "B2", "Grammar · Comparatives", "The fewer..., the easier... (короткое прилагательное + -er)."),
        ("___ you need clarification, please contact the admissions office.", "Should", ["Would", "Could", "Might"], "C1", "Conditionals", "Официальный Type 1 с инверсией: Should you need = If you should need."),
        ("He spoke with such clarity ___ even non-specialists followed the lecture.", "that", ["which", "so", "as"], "B2", "Grammar · Result", "Устойчивая конструкция результата: such + noun + that."),
        ("Not until the votes were recounted ___ the error uncovered.", "was", ["were", "it was", "had"], "C1", "Syntax · Inversion", "Not until в начале предложения вызывает инверсию (was the error uncovered)."),
        ("All things ___, the rollout exceeded our initial adoption targets.", "considered", ["considering", "consider", "to consider"], "C1", "Grammar · Idiomatic", "Устойчивая абсолютная конструкция: All things considered."),
        ("___ I known the flight would divert, I'd have booked the train.", "Had", ["If", "Were", "Should"], "C1", "Conditionals", "Инверсия Type 3 без if: Had I known..."),
    ]
    for sent, correct, dist, level, cat, expl in grammar_mc:
        opts = dist + [correct]
        rng.shuffle(opts)
        q.append(_make_mc(
            next_id(), "EN", ["ielts", "cambridge", "general"], level, cat,
            "Выберите грамматически точный вариант (B2–C1):",
            sent, opts, correct,
            "Обратите внимание на структуру предложения и формальный регистр.",
            expl,
        ))

    # 5. Translation RU -> EN (55 items: 35 MC + 20 written)
    tr_mc = [
        ("Тем не менее (формальный союз в начале предложения)", "Nevertheless", ["However else", "Despite of", "Regardless"], "C1", "Наречие-связка контраста уровня C1."),
        ("Ввиду / вследствие того, что (формально)", "Given that", ["As long that", "Despite that", "Seeing for"], "B2", "Given that + clause означает «учитывая, что»."),
        ("С другой стороны (для сопоставления фактов)", "On the other hand", ["From another hand", "On another side", "In other hand"], "B2", "Только предлог on + the other hand."),
        ("Не говоря уже о том, что...", "Not to mention the fact that", ["Not talking about that", "Without saying the fact", "Except mentioning that"], "C1", "Устойчивая связка для добавления аргумента."),
        ("В той мере, в какой...", "To the extent that", ["In such degree as", "By the level that", "At the scale of"], "C1", "Точный академический эквивалент для IELTS."),
        ("При условии, что...", "Provided that", ["Providing of", "Conditioned if", "Supposed of"], "B2", "Provided that = if and only if."),
        ("Вне зависимости от...", "Regardless of", ["Irregardless from", "Regardless on", "Without regard to of"], "B2", "Всегда regardless of (не irregardless)."),
        ("Дойти до сути проблемы", "Get to the heart of the matter", ["Come to the center of issue", "Touch the core point of", "Find the bottom of task"], "C1", "Идиоматичное выражение для эссе/устной части."),
        ("Значительно перевешивать недостатки", "Far outweigh the drawbacks", ["Strongly overpass the minuses", "Much overweigh disadvantages", "Largely win the drawbacks"], "C1", "Ключевая IELTS-фраза: far outweigh the drawbacks."),
        ("В обозримом будущем", "In the foreseeable future", ["In the visible tomorrow", "For the nearest seeing", "At the predicted time"], "B2", "Устойчивая академическая коллокация."),
        ("Пролить свет на проблему", "Shed light on the issue", ["Drop light over the issue", "Throw lamp on problem", "Bring sun to the topic"], "C1", "Shed light on — стандартная метафора в академических текстах."),
        ("Выдержать испытание временем", "Stand the test of time", ["Keep the exam of years", "Stay the check of time", "Pass the race of age"], "C1", "Идиома stand the test of time."),
        ("С другой точки зрения / напротив", "Conversely", ["Opposite side", "In contrary of", "Backwardly"], "C1", "Conversely вводит прямо противоположное утверждение."),
        ("В результате (формальная связка)", "Consequently", ["As consequence of", "By the result", "In result"], "B2", "Consequently — маркер следствия уровня B2–C1."),
        ("Более того (в академическом эссе)", "Furthermore", ["Beside that", "More than that of", "In addition of"], "B2", "Furthermore вводит дополнительный весомый аргумент."),
        ("Хотя и / несмотря на тот факт, что", "Albeit", ["Althrough", "Despiting", "Though of"], "C1", "Albeit = although (перед прилагательным или фразой)."),
        ("Создавать прецедент", "Set a precedent", ["Put a precedent", "Build an example rule", "Make a prior case"], "C1", "Устойчивый глагол — set (a precedent)."),
        ("Недостаточно просто сказать, что...", "Suffice it to say that", ["Enough to tell that", "It suffices telling that", "Simple saying that"], "C1", "Формальный оборот suffice it to say."),
        ("Вызывать бурные споры", "Spark intense debate", ["Light hot arguments", "Shoot big discussion", "Burn loud debates"], "C1", "Spark intense debate — естественная коллокация."),
        ("Сократить разрыв между...", "Bridge the gap between", ["Shorten the hole between", "Close the wall between", "Cut the distance among"], "C1", "Метафора bridge the gap."),
        ("Двоякая проблема / палка о двух концах", "A double-edged sword", ["A two-sided knife blade", "A twin-sharp weapon", "A double-cut stick"], "C1", "Точная идиома: a double-edged sword."),
        ("Неизбежно приводить к", "Inevitably lead to", ["Unavoidably bring for", "Surely result with", "Necessarily guide to"], "B2", "lead to — правильное управление."),
        ("Нехватка квалифицированных кадров", "A shortage of skilled labor", ["A lackness of trained workers", "Few amount of expert staff", "Shortness in skilled people"], "C1", "shortage of + неисчисляемое сущ."),
        ("Решительные меры", "Decisive measures", ["Determined steps of law", "Strong deciding ways", "Firm choices"], "B2", "Коллокация decisive / stringent measures."),
        ("Укреплять общественное доверие", "Bolster public trust", ["Thicken social faith", "Rise public belief", "Enlarge citizen trust"], "C1", "bolster + trust / confidence / economy."),
        ("Сдержать рост инфляции", "Curb rising inflation", ["Brake growing prices", "Slow up the inflation", "Hold back high costs"], "C1", "curb inflation — экономический стандарт."),
        ("Оказывать пагубное влияние на", "Have a detrimental effect on", ["Make a bad impact in", "Give harmful effect to", "Do detrimental influence over"], "C1", "have a detrimental effect ON."),
        ("Выделиться среди конкурентов", "Stand out from the crowd", ["Stay up from others", "Rise over the line", "Keep out of the group"], "B2", "Устойчивый фразовый глагол stand out."),
        ("Подрывать авторитет", "Undermine credibility", ["Dig under authority", "Break down belief", "Cut below trust"], "C1", "undermine credibility / authority."),
        ("В первую очередь / прежде всего", "First and foremost", ["First and biggest", "Mostly and first", "Prime and foremost"], "C1", "Частая риторическая связка C1."),
        ("По сути / фактически", "Effectively", ["On the practice", "By the effect", "Factually speaking of"], "C1", "Effectively = in effect, virtually."),
        ("Недооценивать масштаб проблемы", "Underestimate the scale of the issue", ["Undervalue the size in problem", "Lower-count the issue scale", "Miss the weight of matter"], "B2", "scale of the issue — точная связка."),
        ("Взять на себя полную ответственность", "Assume full responsibility", ["Take over full fault", "Carry total charge", "Hold entire duty"], "C1", "Формал. вариант take → assume responsibility."),
        ("Быть готовым идти на компромисс", "Be willing to compromise", ["Be agreed to do middle", "Stay ready for dividing", "Keep open for trading"], "B2", "willing to + V1."),
        ("Прийти к обоснованному выводу", "Draw a sound conclusion", ["Pull a right ending", "Catch a valid finish", "Make a deep ending"], "C1", "Коллокация: draw a conclusion."),
    ]
    for ru, correct, dist, level, expl in tr_mc:
        opts = dist + [correct]
        rng.shuffle(opts)
        q.append(_make_tr(
            next_id(), "EN", ["ielts", "cambridge", "general"], level, "Translation",
            "Выберите точный академический перевод (RU → EN):",
            ru, correct, "Обратите внимание на регистр (IELTS / C1).", expl, options=opts,
        ))

    tr_written = [
        ("принять во внимание (3 слова)", "take into account", ["take in account", "bear in mind"], "B2", "take into account — принимать во внимание."),
        ("способствовать чему-либо (2 слова, прилагат. + предлог)", "conducive to", ["contributing to"], "C1", "conducive to — способствующий."),
        ("несмотря на (1 слово, предлог перед сущ.)", "despite", ["in spite of"], "B2", "despite + noun (без предлога of!)."),
        ("смягчить последствия (2 слова)", "mitigate effects", ["mitigate the effects", "alleviate the effects", "mitigate consequences"], "C1", "mitigate (the) effects / consequences."),
        ("достичь консенсуса (3 слова)", "reach a consensus", ["achieve consensus", "arrive at a consensus"], "C1", "reach a consensus."),
        ("пролить свет на (3 слова)", "shed light on", ["throw light on"], "C1", "shed light on."),
        ("положить конец (4 слова)", "put an end to", ["bring an end to"], "B2", "put an end to."),
        ("незаменимый (1 слово)", "indispensable", ["irreplaceable"], "C1", "indispensable — незаменимый."),
        ("усугубить ситуацию (3 слова)", "exacerbate the situation", ["worsen the situation", "aggravate the situation"], "C1", "exacerbate the situation."),
        ("подрывать доверие (2 слова)", "undermine trust", ["erode trust", "undermine confidence"], "C1", "undermine trust."),
        ("нестабильный / изменчивый (1 слово, про рынок)", "volatile", ["unstable"], "C1", "volatile — экономический термин."),
        ("строгие правила (2 слова)", "stringent rules", ["strict rules", "stringent regulations"], "C1", "stringent rules / regulations."),
        ("воздержаться от (2 слова)", "refrain from", ["abstain from"], "C1", "refrain from + V-ing."),
        ("вступить в силу (2 слова)", "take effect", ["come into effect", "come into force"], "B2", "take effect."),
        ("зависеть от (2 слова, формально, не depend)", "hinge on", ["depend on", "rely on", "contingent on"], "C1", "hinge on — полностью зависеть от."),
        ("распространять информацию (2 слова, глагол C1)", "disseminate information", ["spread information"], "C1", "disseminate information."),
        ("в кратчайшие сроки (4 слова)", "in the shortest possible time", ["as soon as possible", "at the earliest opportunity"], "B2", "at the earliest opportunity / asap."),
        ("ощутимый результат (2 слова)", "tangible result", ["tangible outcome", "concrete result"], "C1", "tangible result."),
        ("сократить разрыв (3 слова)", "bridge the gap", ["close the gap", "narrow the gap"], "C1", "bridge the gap."),
        ("представлять угрозу (3 слова)", "pose a threat", ["present a threat"], "C1", "pose a threat."),
    ]
    for ru, correct, acc, level, expl in tr_written:
        q.append(_make_tr(
            next_id(), "EN", ["ielts", "cambridge", "general"], level, "Translation",
            "Переведите ключевое выражение на английский:",
            ru, correct, "Используйте академическую лексику уровня B2–C1.", expl, accepted=acc,
        ))

    # 6. Error Correction (30 items)
    errors_en = [
        ("Despite of the heavy rain, the match continued.", "Despite", ["despite the heavy rain, the match continued", "in spite of"], "B2", "После despite предлог of не ставится."),
        ("The research provides many useful advices for teachers.", "advice", ["much useful advice", "the research provides much useful advice for teachers"], "B2", "advice — неисчисляемое существительное (без -s)."),
        ("Not only he passed the test, but he also scored 95%.", "did he pass", ["not only did he pass"], "C1", "После Not only нужна инверсия (did he pass)."),
        ("I look forward to hear from your department soon.", "hearing", ["to hearing"], "B2", "look forward to + герундий (hearing)."),
        ("She suggested me to revise the opening paragraph.", "that I revise", ["revising", "that i should revise"], "C1", "suggest не используется в схеме suggest someone to do."),
        ("The number of international students have risen sharply.", "has risen", ["has"], "B2", "Подлежащее — The number (ед. число) → has risen."),
        ("Scarcely we had landed when the storm hit.", "had we landed", ["had we"], "C1", "После Scarcely обязательна инверсия (had we landed)."),
        ("If I would have known earlier, I would have stayed.", "had known", ["if i had known"], "B2", "В if-части Type 3 нельзя ставить would."),
        ("This laptop is much more faster than the old one.", "much faster", ["faster"], "B2", "Двойная сравнительная степень (more faster) недопустима."),
        ("He is married with a colleague from the Berlin office.", "to", ["married to"], "B2", "Устойчивый предлог: married to."),
        ("The data shows a steady increase in recycling since 2018.", "has shown", ["have shown"], "C1", "С since 2018 требуется Present Perfect (has shown / have shown)."),
        ("I am used to wake up early during exam week.", "waking", ["waking up"], "B2", "be used to + герундий (waking up)."),
        ("Each of the applicants were notified by email.", "was notified", ["was"], "B2", "Each требует глагол в единственном числе (was)."),
        ("She explained me the logic behind the formula.", "to me", ["explained to me", "explained the logic to me"], "B2", "Правильно: explain something TO someone."),
        ("There are less cars in the city center now.", "fewer", ["fewer cars"], "B2", "С исчисляемым cars используется fewer, а не less."),
        ("The report consists from four analytical chapters.", "of", ["consists of"], "B2", "Правильное управление: consist of."),
        ("Had I saw the warning, I would have canceled.", "seen", ["had i seen"], "C1", "После Had + Subject нужна 3-я форма глагола (seen)."),
        ("They discussed about the proposed tax reform for hours.", "discussed", ["discussed the proposed tax reform"], "B2", "Глагол discuss переходный — предлог about не нужен."),
        ("Hardly had she arrived than her phone rang.", "when", ["hardly had she arrived when"], "C1", "Пара для Hardly / Scarcely — when, а не than."),
        ("We must avoid to repeat the same mistakes.", "repeating", ["avoid repeating"], "B2", "После avoid ставится только герундий (V-ing)."),
        ("The policy prevented residents to park overnight.", "from parking", ["residents from parking"], "C1", "Управление: prevent someone FROM doing something."),
        ("He gave an exact informations about the shipment.", "information", ["some exact information", "exact information"], "B2", "information — неисчисляемое (без an и без -s)."),
        ("Unless you don't hurry, we will miss the train.", "you hurry", ["unless you hurry"], "B2", "Unless уже содержит отрицание — don't лишнее."),
        ("She is capable to manage complex cross-border deals.", "of managing", ["capable of managing"], "B2", "capable требует предлога of + герундий."),
        ("Neither the manager nor the analysts was informed.", "were informed", ["were"], "C1", "С neither... nor глагол согласуется с ближайшим подлежащим (analysts → were)."),
        ("This approach is superior than all previous models.", "to", ["superior to"], "C1", "С латинскими сравнительными (superior/inferior) — предлог to."),
        ("He demanded that the manager resigns immediately.", "resign", ["should resign"], "C1", "Subjunctive после demand that: базовая форма resign."),
        ("I regret to tell you that I lost the receipt yesterday.", "losing", ["having lost"], "C1", "Wait: «regret» about past action — здесь правильнее проверять другое предложение."),
        ("She insisted to pay for the entire team dinner.", "on paying", ["insisted on paying"], "B2", "insist on + герундий."),
        ("The lecture was so boring that half of the audience fell sleep.", "asleep", ["fell asleep"], "B2", "Устойчивое выражение: fall asleep."),
    ]
    errors_en[27] = ("I regret telling you that your application was rejected.", "to tell", ["to inform"], "C1", "Для сообщения плохой новости используется regret + to-infinitive (to tell).")
    for sent, correct, acc, level, expl in errors_en:
        q.append(_make_err(
            next_id(), "EN", ["ielts", "cambridge", "general"], level, "Grammar · Error Correction",
            "Найдите и исправьте ошибку (впишите только исправленное слово или фрагмент):",
            sent, correct, acc, "Проверьте управление, инверсию, согласование или форму глагола.", expl,
        ))

    # 7. Word Order (25 items)
    orders_en = [
        (["seldom", "We", "such", "precision.", "encounter", "have"], "Seldom have we encounter such precision.", "Отрицательное наречие в начале."),  # fix below
    ]
    orders_en = [
        (["Never", "before", "had", "the", "city", "seen", "such", "growth."], "Never before had the city seen such growth.", "C1", "Инверсия после Never before."),
        (["Not", "only", "was", "it", "accurate,", "but", "also", "fast."], "Not only was it accurate, but also fast.", "C1", "Инверсия после Not only."),
        (["Rarely", "do", "investors", "ignore", "rising", "interest", "rates."], "Rarely do investors ignore rising interest rates.", "C1", "Инверсия с do после Rarely."),
        (["Under", "no", "circumstances", "should", "passwords", "be", "shared."], "Under no circumstances should passwords be shared.", "C1", "Инверсия после Under no circumstances."),
        (["Had", "we", "acted", "sooner,", "losses", "would", "be", "smaller."], "Had we acted sooner, losses would be smaller.", "C1", "Инвертированный mixed conditional."),
        (["What", "matters", "most", "is", "consistent", "daily", "practice."], "What matters most is consistent daily practice.", "B2", "Wh-cleft sentence."),
        (["It", "was", "his", "analysis", "that", "convinced", "the", "board."], "It was his analysis that convinced the board.", "B2", "Cleft sentence с It was... that..."),
        (["Little", "did", "she", "know", "how", "vital", "it", "was."], "Little did she know how vital it was.", "C1", "Инверсия после Little."),
        (["No", "sooner", "had", "we", "left", "than", "it", "rained."], "No sooner had we left than it rained.", "C1", "Парная конструкция No sooner ... than."),
        (["Only", "by", "working", "together", "can", "we", "solve", "this."], "Only by working together can we solve this.", "C1", "Инверсия после Only by..."),
        (["Hardly", "had", "the", "talk", "ended", "when", "questions", "began."], "Hardly had the talk ended when questions began.", "C1", "Парная конструкция Hardly ... when."),
        (["The", "proposal", "is", "widely", "expected", "to", "pass", "soon."], "The proposal is widely expected to pass soon.", "B2", "Passive reporting structure."),
        (["Were", "they", "to", "cut", "prices,", "demand", "would", "surge."], "Were they to cut prices, demand would surge.", "C1", "Инвертированный Type 2."),
        (["Seldom", "have", "I", "read", "such", "a", "clear", "report."], "Seldom have I read such a clear report.", "C1", "Инверсия после Seldom."),
        (["The", "more", "data", "we", "collect,", "the", "better", "it", "is."], "The more data we collect, the better it is.", "B2", "Двойной сравнительный оборот."),
        (["Having", "completed", "the", "audit,", "they", "released", "the", "summary."], "Having completed the audit, they released the summary.", "C1", "Перфектный причастный оборот."),
        (["So", "urgent", "was", "the", "memo", "that", "everyone", "paused."], "So urgent was the memo that everyone paused.", "C1", "Инверсия после So + прилагательное."),
        (["At", "no", "time", "did", "the", "witness", "change", "her", "story."], "At no time did the witness change her story.", "C1", "Инверсия после At no time."),
        (["Only", "later", "did", "researchers", "discover", "the", "flaw."], "Only later did researchers discover the flaw.", "C1", "Инверсия после Only later."),
        (["Should", "any", "issue", "arise,", "contact", "our", "desk", "immediately."], "Should any issue arise, contact our desk immediately.", "C1", "Инвертированный Type 1."),
        (["The", "policy", "is", "believed", "to", "have", "reduced", "waste."], "The policy is believed to have reduced waste.", "C1", "Passive reporting о прошлом."),
        (["Not", "until", "midnight", "was", "the", "outage", "fully", "resolved."], "Not until midnight was the outage fully resolved.", "C1", "Инверсия после Not until."),
        (["She", "would", "rather", "we", "postponed", "the", "vote", "today."], "She would rather we postponed the vote today.", "C1", "would rather + Subject + Past Simple."),
        (["It", "is", "essential", "that", "all", "records", "be", "retained."], "It is essential that all records be retained.", "C1", "Subjunctive в официальном стиле."),
        (["Despite", "facing", "opposition,", "the", "team", "met", "its", "deadline."], "Despite facing opposition, the team met its deadline.", "B2", "Despite + герундий."),
    ]
    for tokens, correct, level, expl in orders_en:
        q.append(_make_order(
            next_id(), "EN", ["ielts", "cambridge", "general"], level, "Syntax · Word Order",
            "Соберите грамматически корректное предложение:",
            tokens, correct, "Обратите внимание на инверсию или вводную конструкцию.", expl, rng,
        ))

    q.extend(build_en_extra(rng, next_id, {
        "mc": _make_mc,
        "fill": _make_fill,
        "err": _make_err,
        "order": _make_order,
        "tr": _make_tr,
        "dist": _sample_distractors,
    }))
    return {"tracks": tracks, "questions": q}


# ---------------------------------------------------------------------------
# GERMAN (700 tasks: A2, A2+, B1, B1+, B2, B2+)
# ---------------------------------------------------------------------------

def build_de(rng: random.Random) -> dict[str, Any]:
    tracks = [
        {"id": "goethe-a2", "name": "Goethe / ÖSD A2–A2+", "subtitle": "A2–A2+ · Modalverben, Trennbar & Reflexiv", "levels": ["A2", "A2+"]},
        {"id": "goethe", "name": "Goethe-Zertifikat B1–B1+", "subtitle": "B1–B1+ · Rektion, Relativ & Passiv", "levels": ["B1", "B1+"]},
        {"id": "goethe-b2", "name": "Goethe / Telc B2–B2+", "subtitle": "B2–B2+ · Genitiv, Konjunktiv & Stil", "levels": ["B2", "B2+"]},
        {"id": "osd", "name": "ÖSD A2–B2+", "subtitle": "A2–B2+ · Sprachbausteine & Grammatik", "levels": ["A2", "A2+", "B1", "B1+", "B2", "B2+"]},
        {"id": "telc", "name": "Telc Deutsch A2–B2+", "subtitle": "A2–B2+ · Alltag, Beruf & Prüfung", "levels": ["A2", "A2+", "B1", "B1+", "B2", "B2+"]},
    ]
    q: list[dict[str, Any]] = []
    idx = 0

    def next_id() -> str:
        nonlocal idx
        idx += 1
        return f"de-q{idx:03d}"

    # 1. Rektion: Verben mit Präpositionen (40 MCQs)
    rektion_preps = [
        ("Ich freue mich schon sehr ___ das Wochenende in München.", "auf", ["über", "für", "an"], "sich freuen auf + Akk. (ожидание будущего)"),
        ("Vielen Dank! Ich habe mich sehr ___ dein Geschenk gefreut.", "über", ["auf", "für", "mit"], "sich freuen über + Akk. (радость от случившегося)"),
        ("Wir warten schon seit zwanzig Minuten ___ den Bus.", "auf", ["für", "um", "an"], "warten auf + Akk. — ждать кого/что"),
        ("Er interessiert sich besonders ___ moderne Architektur.", "für", ["über", "an", "auf"], "sich interessieren für + Akk."),
        ("Anna nimmt nächste Woche ___ einem Sprachkurs teil.", "an", ["in", "mit", "zu"], "teilnehmen an + Dat."),
        ("Kannst du mir bitte ___ den Hausaufgaben helfen?", "bei", ["mit", "für", "zu"], "helfen bei + Dat."),
        ("Ich denke oft ___ meine Schulzeit in Berlin.", "an", ["über", "auf", "von"], "denken an + Akk."),
        ("Er hat mich ___ einen guten Rat gebeten.", "um", ["für", "auf", "über"], "bitten um + Akk."),
        ("Sie träumt schon lange ___ einer Reise nach Japan.", "von", ["über", "auf", "an"], "träumen von + Dat."),
        ("Wir müssen uns unbedingt ___ den Termin einigen.", "auf", ["über", "um", "mit"], "sich einigen auf + Akk."),
        ("Die Reise hängt ganz ___ dem Wetter ab.", "von", ["an", "über", "bei"], "abhängen von + Dat."),
        ("Er hat sich bei der Lehrerin ___ die Verspätung entschuldigt.", "für", ["über", "um", "auf"], "sich entschuldigen für + Akk."),
        ("Am Montag fangen wir ___ dem neuen Projekt an.", "mit", ["bei", "an", "zu"], "anfangen mit + Dat."),
        ("Bitte achtet genau ___ die richtige Rechtschreibung.", "auf", ["an", "über", "für"], "achten auf + Akk."),
        ("Ich bin ___ dem Ergebnis wirklich zufrieden.", "mit", ["über", "für", "von"], "zufrieden sein mit + Dat."),
        ("Sie ärgert sich jeden Morgen ___ den starken Verkehr.", "über", ["auf", "an", "für"], "sich ärgern über + Akk."),
        ("Der Film handelt ___ einer jungen Ärztin in Wien.", "von", ["über", "um", "an"], "handeln von + Dat."),
        ("Er erinnert sich noch gut ___ unseren ersten Tag im Büro.", "an", ["auf", "über", "von"], "sich erinnern an + Akk."),
        ("Ich bedanke mich herzlich ___ Ihre schnelle Hilfe.", "für", ["über", "um", "mit"], "sich bedanken für + Akk."),
        ("Sie hat sich gestern ___ eine Stelle als Designerin beworben.", "um", ["für", "auf", "zu"], "sich bewerben um + Akk."),
        ("Wir haben lange ___ die beste Lösung diskutiert.", "über", ["von", "auf", "für"], "diskutieren über + Akk."),
        ("Er beschäftigt sich beruflich ___ künstlicher Intelligenz.", "mit", ["über", "für", "an"], "sich beschäftigen mit + Dat."),
        ("Können Sie mich ___ dem neuen System vertraut machen?", "mit", ["an", "auf", "über"], "vertraut machen mit + Dat."),
        ("Sie zweifelt noch ___ seiner Entscheidung.", "an", ["über", "auf", "von"], "zweifeln an + Dat."),
        ("Bitte kümmern Sie sich heute ___ die neuen Kunden.", "um", ["für", "auf", "über"], "sich kümmern um + Akk."),
        ("Das Buch besteht ___ fünf spannenden Kapiteln.", "aus", ["von", "mit", "in"], "bestehen aus + Dat."),
        ("Hast du dich schon ___ das neue Klima gewöhnt?", "an", ["auf", "mit", "in"], "sich gewöhnen an + Akk."),
        ("Die Chefin besteht ___ einer schriftlichen Bestätigung.", "auf", ["an", "für", "in"], "bestehen auf + Dat. — настаивать на"),
        ("Er hat mich ___ das Konzert am Freitag eingeladen.", "zu", ["für", "auf", "in"], "einladen zu + Dat."),
        ("Ich habe schon gestern ___ dem Chef gesprochen.", "mit", ["zu", "bei", "an"], "sprechen mit + Dat."),
        ("Wir verlassen uns komplett ___ deine Unterstützung.", "auf", ["an", "in", "mit"], "sich verlassen auf + Akk."),
        ("Der Text bezieht sich ___ eine aktuelle Umfrage.", "auf", ["über", "an", "zu"], "sich beziehen auf + Akk."),
        ("Viele Studenten klagen ___ zu hohe Mieten.", "über", ["auf", "von", "um"], "klagen über + Akk."),
        ("Er sorgt sich sehr ___ die Gesundheit seiner Eltern.", "um", ["für", "über", "an"], "sich sorgen um + Akk."),
        ("Sie hofft ___ eine schnelle Antwort der Firma.", "auf", ["für", "über", "an"], "hoffen auf + Akk."),
        ("Der Unterschied liegt ___ der besseren Qualität.", "in", ["an", "bei", "auf"], "liegen in + Dat."),
        ("Ich halte diesen Vorschlag ___ sehr sinnvoll.", "für", ["als", "über", "zu"], "halten für + Akk."),
        ("Er neigt ___ schnellen Entscheidungen unter Druck.", "zu", ["an", "auf", "für"], "neigen zu + Dat."),
        ("Wir haben uns rechtzeitig ___ das Seminar angemeldet.", "für", ["auf", "um", "an"], "sich anmelden für + Akk."),
        ("Mein kleiner Bruder hat große Angst ___ großen Hunden.", "vor", ["für", "über", "von"], "Angst haben vor + Dat."),
    ]
    for sent, correct, dist, note in rektion_preps:
        opts = dist + [correct]
        rng.shuffle(opts)
        q.append(_make_mc(
            next_id(), "DE", ["goethe", "osd", "telc"], "B1", "Grammar · Rektion",
            "Выберите правильный предлог:", sent, opts, correct,
            "Вспомните управление глагола / прилагательного.", note,
        ))

    # 2. Kasus / Artikel nach Präpositionen & Verben (20 fill-blank)
    kasus_fill = [
        ("Ich warte auf ___ (der) Techniker aus Stuttgart.", "den", "warten auf + Akk.: der → den", None),
        ("Sie hilft ___ (der) neuen Kollegin im Büro.", "der", "helfen + Dat. (f): die → der", None),
        ("Er spricht mit ___ (ein) erfahrenen Arzt.", "einem", "mit + Dat. (m): ein → einem", None),
        ("Wir freuen uns auf ___ (die) nächste Woche.", "die", "sich freuen auf + Akk. (f): die → die", None),
        ("Die Lampe hängt über ___ (der) Esstisch.", "dem", "Wo? → über + Dat. (m): der → dem", None),
        ("Stell die Flasche bitte auf ___ (der) Tisch!", "den", "Wohin? → auf + Akk. (m): der → den", None),
        ("Das Fahrrad steht vor ___ (das) Haus.", "dem", "Wo? → vor + Dat. (n): das → dem", None),
        ("Ich lege meinen Pass in ___ (die) Tasche.", "die", "Wohin? → in + Akk. (f): die → die", None),
        ("Seit ___ (ein) Jahr wohne ich in Österreich.", "einem", "seit + Dat. (n): ein → einem", None),
        ("Nach ___ (die) Arbeit gehe ich oft joggen.", "der", "nach + Dat. (f): die → der", None),
        ("Ohne ___ (dein) Hilfe schaffe ich das nicht.", "deine", "ohne + Akk. (f): deine", None),
        ("Für ___ (unser) Team ist dieser Termin wichtig.", "unser", "für + Akk. (n): unser", None),
        ("Aus ___ (der) Bahnhof gehen wir links.", "dem", "aus + Dat. (m): der → dem", None),
        ("Gegenüber ___ (die) Apotheke gibt es ein Café.", "der", "gegenüber + Dat. (f): die → der", None),
        ("Trotz ___ (der) Regen fahren wir mit dem Rad.", "des Regens", "trotz + Genitiv: des Regens", ["des"]),
        ("Wegen ___ (der) Stau bin ich zu spät gekommen.", "des Staus", "wegen + Genitiv: des Staus", ["dem", "des"]),
        ("Er dankt ___ (seine) Lehrerin für die Tipps.", "seiner", "danken + Dat. (f): seine → seiner", None),
        ("Das Buch gehört ___ (mein) jüngeren Bruder.", "meinem", "gehören + Dat. (m): mein → meinem", None),
        ("Wir fahren durch ___ (der) langen Tunnel.", "den", "durch + Akk. (m): der → den", None),
        ("Bei ___ (das) schönen Wetter sitzen wir draußen.", "dem", "bei + Dat. (n): das → dem", None),
    ]
    for sent, ans, note, acc in kasus_fill:
        q.append(_make_fill(
            next_id(), "DE", ["goethe", "osd", "telc"], "B1", "Grammar · Kasus",
            "Впишите правильный артикль / местоимение в нужном падеже:",
            sent, ans, "Проверьте, какой падеж требует глагол или предлог.", note, accepted=acc,
        ))

    # 3. Perfekt haben/sein & Partizip II (20 fill-blank)
    perfekt_fill = [
        ("Gestern ___ ich mit dem ICE nach Frankfurt gefahren.", "bin", "fahren (движение) → sein (ich bin)"),
        ("Am Wochenende ___ wir den ganzen Film gesehen.", "haben", "sehen (переходный) → haben (wir haben)"),
        ("Wann ___ du gestern Abend nach Hause gekommen?", "bist", "kommen (движение) → sein (du bist)"),
        ("Er ___ lange in Hamburg geblieben.", "ist", "bleiben — исключение с sein"),
        ("Wir ___ um sieben Uhr früh aufgestanden.", "sind", "aufstehen (смена состояния) → sein"),
        ("Sie ___ mir schon eine E-Mail geschrieben.", "hat", "schreiben → haben (sie hat)"),
        ("Mein Großvater ___ leider früh gestorben.", "ist", "sterben (смена состояния) → sein"),
        ("Hast du deinen Schlüssel schon ___ (finden)?", "gefunden", "Partizip II от finden — gefunden"),
        ("Wir haben das Formular gestern ___ (unterschreiben).", "unterschrieben", "Неотделяемая приставка unter- → без ge-: unterschrieben"),
        ("Sie hat den Zug leider ___ (verpassen).", "verpasst", "Приставка ver- → без ge-: verpasst"),
        ("Ich habe das Fenster schnell ___ (aufmachen).", "aufgemacht", "Отделяемая приставка auf- → auf-ge-macht"),
        ("Er hat zwei Jahre in Basel ___ (studieren).", "studiert", "Глаголы на -ieren → без ge-: studiert"),
        ("Habt ihr die Tickets schon ___ (bestellen)?", "bestellt", "Приставка be- → без ge-: bestellt"),
        ("Die Kinder sind schnell ___ (einschlafen).", "eingeschlafen", "ein- + ge- + schlafen → eingeschlafen"),
        ("Ich habe gestern meine Oma ___ (anrufen).", "angerufen", "an- + ge- + rufen → angerufen"),
        ("Was ___ am Samstag eigentlich passiert?", "ist", "passieren — всегда с sein"),
        ("Wir haben den ganzen Abend laut ___ (lachen).", "gelacht", "lachen → gelacht"),
        ("Er hat das Problem sofort ___ (verstehen).", "verstanden", "verstehen → verstanden"),
        ("Ich bin vor einer Stunde im Büro ___ (ankommen).", "angekommen", "ankommen → angekommen (с sein)"),
        ("Sie hat die Rechnung sofort ___ (bezahlen).", "bezahlt", "bezahlen → bezahlt (без ge-)"),
    ]
    for sent, ans, note in perfekt_fill:
        q.append(_make_fill(
            next_id(), "DE", ["goethe", "osd", "telc"], "B1", "Tenses · Perfekt",
            "Впишите правильный вспомогательный глагол или Partizip II:",
            sent, ans, "Обратите внимание на движение/состояние (sein) и приставку.", note,
        ))

    # 4. Konnektoren (15 MCQs)
    konn_mc = [
        ("Ich lerne jeden Tag Deutsch, ___ ich in Wien arbeiten möchte.", "weil", ["deshalb", "trotzdem", "aber"], "weil вводит причину и отправляет глагол в конец."),
        ("Es regnet stark, ___ gehe ich ohne Schirm spazieren.", "trotzdem", ["obwohl", "weil", "damit"], "trotzdem — наречие-связка (уступка) на позиции 1."),
        ("___ es sehr kalt war, haben wir draußen gefrühstückt.", "Obwohl", ["Trotzdem", "Deshalb", "Weil"], "Obwohl — подчинительный союз уступки."),
        ("Ich nehme ein Taxi, ___ ich nicht zu spät komme.", "damit", ["weil", "obwohl", "als"], "damit выражает цель."),
        ("Der Zug hatte Verspätung, ___ habe ich den Termin verpasst.", "deshalb", ["weil", "obwohl", "dass"], "deshalb выражает следствие; глагол сразу после него."),
        ("___ ich ein Kind war, wohnten wir auf dem Land.", "Als", ["Wenn", "Während", "Seitdem"], "Als — для однократного события/периода в прошлом."),
        ("Immer ___ ich Zeit habe, lese ich deutsche Zeitungen.", "wenn", ["als", "nachdem", "ob"], "wenn — для повторяющихся событий и настоящего/будущего."),
        ("___ ich gegessen hatte, räumte ich die Küche auf.", "Nachdem", ["Bevor", "Während", "Weil"], "Nachdem + Plusquamperfekt → прошедшее действие."),
        ("Ich weiß noch nicht, ___ ich am Samstag kommen kann.", "ob", ["dass", "weil", "wenn"], "ob = «ли» в косвенном вопросе."),
        ("___ ich koche, hört mein Mann einen Podcast.", "Während", ["Nachdem", "Seitdem", "Bevor"], "Während — одновременность двух действий."),
        ("___ ich nach Deutschland gezogen bin, fahre ich oft Zug.", "Seitdem", ["Bevor", "Obwohl", "Damit"], "Seitdem = с тех пор как."),
        ("Du solltest lernen, ___ du die Prüfung sicher bestehst.", "sodass", ["trotzdem", "ob", "während"], "sodass = так что (следствие)."),
        ("Wir fahren an den See, ___ die Sonne scheint.", "falls", ["trotzdem", "deshalb", "obwohl"], "falls = в случае если."),
        ("Ruf mich an, ___ du aus dem Büro gehst!", "bevor", ["nachdem", "ob", "denn"], "bevor = прежде чем."),
        ("Ich trinke ___ Kaffee noch Tee am Abend.", "weder", ["entweder", "sowohl", "nicht"], "Парный союз: weder ... noch (ни ... ни)."),
    ]
    for sent, correct, dist, note in konn_mc:
        opts = dist + [correct]
        rng.shuffle(opts)
        q.append(_make_mc(
            next_id(), "DE", ["goethe", "osd", "telc"], "B1", "Grammar · Konnektoren",
            "Выберите подходящий союз или наречие-связку:", sent, opts, correct,
            "Проверьте смысл (причина, уступка, цель, время) и позицию глагола.", note,
        ))

    # 5. Relativsätze, Konjunktiv II, Passiv, Adjektive & Wechselpräp. (30 MCQs)
    de_gram_mc = [
        ("Das ist der Kollege, ___ mir gestern geholfen hat.", "der", ["den", "dem", "dessen"], "Relativsatz: Nom. m (wer hat geholfen?) → der"),
        ("Ich suche den Schlüssel, ___ ich verloren habe.", "den", ["der", "dem", "des"], "Relativsatz: Akk. m (was habe ich verloren?) → den"),
        ("Die Frau, ___ Auto vor der Tür steht, ist unsere Nachbarin.", "deren", ["der", "die", "dessen"], "Притяжательный Relativsatz для f → deren"),
        ("Das sind die Freunde, mit ___ wir in den Urlaub fahren.", "denen", ["die", "deren", "dem"], "mit + Dat. Plural → denen"),
        ("Der Mann, ___ ich die E-Mail geschickt habe, antwortet sofort.", "dem", ["den", "der", "dessen"], "schicken + Dat. m → dem"),
        ("Das Buch, ___ Titel ich vergessen habe, war sehr spannend.", "dessen", ["deren", "dem", "das"], "Притяжательный для n/m → dessen"),
        ("Wenn ich reich ___, würde ich ein Haus am Meer kaufen.", "wäre", ["bin", "war", "würde sein"], "Konjunktiv II от sein → wäre"),
        ("___ Sie mir bitte kurz das Fenster öffnen?", "Könnten", ["Können Sie bitte", "Konnten", "Würden"], "Вежливая просьба: Könnten Sie ...?"),
        ("An deiner Stelle ___ ich sofort zum Arzt gehen.", "würde", ["werde", "war", "hatte"], "Совет: An deiner Stelle würde ich ..."),
        ("Er ___ gern einen besseren Job in seiner Stadt.", "hätte", ["würde haben", "hatte", "hat"], "Konjunktiv II от haben → hätte"),
        ("Dieses Gebäude ___ vor zehn Jahren renoviert.", "wurde", ["wird", "ist", "hat"], "Passiv Präteritum → wurde + Partizip II"),
        ("Die Pakete ___ jeden Morgen um acht Uhr geliefert.", "werden", ["wird", "sind", "haben"], "Passiv Präsens (Plural) → werden"),
        ("Der Brief ist schon gestern abgeschickt ___.", "worden", ["geworden", "werden", "wurde"], "Perfekt Passiv → Partizip II + worden"),
        ("Hier ___ man nicht rauchen.", "darf", ["muss", "braucht", "sollte nicht"], "Запрет: nicht dürfen → darf"),
        ("Du ___ nicht kommen, wenn du müde bist.", "musst", ["darfst", "sollst", "willst"], "Отсутствие необходимости: nicht müssen → musst"),
        ("Das ist ein ___ Film für den Freitagabend.", "spannender", ["spannendes", "spannende", "spannenden"], "Неопределенный артикль ein (Nom. m) → -er"),
        ("Ich trinke morgens gern ___ Kaffee.", "schwarzen", ["schwarzer", "schwarzem", "schwarzes"], "Без артикля (Akk. m) → -en"),
        ("Wir wohnen in einer ___ Straße im Zentrum.", "ruhigen", ["ruhige", "ruhiger", "ruhiges"], "После einer (Dat. f) → -en"),
        ("Er hat sich gestern ___ neues Handy gekauft.", "ein", ["einen", "einem", "einer"], "Handy — средний род (das), Akk. → ein"),
        ("Die Kinder spielen gerade ___ Garten.", "im", ["ins", "am", "auf"], "Wo? in + dem = im"),
        ("Am Samstag gehen wir zusammen ___ Kino.", "ins", ["im", "am", "bei"], "Wohin? in + das = ins"),
        ("Mein Termin ist genau ___ Montag um zehn.", "am", ["im", "um", "zu"], "Дни недели: am Montag"),
        ("Der Kurs beginnt ___ September.", "im", ["am", "um", "in den"], "Месяцы: im September"),
        ("Ich arbeite lieber hier ___ in der lauten Fabrik.", "als", ["wie", "dann", "oder"], "Сравнительная степень lieber → als"),
        ("Der Zug ist genauso schnell ___ das Auto.", "wie", ["als", "so", "denn"], "Равное сравнение genauso ... wie"),
        ("Er hat keine Zeit, um ins Kino ___ gehen.", "zu", ["für", "damit", "mit"], "Конструкция цели: um ... zu + Infinitiv"),
        ("Ohne ___ fragen, nahm er meinen Laptop.", "zu", ["dass", "um", "mit"], "ohne ... zu + Infinitiv"),
        ("Wir vergessen oft, die Blumen ___ gießen.", "zu", ["für", "auf", "um"], "Простое дополнение с глаголом → zu + Infinitiv"),
        ("Sie fährt morgen ___ ihrer Tante nach Graz.", "zu", ["nach", "in", "bei"], "К человеку (направление) → zu + Dat."),
        ("Wir fliegen im August ___ Spanien.", "nach", ["zu", "in", "auf"], "Страна без артикля → nach Spanien"),
    ]
    for sent, correct, dist, note in de_gram_mc:
        opts = dist + [correct]
        rng.shuffle(opts)
        q.append(_make_mc(
            next_id(), "DE", ["goethe", "osd", "telc"], "B1", "Grammar",
            "Выберите грамматически правильную форму:", sent, opts, correct,
            "Проверьте род, падеж, наклонение или предлог.", note,
        ))

    # 6. B1 Wortschatz & Nomen-Verb-Verbindungen (45 MCQs)
    de_vocab_mc = [
        ("Ich muss meinen Zahnarzttermin leider auf nächste Woche ___.", "verschieben", ["abschließen", "beweisen", "empfehlen"], "verschieben — переносить срок"),
        ("Die ___ des Vertrags beginnt am ersten Mai.", "Laufzeit", ["Verspätung", "Wahl", "Erlaubnis"], "Laufzeit — срок действия договора"),
        ("Bitte schicken Sie mir Ihren ___ mit Foto bis Freitag.", "Lebenslauf", ["Führerschein", "Fahrplan", "Einkauf"], "Lebenslauf — резюме"),
        ("Die Miete in der Innenstadt ist in den letzten Jahren stark ___.", "gestiegen", ["gefallen", "geblieben", "vergessen"], "steigen — расти (цены)"),
        ("Können Sie mir das Rezept für dieses ___ aufschreiben?", "Medikament", ["Werkzeug", "Gerät", "Gepäck"], "Medikament — лекарство"),
        ("Wegen eines Sturms haben viele Flüge große ___.", "Verspätung", ["Ermäßigung", "Bewerbung", "Anleitung"], "Verspätung — опоздание, задержка"),
        ("Studenten bekommen im Museum eine ___ von fünfzig Prozent.", "Ermäßigung", ["Verbindung", "Erfahrung", "Einladung"], "Ermäßigung — скидка"),
        ("Der Zug fährt heute ausnahmsweise von ___ 7 ab.", "Gleis", ["Treppe", "Koffer", "Ticket"], "Gleis — железнодорожный путь/платформа"),
        ("Das Gerät hat eine zweijährige ___ vom Hersteller.", "Garantie", ["Rechnung", "Quittung", "Werbung"], "Garantie — гарантия"),
        ("Haben Sie eine ___ für den Kauf? Sonst kann ich die Jacke nicht umtauschen.", "Quittung", ["Wohnung", "Stelle", "Reise"], "Quittung — чек"),
        ("Mein ___ ist kaputt, deshalb kommt kein warmes Wasser.", "Heizkörper", ["Aufzug", "Drucker", "Fernseher"], "Heizkörper — батарея/обогреватель"),
        ("Der ___ ist außer Betrieb, wir müssen die Treppe nehmen.", "Aufzug", ["Keller", "Balkon", "Parkplatz"], "Aufzug — лифт"),
        ("Nach dem Umzug müssen wir uns beim Einwohnermeldeamt ___.", "anmelden", ["ausruhen", "beschweren", "umziehen"], "sich anmelden — прописаться/зарегистрироваться"),
        ("Die Firma bietet flexible ___ und Homeoffice an.", "Arbeitszeiten", ["Urlaube", "Prüfungen", "Pausenräume"], "Arbeitszeiten — рабочие часы"),
        ("Es ist wichtig, die Mülltrennung im Alltag zu ___.", "beachten", ["verlieren", "mieten", "kündigen"], "beachten — соблюдать, учитывать"),
        ("Leider muss ich meine Wohnung zum Ende des Monats ___.", "kündigen", ["gründen", "speichern", "übersetzen"], "kündigen — расторгнуть договор/уволиться"),
        ("Bevor du das Programm installierst, lies bitte die ___.", "Anleitung", ["Ausstellung", "Nachricht", "Rechnung"], "Anleitung — инструкция"),
        ("Unsere Abteilung sucht ab sofort eine ___ für Vollzeit.", "Fachkraft", ["Landschaft", "Mahlzeit", "Freizeit"], "Fachkraft — специалист"),
        ("Im Supermarkt gibt es diese Woche frisches Obst im ___.", "Angebot", ["Vertrag", "Ausweis", "Konto"], "im Angebot — по акции/скидке"),
        ("Um Geld zu sparen, vergleichen wir die Preise im ___.", "Internet", ["Bahnhof", "Schrank", "Kalender"], "im Internet — в интернете"),
        ("Bitte ___ Sie die Datei zuerst auf Ihrem Computer.", "speichern", ["liefern", "buchen", "putzen"], "speichern — сохранить файл"),
        ("Er hat das Problem ruhig und ___ gelöst.", "sachlich", ["laut", "nervös", "leer"], "sachlich — по делу, объективно"),
        ("Die ___ zwischen den zwei Städten dauert nur eine Stunde.", "Zugverbindung", ["Schulaufgabe", "Hausarbeit", "Wetterlage"], "Zugverbindung — железнодорожное сообщение"),
        ("Wir müssen alle Gäste rechtzeitig über die Änderung ___.", "informieren", ["bezahlen", "empfangen", "kochen"], "informieren — информировать"),
        ("Sie trägt immer einen ___, wenn sie mit dem Fahrrad fährt.", "Helm", ["Mantel", "Schirm", "Koffer"], "Helm — шлем"),
        ("Die Nachbarn haben sich wegen der ___ Musik beschwert.", "lauten", ["ruhigen", "hellen", "kurzen"], "laut — громкий"),
        ("Nach dem Studium möchte er ___ im Ausland sammeln.", "Berufserfahrung", ["Einkaufsliste", "Fahrtkarte", "Hausordnung"], "Berufserfahrung — опыт работы"),
        ("Am Schalter müssen Sie Ihren gültigen ___ zeigen.", "Ausweis", ["Löffel", "Teppich", "Spiegel"], "Ausweis — удостоверение личности"),
        ("Er möchte ein neues ___ bei dieser Bank eröffnen.", "Konto", ["Zimmer", "Heft", "Lied"], "ein Konto eröffnen — открыть счет"),
        ("Die Straßenbahn fährt im Zehn-Minuten-___.", "Takt", ["Preis", "Platz", "Grund"], "im Zehn-Minuten-Takt — каждые 10 минут"),
        # 15 Nomen-Verb-Verbindungen (B1)
        ("Wir müssen bis Freitag eine wichtige Entscheidung ___.", "treffen", ["machen", "geben", "halten"], "eine Entscheidung treffen — принять решение"),
        ("Sport und Schlaf ___ eine große Rolle für die Gesundheit.", "spielen", ["nehmen", "stehen", "setzen"], "eine Rolle spielen — играть роль"),
        ("Können Sie mir bitte einen kurzen Rat ___?", "geben", ["nehmen", "stellen", "treffen"], "einen Rat geben — дать совет"),
        ("Er möchte heute eine Frage zum Vertrag ___.", "stellen", ["machen", "ziehen", "führen"], "eine Frage stellen — задать вопрос"),
        ("Wir sollten diese Lösung auch in Betracht ___.", "ziehen", ["nehmen", "legen", "bringen"], "in Betracht ziehen — рассмотреть/учесть"),
        ("Die Direktorin wird morgen eine lange Rede ___.", "halten", ["geben", "machen", "führen"], "eine Rede halten — произнести речь"),
        ("Bitte nehmen Sie ___ auf den älteren Fahrgast!", "Rücksicht", ["Abschied", "Teil", "Platz"], "Rücksicht nehmen auf — проявлять уважение/внимание"),
        ("Vielen Dank, dass Sie heute hier ___ nehmen.", "Platz", ["Sitz", "Stuhl", "Raum"], "Platz nehmen — садиться"),
        ("Er hat mir bei der Arbeit große Hilfe ___.", "geleistet", ["gemacht", "gestellt", "gezogen"], "Hilfe leisten — оказать помощь"),
        ("Wir müssen endlich das Gespräch mit dem Vermieter ___.", "führen", ["machen", "stellen", "geben"], "ein Gespräch führen — вести беседу"),
        ("Die Firma hat einen guten Eindruck auf mich ___.", "gemacht", ["gestellt", "gezogen", "gespielt"], "einen Eindruck machen — произвести впечатление"),
        ("Ich nehme morgen an dem Workshop ___.", "teil", ["mit", "an", "auf"], "teilnehmen — принимать участие"),
        ("Das Thema steht heute nicht zur ___.", "Diskussion", ["Aufgabe", "Pause", "Rechnung"], "zur Diskussion stehen — обсуждаться"),
        ("Wir haben gestern einen schönen Ausflug ___.", "gemacht", ["gestellt", "gehalten", "gegeben"], "einen Ausflug machen — съездить на экскурсию"),
        ("Er hat sofort die Verantwortung für den Fehler ___.", "übernommen", ["gemacht", "gestellt", "gehalten"], "Verantwortung übernehmen — взять ответственность"),
    ]
    for sent, correct, dist, note in de_vocab_mc:
        opts = dist + [correct]
        rng.shuffle(opts)
        q.append(_make_mc(
            next_id(), "DE", ["goethe", "osd", "telc"], "B1", "Vocabulary · Wortschatz",
            "Выберите наиболее подходящее слово по смыслу:", sent, opts, correct,
            "Уровень Goethe / ÖSD / Telc B1.", note,
        ))

    # 7. Translation RU -> DE (50 items: 35 MC + 15 written)
    de_tr_mc = [
        ("Несмотря на то что идет дождь...", "Obwohl es regnet...", ["Weil es regnet...", "Trotzdem es regnet...", "Damit es regnet..."], "Obwohl + Nebensatz (глагол в конце)."),
        ("Поэтому я остаюсь дома.", "Deshalb bleibe ich zu Hause.", ["Deshalb ich bleibe zu Hause.", "Weil bleibe ich zu Hause.", "Trotzdem bleibe ich zu Hause."], "После deshalb сразу идет глагол."),
        ("Я с нетерпением жду отпуска.", "Ich freue mich auf den Urlaub.", ["Ich freue mich über den Urlaub.", "Ich warte für den Urlaub.", "Ich denke an den Urlaub."], "sich freuen auf — ожидание будущего."),
        ("Принять решение", "eine Entscheidung treffen", ["eine Entscheidung machen", "eine Entscheidung geben", "eine Entscheidung stellen"], "Устойчивая Nomen-Verb-Verbindung."),
        ("У меня нет времени, потому что я много работаю.", "Ich habe keine Zeit, weil ich viel arbeite.", ["Ich habe keine Zeit, weil ich arbeite viel.", "Ich habe keine Zeit, denn ich viel arbeite.", "Ich habe keine Zeit, trotzdem ich viel arbeite."], "weil отправляет arbeite в конец."),
        ("Я бы охотно поехал в Берлин.", "Ich würde gern nach Berlin fahren.", ["Ich werde gern nach Berlin fahren.", "Ich wollte gern nach Berlin gefahren.", "Ich fahre gern nach Berlin."], "würde gern + Infinitiv (Konjunktiv II)."),
        ("Записаться на прием к врачу", "einen Termin vereinbaren", ["einen Termin kaufen", "einen Termin lernen", "einen Termin sitzen"], "einen Termin vereinbaren / ausmachen."),
        ("Мне нужно перенести встречу.", "Ich muss das Treffen verschieben.", ["Ich muss das Treffen vergessen.", "Ich muss das Treffen bestellen.", "Ich muss das Treffen schließen."], "verschieben — переносить срок."),
        ("К сожалению, я опоздаю на 15 минут.", "Leider verspäte ich mich um 15 Minuten.", ["Leider verspäte ich mich für 15 Minuten.", "Leider bin ich 15 Minuten spät.", "Leider ich verspäte mich."], "sich verspäten um + Akk."),
        ("Участвовать в курсе", "an einem Kurs teilnehmen", ["für einen Kurs teilnehmen", "mit einem Kurs teilnehmen", "in einem Kurs teilnehmen"], "teilnehmen an + Dat."),
        ("Он интересуется спортом.", "Er interessiert sich für Sport.", ["Er interessiert sich über Sport.", "Er interessiert sich an Sport.", "Er interessiert sich mit Sport."], "sich interessieren für + Akk."),
        ("Это зависит от цены.", "Das hängt vom Preis ab.", ["Das hängt am Preis ab.", "Das hängt über den Preis ab.", "Das hängt mit dem Preis ab."], "abhängen von + Dat."),
        ("По моему мнению...", "Meiner Meinung nach...", ["Nach meiner Meinung nach...", "In meiner Meinung...", "Zu meiner Meinung..."], "Meiner Meinung nach (Dativ)."),
        ("С одной стороны — с другой стороны", "einerseits — andererseits", ["erstens — letztens", "entweder — oder", "sowohl — als auch"], "Парная связка контраста."),
        ("Помогать с переездом", "beim Umzug helfen", ["für den Umzug helfen", "über den Umzug helfen", "an den Umzug helfen"], "helfen bei + Dat. (bei + dem = beim)."),
        ("Одолжить другу книгу", "einem Freund ein Buch leihen", ["einen Freund ein Buch leihen", "ein Freund ein Buch leihen", "bei einem Freund ein Buch leihen"], "leihen + Dat. (кому) + Akk. (что)."),
        ("Соблюдать правила", "die Regeln beachten", ["die Regeln kündigen", "die Regeln mieten", "die Regeln verlieren"], "beachten / einhalten."),
        ("Вчера я ездил в Вену.", "Gestern bin ich nach Wien gefahren.", ["Gestern habe ich nach Wien gefahren.", "Gestern bin ich zu Wien gefahren.", "Gestern war ich nach Wien gefahren."], "Perfekt с sein для fahren."),
        ("Расторгнуть договор", "einen Vertrag kündigen", ["einen Vertrag gründen", "einen Vertrag treffen", "einen Vertrag öffnen"], "kündigen — расторгать договор."),
        ("Поздравляю с днем рождения!", "Herzlichen Glückwunsch zum Geburtstag!", ["Herzlichen Glückwunsch für Geburtstag!", "Schöne Glückwünsche an Geburtstag!", "Viel Glück zu dem Geburtstag!"], "Устойчивое поздравление: zum Geburtstag."),
        ("Мне очень понравилось в Гамбурге.", "Es hat mir in Hamburg sehr gefallen.", ["Ich habe in Hamburg sehr gefallen.", "Es gefiel mich in Hamburg.", "Mir war in Hamburg sehr gefallen."], "gefallen + Dat. (mir)."),
        ("Заботиться о детях", "sich um die Kinder kümmern", ["sich für die Kinder kümmern", "sich über die Kinder kümmern", "sich an die Kinder kümmern"], "sich kümmern um + Akk."),
        ("Тем не менее я пойду туда.", "Trotzdem gehe ich dorthin.", ["Obwohl gehe ich dorthin.", "Trotzdem ich gehe dorthin.", "Weil gehe ich dorthin."], "Trotzdem на 1 позиции + глагол на 2."),
        ("Подать заявку на работу", "sich um eine Stelle bewerben", ["sich an eine Stelle bewerben", "sich für eine Arbeit nehmen", "sich mit einer Stelle anmelden"], "sich bewerben um + Akk."),
        ("Я уверен, что это сработает.", "Ich bin sicher, dass es klappt.", ["Ich bin sicher, ob es klappt.", "Ich bin sicher, dass klappt es.", "Ich bin sicher, weil es klappt."], "dass + глагол в конце."),
        ("Забыл, где положил ключи.", "Ich habe vergessen, wo ich die Schlüssel hingelegt habe.", ["Ich habe vergessen, wo habe ich die Schlüssel gelegt.", "Ich habe vergessen, wo die Schlüssel ich gelegt.", "Ich bin vergessen, wo ich die Schlüssel hingelegt habe."], "Косвенный вопрос — глагол в конце."),
        ("Это занимает около получаса.", "Das dauert ungefähr eine halbe Stunde.", ["Das nimmt ungefähr eine halbe Stunde.", "Das bleibt ungefähr eine halbe Stunde.", "Das wartet ungefähr eine halbe Stunde."], "dauern — длиться, занимать время."),
        ("Какое у тебя хобби?", "Was ist dein Hobby?", ["Wer ist dein Hobby?", "Wie ist dein Hobby?", "Wo ist dein Hobby?"], "Was ist ...?"),
        ("Поскольку я болен, я не могу прийти.", "Da ich krank bin, kann ich nicht kommen.", ["Da ich bin krank, kann ich nicht kommen.", "Da ich krank bin, ich kann nicht kommen.", "Weil ich bin krank, kann ich nicht kommen."], "Verb-Verb: bin, kann."),
        ("Проверить счет", "die Rechnung prüfen", ["die Rechnung kochen", "die Rechnung reisen", "die Rechnung schlafen"], "prüfen — проверять."),
        ("Стать дороже", "teurer werden", ["teurer machen", "teurer gehen", "teurer bleiben"], "werden + Komparativ."),
        ("Обратить внимание на детали", "auf die Details achten", ["an die Details achten", "über die Details achten", "für die Details achten"], "achten auf + Akk."),
        ("Прежде чем мы начнем...", "Bevor wir anfangen...", ["Nachdem wir anfangen...", "Trotzdem wir anfangen...", "Deshalb wir anfangen..."], "Bevor — прежде чем."),
        ("У меня болит голова.", "Ich habe Kopfschmerzen.", ["Ich bin Kopfschmerzen.", "Mir sind Kopfschmerzen.", "Ich mache Kopfschmerzen."], "haben + Schmerzen."),
        ("Спасибо за быстрый ответ.", "Vielen Dank für die schnelle Antwort.", ["Vielen Dank über die schnelle Antwort.", "Vielen Dank um die schnelle Antwort.", "Vielen Dank mit der schnellen Antwort."], "Vielen Dank für + Akk."),
    ]
    for ru, correct, dist, note in de_tr_mc:
        opts = dist + [correct]
        rng.shuffle(opts)
        q.append(_make_tr(
            next_id(), "DE", ["goethe", "osd", "telc"], "B1", "Translation",
            "Выберите точный перевод (RU → DE):",
            ru, correct, "Обратите внимание на порядок слов и предлог.", note, options=opts,
        ))

    de_tr_written = [
        ("ждать автобус (глагол + предлог + артикль + сущ.)", "auf den Bus warten", ["warten auf den Bus"], "warten auf + Akk."),
        ("мечтать о море (глагол + предлог)", "vom Meer träumen", ["von dem Meer träumen"], "träumen von + Dat."),
        ("к сожалению (1 слово)", "leider", [], "leider"),
        ("поэтому (1 слово, союзное наречие)", "deshalb", ["deswegen", "darum"], "deshalb / deswegen / darum"),
        ("несмотря на это (1 слово, наречие)", "trotzdem", [], "trotzdem"),
        ("пожалуйста (в просьбе или в ответ на спасибо)", "bitte", [], "bitte"),
        ("согласовать встречу (3 слова, инфинитив)", "einen Termin vereinbaren", ["einen Termin ausmachen"], "einen Termin vereinbaren"),
        ("принимать участие (1 слово с отделяемой приставкой)", "teilnehmen", [], "teilnehmen"),
        ("скидка (1 слово, с артиклем die)", "die Ermäßigung", ["Ermäßigung", "der Rabatt"], "die Ermäßigung / der Rabatt"),
        ("резюме (1 слово, без артикля)", "Lebenslauf", ["der Lebenslauf"], "der Lebenslauf"),
        ("опыт работы (1 слово, без артикля)", "Berufserfahrung", ["die Berufserfahrung"], "die Berufserfahrung"),
        ("по моему мнению (3 слова)", "meiner Meinung nach", [], "meiner Meinung nach"),
        ("зависеть от (глагол + предлог, инф.)", "abhängen von", [], "abhängen von + Dat."),
        ("проверить (1 слово, инф.)", "prüfen", ["kontrollieren", "überprüfen"], "prüfen / überprüfen"),
        ("перенести (срок/встречу, 1 слово, инф.)", "verschieben", [], "verschieben"),
    ]
    for ru, correct, acc, note in de_tr_written:
        q.append(_make_tr(
            next_id(), "DE", ["goethe", "osd", "telc"], "B1", "Translation",
            "Переведите на немецкий (B1):", ru, correct,
            "Учитывайте артикли и управление, если указано.", note, accepted=acc or None,
        ))

    # 8. Word Order (30 items: Nebensatz, TeKaMoLo, Satzklammer, Verb-Verb)
    de_orders = [
        (["Ich", "bleibe", "heute,", "weil", "ich", "krank", "bin."], "Ich bleibe heute, weil ich krank bin.", "Nebensatz с weil."),
        (["Obwohl", "es", "regnet,", "gehen", "wir", "spazieren."], "Obwohl es regnet, gehen wir spazieren.", "Verb-Verb: regnet, gehen."),
        (["Ich", "fahre", "morgen", "wegen", "der", "Arbeit", "nach", "Köln."], "Ich fahre morgen wegen der Arbeit nach Köln.", "TeKaMoLo: Temporal → Kausal → Lokal."),
        (["Er", "hat", "gestern", "seine", "Mutter", "angerufen."], "Er hat gestern seine Mutter angerufen.", "Perfekt Satzklammer."),
        (["Wir", "sind", "letzte", "Woche", "nach", "Wien", "gefahren."], "Wir sind letzte Woche nach Wien gefahren.", "Perfekt с sein."),
        (["Deshalb", "habe", "ich", "leider", "keine", "Zeit."], "Deshalb habe ich leider keine Zeit.", "Инверсия после deshalb."),
        (["Trotzdem", "hat", "sie", "die", "Prüfung", "bestanden."], "Trotzdem hat sie die Prüfung bestanden.", "Инверсия после trotzdem."),
        (["Ich", "hoffe,", "dass", "du", "bald", "gesund", "wirst."], "Ich hoffe, dass du bald gesund wirst.", "Nebensatz с dass."),
        (["Sie", "lernt", "Deutsch,", "damit", "sie", "hier", "arbeiten", "kann."], "Sie lernt Deutsch, damit sie hier arbeiten kann.", "Модальный в самом конце."),
        (["Nachdem", "er", "gegessen", "hatte,", "ging", "er", "weg."], "Nachdem er gegessen hatte, ging er weg.", "Plusquamperfekt + Verb-Verb."),
        (["Wenn", "ich", "Zeit", "habe,", "lese", "ich", "ein", "Buch."], "Wenn ich Zeit habe, lese ich ein Buch.", "Verb-Verb: habe, lese."),
        (["Er", "fragt,", "ob", "der", "Zug", "pünktlich", "kommt."], "Er fragt, ob der Zug pünktlich kommt.", "Косвенный вопрос с ob."),
        (["Ich", "würde", "gern", "einmal", "nach", "Japan", "reisen."], "Ich würde gern einmal nach Japan reisen.", "Konjunktiv II Satzklammer."),
        (["Morgen", "treffen", "wir", "uns", "um", "neun", "Uhr."], "Morgen treffen wir uns um neun Uhr.", "Время на позиции 1 → глагол на 2."),
        (["Der", "Brief", "wurde", "schon", "gestern", "verschickt."], "Der Brief wurde schon gestern verschickt.", "Passiv Präteritum."),
        (["Das", "ist", "ein", "Film,", "den", "ich", "sehr", "mag."], "Das ist ein Film, den ich sehr mag.", "Relativsatz Akk. m."),
        (["Er", "geht", "heute", "mit", "dem", "Rad", "zur", "Arbeit."], "Er geht heute mit dem Rad zur Arbeit.", "TeKaMoLo: Temporal → Modal → Lokal."),
        (["Während", "ich", "lerne,", "höre", "ich", "ruhige", "Musik."], "Während ich lerne, höre ich ruhige Musik.", "Nebensatz с während."),
        (["Ich", "weiß", "nicht,", "wann", "der", "Kurs", "beginnt."], "Ich weiß nicht, wann der Kurs beginnt.", "Косвенный вопрос с wann."),
        (["Wir", "müssen", "das", "Formular", "bis", "Freitag", "abgeben."], "Wir müssen das Formular bis Freitag abgeben.", "Рамочная конструкция с модальным."),
        (["Er", "hat", "versucht,", "das", "Problem", "sofort", "zu", "lösen."], "Er hat versucht, das Problem sofort zu lösen.", "zu + Infinitiv в конце."),
        (["Sie", "fährt", "jeden", "Tag", "schnell", "nach", "Hause."], "Sie fährt jeden Tag schnell nach Hause.", "Temporal → Modal → Lokal."),
        (["Ich", "danke", "Ihnen", "sehr", "für", "Ihre", "Hilfe."], "Ich danke Ihnen sehr für Ihre Hilfe.", "danken + Dat. + für + Akk."),
        (["Am", "Samstag", "haben", "wir", "einen", "Ausflug", "gemacht."], "Am Samstag haben wir einen Ausflug gemacht.", "Обстоятельство на 1 месте → инверсия."),
        (["Seitdem", "er", "hier", "wohnt,", "spricht", "er", "besser."], "Seitdem er hier wohnt, spricht er besser.", "Nebensatz с seitdem."),
        (["Ich", "kann", "leider", "nicht", "zur", "Party", "kommen."], "Ich kann leider nicht zur Party kommen.", "Рамка können ... kommen."),
        (["Bevor", "du", "gehst,", "schließe", "bitte", "das", "Fenster."], "Bevor du gehst, schließe bitte das Fenster.", "Nebensatz с bevor + императив."),
        (["Die", "Tür", "wurde", "von", "dem", "Arbeiter", "repariert."], "Die Tür wurde von dem Arbeiter repariert.", "Passiv с von + Dat."),
        (["Gestern", "wollte", "ich", "meine", "Freundin", "im", "Café", "treffen."], "Gestern wollte ich meine Freundin im Café treffen.", "Präteritum модального глагола."),
        (["Ich", "freue", "mich", "darüber,", "dass", "du", "kommst."], "Ich freue mich darüber, dass du kommst.", "Korrelat darüber + dass."),
    ]
    for tokens, correct, expl in de_orders:
        q.append(_make_order(
            next_id(), "DE", ["goethe", "osd", "telc"], "B1", "Syntax · Word Order",
            "Соберите правильное немецкое предложение:",
            tokens, correct, "Помните о позиции глагола (Pos. 2 / конец в Nebensatz).", expl, rng,
        ))

    q.extend(build_de_extra(rng, next_id, {
        "mc": _make_mc,
        "fill": _make_fill,
        "err": _make_err,
        "order": _make_order,
        "tr": _make_tr,
        "dist": _sample_distractors,
    }))
    return {"tracks": tracks, "questions": q}


# ---------------------------------------------------------------------------
# FRENCH (250 tasks: B1-B2 / DELF-DALF)
# ---------------------------------------------------------------------------

def build_fr(rng: random.Random) -> dict[str, Any]:
    tracks = [
        {"id": "delf-a1a2", "name": "DELF A1 / A2", "subtitle": "A1–A2 · Артикли, глаголы и базовые фразы", "levels": ["A1", "A2"]},
        {"id": "delf", "name": "DELF B1 / B2", "subtitle": "B1–B2 · Grammaire, Lexique & Syntaxe", "levels": ["B1", "B2"]},
        {"id": "dalf", "name": "DALF C1", "subtitle": "C1 · Nuances, Connecteurs & Précision", "levels": ["C1"]},
    ]
    q: list[dict[str, Any]] = []
    idx = 0

    def next_id() -> str:
        nonlocal idx
        idx += 1
        return f"fr-q{idx:03d}"

    # 1. Grammar & Tenses (65 items: 45 MC + 20 fill-blank)
    fr_gram_mc = [
        ("Hier soir, Sophie ___ au théâtre avec sa sœur.", "est allée", ["a allé", "est allé", "a allée"], "B1", "Tenses · Passé Composé", "aller спрягается с être и согласуется в ж.р.: est allée."),
        ("Quand nous ___ petits, nous passions l'été en Bretagne.", "étions", ["sommes", "avons été", "serons"], "B1", "Tenses · Imparfait", "Фон и привычка в прошлом → Imparfait."),
        ("Tout à coup, la lumière ___ pendant le dîner.", "s'est éteinte", ["s'éteignait", "s'éteint", "est éteint"], "B1", "Tenses · Passé Composé", "Внезапное однократное событие → Passé Composé (возвратный глагол с être)."),
        ("Il pleuvait fort quand je ___ de la gare.", "suis sorti", ["sortais", "ai sorti", "sortirai"], "B1", "Tenses · Passé Composé", "Прерывающее фон действие → Passé Composé."),
        ("Elles se ___ rencontrées lors d'un séminaire à Lyon.", "sont", ["ont", "avaient", "étaient"], "B1", "Tenses · Passé Composé", "Возвратные глаголы спрягаются с être."),
        ("Quand j'___ le rapport, je te l'enverrai.", "aurai fini", ["finis", "finirai", "ai fini"], "C1", "Tenses · Futur Antérieur", "Предбудущее после quand → Futur Antérieur."),
        ("Dès qu'il ___, nous commencerons la réunion.", "arrivera", ["arrive", "va arriver", "est arrivé"], "B1", "Tenses · Futur Simple", "После dès que о будущем → Futur Simple."),
        ("Il a affirmé qu'il ___ déjà lu ce dossier.", "avait", ["a", "eut", "aura"], "B2", "Tenses · Plus-que-parfait", "Согласование времен в прошлом → Plus-que-parfait."),
        ("L'an prochain, je ___ mes études en Belgique.", "continuerai", ["continuais", "continue", "ai continué"], "B1", "Tenses · Futur Simple", "Запланированное будущее → Futur Simple."),
        ("Nous ___ en train de dîner lorsque tu as appelé.", "étions", ["sommes", "avons été", "serions"], "B1", "Tenses · Imparfait", "être en train de в прошлом → Imparfait."),
        ("Il faut que tu ___ plus attentif aux délais.", "sois", ["es", "seras", "étais"], "B1", "Grammar · Subjonctif", "После il faut que → Subjonctif от être (sois)."),
        ("Bien qu'il ___ fatigué, il a terminé la présentation.", "soit", ["est", "était", "sera"], "B2", "Grammar · Subjonctif", "bien que всегда требует Subjonctif."),
        ("Je doute qu'elle ___ venir ce soir.", "puisse", ["peut", "pourra", "pouvait"], "B2", "Grammar · Subjonctif", "После douter que → Subjonctif от pouvoir (puisse)."),
        ("Il est essentiel que vous ___ vos arguments.", "sachiez", ["savez", "saurez", "saviez"], "C1", "Grammar · Subjonctif", "Subjonctif от savoir (vous) → sachiez."),
        ("Avant que le train ___, appelle-moi.", "parte", ["part", "partira", "est parti"], "B2", "Grammar · Subjonctif", "avant que управляет Subjonctif (parte)."),
        ("J'aimerais que nous ___ plus tôt demain.", "partions", ["partons", "partirons", "partirions"], "B2", "Grammar · Subjonctif", "Subjonctif от partir (nous) → partions."),
        ("À condition qu'il ___ beau, nous pique-niquerons.", "fasse", ["fait", "fera", "faisait"], "B2", "Grammar · Subjonctif", "à condition que + Subjonctif (faire → fasse)."),
        ("Je cherche un stage qui ___ bien rémunéré.", "soit", ["est", "sera", "était"], "C1", "Grammar · Subjonctif", "Поиск желаемого (неопределенного) → Subjonctif."),
        ("Si j'avais plus de temps, j'___ le violon.", "apprendrais", ["apprenais", "apprendrai", "ai appris"], "B1", "Grammar · Conditionnel", "Si + Imparfait → Conditionnel Présent."),
        ("Si tu étais parti plus tôt, tu ___ le train.", "aurais pris", ["prendrais", "as pris", "avais pris"], "B2", "Grammar · Conditionnel", "Si + Plus-que-parfait → Conditionnel Passé."),
        ("À ta place, je ___ ce poste sans hésiter.", "accepterais", ["accepte", "accepterai", "ai accepté"], "B1", "Grammar · Conditionnel", "Совет с À ta place → Conditionnel Présent."),
        ("Tu ___ moins travailler tard le soir.", "devrais", ["dois", "devras", "devais"], "B1", "Grammar · Conditionnel", "Мягкий совет → devrais."),
        ("Selon la presse, l'accord ___ signé demain.", "serait", ["est", "était", "a été"], "C1", "Grammar · Conditionnel", "Conditionnel журналистский (неподтвержденный факт)."),
        ("Je n'ai plus de café, je vais ___ acheter.", "en", ["y", "le", "lui"], "B1", "Grammar · Pronoms", "en заменяет существительное с частичным артиклем / de."),
        ("Tu vas souvent à Marseille ? — Oui, j'___ vais tous les étés.", "y", ["en", "lui", "le"], "B1", "Grammar · Pronoms", "y заменяет место (à Marseille)."),
        ("Il a téléphoné à ses parents ? — Oui, il ___ a téléphoné.", "leur", ["les", "lui", "en"], "B1", "Grammar · Pronoms", "téléphoner à quelqu'un (COI мн.ч.) → leur."),
        ("Cette série ? Je ___ ai regardée en deux jours.", "l'", ["lui", "en", "y"], "B1", "Grammar · Pronoms", "COD (la) перед гласной → l'; причастие согласовано (regardée)."),
        ("C'est un projet ___ je suis particulièrement fier.", "dont", ["que", "qui", "où"], "B2", "Grammar · Relatifs", "être fier DE → относительное местоимение dont."),
        ("La ville ___ j'ai grandi est très calme.", "où", ["que", "dont", "qui"], "B1", "Grammar · Relatifs", "Указание места → où."),
        ("Voici l'article ___ le professeur a recommandé.", "que", ["qui", "dont", "où"], "B1", "Grammar · Relatifs", "Прямое дополнение → que."),
        ("C'est l'outil ___ permet de gagner du temps.", "qui", ["que", "dont", "où"], "B1", "Grammar · Relatifs", "Подлежащее придаточного → qui."),
        ("Les collègues avec ___ je travaille sont efficaces.", "lesquels", ["qui", "que", "dont"], "B2", "Grammar · Relatifs", "После предлога для мн.ч. (муж.) → lesquels (или qui для людей; здесь точная форма lesquels)."),
        ("Il ne boit ___ vin ___ bière.", "ni ... ni", ["pas ... plus", "plus ... jamais", "ne ... que"], "B2", "Grammar · Négation", "Двойное отрицание: ni ... ni."),
        ("Il n'y a ___ personne dans la salle.", "plus", ["pas", "rien", "ni"], "B1", "Grammar · Négation", "ne ... plus personne (уже никого)."),
        ("Je n'ai rencontré ___ intéressant à la soirée.", "rien d'", ["pas de", "aucun", "plus"], "B2", "Grammar · Négation", "rien + de + прилагательное м.р. ед.ч."),
        ("Elle a ___ envie de voyager que son frère.", "autant d'", ["aussi de", "plus de que", "tant que"], "B2", "Grammar · Comparatifs", "Сравнение существительных: autant de ... que."),
        ("Ce rapport est ___ clair que le précédent.", "aussi", ["autant", "plus", "si"], "B1", "Grammar · Comparatifs", "Сравнение прилагательных: aussi + adj. + que."),
        ("C'est le ___ bon restaurant du quartier.", "meilleur", ["mieux", "plus bon", "bien"], "B1", "Grammar · Comparatifs", "Превосходная степень от bon — le meilleur."),
        ("Il s'exprime ___ en français qu'en allemand.", "mieux", ["meilleur", "plus bien", "bon"], "B1", "Grammar · Comparatifs", "Наречие от bien → mieux."),
        ("En ___ ses efforts, il a réussi le concours.", "redoublant", ["redoubler", "redoublé", "redoublait"], "B2", "Grammar · Gérondif", "Gérondif: en + основа nous -ant (способ действия)."),
        ("Ce musée a été ___ en 1986.", "inauguré", ["inaugurer", "inaugurée", "inaugurés"], "B2", "Grammar · Passif", "Passif: musée (м.р. ед.ч.) → inauguré."),
        ("Les décisions seront ___ demain matin.", "annoncées", ["annoncé", "annoncer", "annoncés"], "B2", "Grammar · Passif", "décisions (ж.р. мн.ч.) → annoncées."),
        ("Il m'a demandé ___ j'étais disponible vendredi.", "si", ["que", "est-ce que", "quand que"], "B1", "Grammar · Discours indirect", "Общий вопрос в косвенной речи → si."),
        ("Je regrette ___ ne pas avoir accepté cette offre.", "de", ["à", "pour", "par"], "B2", "Grammar · Prépositions", "regretter DE + infinitif."),
        ("Elle a fini ___ convaincre toute l'équipe.", "par", ["de", "à", "avec"], "B2", "Grammar · Prépositions", "finir par + infinitif — в конце концов сделать."),
    ]
    for sent, correct, dist, level, cat, expl in fr_gram_mc:
        opts = dist + [correct]
        rng.shuffle(opts)
        q.append(_make_mc(
            next_id(), "FR", ["delf", "dalf"] if level != "B1" else ["delf"], level, cat,
            "Выберите грамматически верную форму:", sent, opts, correct,
            "Проверьте время, наклонение, согласование или местоимение.", expl,
        ))

    fr_fill = [
        ("Il faut que nous ___ (aller) à la banque avant midi.", "allions", "B2", "Subjonctif", "Subjonctif от aller (nous) → allions."),
        ("Je voudrais que tu ___ (venir) avec moi.", "viennes", "B2", "Subjonctif", "Subjonctif от venir (tu) → viennes."),
        ("Elle est ___ (partir) tôt ce matin.", "partie", "B1", "Passé Composé", "С être причастие согласуется в ж.р.: partie."),
        ("Ils sont ___ (rester) à Nice une semaine.", "restés", "B1", "Passé Composé", "С être причастие согласуется во мн.ч.: restés."),
        ("Je n'ai pas ___ (des/de) monnaie pour le parking.", "de", "B1", "Négation", "После отрицания des/de la переходит в de."),
        ("Il ne mange jamais ___ (du/de) sucre.", "de", "B1", "Négation", "После ne... jamais частичный артикль → de."),
        ("Si j'___ (être) toi, j'accepterais.", "étais", "B1", "Conditionnel", "Si + Imparfait (étais)."),
        ("Demain, nous ___ (être) à Paris dès huit heures.", "serons", "B1", "Futur Simple", "Основа être в Futur Simple: ser- → serons."),
        ("Ils ___ (avoir) beaucoup de succès avec ce projet.", "auront", "B1", "Futur Simple", "Основа avoir в Futur Simple: aur- → auront."),
        ("L'an prochain, tu ___ (faire) un stage à Bruxelles.", "feras", "B1", "Futur Simple", "Основа faire в Futur Simple: fer- → feras."),
        ("J'___ (aller) en Espagne l'été prochain.", "irai", "B1", "Futur Simple", "Основа aller в Futur Simple: ir- → irai."),
        ("C'est la maison ___ je rêve depuis longtemps.", "dont", "B2", "Relatifs", "rêver DE → dont."),
        ("Tu penses à ton examen ? — Oui, j'___ pense.", "y", "B1", "Pronoms", "penser à + неодуш. → y."),
        ("Vous parlez de ce projet ? — Oui, nous ___ parlons.", "en", "B1", "Pronoms", "parler DE + неодуш. → en."),
        ("Bien qu'il ___ (avoir) raison, personne ne l'écoute.", "ait", "C1", "Subjonctif", "Subjonctif от avoir (il) → ait."),
        ("Pourvu qu'il ___ (faire) beau samedi !", "fasse", "B2", "Subjonctif", "pourvu que + Subjonctif (fasse)."),
        ("Sans que tu le ___ (savoir), il a réglé la facture.", "saches", "C1", "Subjonctif", "sans que + Subjonctif от savoir (saches)."),
        ("Il est parti sans ___ (dire) au revoir.", "dire", "B1", "Prépositions", "sans + infinitif."),
        ("Elle s'intéresse ___ l'économie durable.", "à", "B1", "Prépositions", "s'intéresser à."),
        ("Ce livre a été écrit ___ un auteur québécois.", "par", "B1", "Passif", "Агент действия в пассиве → par."),
    ]
    for sent, ans, level, cat, expl in fr_fill:
        q.append(_make_fill(
            next_id(), "FR", ["delf", "dalf"] if level != "B1" else ["delf"], level, f"Grammar · {cat}",
            "Впишите правильную форму / слово:", sent, ans,
            "Внимание на основу, согласование и предлог.", expl,
        ))

    # 2. Vocabulary & Connecteurs (60 MCQs)
    fr_vocab_mc = [
        ("Ce secteur connaît une croissance ___; personne ne l'avait prévue.", "fulgurante", ["faible", "lente", "bénigne"], "C1", "fulgurant(e) — стремительный"),
        ("Le gouvernement souhaite ___ l'usage des transports en commun.", "encourager", ["interdire", "entraver", "négliger"], "B1", "encourager — поощрять"),
        ("Il est nécessaire de ___ des mesures concrètes contre le gaspillage.", "prendre", ["faire", "mettre", "donner"], "B1", "prendre des mesures — принять меры"),
        ("Cette réforme soulève de nombreuses ___ parmi les citoyens.", "inquiétudes", ["réussites", "habitudes", "remises"], "B2", "soulever des inquiétudes — вызывать опасения"),
        ("Le télétravail permet de mieux ___ vie privée et vie professionnelle.", "concilier", ["diviser", "oublier", "détruire"], "C1", "concilier — совмещать, согласовывать"),
        ("La météo prévoit une ___ sensible des températures demain.", "baisse", ["hausse de pluie", "pause", "perte"], "B2", "une baisse sensible — ощутимое снижение"),
        ("Les résultats confirment l'___ de cette stratégie.", "efficacité", ["ennui", "absence", "lenteur"], "B2", "efficacité — эффективность"),
        ("L'entreprise a décidé de ___ son équipe commerciale.", "renforcer", ["retarder", "réduire au silence", "dissimuler"], "B2", "renforcer — укрепить"),
        ("Malgré la crise, cette PME reste ___.", "rentable", ["fragile", "obsolète", "opaque"], "B2", "rentable — рентабельный"),
        ("Il faut ___ les sources avant de publier un article.", "vérifier", ["ignorer", "cacher", "exagérer"], "B1", "vérifier — проверять"),
        ("Ce quartier a connu une véritable ___ urbaine.", "transformation", ["panne", "défaite", "réclamation"], "B2", "transformation — преобразование"),
        ("Le projet a été ___ faute de financement suffisant.", "suspendu", ["célébré", "accéléré", "achevé"], "C1", "suspendu — приостановлен"),
        ("Cette décision a un ___ direct sur l'emploi local.", "impact", ["retard", "souvenir", "doute"], "B1", "avoir un impact sur"),
        ("Son discours était à la fois clair et ___.", "convaincant", ["confus", "banal", "flou"], "B2", "convaincant — убедительный"),
        ("Nous devons ___ nos dépenses énergétiques cet hiver.", "maîtriser", ["augmenter", "amplifier", "ignorer"], "C1", "maîtriser — контролировать, сдерживать"),
        ("La ___ des données personnelles est devenue une priorité.", "protection", ["vente", "suppression totale", "fuite"], "B1", "protection des données"),
        ("Ce logiciel est particulièrement ___ pour les débutants.", "intuitif", ["compliqué", "lourd", "obsolète"], "B2", "intuitif — интуитивно понятный"),
        ("Le maire a présenté un plan ___ pour la rénovation du port.", "ambitieux", ["médiocre", "timide", "vague"], "B2", "ambitieux — амбициозный"),
        ("En raison d'un incident technique, le vol est ___.", "retardé", ["annulé hier", "avancé de force", "gratuit"], "B1", "retardé — задержан"),
        ("Cet argument manque de ___ pour convaincre le jury.", "pertinence", ["bruit", "poids physique", "hasard"], "C1", "pertinence — уместность, релевантность"),
        ("Les consommateurs sont de plus en plus ___ aux labels écologiques.", "sensibles", ["hostiles", "sourds", "indifférents"], "B2", "sensible à — восприимчивый к"),
        ("Il s'agit d'un ___ majeur pour la transition énergétique.", "enjeu", ["jouet", "loisir", "détail"], "C1", "enjeu majeur — ключевая задача / ставка"),
        ("L'association lutte contre l'___ sociale des personnes âgées.", "isolement", ["animation", "solidarité", "mobilité"], "B2", "isolement social — социальная изоляция"),
        ("Il a su ___ la situation avec beaucoup de calme.", "gérer", ["aggraver", "fuir", "nier"], "B1", "gérer — справляться, управлять"),
        ("La demande dépasse largement l'___ disponible.", "offre", ["facture", "pluie", "grève"], "B2", "l'offre et la demande — спрос и предложение"),
        ("Cette habitude est ___ pour la santé sur le long terme.", "nocive", ["bénéfique", "neutre", "utile"], "C1", "nocif/nocive — вредный"),
        ("La négociation a ___ à un compromis satisfaisant.", "abouti", ["échoué", "renoncé", "tardé"], "C1", "aboutir à — привести к (результату)"),
        ("Nous avons besoin d'un calendrier ___ et réaliste.", "précis", ["flou", "hasardeux", "absent"], "B1", "précis — точный"),
        ("Les experts ___ une reprise progressive au printemps.", "prévoient", ["refusent", "cachent", "regrettent"], "B2", "prévoir — прогнозировать"),
        ("Le débat a mis en ___ les limites de l'ancien modèle.", "lumière", ["ombre", "nuit", "poche"], "C1", "mettre en lumière — высветить, выявить"),
        ("Il est préférable d'___ un ton neutre dans un courriel officiel.", "adopter", ["crier", "perdre", "jeter"], "B2", "adopter un ton — выбрать тон"),
        ("Cette innovation risque de ___ le marché traditionnel.", "bouleverser", ["endormir", "ralentir", "répéter"], "C1", "bouleverser — перевернуть, потрясти"),
        ("L'auteur ___ la question sous un angle original.", "aborde", ["enterre", "ferme", "efface"], "C1", "aborder une question — затронуть вопрос"),
        ("Le budget a été ___ à la hausse cette année.", "révisé", ["cassé", "brûlé", "gommé"], "B2", "réviser à la hausse — пересмотреть в сторону повышения"),
        ("Un bon résumé doit rester ___ et fidèle au texte.", "concis", ["interminable", "confus", "bavard"], "C1", "concis — лаконичный"),
        ("La ville a ___ un nouveau système de vélos en libre-service.", "déployé", ["démoli", "caché", "refusé"], "B2", "déployer — развернуть, внедрить"),
        ("Faux ami : « actuellement » означает...", "в настоящее время", ["фактически", "действительно", "случайно"], "B2", "actuellement ≠ actually (en fait)."),
        ("Faux ami : « éventuellement » означает...", "возможно, при случае", ["в конце концов", "окончательно", "непременно"], "C1", "éventuellement ≠ eventually (finalement)."),
        ("Faux ami : « sensible » означает...", "чувствительный", ["разумный", "спокойный", "скучный"], "B2", "sensible ≠ sensible EN (raisonnable)."),
        ("Faux ami : « librairie » означает...", "книжный магазин", ["библиотека", "лаборатория", "архив"], "B1", "Библиотека = bibliothèque; librairie = книжный магазин."),
        # 20 Connecteurs logiques (B2-C1)
        ("Ce projet est coûteux ; ___, il est indispensable.", "néanmoins", ["donc", "ainsi", "puisque"], "C1", "néanmoins — тем не менее."),
        ("Les villes s'étendent ; ___, les zones rurales se dépeuplent.", "en revanche", ["parce que", "afin que", "pendant"], "C1", "en revanche — зато, напротив."),
        ("Il s'est levé tôt ___ ne pas rater son train.", "afin de", ["malgré", "tandis que", "donc"], "B2", "afin de + infinitif (цель)."),
        ("Le trafic a augmenté ; ___, la pollution est plus élevée.", "par conséquent", ["cependant", "bien que", "malgré"], "B2", "par conséquent — следовательно."),
        ("Je travaille le matin, ___ mon frère préfère le soir.", "tandis que", ["car", "puisque", "donc"], "B2", "tandis que — в то время как (контраст)."),
        ("Il n'est pas venu ___ sa maladie.", "à cause de", ["grâce à", "bien que", "pourtant"], "B1", "à cause de — из-за (негатив)."),
        ("Nous avons réussi ___ votre aide précieuse.", "grâce à", ["à cause de", "malgré", "sans"], "B1", "grâce à — благодаря (позитив)."),
        ("Ce modèle est rapide ; ___, il consomme peu d'énergie.", "de surcroît", ["pourtant", "néanmoins", "sinon"], "C1", "de surcroît — к тому же, более того."),
        ("Le contrat est signé ; ___ faut-il encore le respecter.", "encore", ["déjà", "jamais", "rien"], "C1", "encore faut-il — нужно еще (уточнение)."),
        ("___ le mauvais temps, la course a eu lieu.", "Malgré", ["Bien que", "Alors que", "Puisque"], "B1", "Malgré + существительное."),
        ("Il est compétent ; ___, il manque parfois d'expérience.", "toutefois", ["donc", "car", "afin de"], "C1", "toutefois — однако."),
        ("___ tu es déjà là, aide-moi à ranger la salle.", "Puisque", ["Bien que", "Malgré", "Afin que"], "B2", "puisque — поскольку (очевидная причина)."),
        ("En ___, le bilan de l'année reste positif.", "somme", ["plus", "moins", "bas"], "C1", "en somme — в целом, в итоге."),
        ("Il n'a pas révisé ; ___ il a échoué à l'examen.", "c'est pourquoi", ["pourtant", "malgré", "bien que"], "B1", "c'est pourquoi — вот почему."),
        ("___ résumer, trois mesures sont prioritaires.", "Pour", ["Par", "Dans", "Sur"], "B1", "pour résumer — подытоживая."),
        ("Cette option est chère ; ___, elle offre une garantie totale.", "en contrepartie", ["à cause de", "alors", "donc"], "C1", "en contrepartie — взамен, с другой стороны."),
        ("Il parle peu ; ___, chacune de ses remarques est utile.", "en effet", ["sinon", "pourquoi", "pourvu que"], "B2", "впрочем, проверьте лучшее слово!"),  # replaced below
        ("Partez maintenant, ___ vous arriverez en retard.", "sinon", ["ainsi", "puisque", "donc"], "B1", "sinon — иначе."),
        ("Il accepte la mission, ___ devoir voyager souvent.", "quitte à", ["malgré", "afin de", "pourtant"], "C1", "quitte à + infinitif — даже ценой того, чтобы."),
        ("Les prix ont baissé ; ___ dit, la qualité demeure excellente.", "cela", ["ceci", "rien", "tout"], "C1", "cela dit — тем не менее / при этом."),
    ]
    fr_vocab_mc[56] = ("Il parle peu ; ___, chacune de ses remarques est pertinente.", "cependant", ["donc", "afin de", "car"], "B2", "cependant — однако (контраст).")
    for sent, correct, dist, level, expl in fr_vocab_mc:
        opts = dist + [correct]
        rng.shuffle(opts)
        q.append(_make_mc(
            next_id(), "FR", ["delf", "dalf"] if level != "B1" else ["delf"], level, "Vocabulary · Lexique",
            "Выберите наиболее точное слово или связку:", sent, opts, correct,
            "Учитывайте смысл и стиль (DELF B1–B2 / DALF C1).", expl,
        ))

    # 3. Translation RU -> FR (55 items: 35 MC + 20 written)
    fr_tr_mc = [
        ("Тем не менее / однако (формально)", "néanmoins", ["donc", "parce que", "grâce à"], "C1", "néanmoins — тем не менее."),
        ("Несмотря на дождь (перед сущ.)", "malgré la pluie", ["bien que la pluie", "malgré qu'il pleut", "cependant la pluie"], "B1", "malgré + существительное."),
        ("Хотя он устал (с Subjonctif)", "bien qu'il soit fatigué", ["malgré qu'il est fatigué", "bien qu'il est fatigué", "pendant qu'il soit fatigué"], "B2", "bien que + Subjonctif."),
        ("Благодаря вашей помощи", "grâce à votre aide", ["à cause de votre aide", "malgré votre aide", "avec de votre aide"], "B1", "grâce à — благодаря."),
        ("Следовательно / таким образом", "par conséquent", ["cependant", "bien que", "tandis que"], "B2", "par conséquent."),
        ("С другой стороны / зато", "en revanche", ["en effet", "en somme", "à cause de"], "C1", "en revanche."),
        ("Принять меры", "prendre des mesures", ["faire des mesures", "mettre des mesures", "donner des mesures"], "B1", "prendre des mesures."),
        ("Надо, чтобы ты сделал это.", "Il faut que tu le fasses.", ["Il faut que tu le fais.", "Il faut que tu le feras.", "Il faut tu le fais."], "B2", "il faut que + Subjonctif (fasses)."),
        ("Если бы у меня было время, я бы пришел.", "Si j'avais le temps, je viendrais.", ["Si j'aurais le temps, je viendrais.", "Si j'ai le temps, je viendrais.", "Si j'avais le temps, je viens."], "B1", "Si + Imparfait → Conditionnel."),
        ("У меня больше нет времени.", "Je n'ai plus de temps.", ["Je n'ai pas plus du temps.", "Je n'ai plus du temps.", "Je ne pas ai de temps."], "B1", "ne ... plus de."),
        ("Она уехала вчера.", "Elle est partie hier.", ["Elle a parti hier.", "Elle est parti hier.", "Elle avait parti hier."], "B1", "partir с être + согласование ж.р."),
        ("В настоящее время", "actuellement", ["éventuellement", "couramment", "précédemment"], "B2", "actuellement = сейчас."),
        ("Зато / взамен", "en contrepartie", ["en retard", "en train", "en bas"], "C1", "en contrepartie."),
        ("Затронуть тему / вопрос", "aborder une question", ["casser une question", "fermer une question", "tomber une question"], "C1", "aborder une question."),
        ("В целом / в итоге", "en somme", ["en fait", "en plus", "en vain"], "C1", "en somme."),
        ("Совмещать работу и семью", "concilier travail et famille", ["mélanger travail et famille", "diviser travail et famille", "quitter travail et famille"], "C1", "concilier."),
        ("Повысить уровень", "élever le niveau", ["baisser le niveau", "perdre le niveau", "cacher le niveau"], "B2", "élever / augmenter le niveau."),
        ("Высшая точка / ключевая ставка", "un enjeu majeur", ["un jeu mineur", "un détail simple", "une pause longue"], "C1", "un enjeu majeur."),
        ("Я с ним часто разговариваю.", "Je lui parle souvent.", ["Je le parle souvent.", "Je parle lui souvent.", "Je lui parle lui."], "B1", "parler à quelqu'un → COI lui."),
        ("Я вижу его каждый день.", "Je le vois tous les jours.", ["Je lui vois tous les jours.", "Je vois le tous les jours.", "Je en vois tous les jours."], "B1", "voir quelqu'un → COD le."),
        ("Она туда часто ходит.", "Elle y va souvent.", ["Elle en va souvent.", "Elle lui va souvent.", "Elle va y souvent."], "B1", "y перед глаголом."),
        ("У меня их три.", "J'en ai trois.", ["J'y ai trois.", "Je les ai trois.", "J'ai trois de eux."], "B1", "en заменяет количественное дополнение."),
        ("Убедительный аргумент", "un argument convaincant", ["un argument banal", "un argument faux", "un argument vide"], "B2", "convaincant."),
        ("Замедлить / помешать проекту", "entraver le projet", ["accélérer le projet", "encourager le projet", "valider le projet"], "C1", "entraver."),
        ("Прежде чем уйти...", "avant de partir...", ["avant que partir...", "malgré partir...", "depuis partir..."], "B2", "avant de + infinitif (одно подлежащее)."),
        ("По сравнению с прошлым годом", "par rapport à l'année dernière", ["en face de l'année dernière", "chez l'année dernière", "grâce à l'année dernière"], "B2", "par rapport à."),
        ("В первую очередь", "en premier lieu", ["en dernier lieu", "en bas lieu", "au premier pied"], "B2", "en premier lieu."),
        ("По моему мнению", "à mon avis", ["en mon avis", "sur mon avis", "par mon avis"], "B1", "à mon avis."),
        ("На самом деле", "en fait", ["actuellement", "bientôt", "jamais"], "B1", "en fait."),
        ("Краткий и ясный", "concis et clair", ["long et flou", "bavard et dur", "lent et vide"], "C1", "concis et clair."),
        ("Я бы хотел забронировать столик.", "Je voudrais réserver une table.", ["Je veux réserve une table.", "Je voudrais réserver un table.", "Je vais réservé une table."], "B1", "Je voudrais + infinitif."),
        ("Это зависит от контекста.", "Cela dépend du contexte.", ["Cela dépend au contexte.", "Cela dépend le contexte.", "Cela dépend sur le contexte."], "B1", "dépendre DE (de + le = du)."),
        ("Без всякого сомнения", "sans aucun doute", ["sans pas de doute", "avec aucun doute", "sans rien doute"], "B2", "sans aucun doute."),
        ("Пересмотреть бюджет", "réviser le budget", ["casser le budget", "oublier le budget", "fuir le budget"], "B2", "réviser le budget."),
        ("Проверить информацию", "vérifier l'information", ["mentir l'information", "perdre l'information", "douter l'information"], "B1", "vérifier l'information."),
    ]
    for ru, correct, dist, level, expl in fr_tr_mc:
        opts = dist + [correct]
        rng.shuffle(opts)
        q.append(_make_tr(
            next_id(), "FR", ["delf", "dalf"] if level != "B1" else ["delf"], level, "Translation",
            "Выберите точный перевод (RU → FR):", ru, correct,
            "Обратите внимание на предлоги, Subjonctif и faux amis.", expl, options=opts,
        ))

    fr_tr_written = [
        ("несмотря на (1 слово, предлог)", "malgré", [], "B1", "malgré + noun."),
        ("благодаря (2 слова)", "grâce à", [], "B1", "grâce à."),
        ("из-за (3 слова)", "à cause de", [], "B1", "à cause de."),
        ("тем не менее (1 слово, формально)", "néanmoins", ["toutefois", "cependant"], "C1", "néanmoins / toutefois / cependant."),
        ("принять меры (3 слова)", "prendre des mesures", [], "B1", "prendre des mesures."),
        ("по моему мнению (3 слова)", "à mon avis", ["selon moi"], "B1", "à mon avis."),
        ("в настоящее время (1 слово)", "actuellement", [], "B2", "actuellement."),
        ("на самом деле (2 слова)", "en fait", [], "B1", "en fait."),
        ("без сомнения (2 слова)", "sans doute", ["sans aucun doute"], "B1", "sans (aucun) doute."),
        ("следовательно (2 слова)", "par conséquent", ["donc"], "B2", "par conséquent."),
        ("зато / напротив (2 слова)", "en revanche", [], "C1", "en revanche."),
        ("по сравнению с (3 слова)", "par rapport à", [], "B2", "par rapport à."),
        ("чтобы (перед инфинитивом, 2 слова)", "afin de", ["pour"], "B2", "afin de + infinitif."),
        ("проверить (1 слово, инфинитив)", "vérifier", ["contrôler"], "B1", "vérifier."),
        ("убедительный (1 слово, м.р.)", "convaincant", [], "B2", "convaincant."),
        ("лаконичный (1 слово, м.р.)", "concis", [], "C1", "concis."),
        ("рентабельный (1 слово)", "rentable", [], "B2", "rentable."),
        ("зависеть от (2 слова, инфинитив)", "dépendre de", [], "B1", "dépendre de."),
        ("в целом / в итоге (2 слова)", "en somme", ["en bref"], "C1", "en somme."),
        ("книжный магазин (2 слова с артиклем)", "une librairie", ["la librairie", "librairie"], "B1", "la/une librairie."),
    ]
    for ru, correct, acc, level, expl in fr_tr_written:
        q.append(_make_tr(
            next_id(), "FR", ["delf", "dalf"] if level != "B1" else ["delf"], level, "Translation",
            "Переведите на французский:", ru, correct,
            "Используйте естественную экзаменационную лексику.", expl, accepted=acc or None,
        ))

    # 4. Error Correction (40 items)
    fr_errors = [
        ("Si j'aurais le temps, je viendrais.", "j'avais", ["avais", "si j'avais le temps, je viendrais"], "B1", "В si-clause нельзя Conditionnel → Imparfait."),
        ("Il faut que tu fais tes devoirs.", "fasses", ["que tu fasses"], "B2", "il faut que + Subjonctif (fasses)."),
        ("Elle a allé au cinéma hier soir.", "est allée", ["allée"], "B1", "aller спрягается с être + согласование."),
        ("Je n'ai pas des amis dans cette ville.", "d'", ["de", "d'amis", "pas d'amis"], "B1", "После отрицания des → d' перед гласной."),
        ("Malgré qu'il pleut, nous sortons.", "Bien qu'il pleuve", ["malgré la pluie", "bien qu'il pleuve"], "C1", "Конструкция malgré que стилистически ошибочна; используй bien que + Subjonctif."),
        ("Je lui vois souvent au bureau.", "le", ["le vois", "la", "je le vois"], "B1", "voir — прямой переходный глагол (COD le/la)."),
        ("Je le téléphone tous les dimanches.", "lui", ["lui téléphone", "je lui téléphone"], "B1", "téléphoner à quelqu'un → COI lui."),
        ("Quand je vais arriver, je t'appellerai.", "j'arriverai", ["arriverai"], "B1", "После quand о будущем → Futur Simple."),
        ("C'est le livre que j'ai besoin.", "dont", ["dont j'ai besoin"], "B2", "avoir besoin DE → dont."),
        ("Il est plus bon que son frère.", "meilleur", ["plus meilleur"], "B1", "Сравнительная от bon — meilleur."),
        ("Elle parle plus bien anglais maintenant.", "mieux", [], "B1", "Сравнительная от bien — mieux."),
        ("Il est parti avant que je finis.", "finisse", ["je finisse"], "B2", "avant que + Subjonctif (finisse)."),
        ("Bien qu'il a de l'argent, il est modeste.", "ait", ["qu'il ait"], "C1", "bien que + Subjonctif от avoir (ait)."),
        ("Je suis content de toi voir.", "te", ["de te voir"], "B1", "Безударное местоимение перед глаголом → te."),
        ("Elle s'est lavé les mains — wait: Elles se sont parlé(es)?", "parlé", [], "C1", "Check sentence below."),  # fixed below
        ("Nous avons visité à Paris l'été dernier.", "visité Paris", ["paris"], "B1", "visiter — прямой переходный (без à)."),
        ("Je cherche une maison qui a un jardin (нет пока в наличии).", "ait", ["qui ait"], "C1", "Потенциальное/желаемое описание → Subjonctif."),
        ("Il ne mange pas rien le matin.", "rien", ["ne mange rien"], "B1", "Нельзя совмещать pas и rien."),
        ("C'est la raison pour laquelle je suis venu sans de retard.", "sans retard", ["sans"], "B1", "После sans артикль опускается (sans retard)."),
        ("J'ai beaucoup de des questions.", "de", ["beaucoup de questions"], "B1", "После beaucoup всегда de (без des)."),
        ("Il faut que nous savons la vérité.", "sachions", ["nous sachions"], "C1", "Subjonctif от savoir → sachions."),
        ("Si tu aurais étudié, tu aurais réussi.", "avais étudié", ["avais"], "B2", "3-й тип: Si + Plus-que-parfait (avais étudié)."),
        ("Elle est venue à la réunion malgré elle était malade.", "malgré sa maladie", ["bien qu'elle soit malade", "bien qu'elle fût malade"], "B2", "malgré + сущ. (не целое предложение)."),
        ("Tu as acheté des pommes ? — Oui, j'ai acheté trois.", "j'en ai acheté", ["en"], "B1", "Обязательное местоимение en при количестве."),
        ("Il a décidé de partir parce que il pleuvait.", "parce qu'il", ["qu'il"], "B1", "Элизия parce que + il → parce qu'il."),
        ("Les lettres que j'ai écrit sont sur la table.", "écrites", ["j'ai écrites"], "C1", "COD (les lettres) перед avoir → согласование écrites."),
        ("Je pense qu'il vienne demain.", "viendra", ["vient"], "B2", "Утвердительное penser que → Indicatif (viendra / vient)."),
        ("Après finir mon travail, je rentrerai.", "avoir fini", ["après avoir fini"], "B2", "après + infinitif passé (avoir fini)."),
        ("Je doute qu'il est honnête.", "soit", ["qu'il soit"], "B2", "douter que + Subjonctif (soit)."),
        ("Elle habite dans le France depuis trois ans.", "en France", ["en"], "B1", "Страна ж.р. → en France."),
        ("Nous allons au États-Unis en juillet.", "aux États-Unis", ["aux"], "B1", "Страна мн.ч. → aux États-Unis."),
        ("Il a oublié à fermer la porte.", "de", ["de fermer"], "B1", "oublier DE + infinitif."),
        ("Elle continue de parler de ses vacances? — Non, je ne vais pas parler à ça.", "d'en parler", ["en parler", "de cela"], "B2", "parler de → en / de cela."),
        ("Il a peur de les chiens.", "des", ["des chiens"], "B1", "Слияние de + les = des."),
        ("J'ai besoin du conseil (любой совет).", "de conseils", ["d'un conseil", "de conseil"], "B1", "После avoir besoin de неопред. des опускается → de conseils."),
        ("Tu vas au cinéma ? — Oui, je vais y.", "j'y vais", ["y vais"], "B1", "Местоимение y ставится строго перед глаголом."),
        ("Je n'aime pas le café, je préfère le thé plus.", "préfère le thé", ["mieux"], "B1", "préférer уже содержит значение «больше»."),
        ("Pendant deux ans, j'habite ici.", "Depuis", ["depuis deux ans"], "B1", "Для длящегося до сих пор действия → depuis."),
        ("Elle est plus âgée de moi.", "que", ["que moi"], "B1", "После сравнительной степени → que."),
        ("Il est interdit à fumer ici.", "de", ["de fumer"], "B1", "Il est interdit DE + infinitif."),
    ]
    fr_errors[14] = ("Elles se sont parlées toute la soirée.", "parlé", ["se sont parlé"], "C1", "parler à — косвенное дополнение, поэтому причастие parlé не согласуется.")
    for sent, correct, acc, level, expl in fr_errors:
        q.append(_make_err(
            next_id(), "FR", ["delf", "dalf"] if level != "B1" else ["delf"], level, "Grammar · Error Correction",
            "Исправьте ошибку (впишите исправленное слово или фрагмент):",
            sent, correct, acc, "Проверьте согласование, Subjonctif, местоимение или предлог.", expl,
        ))

    # 5. Word Order (30 items)
    fr_orders = [
        (["Je", "ne", "sais", "pas", "où", "il", "habite."], "Je ne sais pas où il habite.", "B1", "Порядок в косвенном вопросе прямой."),
        (["Elle", "n'a", "jamais", "visité", "ce", "musée."], "Elle n'a jamais visité ce musée.", "B1", "n' ... jamais вокруг avoir."),
        (["Je", "le", "lui", "donnerai", "demain", "matin."], "Je le lui donnerai demain matin.", "B2", "COD (le) → COI (lui)."),
        (["Nous", "ne", "les", "avons", "pas", "encore", "vus."], "Nous ne les avons pas encore vus.", "B2", "COD перед avoir + согласование vus."),
        (["Il", "ne", "faut", "pas", "oublier", "de", "signer."], "Il ne faut pas oublier de signer.", "B1", "ne ... pas вокруг faut."),
        (["Je", "m'en", "souviendrai", "toujours."], "Je m'en souviendrai toujours.", "C1", "se souvenir de → m'en."),
        (["Tu", "y", "es", "déjà", "allé", "l'an", "dernier", "?"], "Tu y es déjà allé l'an dernier ?", "B1", "y перед être."),
        (["Bien", "qu'il", "pleuve,", "nous", "sortons", "marcher."], "Bien qu'il pleuve, nous sortons marcher.", "B2", "bien que + Subjonctif."),
        (["Si", "j'avais", "su,", "je", "serais", "venu", "tôt."], "Si j'avais su, je serais venu tôt.", "B2", "3-й тип условия."),
        (["Elle", "a", "tout", "compris", "dès", "le", "début."], "Elle a tout compris dès le début.", "B1", "tout между avoir и participe passé."),
        (["Il", "n'y", "a", "plus", "rien", "dans", "le", "frigo."], "Il n'y a plus rien dans le frigo.", "B2", "n'y a plus rien."),
        (["Je", "ne", "lui", "en", "ai", "pas", "parlé."], "Je ne lui en ai pas parlé.", "C1", "COI (lui) перед en."),
        (["C'est", "un", "sujet", "dont", "on", "parle", "souvent."], "C'est un sujet dont on parle souvent.", "B2", "Относительная конструкция с dont."),
        (["Ne", "te", "dépêche", "pas,", "on", "a", "le", "temps."], "Ne te dépêche pas, on a le temps.", "B1", "Отрицательный императив: te перед глаголом."),
        (["En", "travaillant", "ensemble,", "nous", "irons", "plus", "vite."], "En travaillant ensemble, nous irons plus vite.", "B2", "Gérondif в начале фразы."),
        (["Il", "est", "essentiel", "que", "vous", "soyez", "ponctuel."], "Il est essentiel que vous soyez ponctuel.", "B2", "Subjonctif после il est essentiel que."),
        (["Nous", "y", "pensons", "depuis", "plusieurs", "mois."], "Nous y pensons depuis plusieurs mois.", "B1", "y перед глаголом."),
        (["Je", "voudrais", "vous", "en", "dire", "un", "mot."], "Je voudrais vous en dire un mot.", "C1", "Местоимения перед инфинитивом."),
        (["Elle", "est", "venue", "sans", "rien", "dire."], "Elle est venue sans rien dire.", "B2", "sans rien + infinitif."),
        (["Par", "conséquent,", "la", "réunion", "est", "reportée."], "Par conséquent, la réunion est reportée.", "B2", "Вводная связка следствия."),
        (["À", "peine", "est-il", "entré", "que", "le", "téléphone", "sonna."], "À peine est-il entré que le téléphone sonna.", "C1", "Инверсия после à peine."),
        (["Sans", "doute", "a-t-elle", "raison", "sur", "ce", "point."], "Sans doute a-t-elle raison sur ce point.", "C1", "Официальная инверсия после sans doute."),
        (["Le", "dossier", "dont", "j'ai", "besoin", "est", "prêt."], "Le dossier dont j'ai besoin est prêt.", "B2", "Relative clause с dont."),
        (["Ils", "ne", "s'y", "attendaient", "pas", "du", "tout."], "Ils ne s'y attendaient pas du tout.", "C1", "s'attendre à → ne s'y attendaient pas."),
        (["Ce", "film", "est", "bien", "meilleur", "que", "l'autre."], "Ce film est bien meilleur que l'autre.", "B1", "Усиление сравнения: bien meilleur."),
        (["Il", "m'a", "expliqué", "pourquoi", "il", "partait."], "Il m'a expliqué pourquoi il partait.", "B1", "Косвенный вопрос с pourquoi."),
        (["Donne-le-lui", "dès", "que", "tu", "le", "vois."], "Donne-le-lui dès que tu le vois.", "C1", "Императив с двойным местоимением."),
        (["Quoi", "qu'il", "arrive,", "nous", "resterons", "calmement", "unis."], "Quoi qu'il arrive, nous resterons calmement unis.", "C1", "Quoi que + Subjonctif."),
        (["Nous", "avons", "décidé", "de", "ne", "pas", "y", "aller."], "Nous avons décidé de ne pas y aller.", "B2", "ne pas перед y + infinitif."),
        (["Avant", "de", "signer,", "lisez", "chaque", "clause", "attentivement."], "Avant de signer, lisez chaque clause attentivement.", "B2", "avant de + infinitif."),
    ]
    for tokens, correct, level, expl in fr_orders:
        q.append(_make_order(
            next_id(), "FR", ["delf", "dalf"] if level != "B1" else ["delf"], level, "Syntax · Word Order",
            "Соберите правильное французское предложение:",
            tokens, correct, "Проверьте порядок местоимений и отрицания.", expl, rng,
        ))

    q.extend(build_fr_a1_a2(rng, next_id))
    return {"tracks": tracks, "questions": q}


def _starts_vowel(word: str) -> bool:
    return word[0].lower() in "aeiouyàâéèêîôùûh"


def _elide_je(verb_form: str) -> str:
    return f"J'{verb_form}" if verb_form[0].lower() in "aeiouyéèêh" else f"Je {verb_form}"


def build_fr_a1_a2(rng: random.Random, next_id: Any) -> list[dict[str, Any]]:
    """Generate 450 unique, natural French A1-A2 exercises via templates & dictionaries."""
    q: list[dict[str, Any]] = []
    tr = ["delf-a1a2"]

    # ------------------------------------------------------------------
    # 1. Articles (95 tasks): 20 def + 20 indef + 30 contracted + 25 partitive
    # ------------------------------------------------------------------
    def_nouns = [
        ("café", "m", False, "le", "J'aime beaucoup ___ café le matin."),
        ("musique", "f", False, "la", "Sophie écoute ___ musique classique."),
        ("école", "f", False, "l'", "Les enfants arrivent à ___ école à huit heures."),
        ("livres", "m", True, "les", "Paul range ___ livres sur la table."),
        ("chocolat", "m", False, "le", "Ma sœur adore ___ chocolat noir."),
        ("mer", "f", False, "la", "Nous regardons ___ mer depuis le balcon."),
        ("hôtel", "m", False, "l'", "Le taxi s'arrête devant ___ hôtel central."),
        ("vacances", "f", True, "les", "Ils préparent ___ vacances d'été."),
        ("train", "m", False, "le", "Je prends souvent ___ train pour Lyon."),
        ("banque", "f", False, "la", "Où est ___ banque la plus proche ?"),
        ("ordinateur", "m", False, "l'", "Marc allume ___ ordinateur avant la réunion."),
        ("fruits", "m", True, "les", "Nous lavons ___ fruits avant le repas."),
        ("soleil", "m", False, "le", "Aujourd'hui, ___ soleil brille dans le ciel."),
        ("plage", "f", False, "la", "En juillet, ___ plage est très animée."),
        ("histoire", "f", False, "l'", "Cette classe étudie ___ histoire de France."),
        ("étudiants", "m", True, "les", "___ étudiants travaillent à la bibliothèque."),
        ("fromage", "m", False, "le", "En France, on mange souvent ___ fromage."),
        ("télévision", "f", False, "la", "Mes parents regardent ___ télévision le soir."),
        ("appartement", "m", False, "l'", "___ appartement de Julie est très lumineux."),
        ("chaussures", "f", True, "les", "Tu préfères ___ chaussures noires ou bleues ?"),
    ]
    def_pool = ["le", "la", "l'", "les"]
    for noun, gender, is_pl, art, sent in def_nouns:
        opts = list(def_pool)
        rng.shuffle(opts)
        reason = (
            "Множественное число → les." if is_pl
            else "Перед гласной или немым h → l'." if art == "l'"
            else f"«{noun}» — {'мужского' if gender == 'm' else 'женского'} рода → {art}."
        )
        q.append(_make_mc(
            next_id(), "FR", tr, "A1", "Grammar · Articles",
            "Выберите правильный определенный артикль (le / la / l' / les):",
            sent, opts, art, "Определите род, число и первую букву слова.", reason,
        ))

    indef_nouns = [
        ("croissant", "m", False, "un", "Je voudrais ___ croissant chaud, s'il vous plaît."),
        ("table", "f", False, "une", "Il y a ___ table libre près de la fenêtre."),
        ("amis", "m", True, "des", "Claire invite ___ amis pour son anniversaire."),
        ("stylo", "m", False, "un", "Est-ce que tu as ___ stylo bleu ?"),
        ("voiture", "f", False, "une", "Mon oncle achète ___ voiture électrique."),
        ("fleurs", "f", True, "des", "Il offre ___ fleurs à sa mère."),
        ("sac", "m", False, "un", "Elle porte ___ sac en cuir noir."),
        ("maison", "f", False, "une", "Nous cherchons ___ maison avec un jardin."),
        ("tomates", "f", True, "des", "J'achète ___ tomates mûres au marché."),
        ("billet", "m", False, "un", "Paul réserve ___ billet de train pour Nice."),
        ("adresse", "f", False, "une", "Vous pouvez écrire ___ adresse e-mail ici."),
        ("gâteaux", "m", True, "des", "La pâtisserie vend ___ gâteaux délicieux."),
        ("verre", "m", False, "un", "Apporte-moi ___ verre propre, s'il te plaît."),
        ("idée", "f", False, "une", "C'est ___ idée très pratique pour l'équipe."),
        ("lunettes", "f", True, "des", "David porte ___ lunettes pour lire."),
        ("journal", "m", False, "un", "Le matin, mon père lit ___ journal local."),
        ("question", "f", False, "une", "Est-ce que je peux poser ___ question ?"),
        ("photos", "f", True, "des", "Nous prenons ___ photos devant le Louvre."),
        ("appartement", "m", False, "un", "Ils louent ___ appartement près du parc."),
        ("veste", "f", False, "une", "Mets ___ veste, il fait un peu frais dehors."),
    ]
    indef_pool = ["un", "une", "des", "du"]
    for noun, gender, is_pl, art, sent in indef_nouns:
        opts = list(indef_pool)
        rng.shuffle(opts)
        reason = (
            "Множественное число → des." if is_pl
            else f"«{noun}» — {'мужского' if gender == 'm' else 'женского'} рода → {art}."
        )
        q.append(_make_mc(
            next_id(), "FR", tr, "A1", "Grammar · Articles",
            "Выберите правильный неопределенный артикль (un / une / des):",
            sent, opts, art, "Учитывайте род и число существительного.", reason,
        ))

    # 30 contracted articles (à + le/la/l'/les → au/à la/à l'/aux)
    places = [
        ("cinéma", "au", "Je vais ___ cinéma avec Léa samedi.", "à + le = au"),
        ("plage", "à la", "Les enfants courent ___ plage.", "à + la = à la"),
        ("école", "à l'", "Lucas marche ___ école tous les matins.", "à + l' = à l' (гласная)"),
        ("États-Unis", "aux", "Mon frère travaille ___ États-Unis.", "à + les = aux"),
        ("parc", "au", "Nous pique-niquons ___ parc dimanche.", "à + le = au"),
        ("gare", "à la", "Le bus arrive ___ gare à midi.", "à + la = à la"),
        ("aéroport", "à l'", "Elle accompagne sa sœur ___ aéroport.", "à + l' = à l' (гласная)"),
        ("Pays-Bas", "aux", "Nous voyageons ___ Pays-Bas en avril.", "à + les = aux"),
        ("musée", "au", "Tu veux aller ___ musée cet après-midi ?", "à + le = au"),
        ("piscine", "à la", "Ils nagent ___ piscine municipale.", "à + la = à la"),
        ("université", "à l'", "Nina étudie le droit ___ université.", "à + l' = à l' (гласная)"),
        ("toilettes", "aux", "Excusez-moi, pour aller ___ toilettes ?", "à + les = aux"),
        ("supermarché", "au", "Papa achète du lait ___ supermarché.", "à + le = au"),
        ("boulangerie", "à la", "Je passe ___ boulangerie pour le pain.", "à + la = à la"),
        ("hôtel", "à l'", "Nous restons ___ hôtel près du lac.", "à + l' = à l' (немое h)"),
        ("bureau", "au", "Julien arrive tôt ___ bureau lundi.", "à + le = au"),
        ("bibliothèque", "à la", "Emma révise ___ bibliothèque.", "à + la = à la"),
        ("hôpital", "à l'", "Le médecin travaille ___ hôpital central.", "à + l' = à l' (немое h)"),
        ("montagnes", "aux", "En hiver, ils vont ___ montagnes.", "à + les = aux"),
        ("restaurant", "au", "On dîne ___ restaurant italien ce soir ?", "à + le = au"),
        ("pharmacie", "à la", "Va ___ pharmacie chercher les vitamines.", "à + la = à la"),
        ("arrêt", "à l'", "Attends-moi ___ arrêt de tramway.", "à + l' = à l' (гласная)"),
        ("marché", "au", "Maman va ___ marché chaque samedi.", "à + le = au"),
        ("banque", "à la", "Je dois passer ___ banque avant seize heures.", "à + la = à la"),
        ("opéra", "à l'", "Nous allons ___ opéra vendredi soir.", "à + l' = à l' (гласная)"),
        ("café", "au", "Tu prends un thé ___ café du coin ?", "à + le = au"),
        ("poste", "à la", "Il envoie un colis ___ poste.", "à + la = à la"),
        ("exposition", "à l'", "Ils assistent ___ exposition photo.", "à + l' = à l' (гласная)"),
        ("théâtre", "au", "Ce soir, nous allons ___ théâtre.", "à + le = au"),
        ("librairie", "à la", "J'achète un roman ___ librairie.", "à + la = à la"),
    ]
    contr_pool = ["au", "à la", "à l'", "aux"]
    for i, (place, ans, sent, reason) in enumerate(places):
        if i < 15:
            opts = list(contr_pool)
            rng.shuffle(opts)
            q.append(_make_mc(
                next_id(), "FR", tr, "A1" if i < 10 else "A2", "Grammar · Articles",
                "Выберите правильный слитный артикль (au / à la / à l' / aux):",
                sent, opts, ans, f"Учитывайте род/число слова «{place}».", f"Верно: {reason}.",
            ))
        else:
            q.append(_make_fill(
                next_id(), "FR", tr, "A2", "Grammar · Articles",
                "Впишите слитный артикль с предлогом à (au / à la / à l' / aux):",
                sent, ans, f"Определите род и число слова «{place}».", f"Верно: {reason}.",
            ))

    # 25 partitive articles (du / de la / de l' / des / de)
    partitives = [
        ("pain", "du", "Je prends ___ pain avec mon dîner.", "м.р. → du"),
        ("salade", "de la", "Elle prépare ___ salade verte.", "ж.р. → de la"),
        ("eau", "de l'", "Vous voulez ___ eau minérale ?", "гласная → de l'"),
        ("pâtes", "des", "Les enfants mangent ___ pâtes.", "мн.ч. → des"),
        ("beurre", "du", "Il met ___ beurre sur sa tartine.", "м.р. → du"),
        ("confiture", "de la", "Tu veux ___ confiture de fraises ?", "ж.р. → de la"),
        ("huile", "de l'", "Ajoute ___ huile d'olive dans la poêle.", "немое h → de l'"),
        ("légumes", "des", "Le chef coupe ___ légumes frais.", "мн.ч. → des"),
        ("lait", "du", "Je bois ___ lait chaud le soir.", "м.р. → du"),
        ("soupe", "de la", "En hiver, nous mangeons ___ soupe.", "ж.р. → de la"),
        ("orangeade", "de l'", "Paul commande ___ orangeade bien fraîche.", "гласная → de l'"),
        ("céréales", "des", "Le matin, Alice prend ___ céréales.", "мн.ч. → des"),
        ("riz", "du", "On achète ___ riz basmati ?", "м.р. → du"),
        ("viande", "de la", "Mon voisin ne mange presque pas ___ viande.", "после отрицания → de", True),
        ("sucre", "de", "Je ne mets jamais ___ sucre dans le thé.", "после ne... jamais → de", True),
        ("miel", "du", "Elle ajoute ___ miel dans son yaourt.", "м.р. → du"),
        ("farine", "de la", "Il faut acheter ___ farine pour le gâteau.", "ж.р. → de la"),
        ("ail", "de l'", "Ce plat contient ___ ail et du persil.", "гласная → de l'"),
        ("poires", "des", "Je cueille ___ poires dans le jardin.", "мн.ч. → des"),
        ("poisson", "du", "Vendredi, nous cuisinons ___ poisson.", "м.р. → du"),
        ("mayonnaise", "de la", "Il n'y a plus ___ mayonnaise? — Non, plus de.", "ж.р. → de la", False),
        ("limonade", "de la", "Servez-nous ___ limonade maison.", "ж.р. → de la"),
        ("épices", "des", "Ce marché vend ___ épices rares.", "мн.ч. → des"),
        ("chocolat", "de", "Je ne veux pas ___ chocolat ce soir.", "после ne... pas → de", True),
        ("sel", "du", "Passe-moi ___ sel, s'il te plaît.", "м.р. → du"),
    ]
    partitives[20] = ("crème", "de la", "Ajoutez ___ crème fraîche sur la tarte.", "ж.р. → de la")
    part_pool = ["du", "de la", "de l'", "des"]
    for i, entry in enumerate(partitives):
        word, ans, sent, reason = entry[0], entry[1], entry[2], entry[3]
        is_neg = len(entry) > 4 and entry[4]
        if i < 15:
            opts = ["de", "du", "de la", "des"] if is_neg else list(part_pool)
            rng.shuffle(opts)
            q.append(_make_mc(
                next_id(), "FR", tr, "A2", "Grammar · Articles",
                "Выберите правильный частичный артикль (или de после отрицания):",
                sent, opts, ans, f"Проверьте отрицание и род слова «{word}».", f"Верно: {reason}.",
            ))
        else:
            q.append(_make_fill(
                next_id(), "FR", tr, "A2", "Grammar · Articles",
                "Впишите частичный артикль (du / de la / de l' / des / de):",
                sent, ans, f"Учитывайте отрицание и род слова «{word}».", f"Верно: {reason}.",
            ))

    # ------------------------------------------------------------------
    # 2. Présent Conjugation (100 tasks): 36 core irregular + 64 -er verbs
    # ------------------------------------------------------------------
    core_verbs = {
        "être": {
            "forms": [("Je", "suis"), ("Tu", "es"), ("Il", "est"), ("Nous", "sommes"), ("Vous", "êtes"), ("Ils", "sont")],
            "complements": [
                "content aujourd'hui.",
                "en retard ce matin.",
                "professeur de français.",
                "prêts pour le départ.",
                "très fatigué après le voyage.",
                "dans le train pour Lille.",
            ],
        },
        "avoir": {
            "forms": [("Je", "ai"), ("Tu", "as"), ("Elle", "a"), ("Nous", "avons"), ("Vous", "avez"), ("Elles", "ont")],
            "complements": [
                "vingt-quatre ans.",
                "un rendez-vous à midi.",
                "une nouvelle voiture.",
                "deux chats à la maison.",
                "besoin d'un stylo.",
                "des cours le mardi.",
            ],
        },
        "aller": {
            "forms": [("Je", "vais"), ("Tu", "vas"), ("On", "va"), ("Nous", "allons"), ("Vous", "allez"), ("Ils", "vont")],
            "complements": [
                "au bureau en métro.",
                "chez le dentiste demain.",
                "à la mer en été.",
                "au marché samedi matin.",
                "à pied jusqu'au parc.",
                "en Italie pour Noël.",
            ],
        },
        "faire": {
            "forms": [("Je", "fais"), ("Tu", "fais"), ("Il", "fait"), ("Nous", "faisons"), ("Vous", "faites"), ("Elles", "font")],
            "complements": [
                "du sport trois fois par semaine.",
                "les courses après le travail.",
                "un gâteau aux pommes.",
                "une promenade en forêt.",
                "de la natation le jeudi.",
                "les devoirs dans le salon.",
            ],
        },
        "vouloir": {
            "forms": [("Je", "veux"), ("Tu", "veux"), ("Elle", "veut"), ("Nous", "voulons"), ("Vous", "voulez"), ("Ils", "veulent")],
            "complements": [
                "un café sans sucre.",
                "apprendre le français vite.",
                "réserver une chambre calme.",
                "visiter le musée d'Orsay.",
                "payer par carte bancaire.",
                "partir tôt demain matin.",
            ],
        },
        "pouvoir": {
            "forms": [("Je", "peux"), ("Tu", "peux"), ("On", "peut"), ("Nous", "pouvons"), ("Vous", "pouvez"), ("Elles", "peuvent")],
            "complements": [
                "t'aider avec tes valises.",
                "répéter plus lentement ?",
                "entrer dans la salle maintenant.",
                "commencer la réunion à dix heures.",
                "ouvrir la fenêtre, s'il vous plaît ?",
                "venir au dîner samedi.",
            ],
        },
    }
    count_core = 0
    for verb, data in core_verbs.items():
        all_forms = [f for _, f in data["forms"]]
        for (subj, form), comp in zip(data["forms"], data["complements"]):
            subj_display = "J'" if subj == "Je" and form[0].lower() in "aeiouy" else f"{subj} "
            sent = f"{subj_display}___ ({verb}) {comp}"
            lvl = "A1" if verb in ("être", "avoir", "aller", "faire") else "A2"
            if count_core % 2 == 0:
                opts = _sample_distractors(all_forms + ["est", "ait", "font", "vont", "sommes", "avez"], form, rng, 3)
                q.append(_make_mc(
                    next_id(), "FR", tr, lvl, "Tenses · Présent",
                    f"Выберите правильную форму глагола «{verb}» в Présent:",
                    sent, opts, form, f"Подлежащее — {subj}.", f"{subj} + {verb} → {form}.",
                ))
            else:
                q.append(_make_fill(
                    next_id(), "FR", tr, lvl, "Tenses · Présent",
                    f"Поставьте глагол «{verb}» в Présent:",
                    sent, form, f"Вспомните спряжение {verb} для {subj}.", f"{subj} + {verb} → {form}.",
                ))
            count_core += 1

    # 64 regular -er verbs (16 verbs x 4 distinct subjects/contexts)
    er_verbs = [
        ("parler", "parl", ["français au bureau.", "avec la voisine.", "très vite au téléphone.", "de leur voyage."], False),
        ("habiter", "habit", ["à Toulouse.", "dans une petite rue.", "près de la rivière.", "en centre-ville."], False),
        ("travailler", "travaill", ["dans une librairie.", "le samedi matin.", "à distance le lundi.", "toute la journée."], False),
        ("aimer", "aim", ["les films français.", "courir le matin.", "le jazz et le blues.", "voyager en train."], False),
        ("écouter", "écout", ["un podcast chaque jour.", "la radio en cuisinant.", "de la musique douce.", "les explications du guide."], False),
        ("regarder", "regard", ["un documentaire.", "les photos de vacances.", "la carte du métro.", "le match ensemble."], False),
        ("manger", "mang", ["une pomme à midi.", "au café du quartier.", "du poisson frais.", "rarement tard le soir."], "ger"),
        ("commencer", "commenc", ["le cours à neuf heures.", "un nouveau cahier.", "la journée tôt.", "l'exercice numéro deux."], "cer"),
        ("voyager", "voyag", ["en bus régional.", "souvent pour le travail.", "avec un sac léger.", "en Europe cet été."], "ger"),
        ("chercher", "cherch", ["mes clés partout.", "une boulangerie ouverte.", "un hôtel pas cher.", "un bon dictionnaire."], False),
        ("jouer", "jou", ["au tennis le dimanche.", "de la guitare le soir.", "aux échecs après dîner.", "dans le parc voisin."], False),
        ("étudier", "étudi", ["la grammaire française.", "à la médiathèque.", "tous les soirs.", "l'art contemporain."], False),
        ("donner", "donn", ["mon numéro à Julie.", "un bon conseil.", "les tickets au contrôleur.", "le menu aux clients."], False),
        ("fermer", "ferm", ["la porte à clé.", "le magasin à vingt heures.", "les fenêtres avant la pluie.", "mon ordinateur tard."], False),
        ("visiter", "visit", ["la cathédrale de Reims.", "le château de Chambord.", "les vieux quartiers.", "des musées gratuits."], False),
        ("préparer", "prépar", ["le petit-déjeuner.", "une valise pour Lyon.", "le repas de fête.", "un exposé clair."], False),
    ]
    er_endings = {
        "Je": "e",
        "Tu": "es",
        "Il": "e",
        "Elle": "e",
        "Nous": "ons",
        "Vous": "ez",
        "Ils": "ent",
        "Elles": "ent",
    }
    subj_cycle = [
        ("Je", "Tu", "Nous", "Ils"),
        ("Tu", "Elle", "Vous", "Elles"),
        ("Il", "Nous", "Vous", "Ils"),
        ("Je", "Elle", "Nous", "Elles"),
    ]

    def conj_er(stem: str, subj: str, rule: Any) -> str:
        end = er_endings[subj]
        if rule == "ger" and subj == "Nous":
            return f"{stem}eons"
        if rule == "cer" and subj == "Nous":
            return f"{stem[:-1]}çons"
        return f"{stem}{end}"

    er_idx = 0
    for v_idx, (verb, stem, comps, rule) in enumerate(er_verbs):
        subjects = subj_cycle[v_idx % len(subj_cycle)]
        forms_all = [conj_er(stem, s, rule) for s in ["Je", "Tu", "Il", "Nous", "Vous", "Ils"]]
        for subj, comp in zip(subjects, comps):
            form = conj_er(stem, subj, rule)
            subj_prefix = "J'" if subj == "Je" and form[0].lower() in "aeiouyéèêh" else f"{subj} "
            sent = f"{subj_prefix}___ ({verb}) {comp}"
            lvl = "A2" if rule in ("ger", "cer") and subj == "Nous" else "A1"
            expl = (
                f"Глагол на -ger: для nous сохраняется e → {form}." if rule == "ger" and subj == "Nous"
                else f"Глагол на -cer: для nous пишется ç → {form}." if rule == "cer" and subj == "Nous"
                else f"1-я группа (-er): для {subj} окончание -{er_endings[subj]} → {form}."
            )
            if er_idx % 2 == 0:
                extra_bad = [f"{stem}ons", f"{stem}e", f"{stem}es", f"{stem}ez", f"{stem}ent", f"{stem}s"]
                opts = _sample_distractors(forms_all + extra_bad, form, rng, 3)
                q.append(_make_mc(
                    next_id(), "FR", tr, lvl, "Tenses · Présent",
                    f"Выберите правильную форму глагола «{verb}»:",
                    sent, opts, form, f"Обратите внимание на лицо ({subj}) и окончание.", expl,
                ))
            else:
                q.append(_make_fill(
                    next_id(), "FR", tr, lvl, "Tenses · Présent",
                    f"Поставьте глагол «{verb}» в Présent:",
                    sent, form, f"Спряжение глагола 1-й группы (-er) для {subj}.", expl,
                ))
            er_idx += 1

    # ------------------------------------------------------------------
    # 3. Possessive Adjectives (35 tasks: 20 MC + 15 fill)
    # ------------------------------------------------------------------
    poss_items = [
        ("C'est ___ frère, il s'appelle Thomas.", "mon", ["ma", "mes", "sa"], "A1", "frère (м.р. ед.ч.) → mon."),
        ("Voici ___ sœur, elle habite à Nantes.", "ma", ["mon", "mes", "ton"], "A1", "sœur (ж.р. ед.ч.) → ma."),
        ("Je cherche ___ clés dans la cuisine.", "mes", ["mon", "ma", "tes"], "A1", "clés (мн.ч.) → mes."),
        ("Où est ___ sac à dos ?", "ton", ["ta", "tes", "son"], "A1", "sac (м.р. ед.ч.) → ton."),
        ("Tu as pris ___ carte bancaire ?", "ta", ["ton", "tes", "ma"], "A1", "carte (ж.р. ед.ч.) → ta."),
        ("N'oublie pas ___ lunettes de soleil !", "tes", ["ton", "ta", "ses"], "A1", "lunettes (мн.ч.) → tes."),
        ("Paul prépare ___ valise pour demain.", "sa", ["son", "ses", "leur"], "A1", "valise (ж.р. ед.ч.) → sa."),
        ("Julie lit ___ journal préféré.", "son", ["sa", "ses", "ma"], "A1", "journal (м.р. ед.ч.) → son."),
        ("Il range ___ chaussures dans l'entrée.", "ses", ["son", "sa", "leurs"], "A1", "chaussures (мн.ч.) → ses."),
        ("C'est ___ amie italienne, Laura.", "mon", ["ma", "mes", "sa"], "A2", "amie начинается с гласной → mon amie."),
        ("Tu aimes ___ école de langue ?", "ton", ["ta", "tes", "son"], "A2", "école начинается с гласной → ton école."),
        ("Marc adore ___ entreprise actuelle.", "son", ["sa", "ses", "ma"], "A2", "entreprise (ж.р. на гласную) → son entreprise."),
        ("Elle nous raconte ___ histoire d'enfance.", "son", ["sa", "ses", "ton"], "A2", "histoire (ж.р., немое h) → son histoire."),
        ("Notez ___ adresse ici, s'il vous plaît.", "votre", ["vos", "ton", "notre"], "A1", "adresse (ед.ч., вы) → votre."),
        ("Montrez-moi ___ billets, s'il vous plaît.", "vos", ["votre", "nos", "leurs"], "A1", "billets (мн.ч., вы) → vos."),
        ("Nous aimons beaucoup ___ quartier.", "notre", ["nos", "votre", "leur"], "A1", "quartier (ед.ч., мы) → notre."),
        ("Nous invitons ___ voisins au barbecue.", "nos", ["notre", "vos", "ses"], "A1", "voisins (мн.ч., мы) → nos."),
        ("Les enfants rangent ___ chambre.", "leur", ["leurs", "son", "ses"], "A2", "chambre (ед.ч., они) → leur."),
        ("Ils lavent ___ voitures le week-end.", "leurs", ["leur", "nos", "vos"], "A2", "voitures (мн.ч., они) → leurs."),
        ("C'est ___ idée pour le projet d'été.", "mon", ["ma", "mes", "ta"], "A2", "idée (ж.р. на гласную) → mon idée."),
        # 15 fill-blank
        ("J'apporte ___ passeport à l'aéroport. (мой)", "mon", ["A1"], "passeport (м.р. ед.ч.) → mon."),
        ("Je prends ___ veste grise. (моя)", "ma", ["A1"], "veste (ж.р. ед.ч.) → ma."),
        ("Je fais ___ devoirs maintenant. (мои)", "mes", ["A1"], "devoirs (мн.ч.) → mes."),
        ("Tu connais ___ adresse e-mail ? (твой/твоя)", "ton", ["A2"], "adresse начинается с гласной → ton adresse."),
        ("Tu as perdu ___ téléphone ? (твой)", "ton", ["A1"], "téléphone (м.р. ед.ч.) → ton."),
        ("Tu ranges ___ affaires ? (твои)", "tes", ["A1"], "affaires (мн.ч.) → tes."),
        ("Marie appelle ___ père chaque soir. (её)", "son", ["A1"], "père (м.р. ед.ч.) → son."),
        ("Lucas vend ___ bicyclette bleue. (его)", "sa", ["A1"], "bicyclette (ж.р. ед.ч.) → sa."),
        ("Elle aide ___ cousins samedi. (её)", "ses", ["A1"], "cousins (мн.ч.) → ses."),
        ("Nous préparons ___ café ensemble. (наш)", "notre", ["A1"], "café (ед.ч.) → notre."),
        ("Nous prenons ___ parapluies. (наши)", "nos", ["A2"], "parapluies (мн.ч.) → nos."),
        ("Vous aimez ___ nouveau bureau ? (ваш)", "votre", ["A1"], "bureau (ед.ч.) → votre."),
        ("Vous oubliez ___ gants sur le banc. (ваши)", "vos", ["A2"], "gants (мн.ч.) → vos."),
        ("Ils aiment ___ professeur de maths. (их)", "leur", ["A2"], "professeur (ед.ч.) → leur."),
        ("Elles cherchent ___ clés partout. (их)", "leurs", ["A2"], "clés (мн.ч.) → leurs."),
    ]
    for i, item in enumerate(poss_items):
        if i < 20:
            sent, ans, dist, lvl, expl = item
            opts = dist + [ans]
            rng.shuffle(opts)
            q.append(_make_mc(
                next_id(), "FR", tr, lvl, "Grammar · Possessifs",
                "Выберите правильное притяжательное прилагательное:",
                sent, opts, ans, "Согласуйте с родом и числом самого предмета.", expl,
            ))
        else:
            sent, ans, lvl_list, expl = item
            q.append(_make_fill(
                next_id(), "FR", tr, lvl_list[0], "Grammar · Possessifs",
                "Впишите притяжательное прилагательное:",
                sent, ans, "Помните про правило гласной для ж.р. (mon/ton/son).", expl,
            ))

    # ------------------------------------------------------------------
    # 4. Futur Proche (30) & Passé Composé A2 (35) = 65 tasks
    # ------------------------------------------------------------------
    fut_proche = [
        ("Je", "vais", "prendre le métro ce soir."),
        ("Tu", "vas", "acheter des baguettes demain."),
        ("Il", "va", "regarder le film tout à l'heure."),
        ("Elle", "va", "préparer une tarte ce week-end."),
        ("Nous", "allons", "partir en vacances lundi."),
        ("Vous", "allez", "visiter Bordeaux bientôt."),
        ("Ils", "vont", "manger au restaurant ce soir."),
        ("Elles", "vont", "étudier pour l'examen demain."),
        ("On", "va", "boire un café après la pause."),
        ("Je", "vais", "téléphoner à ma grand-mère ce soir."),
        ("Tu", "vas", "finir ce livre cette semaine."),
        ("Il", "va", "pleuvoir cet après-midi."),
        ("Nous", "allons", "réserver deux billets tout de suite."),
        ("Vous", "allez", "rencontrer le directeur demain."),
        ("Ils", "vont", "déménager à Lyon en septembre."),
        ("Je", "vais", "faire du sport demain matin."),
        ("Tu", "vas", "dormir tôt ce soir."),
        ("Elle", "va", "envoyer le message bientôt."),
        ("On", "va", "prendre le bus numéro 12."),
        ("Nous", "allons", "cuisiner des pâtes ensemble."),
        ("Vous", "allez", "ouvrir le magasin à neuf heures."),
        ("Elles", "vont", "prendre le train de huit heures."),
        ("Il", "va", "changer de travail ce mois-ci."),
        ("Je", "vais", "écouter ce disque ce soir."),
        ("Tu", "vas", "apprendre cette chanson vite."),
        ("Nous", "allons", "nettoyer l'appartement samedi."),
        ("Ils", "vont", "jouer au football dans le parc."),
        ("Elle", "va", "choisir une robe rouge."),
        ("Vous", "allez", "commander une salade fraîche."),
        ("Je", "vais", "écrire une carte postale de Nice."),
    ]
    aller_pool = ["vais", "vas", "va", "allons", "allez", "vont"]
    for i, (subj, form, rest) in enumerate(fut_proche):
        sent = f"{subj} ___ {rest}"
        if i < 15:
            opts = _sample_distractors(aller_pool, form, rng, 3)
            q.append(_make_mc(
                next_id(), "FR", tr, "A1", "Tenses · Futur Proche",
                "Соберите Futur Proche — выберите форму глагола aller:",
                sent, opts, form, f"Подлежащее — {subj}.", f"Futur Proche: {subj} {form} + inf.",
            ))
        else:
            q.append(_make_fill(
                next_id(), "FR", tr, "A2", "Tenses · Futur Proche",
                "Впишите нужную форму aller для Futur Proche:",
                sent, form, "Futur Proche = aller (в Présent) + инфинитив.", f"{subj} {form} + inf.",
            ))

    pc_items = [
        ("Hier, j'___ mangé dans un petit bistrot.", "ai", "A2", "manger спрягается с avoir (j'ai mangé)."),
        ("Elle ___ arrivée à la gare à dix heures.", "est", "A2", "arriver — глагол движения с être."),
        ("Nous ___ visité le château hier matin.", "avons", "A2", "visiter спрягается с avoir."),
        ("Ils ___ allés au cinéma vendredi.", "sont", "A2", "aller спрягается с être (ils sont allés)."),
        ("Tu ___ fini ton déjeuner ?", "as", "A2", "finir → tu as fini."),
        ("Marie est ___ (partir) en Espagne lundi.", "partie", "A2", "С être согласование ж.р.: partie."),
        ("Paul et Marc sont ___ (venir) en bus.", "venus", "A2", "С être согласование м.р. мн.ч.: venus."),
        ("Elles sont ___ (rester) chez elles.", "restées", "A2", "С être согласование ж.р. мн.ч.: restées."),
        ("J'ai ___ (prendre) un jus d'orange.", "pris", "A2", "Participe passé от prendre — pris."),
        ("Elle a ___ (faire) un très bon gâteau.", "fait", "A2", "Participe passé от faire — fait."),
        ("Nous avons ___ (boire) de l'eau gazeuse.", "bu", "A2", "Participe passé от boire — bu."),
        ("Tu as ___ (lire) ce message ?", "lu", "A2", "Participe passé от lire — lu."),
        ("Il a ___ (voir) un chien dans la rue.", "vu", "A2", "Participe passé от voir — vu."),
        ("Vous avez ___ (écrire) une belle lettre.", "écrit", "A2", "Participe passé от écrire — écrit."),
        ("Ils ont ___ (dire) bonjour à tous.", "dit", "A2", "Participe passé от dire — dit."),
        ("Elle a ___ (mettre) son manteau gris.", "mis", "A2", "Participe passé от mettre — mis."),
        ("J'ai ___ (avoir) une journée très chargée.", "eu", "A2", "Participe passé от avoir — eu."),
        ("Nous avons ___ (être) très contents.", "été", "A2", "Participe passé от être — été."),
        ("Il est ___ (descendre) au deuxième arrêt.", "descendu", "A2", "descendre (без прямого доп.) → être."),
        ("Elles sont ___ (entrer) dans la boutique.", "entrées", "A2", "entrer с être, ж.р. мн.ч. → entrées."),
        # 15 fill-blank
        ("Hier soir, nous ___ (regarder, только aux.) un film.", "avons", "A2", "regarder → avons regardé."),
        ("Samedi, elle ___ (aller, только aux.) à la plage.", "est", "A2", "aller → est allée."),
        ("J'___ (parler, только aux.) avec le vendeur.", "ai", "A2", "parler → ai parlé."),
        ("Ils ___ (naître, только aux.) à Marseille.", "sont", "A2", "naître всегда спрягается с être."),
        ("Tu ___ (écouter, только aux.) la radio ?", "as", "A2", "écouter → as écouté."),
        ("Claire est ___ (tomber) dans le jardin.", "tombée", "A2", "tomber с être, ж.р. → tombée."),
        ("Lucas est ___ (sortir) avec son chien.", "sorti", "A2", "sortir с être, м.р. → sorti."),
        ("Nous sommes ___ (monter) au cinquième étage.", "montés", "A2", "monter с être, мн.ч. → montés."),
        ("J'ai ___ (dormir) huit heures cette nuit.", "dormi", "A2", "dormir → dormi."),
        ("Elle a ___ (choisir) une jupe verte.", "choisi", "A2", "choisir → choisi."),
        ("Tu as ___ (attendre) longtemps ?", "attendu", "A2", "attendre → attendu."),
        ("Nous avons ___ (vendre) l'ancien vélo.", "vendu", "A2", "vendre → vendu."),
        ("Il a ___ (comprendre) la règle facilement.", "compris", "A2", "comprendre → compris."),
        ("Vous avez ___ (ouvrir) la boîte ?", "ouvert", "A2", "ouvrir → ouvert."),
        ("Elles ont ___ (pouvoir) arriver à l'heure.", "pu", "A2", "pouvoir → pu."),
    ]
    for i, (sent, ans, lvl, expl) in enumerate(pc_items):
        if i < 20:
            if ans in ("ai", "as", "a", "avons", "avez", "ont", "est", "sont"):
                opts = _sample_distractors(["ai", "as", "avons", "est", "sont", "suis"], ans, rng, 3)
            elif ans in ("partie", "venus", "restées", "entrées", "descendu"):
                base = ans.rstrip("es")
                opts = _sample_distractors([base, base + "e", base + "s", base + "es", "parti", "venu", "resté", "entré"], ans, rng, 3)
            else:
                opts = _sample_distractors(["pris", "fait", "bu", "lu", "vu", "écrit", "dit", "mis", "eu", "été"], ans, rng, 3)
            q.append(_make_mc(
                next_id(), "FR", tr, lvl, "Tenses · Passé Composé",
                "Выберите правильную форму для Passé Composé:",
                sent, opts, ans, "Проверьте вспомогательный глагол (avoir/être) и причастие.", expl,
            ))
        else:
            q.append(_make_fill(
                next_id(), "FR", tr, lvl, "Tenses · Passé Composé",
                "Впишите недостающее слово в Passé Composé:",
                sent, ans, "Помните про согласование с être.", expl,
            ))

    # ------------------------------------------------------------------
    # 5. Negation (20 MC) & A1-A2 Error Correction (15) = 35 tasks
    # ------------------------------------------------------------------
    neg_mc = [
        ("Je ___ parle ___ italien.", "ne ... pas", ["ne ... jamais", "ne ... rien", "pas ... ne"], "A1", "Базовое отрицание: ne ... pas."),
        ("Il ___ va ___ à la piscine en hiver.", "ne ... jamais", ["ne ... pas encore", "n' ... aucun", "pas ... jamais"], "A2", "«Никогда» → ne ... jamais."),
        ("Nous n'avons ___ de café à la maison.", "plus", ["pas de", "jamais de", "rien de"], "A2", "ne ... plus de = больше нет."),
        ("Tu as un chien ? — Non, je n'ai pas ___ chien.", "de", ["un", "le", "du"], "A1", "После ne... pas артикль un → de."),
        ("Elle ne mange pas ___ poisson.", "de", ["du", "le", "des"], "A2", "После отрицания частичный du → de."),
        ("Il n'achète pas ___ pommes aujourd'hui.", "de", ["des", "les", "un"], "A2", "После отрицания des → de."),
        ("Ce n'est pas ___ problème grave.", "un", ["de", "du", "d'"], "A2", "С глаголом être артикль un НЕ меняется на de."),
        ("Il ne regarde ___ le matin.", "rien", ["personne", "jamais de", "plus de"], "A2", "«Ничего не смотрит» → ne ... rien."),
        ("Je ne connais ___ dans cette ville.", "personne", ["rien", "pas de", "jamais"], "A2", "«Никого не знаю» → ne ... personne."),
        ("Elle ___ habite ___ à Paris.", "n' ... plus", ["ne ... pas de", "ne ... rien", "pas ... plus"], "A2", "Элизия перед гласной: n'habite plus."),
        ("Tu prends du sucre ? — Non, je ___ prends pas ___ sucre.", "ne ... de", ["n' ... du", "ne ... le", "ne ... un"], "A2", "ne ... pas de + сущ."),
        ("Je ___ vais pas travailler demain.", "ne", ["n'", "non", "pas"], "A1", "Отрицание в Futur Proche обнимает aller."),
        ("Nous ___ avons pas vu le film.", "n'", ["ne", "non", "pas"], "A2", "Элизия ne → n' перед avons."),
        ("Il ___ est jamais en retard.", "n'", ["ne", "pas", "non"], "A2", "Элизия n' перед est."),
        ("Elle ne veut ___ de thé ___ de café.", "ni ... ni", ["pas ... pas", "plus ... jamais", "rien ... rien"], "A2", "ni ... ni = ни ... ни."),
        ("Je n'ai pas ___ ordinateur portable.", "d'", ["un", "de le", "du"], "A2", "Перед гласной de → d'."),
        ("Il n'y a ___ bruit dans ce parc.", "aucun", ["pas", "rien", "plus"], "A2", "aucun + м.р. ед.ч. (никакого шума)."),
        ("Non merci, je ___ bois pas d'alcool.", "ne", ["n'", "non", "ni"], "A1", "Перед согласной пишется ne."),
        ("Tu travailles le dimanche ? — Non, ___ !", "jamais", ["rien", "personne", "pas de"], "A1", "Краткий ответ «никогда» — jamais."),
        ("Est-ce qu'il a des frères ? — Non, il n'a pas ___ frères.", "de", ["des", "les", "du"], "A1", "После ne... pas артикль des → de."),
    ]
    for sent, ans, dist, lvl, expl in neg_mc:
        opts = dist + [ans]
        rng.shuffle(opts)
        q.append(_make_mc(
            next_id(), "FR", tr, lvl, "Grammar · Négation",
            "Выберите правильную форму отрицания:", sent, opts, ans,
            "Следите за элизией (ne → n') и заменой артикля на de/d'.", expl,
        ))

    a1a2_errors = [
        ("Je suis vingt-deux ans.", "J'ai", ["ai", "j'ai vingt-deux ans"], "A1", "Возраст выражается через avoir: J'ai 22 ans."),
        ("Vous faisez beaucoup de sport.", "faites", ["vous faites"], "A1", "Форма faire для vous — faites."),
        ("Nous mangons au restaurant ce soir.", "mangeons", ["nous mangeons"], "A1", "У глаголов на -ger для nous нужна e: mangeons."),
        ("Nous commencons la leçon à neuf heures.", "commençons", ["nous commençons"], "A1", "У глаголов на -cer для nous пишется ç."),
        ("C'est ma école préférée.", "mon", ["mon école"], "A2", "Перед женским существительным на гласную → mon."),
        ("Je vais à le cinéma samedi.", "au", ["au cinéma"], "A1", "Слияние: à + le = au."),
        ("Il revient de le parc à midi.", "du", ["du parc"], "A1", "Слияние: de + le = du."),
        ("Est-ce que il parle anglais ?", "qu'il", ["est-ce qu'il"], "A1", "Элизия: que + il → qu'il."),
        ("J'ai un sœur et deux frères.", "une", ["une sœur"], "A1", "sœur — женского рода → une sœur."),
        ("Je veux acheter deux journals.", "journaux", ["deux journaux"], "A2", "Слова на -al образуют мн.ч. на -aux."),
        ("Ils vont à les États-Unis en juin.", "aux", ["aux États-Unis"], "A1", "Слияние: à + les = aux."),
        ("Je vais pas ne travailler demain.", "ne vais pas", ["je ne vais pas"], "A2", "В Futur Proche ne... pas обнимает aller."),
        ("Elle est allé à Lyon hier.", "allée", ["est allée"], "A2", "С être нужно согласование ж.р.: allée."),
        ("Il y a une bonne boulangerie près le métro.", "près du", ["du"], "A2", "Управление: près de + le = près du."),
        ("Je n'ai pas un vélo.", "de", ["de vélo", "pas de vélo"], "A1", "После ne... pas артикль un → de."),
    ]
    for sent, ans, acc, lvl, expl in a1a2_errors:
        q.append(_make_err(
            next_id(), "FR", tr, lvl, "Grammar · Error Correction",
            "Исправьте базовую ошибку (впишите только исправленное слово/фразу):",
            sent, ans, acc, "Проверьте артикль, род, спряжение или слияние.", expl,
        ))

    # ------------------------------------------------------------------
    # 6. Questions (20) & Prepositions of Place/Time (25) = 45 tasks
    # ------------------------------------------------------------------
    questions_items = [
        ("___ habitez-vous ? — À Bordeaux.", "Où", ["Quand", "Pourquoi", "Combien"], "A1", "Вопрос о месте → Où (где)."),
        ("___ arrive le train ? — À quatorze heures.", "Quand", ["Où", "Comment", "Qui"], "A1", "Вопрос о времени → Quand (когда)."),
        ("___ étudiez-vous le français ? — Parce que j'adore la culture.", "Pourquoi", ["Quand", "Où", "Combien"], "A1", "Ответ parce que → вопрос Pourquoi."),
        ("___ ça va aujourd'hui ?", "Comment", ["Combien", "Où", "Quel"], "A1", "Вопрос о состоянии → Comment ça va ?"),
        ("___ coûte ce pull bleu ?", "Combien", ["Comment", "Quand", "Pourquoi"], "A1", "Вопрос о цене/количестве → Combien."),
        ("___ est-ce que tu appelles ? — Mon frère.", "Qui", ["Que", "Où", "Quand"], "A1", "Вопрос о человеке → Qui (кого/кто)."),
        ("___ est-ce que tu veux manger ?", "Qu'", ["Qui", "Où", "Comment"], "A1", "Перед гласной que → Qu' (Qu'est-ce que)."),
        ("___ heure est-il ?", "Quelle", ["Quel", "Quels", "Quelles"], "A1", "heure — ж.р. ед.ч. → Quelle."),
        ("___ est ton numéro de téléphone ?", "Quel", ["Quelle", "Quels", "Quelles"], "A1", "numéro — м.р. ед.ч. → Quel."),
        ("___ sports aimez-vous pratiquer ?", "Quels", ["Quel", "Quelle", "Quelles"], "A2", "sports — м.р. мн.ч. → Quels."),
        ("___ langues parles-tu ?", "Quelles", ["Quels", "Quelle", "Quel"], "A2", "langues — ж.р. мн.ч. → Quelles."),
        ("___-ce que vous prenez le métro ?", "Est", ["Avez", "Faites", "Êtes"], "A1", "Универсальный оборот вопроса: Est-ce que."),
        ("Est-ce ___ tu travailles lundi ?", "que", ["qu'", "qui", "quoi"], "A1", "Перед согласной (tu) пишется que."),
        ("Est-ce ___ elle parle espagnol ?", "qu'", ["que", "qui", "où"], "A1", "Перед гласной (elle) → qu'."),
        ("___ de personnes viennent ce soir ?", "Combien", ["Comment", "Quand", "Quel"], "A2", "Combien de + сущ. (сколько человек)."),
        ("De ___ ville venez-vous ?", "quelle", ["quel", "quelles", "quels"], "A2", "ville — ж.р. ед.ч. → quelle."),
        ("À ___ heure ouvre la banque ?", "quelle", ["quel", "quels", "quelles"], "A1", "heure — ж.р. ед.ч. → quelle."),
        ("___ jour sommes-nous aujourd'hui ?", "Quel", ["Quelle", "Quels", "Quelles"], "A1", "jour — м.р. ед.ч. → Quel."),
        ("Tu pars ___ vacances ? — En août.", "quand en", ["où en", "comment en", "pourquoi en"], "A2", "Вопрос о времени → quand en."),
        ("___ est le mot de passe du wi-fi ?", "Quel", ["Quelle", "Qui", "Où"], "A1", "mot — м.р. ед.ч. → Quel."),
    ]
    for i, (sent, ans, dist, lvl, expl) in enumerate(questions_items):
        if i < 12:
            opts = dist + [ans]
            rng.shuffle(opts)
            q.append(_make_mc(
                next_id(), "FR", tr, lvl, "Syntax · Questions",
                "Выберите правильное вопросительное слово:", sent, opts, ans,
                "Определите, о чем спрашивают (место, время, причина, род/число).", expl,
            ))
        else:
            q.append(_make_fill(
                next_id(), "FR", tr, lvl, "Syntax · Questions",
                "Впишите вопросительное слово / частицу:", sent, ans,
                "Учитывайте род существительного и элизию.", expl,
            ))

    prep_items = [
        ("J'habite ___ Paris depuis deux ans.", "à", ["en", "au", "dans"], "A1", "С городами всегда предлог à."),
        ("Elle voyage ___ France en septembre.", "en", ["à", "au", "aux"], "A1", "Страна ж.р. → en France."),
        ("Nous partons ___ Canada l'été prochain.", "au", ["en", "à", "aux"], "A1", "Страна м.р. → au Canada."),
        ("Ils vivent ___ États-Unis.", "aux", ["en", "au", "à"], "A1", "Страна мн.ч. → aux États-Unis."),
        ("Ce soir, je dîne ___ mes parents.", "chez", ["à", "dans", "sur"], "A1", "К людям домой → chez + лицо."),
        ("Le chat dort ___ le canapé.", "sur", ["en", "chez", "depuis"], "A1", "На поверхности → sur."),
        ("Les clés sont ___ mon sac.", "dans", ["sur", "chez", "avant"], "A1", "Внутри → dans."),
        ("Mes chaussures sont ___ le lit.", "sous", ["dans", "en", "chez"], "A1", "Под предметом → sous."),
        ("La voiture est garée ___ la maison.", "devant", ["en", "au", "chez"], "A2", "Перед зданием → devant."),
        ("Le jardin se trouve ___ l'école.", "derrière", ["en", "depuis", "pendant"], "A2", "Позади → derrière."),
        ("Je travaille ici ___ 2022.", "depuis", ["pendant", "dans", "avant"], "A2", "Действие продолжается до сих пор → depuis."),
        ("Nous avons marché ___ une heure.", "pendant", ["depuis", "chez", "à"], "A2", "Завершенная длительность → pendant."),
        ("Le train arrive ___ dix minutes.", "dans", ["depuis", "pendant", "sur"], "A2", "Через (в будущем) → dans."),
        ("Le magasin est ouvert ___ neuf heures à dix-neuf heures.", "de", ["à", "en", "chez"], "A2", "Промежуток: de ... à ..."),
        ("Je vais ___ le médecin demain matin.", "chez", ["à", "dans", "au"], "A1", "К специалисту (профессии) → chez."),
        ("On se retrouve ___ la gare ?", "à", ["en", "chez", "sous"], "A1", "Место встречи → à la gare."),
        ("___ été, il fait très chaud à Nice.", "En", ["À", "Au", "Dans"], "A1", "Времена года (кроме весны) → en été."),
        ("Les fleurs poussent ___ printemps.", "au", ["en", "à", "aux"], "A2", "Исключение: au printemps (весной)."),
        ("Je me lève ___ sept heures précises.", "à", ["en", "sur", "pendant"], "A1", "Точное время → à 7 heures."),
        ("Nous étudions le français ___ le soir.", "jusque dans", ["chez", "sous", "depuis"], "A2", "уточнить!"),  # replaced below
        ("Je vais à Lyon ___ train.", "en", ["par", "sur", "chez"], "A1", "Транспорт (внутри) → en train / en bus."),
        ("Elle va à l'école ___ pied.", "à", ["en", "par", "sur"], "A1", "Пешком / на велосипеде → à pied / à vélo."),
        ("La boulangerie est ___ face de la poste.", "en", ["au", "sur", "à"], "A2", "en face de — напротив."),
        ("Le café est à côté ___ parc.", "du", ["de le", "au", "en"], "A2", "à côté de + le = à côté du."),
        ("Il part ___ Espagne pour une semaine.", "en", ["au", "à", "aux"], "A1", "Страна ж.р. на гласную → en Espagne."),
    ]
    prep_items[19] = ("Lave-toi les mains ___ de manger.", "avant", ["après", "depuis", "chez"], "A2", "avant de + infinitif (перед едой).")
    for i, (sent, ans, dist, lvl, expl) in enumerate(prep_items):
        if i < 15:
            opts = dist + [ans]
            rng.shuffle(opts)
            q.append(_make_mc(
                next_id(), "FR", tr, lvl, "Grammar · Prépositions",
                "Выберите правильный предлог места или времени:", sent, opts, ans,
                "Проверьте страну/город, транспорт или маркер времени.", expl,
            ))
        else:
            q.append(_make_fill(
                next_id(), "FR", tr, lvl, "Grammar · Prépositions",
                "Впишите подходящий предлог:", sent, ans,
                "Внимание на устойчивые предлоги (à/en/au/chez).", expl,
            ))

    # ------------------------------------------------------------------
    # 7. Short Phrases Translation RU -> FR (45 tasks: 30 MC + 15 written)
    # ------------------------------------------------------------------
    tr_a1a2_mc = [
        ("Меня зовут Анна.", "Je m'appelle Anna.", ["Je suis appelle Anna.", "Mon nom appelle Anna.", "Je m'appelles Anna."], "A1", "s'appeler → je m'appelle."),
        ("Мне двадцать лет.", "J'ai vingt ans.", ["Je suis vingt ans.", "J'avais vingt ans.", "Je fais vingt ans."], "A1", "Возраст выражается с avoir."),
        ("Сколько это стоит?", "Combien ça coûte ?", ["Comment ça coûte ?", "Où ça coûte ?", "Quand ça coûte ?"], "A1", "Combien ça coûte ?"),
        ("Счёт, пожалуйста.", "L'addition, s'il vous plaît.", ["La carte, s'il vous plaît.", "Le ticket, s'il vous plaît.", "La table, s'il vous plaît."], "A1", "l'addition — счёт в кафе/ресторане."),
        ("Где находится станция метро ?", "Où est la station de métro ?", ["Quand est la station de métro ?", "Qui est la station de métro ?", "Combien est la station de métro ?"], "A1", "Où est ... ?"),
        ("Я не понимаю.", "Je ne comprends pas.", ["Je ne comprend pas.", "Je pas comprends.", "Je ne sais pas comprendre."], "A1", "comprendre → je comprends."),
        ("Говорите медленнее, пожалуйста.", "Parlez plus lentement, s'il vous plaît.", ["Parle plus lent.", "Parlez trop vite.", "Parler lentement merci."], "A2", "plus lentement — медленнее."),
        ("Я живу в Париже.", "J'habite à Paris.", ["J'habite en Paris.", "Je suis habite à Paris.", "J'habite au Paris."], "A1", "С городами — предлог à."),
        ("Я иду в булочную.", "Je vais à la boulangerie.", ["Je vais au boulangerie.", "Je vais en boulangerie.", "Je suis vais à la boulangerie."], "A1", "boulangerie ж.р. → à la."),
        ("Кофе с молоком, пожалуйста.", "Un café au lait, s'il vous plaît.", ["Un café à lait.", "Un café du lait.", "Un café de lait."], "A1", "устойчиво: un café au lait."),
        ("Стакан воды, пожалуйста.", "Un verre d'eau, s'il vous plaît.", ["Un verre de l'eau.", "Un verre du eau.", "Un verre eau."], "A1", "количество + de/d' + сущ."),
        ("Я хочу купить хлеб.", "Je veux acheter du pain.", ["Je veux acheter le pain.", "Je veux acheter de pain.", "Je veux achète du pain."], "A2", "частичный артикль du pain."),
        ("Завтра я буду работать дома.", "Demain, je vais travailler à la maison.", ["Demain, je travaille pas maison.", "Demain, j'ai travaillé à maison.", "Demain, je suis travailler maison."], "A2", "Futur Proche: je vais travailler."),
        ("Вчера она уехала в Ниццу.", "Hier, elle est partie à Nice.", ["Hier, elle a parti à Nice.", "Hier, elle est parti à Nice.", "Hier, elle part à Nice."], "A2", "partir с être + ж.р. partie."),
        ("Я люблю слушать музыку.", "J'aime écouter de la musique.", ["J'aime écoute la musique.", "Je aime écouter musique.", "J'aime écouter du musique."], "A1", "aimer + infinitif."),
        ("Мы едем на поезде.", "Nous allons en train.", ["Nous allons à train.", "Nous allons au train.", "Nous allons chez train."], "A1", "en train / en bus."),
        ("Он ходит пешком на работу.", "Il va au travail à pied.", ["Il va en travail en pied.", "Il va à le travail à pied.", "Il va au travail sur pied."], "A2", "au travail + à pied."),
        ("Который сейчас час?", "Quelle heure est-il ?", ["Quel heure est-il ?", "Quelles heure est-il ?", "Combien heure est-il ?"], "A1", "heure ж.р. → Quelle heure."),
        ("Сегодня хорошая погода.", "Il fait beau aujourd'hui.", ["Il est beau aujourd'hui.", "C'est fait beau aujourd'hui.", "Il a beau aujourd'hui."], "A1", "Погода выражается через il fait."),
        ("У меня нет времени.", "Je n'ai pas le temps.", ["Je ne suis pas temps.", "Je n'ai pas un temps.", "Je pas ai le temps."], "A1", "avoir le temps → pas le temps."),
        ("Прямо, потом налево.", "Tout droit, puis à gauche.", ["Tout gauche, puis à droit.", "Toujours droit, puis gauche.", "En face, puis de gauche."], "A1", "tout droit, puis à gauche."),
        ("Можно заплатить картой ?", "Est-ce que je peux payer par carte ?", ["Est-ce que je peut payer carte ?", "Puis-je payer de carte ?", "Est-ce que peux je payer par carte ?"], "A2", "pouvoir → je peux + par carte."),
        ("Я ищу остановку автобуса.", "Je cherche l'arrêt de bus.", ["Je cherche le arrêt bus.", "Je cherche à l'arrêt de bus.", "Je cherche une arrêt de bus."], "A2", "arrêt (гласная) → l'arrêt de bus."),
        ("Моя подруга говорит по-французски.", "Mon amie parle français.", ["Ma amie parle français.", "Mon amie parlent français.", "Ma amie parles français."], "A2", "Перед гласной ж.р. → mon amie."),
        ("Мы едим сыр каждый день.", "Nous mangeons du fromage tous les jours.", ["Nous mangons du fromage.", "Nous mangeons de fromage.", "Nous mangeons au fromage."], "A2", "manger → nous mangeons + du."),
        ("Где вы работаете ?", "Où est-ce que vous travaillez ?", ["Où vous travaillez pas ?", "Quand est-ce que vous travaillez ?", "Pourquoi est-ce que vous travaillez ?"], "A1", "Où est-ce que..."),
        ("До скорой встречи !", "À bientôt !", ["À hier !", "En bientôt !", "Au bientôt !"], "A1", "À bientôt !"),
        ("Повторите, пожалуйста.", "Répétez, s'il vous plaît.", ["Répéter merci.", "Répètez s'il te.", "Vous répétez pas."], "A1", "Вежливый императив: Répétez."),
        ("Это рядом с вокзалом.", "C'est près de la gare.", ["C'est près la gare.", "C'est près à la gare.", "C'est près du gare."], "A1", "près de la gare."),
        ("Я очень рад вас видеть.", "Je suis ravi de vous voir.", ["Je suis ravi à vous voir.", "J'ai ravi de vous voir.", "Je suis ravi vous voir."], "A2", "être ravi de + infinitif."),
    ]
    for ru, correct, dist, lvl, expl in tr_a1a2_mc:
        opts = dist + [correct]
        rng.shuffle(opts)
        q.append(_make_tr(
            next_id(), "FR", tr, lvl, "Translation",
            "Выберите точный перевод короткой фразы (RU → FR):",
            ru, correct, "Базовая фраза DELF A1–A2.", expl, options=opts,
        ))

    tr_a1a2_written = [
        ("добрый день (1 слово)", "bonjour", [], "A1", "bonjour."),
        ("до свидания (2 слова)", "au revoir", [], "A1", "au revoir."),
        ("спасибо большое (2 слова)", "merci beaucoup", [], "A1", "merci beaucoup."),
        ("да, пожалуйста (4 слова)", "oui, s'il vous plaît", ["s'il vous plaît"], "A1", "s'il vous plaît."),
        ("добрый вечер (1 слово)", "bonsoir", [], "A1", "bonsoir."),
        ("спокойной ночи (2 слова)", "bonne nuit", [], "A1", "bonne nuit."),
        ("я француз (3 слова, м.р.)", "je suis français", [], "A1", "je suis français."),
        ("я говорю по-французски (3 слова)", "je parle français", [], "A1", "je parle français."),
        ("я иду в кино (4 слова)", "je vais au cinéma", [], "A1", "je vais au cinéma."),
        ("я живу в Лионе (4 слова)", "j'habite à lyon", ["j'habite à Lyon"], "A1", "J'habite à Lyon."),
        ("налево (2 слова)", "à gauche", [], "A1", "à gauche."),
        ("направо (2 слова)", "à droite", [], "A1", "à droite."),
        ("прямо (2 слова)", "tout droit", [], "A1", "tout droit."),
        ("хлеб (с неопредел. артиклем)", "un pain", ["du pain"], "A1", "un pain / du pain."),
        ("завтра вечером (2 слова)", "demain soir", [], "A2", "demain soir."),
    ]
    for ru, correct, acc, lvl, expl in tr_a1a2_written:
        q.append(_make_tr(
            next_id(), "FR", tr, lvl, "Translation",
            "Переведите короткую фразу на французский:",
            ru, correct, "Уровень A1–A2, проверьте артикли и предлоги.", expl, accepted=acc or None,
        ))

    # ------------------------------------------------------------------
    # 8. Word Order A1-A2 (30 tasks)
    # ------------------------------------------------------------------
    a1a2_orders = [
        (["Je", "suis", "étudiant", "à", "Paris."], "Je suis étudiant à Paris.", "A1", "Порядок SVO."),
        (["Tu", "habites", "près", "du", "parc", "?"], "Tu habites près du parc ?", "A1", "Интонационный вопрос."),
        (["Elle", "aime", "le", "chocolat", "chaud."], "Elle aime le chocolat chaud.", "A1", "Прилагательное цвета/свойства после сущ."),
        (["Nous", "allons", "au", "cinéma", "ce", "soir."], "Nous allons au cinéma ce soir.", "A1", "Место, затем время."),
        (["Est-ce", "que", "vous", "parlez", "anglais", "?"], "Est-ce que vous parlez anglais ?", "A1", "Est-ce que + S + V + O."),
        (["Je", "ne", "mange", "pas", "de", "viande."], "Je ne mange pas de viande.", "A1", "ne... pas + de."),
        (["Il", "n'a", "pas", "le", "temps", "aujourd'hui."], "Il n'a pas le temps aujourd'hui.", "A1", "n'a pas le temps."),
        (["Je", "vais", "acheter", "du", "pain", "frais."], "Je vais acheter du pain frais.", "A1", "Futur Proche."),
        (["Demain,", "nous", "allons", "visiter", "le", "musée."], "Demain, nous allons visiter le musée.", "A1", "Время в начале + Futur Proche."),
        (["Hier,", "j'ai", "pris", "le", "train", "tôt."], "Hier, j'ai pris le train tôt.", "A2", "Passé Composé с avoir."),
        (["Marie", "est", "arrivée", "en", "retard", "hier."], "Marie est arrivée en retard hier.", "A2", "Passé Composé с être + ж.р."),
        (["Où", "est", "la", "boulangerie", "la", "plus", "proche", "?"], "Où est la boulangerie la plus proche ?", "A2", "Вопрос о месте."),
        (["C'est", "une", "petite", "ville", "très", "calme."], "C'est une petite ville très calme.", "A2", "petite перед сущ., calme после."),
        (["Combien", "coûte", "un", "billet", "de", "métro", "?"], "Combien coûte un billet de métro ?", "A1", "Вопрос о цене."),
        (["Je", "voudrais", "un", "café", "et", "un", "croissant."], "Je voudrais un café et un croissant.", "A1", "Заказ в кафе."),
        (["Ils", "travaillent", "ensemble", "tous", "les", "jours."], "Ils travaillent ensemble tous les jours.", "A1", "Частотность в конце."),
        (["Mon", "amie", "habite", "dans", "un", "grand", "appartement."], "Mon amie habite dans un grand appartement.", "A2", "mon amie + grand перед сущ."),
        (["Nous", "ne", "voulons", "pas", "prendre", "le", "taxi."], "Nous ne voulons pas prendre le taxi.", "A2", "Отрицание перед инфинитивом."),
        (["Est-ce", "qu'il", "fait", "beau", "à", "Lyon", "?"], "Est-ce qu'il fait beau à Lyon ?", "A1", "Вопрос о погоде."),
        (["Elle", "achète", "des", "pommes", "rouges", "au", "marché."], "Elle achète des pommes rouges au marché.", "A1", "Цвет (rouges) после сущ."),
        (["Quand", "est-ce", "que", "le", "cours", "commence", "?"], "Quand est-ce que le cours commence ?", "A2", "Quand est-ce que + S + V."),
        (["Je", "me", "lève", "à", "sept", "heures", "chaque", "matin."], "Je me lève à sept heures chaque matin.", "A2", "Возвратный глагол + время."),
        (["Vous", "devez", "tourner", "à", "gauche", "ici."], "Vous devez tourner à gauche ici.", "A2", "Указание дороги."),
        (["Paul", "lit", "son", "journal", "devant", "la", "fenêtre."], "Paul lit son journal devant la fenêtre.", "A1", "Притяжательное + предлог места."),
        (["Nous", "sommes", "restés", "à", "la", "maison", "dimanche."], "Nous sommes restés à la maison dimanche.", "A2", "Passé Composé с être."),
        (["Pourquoi", "est-ce", "que", "tu", "es", "fatigué", "?"], "Pourquoi est-ce que tu es fatigué ?", "A1", "Вопрос с pourquoi."),
        (["Il", "y", "a", "deux", "chaises", "dans", "la", "chambre."], "Il y a deux chaises dans la chambre.", "A1", "Конструкция il y a."),
        (["Elle", "va", "mettre", "sa", "nouvelle", "robe", "bleue."], "Elle va mettre sa nouvelle robe bleue.", "A2", "Futur Proche + порядок прилагательных."),
        (["Je", "ne", "vais", "pas", "regarder", "la", "télé", "ce", "soir."], "Je ne vais pas regarder la télé ce soir.", "A2", "Отрицательный Futur Proche."),
        (["Tu", "veux", "venir", "chez", "moi", "samedi", "?"], "Tu veux venir chez moi samedi ?", "A1", "Приглашение с chez moi."),
    ]
    for tokens, correct, level, expl in a1a2_orders:
        q.append(_make_order(
            next_id(), "FR", tr, level, "Syntax · Word Order",
            "Соберите правильное французское предложение:",
            tokens, correct, "Проверьте порядок слов, отрицание и прилагательные.", expl, rng,
        ))

    return q


# ---------------------------------------------------------------------------
# BULGARIAN (250 tasks: A1-B2)
# ---------------------------------------------------------------------------

def build_bg(rng: random.Random) -> dict[str, Any]:
    tracks = [
        {"id": "general-bg", "name": "Български A1–B2", "subtitle": "A1–B2 · Граматика, Лексика & Словоред", "levels": ["A1", "A2", "B1", "B2"]},
        {"id": "exam-bg", "name": "Изпит B1 / B2", "subtitle": "B1–B2 · Членуване, Времена & Преизказно", "levels": ["B1", "B2"]},
    ]
    q: list[dict[str, Any]] = []
    idx = 0

    def next_id() -> str:
        nonlocal idx
        idx += 1
        return f"bg-q{idx:03d}"

    def bg_tracks(level: str) -> list[str]:
        return ["general-bg", "exam-bg"] if level in ("B1", "B2") else ["general-bg"]

    # 1. Grammar MCQs (65 items)
    bg_gram_mc = [
        ("___ е много интересен и модерен.", "Градът", ["Града", "Градта", "Градто"], "A1", "Grammar · Членуване", "Градът — подлежащее в м.р. ед.ч. → полный член -ът."),
        ("Аз познавам добре ___ на София.", "центъра", ["центърът", "центърта", "центърто"], "A1", "Grammar · Членуване", "Дополнение в м.р. ед.ч. → краткий член -а."),
        ("___ чете нова книга в стаята.", "Учителят", ["Учителя", "Учителта", "Учителът"], "A2", "Grammar · Членуване", "Учител → подлежащее → полный член -ят."),
        ("Виждам ___ пред университета.", "учителя", ["учителят", "учителта", "учителто"], "A2", "Grammar · Членуване", "Прямое дополнение → краткий член -я."),
        ("___ е на масата в кухнята.", "Книгата", ["Книгът", "Книгото", "Книгате"], "A1", "Grammar · Членуване", "Книга (ж.р.) → член -та."),
        ("___ пред къщата е много високо.", "Дървото", ["Дървата", "Дървът", "Дървоте"], "A1", "Grammar · Членуване", "Дърво (ср.р.) → член -то."),
        ("___ вече пристигнаха на гарата.", "Гостите", ["Гостита", "Гостито", "Гостът"], "A1", "Grammar · Членуване", "Мн.ч. с окончанием -и → член -те."),
        ("___ ми харесва повече от лятото.", "Зимата", ["Зимът", "Зимото", "Зимате"], "A1", "Grammar · Членуване", "Зима (ж.р.) → -та."),
        ("___ проект беше приет единодушно.", "Новият", ["Новия", "Новата", "Новото"], "B1", "Grammar · Членуване", "Членуется только первое слово (прилагательное), подлежащее → -ят."),
        ("Ние подкрепихме ___ проект.", "новия", ["новият", "новата", "новото"], "B1", "Grammar · Членуване", "Дополнение → краткий член -я."),
        ("___ е отворен всеки ден до осем.", "Магазинът", ["Магазина", "Магазинта", "Магазинто"], "A1", "Grammar · Членуване", "Подлежащее м.р. → полный член -ът."),
        ("Купих хляб от ___ до нас.", "магазина", ["магазинът", "магазинта", "магазинто"], "A1", "Grammar · Членуване", "После предлога (дополнение) → краткий член -а."),
        ("___ на бюрото не работи.", "Компютърът", ["Компютъра", "Компютърта", "Компютърто"], "A2", "Grammar · Членуване", "Подлежащее м.р. → -ът."),
        ("Трябва да поправя ___ до петък.", "компютъра", ["компютърът", "компютърта", "компютърто"], "A2", "Grammar · Членуване", "Прямое дополнение → -а."),
        ("___ играят в парка цял следобед.", "Децата", ["Децате", "Децото", "Децът"], "A1", "Grammar · Членуване", "Деца (мн.ч. на -а) → член -та."),
        ("Ние ___ български език от миналата година.", "учим", ["учиме", "учат", "учи"], "A1", "Tenses · Сегашно", "1 л. мн.ч. у глаголов 2 спр.: учим (не учиме)."),
        ("Всяка сутрин те ___ кафе без захар.", "пият", ["пиеме", "пие", "пиеш"], "A1", "Tenses · Сегашно", "3 л. мн.ч. от пия → пият."),
        ("Ти често ___ до морето през юли.", "пътуваш", ["пътува", "пътувам", "пътуват"], "A1", "Tenses · Сегашно", "2 л. ед.ч. 3 спр. → -аш."),
        ("Вие ___ ли да говорите по-бавно?", "можете", ["можеш", "могат", "може"], "A1", "Tenses · Сегашно", "2 л. мн.ч. от мога → можете."),
        ("Аз ___ наблизо до парка.", "живея", ["живееш", "живеем", "живеят"], "A1", "Tenses · Сегашно", "1 л. ед.ч. → живея."),
        ("Утре ___ в Пловдив рано сутринта.", "ще замина", ["заминах", "бях заминал", "няма да заминавам ли"], "A2", "Tenses · Бъдеще", "Будущее время: ще + настоящее время."),
        ("В неделя аз ___ на работа.", "няма да ходя", ["не ще ходя", "не ходих", "не съм ходил"], "A2", "Tenses · Бъдеще", "Отрицание будущего: няма да + глагол."),
        ("___ дойдеш ли на концерта в петък?", "Ще", ["Няма", "Дали ще си", "Бил"], "A2", "Tenses · Бъдеще", "Вопрос в будущем времени: Ще + глагол + ли?"),
        ("След два дни ние ___ новия договор.", "ще подпишем", ["подписахме", "подписвахме", "сме подписали"], "A2", "Tenses · Бъдеще", "Маркер «след два дни» → будущее время."),
        ("Дъждът ___ да спре до вечерта.", "няма", ["не", "никога", "никой"], "A2", "Tenses · Бъдеще", "няма да + глагол = отрицание в будущем."),
        ("Вчера ___ много интересен филм.", "гледах", ["гледам", "ще гледам", "да гледам"], "A2", "Tenses · Аорист", "Вчера → прошедшее время (аорист гледах)."),
        ("Миналия месец тя ___ нов апартамент.", "купи", ["купува", "ще купи", "е купувала"], "B1", "Tenses · Аорист", "Завершенный факт в прошлом → аорист купи."),
        ("Преди една седмица ние ___ в Бургас.", "бяхме", ["сме", "ще бъдем", "бъдем"], "A2", "Tenses · Аорист", "Аорист от съм (ние) → бяхме."),
        ("Изведнъж токът ___ в целия квартал.", "спря", ["спира", "ще спре", "е спирал"], "B1", "Tenses · Аорист", "Внезапное завершенное событие → аорист."),
        ("Миналата година те ___ курс по английски.", "завършиха", ["завършват", "ще завършат", "завърши"], "B1", "Tenses · Аорист", "3 л. мн.ч. аорист → -ха."),
        ("Вече ___ чел тази книга два пъти.", "съм", ["бях", "ще", "е"], "B1", "Tenses · Перфект", "1 л. ед.ч. перфект: съм чел."),
        ("Още не ___ получили отговор от банката.", "сме", ["бяхме", "сте", "са"], "B1", "Tenses · Перфект", "1 л. мн.ч. перфект: сме получили."),
        ("Мария вече ___ за работа.", "е тръгнала", ["тръгна ли", "е тръгнал", "ще тръгне"], "B1", "Tenses · Перфект", "Ж.р. ед.ч. перфект: е тръгнала."),
        ("Никога не ___ бил във Варна през зимата.", "съм", ["си", "е", "са"], "A2", "Tenses · Перфект", "Жизненный опыт с «никога не» → съм бил."),
        ("Иван ___ купил билетите още вчера сутринта (лично знам).", "е", ["да", "ще", "би"], "B1", "Tenses · Перфект", "В 3 л. ед.ч. перфекта связка е сохраняется."),
        ("Искам ___ говоря с управителя.", "да", ["че", "за да", "ако"], "A2", "Syntax · Да-конструкция", "После искам вместо инфинитива ставится да + глагол."),
        ("Той може ___ плува много добре.", "да", ["ли", "че", "ще"], "A2", "Syntax · Да-конструкция", "После мога → да + спрягаемый глагол."),
        ("Утре трябва ___ стана в шест часа.", "да", ["ще", "че", "ако"], "A2", "Syntax · Да-конструкция", "трябва да + глагол в одном лице."),
        ("Отидох в библиотеката, ___ да намеря статията.", "за", ["че", "до", "от"], "B1", "Syntax · Да-конструкция", "Союз цели: за да."),
        ("Тя каза, ___ ще пристигне след час.", "че", ["да", "ли", "ако"], "A2", "Grammar · Съюзи", "Изъяснительный союз (что) → че."),
        ("Обичам да чета, ___ вечер имам свободно време.", "когато", ["защото", "макар че", "освен"], "A2", "Grammar · Съюзи", "Временной союз (когда) → когато."),
        ("Не излязох, ___ валеше силен дъжд.", "защото", ["въпреки че", "ако", "за да"], "A2", "Grammar · Съюзи", "Причина (потому что) → защото."),
        ("___ беше студено, разходихме се в парка.", "Въпреки че", ["Защото", "Щом", "За да"], "B1", "Grammar · Съюзи", "Уступка (несмотря на то что) → въпреки че."),
        ("___ вали утре, ще останем вкъщи.", "Ако", ["Когато минала", "Защото", "Макар"], "A2", "Grammar · Съюзи", "Условие (если) → ако."),
        ("___ дойдеш, ще ти покажа снимките.", "Щом", ["Въпреки че", "Защо", "Където"], "B2", "Grammar · Съюзи", "Щом = как только / раз уж."),
        ("Той ___ даде ключа веднага.", "ми", ["ме", "аз", "мен"], "A2", "Grammar · Местоимения", "Кому? (Dat.) → краткое местоимение ми."),
        ("Вчера ___ срещнах пред киното.", "го", ["му", "той", "негов"], "A2", "Grammar · Местоимения", "Кого? (Akk., м.р.) → го."),
        ("Дадох ___ книгата за уикенда.", "ѝ", ["я", "тя", "нея"], "B1", "Grammar · Местоимения", "Кому? (Dat., ж.р.) → ѝ (с ударением)."),
        ("Виждаш ли колегите? Да, виждам ___.", "ги", ["им", "тях", "те"], "A2", "Grammar · Местоимения", "Кого? (Akk., мн.ч.) → ги."),
        ("Благодарих ___ за помощта.", "им", ["ги", "тях", "те"], "B1", "Grammar · Местоимения", "Кому? (Dat., мн.ч.) → им."),
        ("Моля, обади ___ утре сутрин!", "ми се", ["ме се", "се ми", "аз се"], "B1", "Grammar · Местоимения", "Возвратный глагол обадя се + кому (ми) → ми се."),
        ("Ще ти кажа, когато ___ видя.", "я", ["ѝ", "тя", "нея"], "B1", "Grammar · Местоимения", "Кого? (Akk., ж.р.) → я."),
        ("В стаята има три ___.", "стола", ["столове", "столи", "стол"], "B1", "Grammar · Бройна форма", "После числительного у неодуш. м.р. ед.ч. → бройна форма на -а (три стола)."),
        ("Купих пет ___ за проекта.", "компютъра", ["компютри", "компютъри", "компютър"], "B1", "Grammar · Бройна форма", "Числительное + неодуш. м.р. → пет компютъра."),
        ("На срещата дойдоха четирима ___.", "инженери", ["инженера", "инженер", "инженерима"], "B2", "Grammar · Бройна форма", "Для лиц м.р. используется числительное на -ма + обычное мн.ч."),
        ("Това кафе е ___ от другото.", "по-хубаво", ["по хубаво", "най-хубаво", "много хубаво"], "A2", "Grammar · Степенуване", "Сравнительная степень пишется через дефис: по-хубаво."),
        ("София е ___ град в България.", "най-големият", ["по-големият", "най големият", "най-голям"], "A2", "Grammar · Степенуване", "Превосходная степень через дефис + полный член: най-големият."),
        ("Отивам ___ работа с метрото.", "на", ["в", "до", "от"], "A1", "Grammar · Предлози", "Устойчивый предлог: на работа."),
        ("Книгата е ___ масата.", "на", ["в", "през", "за"], "A1", "Grammar · Предлози", "На поверхности → на масата."),
        ("Прибирам се вкъщи ___ 18:00 часа.", "в", ["на", "през", "до"], "A1", "Grammar · Предлози", "Точное время → в 18:00 часа."),
        ("___ лятото често ходим на планина.", "През", ["На", "В", "До"], "A2", "Grammar · Предлози", "Времена года, недели → през лятото."),
        ("Това е подарък ___ моята сестра.", "за", ["на", "от", "с"], "A1", "Grammar · Предлози", "Предназначение (для) → за."),
        ("Според вестниците вчера той ___ за Германия (преизказ).", "заминал", ["е заминал", "заминава", "ще замине"], "B2", "Grammar · Преизказно", "В преизказном наклонении 3 л. опускается связка е."),
        ("Казаха, че гостите вече ___ пристигнали (преизказ).", "били", ["са", "бяха", "ще са"], "B2", "Grammar · Преизказно", "Сложный пересказ со слов → били пристигнали (без са)."),
        ("Ако имах повече време, ___ да уча италиански.", "бих започнал", ["започвам", "ще започна", "започнах"], "B2", "Grammar · Условно", "Условное наклонение: бих + л-причастие (без да)."),
    ]
    for sent, correct, dist, level, cat, expl in bg_gram_mc:
        opts = dist + [correct]
        rng.shuffle(opts)
        q.append(_make_mc(
            next_id(), "BG", bg_tracks(level), level, cat,
            "Изберете граматически правилния вариант:", sent, opts, correct,
            "Обърнете внимание на члена, времето или клитиката.", expl,
        ))

    # 2. Grammar fill-blank (40 items)
    bg_fill = [
        ("В стаята има един нов стол. ___ е много удобен. (стол, пълен член)", "Столът", "A1", "Членуване", "Подлежащее м.р. ед.ч. → Столът."),
        ("Купих нов стол и сложих ___ до прозореца. (стол, кратък член)", "стола", "A1", "Членуване", "Дополнение м.р. ед.ч. → стола."),
        ("Искам ___ отида на кино тази вечер.", "да", "A2", "Да-конструкция", "После искам → да + глагол."),
        ("Не мога ___ дойда днес на срещата.", "да", "A2", "Да-конструкция", "После мога → да + глагол."),
        ("Утре ___ вали сняг в планините.", "ще", "A2", "Бъдеще", "Частица будущего времени → ще."),
        ("Днес ___ да има лекция, преподавателят е болен.", "няма", "A2", "Бъдеще", "Отрицание будущего: няма да."),
        ("Вчера аз ___ (чета) цялата вечер.", "четох", "B1", "Аорист", "Аорист 1 л. ед.ч. от чета → четох."),
        ("Ние ___ (говоря) с директора вчера.", "говорихме", "B1", "Аорист", "Аорист 1 л. мн.ч. → говорихме."),
        ("Те ___ (отивам → отида) на море миналия август.", "отидоха", "B1", "Аорист", "Аорист 3 л. мн.ч. от отида → отидоха."),
        ("Аз вече ___ бил в Пловдив.", "съм", "A2", "Перфект", "1 л. ед.ч. перфект → съм."),
        ("Ти ___ ли виждал новия музей?", "си", "A2", "Перфект", "2 л. ед.ч. перфект → си."),
        ("Ние още не ___ започнали задачата.", "сме", "A2", "Перфект", "1 л. мн.ч. перфект → сме."),
        ("Вие ___ ли чули тази новина?", "сте", "A2", "Перфект", "2 л. мн.ч. перфект → сте."),
        ("Те ___ дошли навреме за влака.", "са", "A2", "Перфект", "3 л. мн.ч. перфект → са."),
        ("Той не ___ видя вчера в офиса. (мен — кратка форма)", "ме", "A2", "Местоимения", "Прямое дополнение «меня» → ме."),
        ("Моля, кажи ___ къде е аптеката. (на мен — кратка форма)", "ми", "A2", "Местоимения", "Косвенное «мне» → ми."),
        ("Пиша ___ писмо всеки месец. (на него — кратка форма)", "му", "B1", "Местоимения", "Косвенное м.р. → му."),
        ("Ще ___ потърся утре по телефона. (тебе — кратка форма)", "те", "A2", "Местоимения", "Прямое «тебя» → те."),
        ("На изпита имаше два ___ (вариант, бройна форма).", "варианта", "B1", "Бройна форма", "После числительного у неодуш. м.р. → -а."),
        ("В офиса работят три ___ (принтер, бройна форма).", "принтера", "B1", "Бройна форма", "три принтера."),
        ("Къщата на сестра ми е ___ (голям, ср. степен).", "по-голяма", "A2", "Степенуване", "Сравнительная степень с дефисом: по-голяма."),
        ("Това е ___ (добър, превъзходна степен) идея.", "най-добрата", "B1", "Степенуване", "Превосходная степень ж.р. → най-добрата.", ["най-добра"]),
        ("Разговарям ___ колега по телефона.", "с", "A1", "Предлози", "с + сущ."),
        ("Отивам ___ магазина за мляко.", "до", "A1", "Предлози", "до магазина / в магазина.", ["в"]),
        ("Пътувам ___ влак до Варна.", "с", "A1", "Предлози", "На транспорте → с влак / с автобус."),
        ("Той живее в България ___ три години.", "от", "A2", "Предлози", "«В течение 3 лет (до сих пор)» → от три години."),
        ("След работа отивам ___ фитнес.", "на", "A1", "Предлози", "Устойчиво: на фитнес / на кино / на театър."),
        ("Всяка сутрин ___ (ставам, аз) в седем.", "ставам", "A1", "Сегашно", "1 л. ед.ч. 3 спр. → ставам."),
        ("Те ___ (работя, сегашно) дистанционно.", "работят", "A1", "Сегашно", "3 л. мн.ч. 2 спр. → работят."),
        ("Ние ___ (пия, сегашно) зелен чай.", "пием", "A1", "Сегашно", "1 л. мн.ч. 1 спр. → пием."),
        ("Учителката ___ (влизам, аорист) точно в осем.", "влезе", "B1", "Аорист", "Аорист 3 л. ед.ч. от вляза → влезе."),
        ("Вчера ___ (купя, аз, аорист) два билета.", "купих", "B1", "Аорист", "Аорист 1 л. ед.ч. от купя → купих."),
        ("Той ___ (направя, аорист) страхотна презентация.", "направи", "B1", "Аорист", "Аорист 3 л. ед.ч. от направя → направи."),
        ("Трябва ___ си купим нови обувки.", "да", "A2", "Да-конструкция", "трябва да + си + глагол."),
        ("Когато имам време, обичам ___ готвя.", "да", "A1", "Да-конструкция", "обичам да + глагол."),
        ("Според новините градът ___ (бъда, преизказ, 3 л. ед.ч.) много спокоен.", "бил", "B2", "Преизказно", "Пересказ от съм → бил (без е)."),
        ("Казаха, че срещата ___ (свърша, преизказ, ж.р.) рано.", "свършила", "B2", "Преизказно", "Пересказ ж.р. → свършила (без е)."),
        ("Той ___ (искам, условно 1 л.) да помогна.", "бих искал", "B1", "Условно", "Условное наклонение → бих искал.", ["би искал"]),
        ("Дали имате свободна маса? — Имате ___ свободна маса?", "ли", "A1", "Въпроси", "Вопросительная частица ли ставится после глагола."),
        ("Вчера валя дъжд, ___ днес е слънчево.", "но", "A1", "Съюзи", "Противопоставление → но / а.", ["а"]),
    ]
    for sent, ans, level, cat, expl, *rest in bg_fill:
        acc = rest[0] if rest else None
        q.append(_make_fill(
            next_id(), "BG", bg_tracks(level), level, f"Grammar · {cat}",
            "Впишите правильную форму или слово:", sent, ans,
            "Проверьте член, время, клитику или предлог.", expl, accepted=acc,
        ))

    # 3. Error Correction (25 items)
    bg_errors = [
        ("Учителя говори ясно на урока.", "Учителят", ["учителят говори ясно на урока"], "A2", "Учителят — подлежащее, нужен полный член -ят."),
        ("Го видях вчера на спирката.", "Видях го", ["видях го вчера на спирката"], "A2", "Краткое местоимение го не может стоять в начале предложения."),
        ("Не ще мога да дойда на срещата.", "Няма да", ["няма да мога"], "A2", "Отрицание будущего времени: няма да + глагол."),
        ("Ние учиме български от една година.", "учим", ["ние учим"], "A2", "Литературная норма 1 л. мн.ч.: учим (не учиме)."),
        ("Искам да кажа ти една новина.", "да ти кажа", ["ти кажа"], "A2", "Клитика ти стоит между да и глаголом."),
        ("Вчера купих три хлябове.", "хляба", ["три хляба"], "B1", "Бройна форма после числительного: три хляба."),
        ("Това е най големия град.", "най-големият", ["най-големия"], "B1", "най- пишется через дефис; для подлежащего полный член."),
        ("Книгата е по интересна от филма.", "по-интересна", [], "A2", "Сравнительная частица по- пишется через дефис."),
        ("Ще ти обадя утре сутрин.", "се обадя", ["ще ти се обадя"], "B1", "Глагол возвратный: обадя се (Ще ти се обадя)."),
        ("Той отиде в работа рано.", "на работа", ["на"], "A1", "Устойчивый предлог: на работа."),
        ("Видях новият филм вчера.", "новия", ["новия филм"], "B1", "Прямое дополнение → краткий член -я (новия)."),
        ("Четах тази книга вчера цял ден.", "четох", [], "B1", "Для завершенного факта в прошлом (вчера) — аорист четох."),
        ("Ако бих имал време, щях да дойда.", "имах", ["ако имах"], "B2", "В придаточном с ако не ставится бих."),
        ("Дадох го му преди малко.", "му го", ["дадох му го"], "B1", "Порядок двух клитик: сначала Dat. (му), потом Akk. (го)."),
        ("Тя каза да ще закъснее.", "че", ["че ще закъснее"], "A2", "Изъяснительное «что» — че, не да."),
        ("В стаята имаше пет студента.", "студенти", ["петима студенти"], "B1", "Для лиц м.р. бройна форма не используется (петима студенти)."),
        ("Немам време днес.", "Нямам", [], "A1", "Литературная форма: нямам (не немам)."),
        ("Той беше се върнал — wait: Той се е върнал у дома снощи.", "се върна", [], "B1", "Со словом снощи обычно аорист: Той се върна."),
        ("Искам да не пуша тук — не! Правилният вариант е: Мисля, че той не е прав. Замени: Не си ме разбрал? — Да, не ме.", "не съм", ["не съм те разбрал"], "B1", "Повтор вспомогательного глагола в кратком ответе."),
        ("Той дойде за да ми помогни.", "помогне", ["помогне"], "B1", "3 л. ед.ч. 1 спр. от помогна → помогне (не помогни)."),
        ("Се радвам да те видя.", "Радвам се", [], "A2", "Частица се не может открывать предложение."),
        ("Ми харесва този град.", "Харесва ми", [], "A2", "Краткое местоимение ми не ставится в начале предложения."),
        ("Те работят във вторник и в четвъртък, а през събота почиват.", "в събота", [], "A2", "С днями недели используется предлог в (в събота)."),
        ("Той сигурно е забравил, казаха, че той е дошъл късно (пересказ).", "дойде/дошъл", ["дошъл"], "B2", "В пересказе 3 л. е опускается: казаха, че той дошъл късно."),
        ("Дали ти знаеш ли къде е гарата?", "Знаеш ли", ["дали знаеш"], "B1", "Нельзя совмещать дали и ли в одном вопросе."),
    ]
    # Replace items 17 and 18 with crisp unambiguous traps
    bg_errors[17] = ("Мога да отивам утре, ако имам време (еднократно).", "отида", ["да отида"], "B1", "Для однократного действия после мога да нужен совершенный вид (отида).")
    bg_errors[18] = ("Аз живея в София от пет години вече — в офиса има два стол.", "стола", ["два стола"], "A2", "После числительного два у неодуш. м.р. нужна бройна форма: два стола.")
    bg_errors[23] = ("Според вестника вчера влакът е закъснял с час (чист преизказ).", "закъснял", ["влакът закъснял"], "B2", "При пересказе в 3 л. ед.ч. связка е опускается: влакът закъснял.")
    for sent, correct, acc, level, expl in bg_errors:
        q.append(_make_err(
            next_id(), "BG", bg_tracks(level), level, "Grammar · Error Correction",
            "Намерете и поправете грешката (напишете само вярната дума/фраза):",
            sent, correct, acc, "Проверете члена, клитиката, предлога или времето.", expl,
        ))

    # 4. Vocabulary & False Friends RU<->BG (45 MCQs)
    bg_vocab_mc = [
        ("Ложный друг: «направо» по-болгарски означает...", "прямо", ["направо (вправо)", "назад", "налево"], "A1"),
        ("Ложный друг: «гора» по-болгарски означает...", "лес", ["гора (возвышенность)", "долина", "река"], "A1"),
        ("Ложный друг: «стол» по-болгарски означает...", "стул", ["стол (обеденный)", "шкаф", "полка"], "A1"),
        ("Ложный друг: «маса» по-болгарски означает...", "стол", ["масса (тяжесть)", "диван", "кресло"], "A1"),
        ("Ложный друг: «булка» по-болгарски означает...", "невеста", ["хлебная булка", "пирог", "девушка"], "A2"),
        ("Ложный друг: «майка» по-болгарски означает...", "мама / мать", ["майка (одежда)", "рубашка", "тетя"], "A1"),
        ("Ложный друг: «дума» по-болгарски означает...", "слово", ["мысль", "парламент", "фраза"], "A2"),
        ("Ложный друг: «живот» по-болгарски означает...", "жизнь", ["живот (часть тела)", "здоровье", "тело"], "A1"),
        ("Ложный друг: «диня» по-болгарски означает...", "арбуз", ["дыня", "тыква", "яблоко"], "A1"),
        ("Ложный друг: «ягода» по-болгарски означает...", "клубника", ["смородина", "вишня", "малина"], "A1"),
        ("Ложный друг: «чаша» по-болгарски означает...", "стакан / бокал", ["чашка только с блюдцем", "ложка", "тарелка"], "A2"),
        ("Ложный друг: «пари» по-болгарски означает...", "деньги", ["пары (влюбленные)", "туман", "перчатки"], "A1"),
        ("Ложный друг: «пъпеш» по-болгарски означает...", "дыня", ["перец", "персик", "арбуз"], "A2"),
        ("Ложный друг: «седмица» по-болгарски означает...", "неделя", ["седьмой этаж", "семеро", "суббота"], "A1"),
        ("Ложный друг: «година» по-болгарски означает...", "год", ["час", "время суток", "сезон"], "A1"),
        ("Ложный друг: «час» по-болгарски означает...", "час / урок", ["год", "минута", "утро"], "A1"),
        ("Ложный друг: «неделя» по-болгарски означает...", "воскресенье", ["вся неделя (7 дней)", "понедельник", "выходные"], "A1"),
        ("Ложный друг: «среща» по-болгарски означает...", "встреча", ["среда", "вечер", "договор"], "A2"),
        ("Ложный друг: «урок» по-болгарски означает...", "урок / занятие", ["сглаз", "каникулы", "оценка"], "A2"),
        ("Ложный друг: «правя» по-болгарски означает...", "делать", ["править (управлять)", "проверять", "писать"], "A1"),
        ("Ложный друг: «корем» по-болгарски означает...", "живот", ["корень", "спина", "горло"], "B1"),
        ("Ложный друг: «стая» по-болгарски означает...", "комната", ["стая птиц", "окно", "лестница"], "A1"),
        ("Ложный друг: «планина» по-болгарски означает...", "гора", ["равнина", "море", "пляж"], "A1"),
        ("Ложный друг: «билет за влак» — это...", "билет на поезд", ["билет на самолет", "пропуск", "квитанция"], "A1"),
        ("Ложный друг: «гара» — это...", "вокзал", ["гараж", "аптека", "почта"], "A1"),
        ("Отказвам се от ___.", "договора", ["времето", "стола", "небето"], "B1"),
        ("Трябва да направя ___ за зъболекар.", "резервация / час", ["прозорец", "пътека", "закуска"], "B1"),
        ("В центъра има голямо ___ в пет часá.", "задръстване", ["споразумение", "училище", "удоволствие"], "B1"),
        ("Фирмата търси специалист с опит и ___.", "препоръки", ["чадъри", "билети", "балкони"], "B2"),
        ("Поради ремонта асансьорът е ___.", "временно спрян", ["сладък", "нов", "топъл"], "B1"),
        ("Собственикът иска ___ в началото на всеки месец.", "наема", ["снега", "ключа", "вестника"], "B1"),
        ("След дългата разходка се чувствам ___.", "уморен", ["скъп", "празен", "висок"], "A2"),
        ("Крайният ___ за предаване е петък.", "срок", ["вход", "под", "шум"], "B1"),
        ("Има ли ___ за студенти в музея?", "намаление", ["събитие", "сравнение", "условие"], "A2"),
        ("Пътят минава ___ красива планина.", "през", ["освен", "дори", "макар"], "A2"),
        ("Той успя да ___ проблема много бързо.", "реши", ["счупи", "загуби", "изпие"], "A2"),
        ("Моля, запазете ___ след покупката.", "касовата бележка", ["вратата", "зимата", "улицата"], "B1"),
        ("Договорът влиза в ___ от първи януари.", "сила", ["вода", "стая", "чанта"], "B2"),
        ("Изпитвам голямо ___ към вашия труд.", "уважение", ["разписание", "закъснение", "съседи"], "B2"),
        ("Условията за работа са изключително ___.", "благоприятни", ["мокри", "гладни", "тесни"], "B2"),
        ("Изследването доказва ___ на новата методика.", "ефективността", ["шума", "студа", "мрака"], "B2"),
        ("Разходите за отопление се ___ тази зима.", "увеличиха", ["засмяха", "забравиха", "отпочинаха"], "B1"),
        ("Влакът пристига с десет минути ___.", "закъснение", ["учебник", "опит", "резултат"], "A2"),
        ("Предложението е много ___ за малкия бизнес.", "изгодно", ["скучно", "тъжно", "студено"], "B2"),
        ("Трябва да се ___ с местните правила.", "съобразим", ["обядваме", "почиваме", "спим"], "B2"),
    ]
    for prompt_or_sent, correct, dist, level in bg_vocab_mc:
        opts = dist + [correct]
        rng.shuffle(opts)
        is_ff = prompt_or_sent.startswith("Ложный друг:")
        q.append(_make_mc(
            next_id(), "BG", bg_tracks(level), level,
            "Vocabulary · Лексика",
            prompt_or_sent if is_ff else "Изберете най-подходящата дума по смисъл:",
            None if is_ff else prompt_or_sent,
            opts, correct,
            "Осторожно с «ложными друзьями» между русским и болгарским!" if is_ff else "Оценете контекста.",
            f"Правилният отговор е «{correct}».",
        ))

    # 5. Translation RU -> BG (45 items: 30 MC + 15 written)
    bg_tr_mc = [
        ("Я хочу пойти в кино.", "Искам да отида на кино.", ["Искам отивам в кино.", "Искам да отивам в кино.", "Искам че отида на кино."], "A1", "Да-конструкция + предлог на кино."),
        ("Завтра я не приду.", "Утре няма да дойда.", ["Утре не ще дойда.", "Утре не дойдох.", "Утре не съм дошъл."], "A2", "Отрицание будущего: няма да."),
        ("Вчера я купил билет.", "Вчера купих билет.", ["Вчера купувам билет.", "Вчера ще купя билет.", "Вчера купех билет."], "A2", "Аорист купих."),
        ("Поворачивайте прямо!", "Завийте / вървете направо!", ["Вървете надясно!", "Вървете наляво!", "Вървете назад!"], "A1", "направо = прямо."),
        ("Где находится вокзал?", "Къде се намира гарата?", ["Къде е гаражът?", "Кога идва гарата?", "Какво е гарата?"], "A1", "гара = вокзал."),
        ("Мне нравится этот город.", "Харесва ми този град.", ["Ми харесва този град.", "Аз харесват този град.", "Харесвам ми този град."], "A2", "Клитика ми после глагола."),
        ("Я тебя не видел.", "Не те видях.", ["Те не видях.", "Не видях те ти.", "Аз не ти видях."], "A2", "После не клитика перед глаголом."),
        ("Сколько это стоит?", "Колко струва това?", ["Какво струва това?", "Кога струва това?", "Къде струва това?"], "A1", "Колко струва?"),
        ("Извините за опоздание.", "Извинете за закъснението.", ["Извинете за спирката.", "Извинете за цената.", "Извинете за стаята."], "A2", "закъснение = опоздание (членовано: -то)."),
        ("Я живу здесь три года.", "Живея тук от три години.", ["Живея тук за три години.", "Живея тук през три години.", "Живях тук до три години."], "A2", "Длительность до сих пор → от."),
        ("Идем прямо в лес.", "Отиваме направо в гората.", ["Отиваме надясно в планината.", "Отиваме в планината.", "Отиваме в стаята."], "A2", "гора = лес; направо = прямо."),
        ("Два стула стоят у стола.", "Два стола са до масата.", ["Две маси са до стола.", "Два стол са до маса.", "Две столове са до масата."], "A2", "стол = стул, маса = стол; бройна форма два стола."),
        ("Я должен работать завтра.", "Трябва да работя утре.", ["Трябва работя утре.", "Трябва че работя утре.", "Трябва ще работя утре."], "A1", "трябва да + глагол."),
        ("Не могу вас понять.", "Не мога да ви разбера.", ["Не мога да разбирате ме.", "Не мога ви разбера.", "Не мога да разбера ви."], "A2", "да + клитика ви + глагол."),
        ("У меня нет денег.", "Нямам пари.", ["Немам пари.", "Нямам пар.", "Не съм пари."], "A1", "пари = деньги."),
        ("Мы учимся вместе.", "Учим заедно.", ["Учиме заедно.", "Учат заедно.", "Учим се да заедно."], "A2", "Литературная форма 1 л. мн.ч.: учим."),
        ("Когда начинается урок?", "Кога започва часът?", ["Кога започва годината?", "Къде е седмицата?", "Колко е часът?"], "A2", "час = урок / час."),
        ("Я уже прочитал статью.", "Вече прочетох статията.", ["Вече чета статия.", "Още не прочетох статията.", "Утре ще прочета статията."], "B1", "Аорист прочетох + членувано статията."),
        ("Она сказала, что придет.", "Тя каза, че ще дойде.", ["Тя каза, да ще дойде.", "Тя каза, че дойде.", "Тя каза, ли ще дойде."], "B1", "че + ще дойде."),
        ("Несмотря на то что холодно...", "Въпреки че е студено...", ["Защото е студено...", "Ако е студено...", "Когато е студено..."], "B1", "въпреки че — уступка."),
        ("Пожалуйста, передайте мне воду.", "Моля, подайте ми водата.", ["Моля, ми подайте водата.", "Моля, подайте вода ми.", "Моля, дайте я ми водата."], "B1", "Клитика после императива: подайте ми."),
        ("Это самая интересная книга.", "Това е най-интересната книга.", ["Това е по-интересна книга.", "Това е най интересната книга.", "Това е най-интересен книга."], "A2", "Превосходная степень через дефис + -та."),
        ("Счет, пожалуйста.", "Сметката, моля.", ["Рецептата, моля.", "Бележката, моля.", "Книгата, моля."], "A1", "Сметката, моля."),
        ("Можно оплатить картой?", "Може ли да платя с карта?", ["Мога ли платя карта?", "Може да платя ли с карта?", "Има ли да платя карта?"], "A2", "Може ли да платя с карта?"),
        ("Он уехал (по слухам).", "Той заминал.", ["Той заминава.", "Той ще замине.", "Той да замине."], "B2", "Преизказно наклонение в 3 л. без е."),
        ("Если бы я знал...", "Ако знаех...", ["Ако бих знаел...", "Когато знам...", "Докато ще знам..."], "B2", "Условие в прошлом без бих."),
        ("На следующей неделе.", "Следващата седмица.", ["Следващата неделя.", "Предишната седмица.", "През годината."], "A1", "седмица = неделя; неделя = воскресенье."),
        ("Я вам позвоню.", "Ще ви се обадя.", ["Ще ви обадя.", "Ви ще се обадя.", "Ще се обадя ви."], "B1", "Клитика ви + се перед глаголом."),
        ("Дай мне это!", "Дай ми го!", ["Ми го дай!", "Дай го ми!", "Го дай ми!"], "B1", "Порядок: глагол + Dat. (ми) + Akk. (го)."),
        ("Удачи на экзамене!", "Успех на изпита!", ["Успех в изпит!", "Успех на стаята!", "Успех до работата!"], "A2", "Успех на изпита!"),
    ]
    for ru, correct, dist, level, expl in bg_tr_mc:
        opts = dist + [correct]
        rng.shuffle(opts)
        q.append(_make_tr(
            next_id(), "BG", bg_tracks(level), level, "Translation",
            "Изберете точния превод (RU → BG):", ru, correct,
            "Обърнете внимание на клитиките и «ложните приятели».", expl, options=opts,
        ))

    bg_tr_written = [
        ("спасибо (1 слово)", "благодаря", ["мерси"], "A1", "благодаря."),
        ("пожалуйста (1 слово)", "моля", [], "A1", "моля."),
        ("вокзал (1 слово, без члена)", "гара", [], "A1", "гара (ж.р.)."),
        ("стул (1 слово, без члена)", "стол", [], "A1", "стол (м.р.)."),
        ("стол (1 слово, без члена)", "маса", [], "A1", "маса (ж.р.)."),
        ("деньги (1 слово)", "пари", [], "A1", "пари."),
        ("неделя (7 дней, 1 слово)", "седмица", [], "A1", "седмица."),
        ("воскресенье (1 слово)", "неделя", [], "A1", "неделя."),
        ("лес (1 слово)", "гора", [], "A1", "гора."),
        ("гора (1 слово)", "планина", [], "A1", "планина."),
        ("арбуз (1 слово)", "диня", [], "A1", "диня."),
        ("клубника (1 слово)", "ягода", [], "A1", "ягода."),
        ("завтра не приду (4 слова)", "утре няма да дойда", [], "A2", "утре няма да дойда."),
        ("хочу пойти (3 слова)", "искам да отида", [], "A2", "искам да отида."),
        ("опоздание (1 слово, без члена)", "закъснение", [], "A2", "закъснение."),
    ]
    for ru, correct, acc, level, expl in bg_tr_written:
        q.append(_make_tr(
            next_id(), "BG", bg_tracks(level), level, "Translation",
            "Преведете на български език:", ru, correct,
            "Пишете с кирилица.", expl, accepted=acc or None,
        ))

    # 6. Word Order (30 items: clitics, ли, да, ще, няма да)
    bg_orders = [
        (["Искам", "да", "ти", "кажа", "нещо."], "Искам да ти кажа нещо.", "A2", "ти стоит между да и глаголом."),
        (["Не", "го", "видях", "вчера."], "Не го видях вчера.", "A2", "После не клитика перед глаголом."),
        (["Видях", "го", "пред", "офиса."], "Видях го пред офиса.", "A2", "го не может начинать предложение."),
        (["Ще", "ти", "се", "обадя", "утре."], "Ще ти се обадя утре.", "B1", "Порядок: ще + ти + се + глагол."),
        (["Няма", "да", "мога", "да", "дойда."], "Няма да мога да дойда.", "A2", "Двойная да-конструкция."),
        (["Дадох", "му", "го", "преди", "час."], "Дадох му го преди час.", "B1", "Сначала Dat. (му), потом Akk. (го)."),
        (["Говориш", "ли", "български", "език?"], "Говориш ли български език?", "A1", "Частица ли после глагола."),
        (["Ще", "дойдеш", "ли", "с", "нас?"], "Ще дойдеш ли с нас?", "A2", "Вопрос в будущем времени."),
        (["Той", "не", "ми", "е", "писал."], "Той не ми е писал.", "B1", "Отрицание + ми + е + причастие."),
        (["Вчера", "купих", "две", "нови", "книги."], "Вчера купих две нови книги.", "A1", "Простой порядок в аористе."),
        (["Харесва", "ми", "да", "живея", "тук."], "Харесва ми да живея тук.", "A2", "ми после глагола."),
        (["Моля,", "кажете", "ми", "пътя."], "Моля, кажете ми пътя.", "A2", "ми после императива."),
        (["Тя", "каза,", "че", "ще", "закъснее."], "Тя каза, че ще закъснее.", "A2", "Придаточное с че."),
        (["Оставам", "вкъщи,", "защото", "съм", "болен."], "Оставам вкъщи, защото съм болен.", "A2", "Придаточное причины."),
        (["Въпреки", "че", "вали,", "ще", "излезем."], "Въпреки че вали, ще излезем.", "B1", "Уступительное предложение."),
        (["Трябва", "да", "се", "приберем", "рано."], "Трябва да се приберем рано.", "A2", "се между да и глаголом."),
        (["Не", "съм", "я", "виждал", "отдавна."], "Не съм я виждал отдавна.", "B1", "Перфект с клитикой я."),
        (["В", "момента", "нямам", "свободно", "време."], "В момента нямам свободно време.", "A1", "Обстоятельство времени в начале."),
        (["Отивам", "на", "работа", "с", "метрото."], "Отивам на работа с метрото.", "A1", "Устойчивые предлоги."),
        (["Книгата", "е", "на", "дървената", "маса."], "Книгата е на дървената маса.", "A2", "Членуется только прилагательное."),
        (["Имате", "ли", "свободна", "стая", "днес?"], "Имате ли свободна стая днес?", "A1", "Вопрос с имате ли."),
        (["Много", "се", "радвам", "да", "ви", "видя."], "Много се радвам да ви видя.", "A2", "Много + се + радвам."),
        (["Дай", "ми", "я", "за", "малко."], "Дай ми я за малко.", "B1", "Императив + Dat. (ми) + Akk. (я)."),
        (["Можеш", "ли", "да", "ми", "помогнеш?"], "Можеш ли да ми помогнеш?", "A2", "Вежливый вопрос."),
        (["Бихте", "ли", "ми", "казали", "часа?"], "Бихте ли ми казали часа?", "B2", "Вежливое условное наклонение."),
        (["Всички", "вече", "са", "пристигнали", "навреме."], "Всички вече са пристигнали навреме.", "B1", "Перфект 3 л. мн.ч."),
        (["Казаха,", "че", "влакът", "закъснял", "днес."], "Казаха, че влакът закъснял днес.", "B2", "Преизказно наклонение без е."),
        (["Не", "забравяй", "да", "си", "вземеш", "чадър."], "Не забравяй да си вземеш чадър.", "B1", "Отрицательный императив + да си."),
        (["Когато", "имам", "време,", "чета", "книга."], "Когато имам време, чета книга.", "A2", "Сложноподчиненное с когато."),
        (["Понеже", "е", "късно,", "тръгваме", "веднага."], "Понеже е късно, тръгваме веднага.", "B2", "Причина с понеже."),
    ]
    for tokens, correct, level, expl in bg_orders:
        q.append(_make_order(
            next_id(), "BG", bg_tracks(level), level, "Syntax · Word Order",
            "Соберите правильное болгарское предложение:",
            tokens, correct, "Помните о позиции клитик (ме, го, ми, му, се, ли).", expl, rng,
        ))

    return {"tracks": tracks, "questions": q}


# ---------------------------------------------------------------------------
# VALIDATION & EXPORT
# ---------------------------------------------------------------------------

def validate_dataset(lang: str, dataset: dict[str, Any]) -> None:
    questions = dataset["questions"]
    seen_ids: set[str] = set()
    seen_keys: set[tuple[str, str, str]] = set()
    seen_prompts: set[tuple[str, str]] = set()

    for item in questions:
        qid = item["id"]
        assert qid not in seen_ids, f"[{lang}] Duplicate id: {qid}"
        seen_ids.add(qid)

        key = (
            item["language"],
            (item.get("sentence") or item["prompt"]).strip().lower(),
            item["correctAnswer"].strip().lower(),
        )
        assert key not in seen_keys, f"[{lang}] Duplicate question key: {key}"
        seen_keys.add(key)

        prompt_key = (
            item["prompt"].strip().lower(),
            (item.get("sentence") or item["correctAnswer"]).strip().lower(),
        )
        assert prompt_key not in seen_prompts, f"[{lang}] Duplicate formulation: {prompt_key}"
        seen_prompts.add(prompt_key)

        if item.get("options"):
            opts = item["options"]
            assert len(opts) == 4, f"[{lang}] {qid}: expected 4 options, got {len(opts)}"
            assert len({_norm_token(o) for o in opts}) == 4, f"[{lang}] {qid}: duplicate options {opts}"
            assert item["correctAnswer"] in opts, f"[{lang}] {qid}: correctAnswer not in options"

        if item["type"] == "word-order":
            joined_sorted = sorted(item["tokens"])
            expected_sorted = sorted(item["correctAnswer"].split(" "))
            assert joined_sorted == expected_sorted, (
                f"[{lang}] {qid}: word-order tokens mismatch: {joined_sorted} != {expected_sorted}"
            )


def print_summary(datasets: dict[str, dict[str, Any]]) -> None:
    total = 0
    print("\nLinguaArchive Exercise Generator Summary")
    print("=" * 60)
    for lang, ds in datasets.items():
        qs = ds["questions"]
        total += len(qs)
        by_type = Counter(q["type"] for q in qs)
        by_level = Counter(q["level"] for q in qs)
        print(f"\n{lang}: {len(qs)} unique tasks")
        print(f"  Levels: {dict(sorted(by_level.items()))}")
        print(f"  Types:  {dict(sorted(by_type.items()))}")
    print("\n" + "=" * 60)
    print(f"TOTAL: {total} unique tasks written to {EXAMS_DIR}")


def main() -> None:
    rng = random.Random(20261219)
    datasets = {
        "EN": build_en(rng),
        "DE": build_de(rng),
        "FR": build_fr(rng),
        "BG": build_bg(rng),
    }

    total = sum(len(ds["questions"]) for ds in datasets.values())
    assert 500 <= total <= 3000, f"Expected 500..3000 total tasks, got {total}"

    EXAMS_DIR.mkdir(parents=True, exist_ok=True)
    for lang, ds in datasets.items():
        validate_dataset(lang, ds)
        out_path = EXAMS_DIR / f"{lang.lower()}.json"
        out_path.write_text(
            json.dumps(ds, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    print_summary(datasets)


if __name__ == "__main__":
    main()
