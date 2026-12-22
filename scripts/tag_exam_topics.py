from collections import Counter
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "frontend" / "src" / "data"
RULES_DIR = DATA_DIR / "rules"
EXAMS_DIR = DATA_DIR / "exams"

SUPPLEMENT_RE_CACHE = {
    lang: re.compile(rf"^{lang}-topic-\d+$") for lang in ("en", "de", "fr", "bg")
}


def q_text(q: dict) -> str:
    return " ".join(
        str(q.get(k, "")) for k in ("category", "explanation", "prompt", "sentence", "correctAnswer")
    ).lower()


def classify_en(q: dict) -> str | None:
    cat = str(q.get("category", "")).lower()
    exp = str(q.get("explanation", "")).lower()
    prompt = str(q.get("prompt", "")).lower()
    sent = str(q.get("sentence", "")).lower()
    ans = str(q.get("correctAnswer", "")).lower()
    full = f"{cat} {exp} {prompt} {sent} {ans}"

    if cat.startswith("vocabulary") or cat == "translation":
        return None

    # Explicit specific categories & explanations first
    if "negative inversion" in exp or "инверси" in exp or "inversion" in cat or any(
        k in sent for k in ("never before", "not only", "hardly had", "scarcely had", "no sooner", "rarely ", "seldom ", "little did", "only after", "only when", "under no circumstances")
    ):
        return "en-negative-inversion"

    if "cleft" in full or "participle" in full or "причастн" in exp or "rasщеп" in exp or "расщеп" in exp or re.match(r"^(what |it was |it is )", sent):
        if "cleft" in cat or "participle" in cat or "participle" in exp or "cleft" in exp or "what " in exp or "it was " in exp or "having " in sent:
            return "en-cleft-participle-clauses"

    if "reported speech" in full or "indirect speech" in full or "backshift" in full or "косвенн" in exp:
        return "en-reported-speech"

    if "gerund" in full or "infinitive" in full or "герунди" in exp or "инфинитив" in exp or "stop doing" in exp or "remember doing" in exp or "regret " in exp or "try doing" in exp:
        return "en-gerund-infinitive"

    if "relative clause" in full or "non-defining" in exp or "defining" in exp or "who/which" in exp or "which" in exp and "относительн" in exp or "whose" in exp or "whom" in exp:
        return "en-relative-clauses"

    if "conditional" in full or "2nd conditional" in exp or "3rd conditional" in exp or "mixed conditional" in exp or "wish" in cat or "unreal past" in cat or "subjunctive" in cat or "would have" in full or "hadn't" in sent and "would" in sent or "unless" in exp and "услов" in exp or "if i were" in full:
        return "en-conditionals-2-3"

    if "passive" in full or "пассив" in exp or "страдат" in exp or "is said to" in full or "is believed to" in full or "has been built" in sent or "was built" in sent:
        return "en-passive-voice"

    if "modal" in full or "deduction" in exp or "must have" in full or "can't have" in full or "might have" in full or "could have" in full or "should have" in full or "ought to" in full or "needn't" in full or "must be" in ans or "can't be" in ans or "might be" in ans:
        return "en-modals-deduction"

    if "article" in full or "артикл" in exp or re.search(r"\b(a/an|an|a|the)\b", exp) and ("vowel" in exp or "consonant" in exp or "sound" in exp or "исчисляем" in exp or "уникальн" in exp or "первом упоминании" in exp or "zero article" in exp or "артик" in exp):
        return "en-articles"

    if "present perfect continuous" in exp or "have been " in ans or "has been " in ans and "ing" in ans:
        return "en-present-perfect-continuous"

    if "past perfect" in exp or "had " in ans and ("by the time" in sent or "before" in sent or "already" in sent or "hadn't" in ans or "had already" in ans):
        return "en-past-perfect"

    if "future" in exp or "will have" in ans or "going to" in ans or "will be" in ans or "by next" in sent or "by 203" in sent or "by december" in sent or "by the end of" in sent or "tomorrow" in sent and ("will" in ans or "is going to" in ans or "are meeting" in ans):
        return "en-future-forms"

    if "present perfect" in exp or "since" in exp and ("have" in ans or "has" in ans) or "yet" in exp and ("have" in ans or "has" in ans) or "already" in exp and ("have" in ans or "has" in ans) or "ever" in exp and ("have" in ans or "has" in ans):
        return "en-present-perfect"

    if "past simple" in exp or "did " in ans or "yesterday" in sent or "ago" in sent or "last year" in sent or "in 201" in sent or "in 202" in sent or "last week" in sent:
        return "en-past-simple"

    if "present simple" in exp or "present continuous" in exp or "stative" in exp or "статич" in exp or "now" in sent and "is " in ans and "ing" in ans or "every day" in sent or "usually" in sent or "always" in sent or "научный факт" in exp or "привычк" in exp:
        return "en-present-simple-continuous"

    # Broad fallback for Tenses category
    if cat == "tenses":
        if "have been" in ans or "has been" in ans:
            return "en-present-perfect-continuous"
        if "had " in ans or "hadn't" in ans:
            return "en-past-perfect"
        if "will " in ans or "going to" in ans:
            return "en-future-forms"
        if "have " in ans or "has " in ans:
            return "en-present-perfect"
        if "was " in ans or "were " in ans or re.search(r"\b[a-z]+ed\b", ans):
            return "en-past-simple"
        return "en-present-simple-continuous"

    # Additional article/modal/gerund cues in Grammar
    if "a/an" in full or ans in ("a", "an", "the", "—", "ø", "no article"):
        return "en-articles"

    if any(k in exp for k in ("-ing", "to-infinitive", "to +", "gerund")):
        return "en-gerund-infinitive"

    if "if" in sent and ("would" in full or "had" in full):
        return "en-conditionals-2-3"

    if any(k in ans for k in ("who", "which", "whose", "whom", "where")):
        return "en-relative-clauses"

    if "modal" in exp or any(k in exp for k in ("must", "might", "could", "should", "ought")):
        return "en-modals-deduction"

    return None


def classify_de(q: dict) -> str | None:
    cat = str(q.get("category", "")).lower()
    exp = str(q.get("explanation", "")).lower()
    sent = str(q.get("sentence", "")).lower()
    ans = str(q.get("correctAnswer", "")).lower()
    full = f"{cat} {exp} {sent} {ans}"

    if cat.startswith("vocabulary") or cat == "translation":
        return None

    if "modalverb" in cat or "modal" in exp or any(k in exp for k in ("können", "müssen", "dürfen", "sollen", "wollen", "mögen", "möchte")):
        return "de-modalverben"

    if "trennbar" in cat or "trennbar" in exp or "отделяем" in exp or "приставк" in exp:
        return "de-trennbare-verben"

    if "reflexiv" in cat or "reflexiv" in exp or "возвратн" in exp or re.search(r"\bsich\b", exp):
        return "de-reflexive-verben"

    if "relativ" in cat or "relativ" in exp or "относительн" in exp or "denen" in exp or "deren" in exp:
        return "de-relativsaetze"

    if "infinitiv mit zu" in cat or "infinitiv" in exp or "um ... zu" in exp or "ohne ... zu" in exp or "statt ... zu" in exp or "zu bezahlen" in full or "anzurufen" in full:
        return "de-infinitiv-zu"

    if "konnektor" in cat or "zweiteilig" in exp or any(k in full for k in ("sowohl", "weder", "entweder", "nicht nur", "zwar", "je ... desto", "desto")):
        return "de-zweiteilige-konnektoren"

    if "nominalisierung" in cat or "partizipial" in full or "номинал" in exp or "причаст" in exp or "b2+ stil" in cat:
        return "de-nominalisierung-partizipial"

    if "plusquamperfekt" in full or ("hatte " in ans or "war " in ans) and ("nachdem" in sent or "bevor" in sent):
        return "de-plusquamperfekt"

    if "perfekt" in cat or "perfekt" in exp or "partizip ii" in exp or "partizip 2" in exp:
        return "de-perfekt"

    if "präteritum" in cat or "präteritum" in exp or "praeteritum" in full:
        return "de-praeteritum"

    if "konjunktiv" in cat or "konjunktiv" in exp or "würde" in full or "hätte" in full or "wäre" in full or "könnte" in ans:
        return "de-konjunktiv-2"

    if "passiv" in cat or "passiv" in exp or "пассив" in exp or "werden" in exp and ("wird" in ans or "wurde" in ans or "worden" in full):
        return "de-vorgangspassiv"

    if "tekamolo" in full or "время" in exp and "место" in exp or "temporal" in exp or "kausal" in exp or "lokal" in exp or "modal" in exp and "порядок" in exp:
        return "de-tekamolo"

    if "nebensatz" in full or any(k in exp for k in ("weil", "dass", "obwohl", "ob ", "wenn", "als ", "nachdem", "bevor", "während", "damit", "verb am ende", "глагол в конец")):
        return "de-nebensatz"

    if "wechselpräposition" in full or "präposition" in cat or "rektion" in cat or "kasus" in cat or "dativ" in exp or "akkusativ" in exp or "dat." in exp or "akk." in exp or "possessiv" in cat or "adjektiv" in cat:
        if any(k in full for k in ("auf", "in", "an", "über", "unter", "vor", "hinter", "neben", "zwischen", "wohin", "wo ", "akk", "dat")):
            return "de-wechselpraepositionen"

    if cat == "syntax · word order":
        if any(k in ans for k in ("weil", "dass", "obwohl", "ob ", "wenn ", "nachdem", "bevor", "damit")):
            return "de-nebensatz"
        return "de-tekamolo"

    if cat == "grammar · error correction":
        if any(k in exp for k in ("weil", "dass", "obwohl", "конец")):
            return "de-nebensatz"
        if any(k in exp for k in ("perfekt", "sein", "haben", "partizip")):
            return "de-perfekt"
        if any(k in exp for k in ("präteritum",)):
            return "de-praeteritum"
        if any(k in exp for k in ("konjunktiv", "wäre", "hätte", "würde")):
            return "de-konjunktiv-2"
        if any(k in exp for k in ("passiv", "wird", "wurde")):
            return "de-vorgangspassiv"
        if any(k in exp for k in ("dativ", "akkusativ", "genitiv", "предлог", "падеж")):
            return "de-wechselpraepositionen"

    return None


def classify_fr(q: dict) -> str | None:
    cat = str(q.get("category", "")).lower()
    exp = str(q.get("explanation", "")).lower()
    sent = str(q.get("sentence", "")).lower()
    ans = str(q.get("correctAnswer", "")).lower()
    full = f"{cat} {exp} {sent} {ans}"

    if cat.startswith("vocabulary") or cat == "translation":
        return None

    if "articles" in cat or "article" in exp or "артикл" in exp or "contracté" in exp or "partitif" in exp:
        return "fr-articles"

    if "possessif" in cat or "possessif" in exp or "притяж" in exp:
        return "fr-possessives"

    if "négation" in cat or "negation" in full or "отриц" in exp or "ne ... pas" in full or "ne... pas" in full or "ne... jamais" in exp or "n' ... jamais" in exp or "pas de" in exp:
        return "fr-negation"

    if "question" in cat or "вопрос" in exp or "est-ce que" in full or "combien" in exp or "pourquoi" in exp or "quand" in exp and "?" in sent:
        return "fr-questions"

    if "futur proche" in cat or "futur proche" in exp or "aller + инфинитив" in exp or "aller + inf" in exp:
        return "fr-futur-proche"

    if "passé composé" in cat or "passé composé" in exp or "passe compose" in full or "participe passé" in exp or "согласовани" in exp and "être" in exp:
        return "fr-passe-compose"

    if "imparfait" in cat or "imparfait" in exp:
        return "fr-imparfait"

    if "plus-que-parfait" in cat or "plus-que-parfait" in exp:
        return "fr-plus-que-parfait"

    if "futur simple" in cat or "futur simple" in exp:
        return "fr-futur-simple"

    if "subjonctif" in cat or "subjonctif" in exp or "сослаг" in exp:
        return "fr-subjonctif-present"

    if "conditionnel" in cat or "conditionnel" in exp or "условн" in exp or "si-clause" in exp:
        return "fr-conditionnel-present"

    if "pronom" in cat or "cod" in exp or "coi" in exp or "lui " in exp or "leur " in exp or "y / en" in exp or "местоим" in exp:
        return "fr-pronoms-cod-coi"

    if "présent" in cat or "présent" in exp:
        core_hits = ("être", "avoir", "aller", "faire", "suis", "es ", "est ", "sommes", "êtes", "sont", "ai ", "as ", "a ", "avons", "avez", "ont", "vais", "vas", "va ", "allons", "allez", "vont", "fais", "fait", "faisons", "faites", "font")
        if any(k in exp or k in ans for k in core_hits):
            return "fr-present-core-verbs"
        return "fr-present-er"

    if any(k in exp for k in ("род", "числ", "féminin", "masculin", "pluriel", "множеств", "женск", "мужск", "accord", "согласовани")):
        return "fr-gender-number"

    if cat == "grammar · error correction":
        if "subjonctif" in exp:
            return "fr-subjonctif-present"
        if "conditionnel" in exp or "imparfait" in exp:
            return "fr-conditionnel-present"
        if "article" in exp or "du" in exp or "des" in exp or "de la" in exp:
            return "fr-articles"
        if "passé" in exp or "avoir" in exp or "être" in exp:
            return "fr-passe-compose"
        if "ne " in exp or "pas" in exp:
            return "fr-negation"
        if "mon" in exp or "ma " in exp or "mes" in exp or "son " in exp or "sa " in exp:
            return "fr-possessives"

    if cat == "syntax · word order":
        if any(k in ans for k in ("est-ce que", "?")):
            return "fr-questions"
        if any(k in ans for k in ("ne ", "n'", "pas", "jamais", "plus")):
            return "fr-negation"
        if any(k in ans for k in ("lui", "leur", " le ", " la ", " les ")):
            return "fr-pronoms-cod-coi"

    return None


def classify_bg(q: dict) -> str | None:
    cat = str(q.get("category", "")).lower()
    exp = str(q.get("explanation", "")).lower()
    sent = str(q.get("sentence", "")).lower()
    ans = str(q.get("correctAnswer", "")).lower()
    full = f"{cat} {exp} {sent} {ans}"

    if cat.startswith("vocabulary") or cat == "translation":
        return None

    if "членуване" in cat or "полный член" in exp or "краткий член" in exp or "член" in exp and ("-ът" in exp or "-ят" in exp or "-а" in exp or "-та" in exp or "-то" in exp or "-те" in exp):
        return "bg-definite-article"

    if "преизказ" in cat or "преизказ" in exp:
        return "bg-renarrative"

    if "да-конструкция" in cat or "да-конструкц" in exp or "инфинитив" in exp or ("да " in ans and "искам" in sent):
        return "bg-da-construction"

    if "местоимения" in cat or "клитик" in exp or "местоим" in exp or any(k in full for k in ("кратк", "ме ", "ми ", "го ", "му ", "ти ")):
        return "bg-short-pronouns"

    if "бъдеще" in cat or "бъдеще" in exp or "няма да" in full or "ще " in ans:
        return "bg-future-tense"

    if "аорист" in cat or "аорист" in exp or "минало свършено" in exp:
        return "bg-aorist"

    if "перфект" in cat or "перфект" in exp or "минало неопределено" in exp:
        return "bg-perfect"

    if "сегашно" in cat or "сегашно" in exp:
        return "bg-present-tense"

    if cat == "syntax · word order":
        if "да " in ans:
            return "bg-da-construction"
        if "ще " in ans or "няма да" in ans:
            return "bg-future-tense"
        if any(f" {p} " in f" {ans} " for p in ("ме", "ми", "те", "ти", "го", "му", "я", "й", "ни", "ви", "ги", "им")):
            return "bg-short-pronouns"

    return None


CLASSIFIERS = {
    "en": classify_en,
    "de": classify_de,
    "fr": classify_fr,
    "bg": classify_bg,
}


def make_supplement(
    qid: str,
    lang: str,
    track_ids: list[str],
    level: str,
    category: str,
    rule_id: str,
    prompt: str,
    sentence: str,
    options: list[str],
    correct: str,
    explanation: str,
) -> dict:
    return {
        "id": qid,
        "language": lang.upper(),
        "trackIds": track_ids,
        "level": level,
        "category": category,
        "type": "multiple-choice",
        "prompt": prompt,
        "sentence": sentence,
        "options": options,
        "correctAnswer": correct,
        "explanation": explanation,
        "ruleId": rule_id,
    }


# Curated supplements for any rule that has < 8 questions after classifying existing pool.
# Format: (rule_id, level, category, prompt, sentence, options, correct, explanation)
SUPPLEMENTS: dict[str, list[tuple[str, str, str, str, str, list[str], str, str]]] = {
    "en": [
        # en-present-simple-continuous
        ("en-present-simple-continuous", "A2", "Tenses · Present", "Выберите правильную форму глагола:", "She usually ___ to work by bike, but today she is taking the tram.", ["goes", "is going", "went", "has gone"], "goes", "Регулярная привычка с usually требует Present Simple."),
        ("en-present-simple-continuous", "A2", "Tenses · Present", "Выберите правильную форму глагола:", "Look! It ___ heavily outside right now.", ["is snowing", "snows", "snowed", "has snowed"], "is snowing", "Действие происходит прямо сейчас (Look! / right now) → Present Continuous."),
        ("en-present-simple-continuous", "B1", "Tenses · Present", "Выберите правильную форму глагола:", "I ___ what you mean, even though I disagree.", ["understand", "am understanding", "understood", "have been understanding"], "understand", "Статический глагол understand не используется в Continuous."),
        ("en-present-simple-continuous", "B1", "Tenses · Present", "Выберите правильную форму глагола:", "Our team ___ on a new mobile layout this week.", ["is working", "works", "worked", "has worked"], "is working", "Временный проект (this week) → Present Continuous."),
        # en-present-perfect-continuous
        ("en-present-perfect-continuous", "B2", "Tenses · Present Perfect Continuous", "Выберите правильную форму глагола:", "They ___ the archive software since early January.", ["have been updating", "updated", "are updating", "update"], "have been updating", "Действие началось в прошлом и длится до сих пор (since) → Present Perfect Continuous."),
        ("en-present-perfect-continuous", "B2", "Tenses · Present Perfect Continuous", "Выберите правильную форму глагола:", "Your eyes look tired. How long ___ at the screen?", ["have you been staring", "did you stare", "are you staring", "do you stare"], "have you been staring", "Видимый результат длительного действия → Present Perfect Continuous."),
        ("en-present-perfect-continuous", "B2", "Tenses · Present Perfect Continuous", "Выберите правильную форму глагола:", "She ___ German for three years before moving to Vienna.", ["has been studying", "is studying", "studies", "studied"], "has been studying", "Акцент на длительности процесса с for → Present Perfect Continuous."),
        ("en-present-perfect-continuous", "B2", "Tenses · Present Perfect Continuous", "Выберите правильную форму глагола:", "It ___ all morning, so the paths are muddy.", ["has been raining", "rains", "rained", "is going to rain"], "has been raining", "Недавняя длительная причина видимого результата → Present Perfect Continuous."),
        ("en-present-perfect-continuous", "B2", "Tenses · Present Perfect Continuous", "Выберите правильную форму глагола:", "We ___ to fix this sync issue for over two hours.", ["have been trying", "tried", "try", "will try"], "have been trying", "Незавершённый процесс в течение двух часов → Present Perfect Continuous."),
        ("en-present-perfect-continuous", "B2", "Tenses · Present Perfect Continuous", "Выберите правильную форму глагола:", "He ___ extra shifts lately to pay for his trip.", ["has been working", "works", "worked", "had worked"], "has been working", "Маркер lately с акцентом на повторяющийся процесс → Present Perfect Continuous."),
        ("en-present-perfect-continuous", "B2", "Tenses · Present Perfect Continuous", "Выберите правильную форму глагола:", "Scientists ___ Arctic ice thickness for decades.", ["have been tracking", "track", "tracked", "will track"], "have been tracking", "Процесс, продолжающийся десятилетиями → Present Perfect Continuous."),
        ("en-present-perfect-continuous", "B2", "Tenses · Present Perfect Continuous", "Выберите правильную форму глагола:", "I ___ for your call since noon.", ["have been waiting", "am waiting", "waited", "wait"], "have been waiting", "С since noon нужен Present Perfect Continuous."),
        # en-past-perfect
        ("en-past-perfect", "B1", "Tenses · Past Perfect", "Выберите правильную форму глагола:", "By the time we reached the platform, the train ___.", ["had left", "left", "has left", "leaves"], "had left", "Действие завершилось раньше другого действия в прошлом → Past Perfect."),
        ("en-past-perfect", "B1", "Tenses · Past Perfect", "Выберите правильную форму глагола:", "She realized she ___ her passport at home.", ["had left", "left", "has left", "was leaving"], "had left", "Предшествующее событие до осознания в прошлом → Past Perfect."),
        ("en-past-perfect", "B1", "Tenses · Past Perfect", "Выберите правильную форму глагола:", "We couldn't enter because we ___ the tickets.", ["had forgotten", "forgot", "have forgotten", "forget"], "had forgotten", "Причина в прошлом произошла раньше самого события → Past Perfect."),
        ("en-past-perfect", "B1", "Tenses · Past Perfect", "Выберите правильную форму глагола:", "He had never spoken French before he ___ to Lyon.", ["moved", "had moved", "has moved", "moves"], "moved", "После before для более позднего действия в прошлом используется Past Simple."),
        ("en-past-perfect", "B2", "Tenses · Past Perfect", "Выберите правильную форму глагола:", "After the team ___ the report, they presented the summary.", ["had finalized", "finalizes", "has finalized", "will finalize"], "had finalized", "Предшествующее завершённое действие в прошлом → Past Perfect."),
        ("en-past-perfect", "B1", "Tenses · Past Perfect", "Выберите правильную форму глагола:", "When I opened the email, someone ___ already replied.", ["had", "has", "was", "did"], "had", "Связка had already + V3 описывает более раннее прошлое."),
        ("en-past-perfect", "B2", "Tenses · Past Perfect", "Выберите правильную форму глагола:", "The garden was flooded because it ___ heavily overnight.", ["had rained", "rained", "has rained", "rains"], "had rained", "Причина состояния в прошлом → Past Perfect."),
        ("en-past-perfect", "B1", "Tenses · Past Perfect", "Выберите правильную форму глагола:", "She ___ the book twice before watching the film.", ["had read", "has read", "reads", "will read"], "had read", "Опыт до момента в прошлом → Past Perfect."),
        # en-reported-speech
        ("en-reported-speech", "B2", "Grammar · Reported Speech", "Выберите правильный вариант косвенной речи:", "He said that he ___ the draft the day before.", ["had finished", "finished", "has finished", "finishes"], "had finished", "При согласовании времён Past Simple / Present Perfect переходит в Past Perfect."),
        ("en-reported-speech", "B2", "Grammar · Reported Speech", "Выберите правильный вариант косвенной речи:", "Anna told me she ___ to Berlin the following week.", ["would travel", "will travel", "travels", "is traveling"], "would travel", "В косвенной речи will меняется на would."),
        ("en-reported-speech", "B2", "Grammar · Reported Speech", "Выберите правильный вариант косвенной речи:", "The guide asked us where we ___ from.", ["came", "do come", "did come", "are coming"], "came", "В косвенном вопросе прямой порядок слов и сдвиг времени назад."),
        ("en-reported-speech", "B2", "Grammar · Reported Speech", "Выберите правильный вариант косвенной речи:", "She ___ me not to share the password.", ["told", "said", "spoke", "talked"], "told", "После tell сразу идёт дополнение (tell someone to do)."),
        ("en-reported-speech", "B2", "Grammar · Reported Speech", "Выберите правильный вариант косвенной речи:", "Tom claimed he ___ never seen that file before.", ["had", "has", "did", "was"], "had", "Present Perfect в прямой речи → Past Perfect в косвенной."),
        ("en-reported-speech", "B2", "Grammar · Reported Speech", "Выберите правильный вариант косвенной речи:", "They wondered whether the bus ___ on time.", ["would arrive", "will arrive", "arrives", "arrive"], "would arrive", "Косвенный общий вопрос вводится whether/if сдвигом will → would."),
        ("en-reported-speech", "B2", "Grammar · Reported Speech", "Выберите правильный вариант косвенной речи:", "My teacher explained that she ___ busy right then.", ["was", "is", "has been", "will be"], "was", "После explained в прошлом am/is переходит в was."),
        ("en-reported-speech", "B2", "Grammar · Reported Speech", "Выберите правильный вариант косвенной речи:", "He promised that he ___ the documents by noon.", ["would send", "will send", "sends", "sent"], "would send", "Обещание в прошлом: will send → would send."),
        # en-passive-voice
        ("en-passive-voice", "B1", "Grammar · Passive Voice", "Выберите правильную форму пассивного залога:", "The new metro line ___ last September.", ["was opened", "opened", "has opened", "is opening"], "was opened", "Конкретный прошлый период + объект действия → Past Simple Passive."),
        ("en-passive-voice", "B1", "Grammar · Passive Voice", "Выберите правильную форму пассивного залога:", "All rules ___ offline on your device.", ["are stored", "stored", "are storing", "have stored"], "are stored", "Постоянный факт в пассиве → Present Simple Passive (are + V3)."),
        ("en-passive-voice", "B2", "Grammar · Passive Voice", "Выберите правильную форму пассивного залога:", "The bridge ___ for safety right now.", ["is being inspected", "is inspected", "inspected", "has inspected"], "is being inspected", "Действие в процессе прямо сейчас → Present Continuous Passive."),
        ("en-passive-voice", "B2", "Grammar · Passive Voice", "Выберите правильную форму пассивного залога:", "Three historic buildings ___ by the end of the year.", ["will have been restored", "will restore", "are restoring", "restored"], "will have been restored", "Future Perfect Passive: will have been + V3."),
        ("en-passive-voice", "B2", "Grammar · Passive Voice", "Выберите правильную форму пассивного залога:", "The report must ___ before Friday.", ["be submitted", "submit", "submitting", "to submit"], "be submitted", "Модальный глагол + пассив: modal + be + V3."),
        ("en-passive-voice", "B2", "Grammar · Passive Voice", "Выберите правильную форму пассивного залога:", "Several errors ___ during the final audit.", ["were discovered", "discovered", "are discovering", "have discover"], "were discovered", "Множественное число в прошлом пассиве → were + V3."),
        # en-cleft-participle-clauses
        ("en-cleft-participle-clauses", "C1", "Syntax · Cleft & Participle", "Выберите корректную конструкцию:", "___ impressed the jury most was her concise conclusion.", ["What", "That", "Which", "It"], "What", "What-cleft подчёркивает мысль: What + clause + was + focus."),
        ("en-cleft-participle-clauses", "C1", "Syntax · Cleft & Participle", "Выберите корректную конструкцию:", "___ in 1924, the library still welcomes thousands of readers.", ["Built", "Building", "Having build", "To build"], "Built", "Пассивный причастный оборот (V3) вместо Which was built."),
        ("en-cleft-participle-clauses", "C1", "Syntax · Cleft & Participle", "Выберите корректную конструкцию:", "It was my mentor ___ encouraged me to apply.", ["who", "what", "which", "whom"], "who", "It-cleft для человека: It was [person] who..."),
        ("en-cleft-participle-clauses", "C1", "Syntax · Cleft & Participle", "Выберите корректную конструкцию:", "___ the instructions carefully, she solved the task quickly.", ["Having read", "Read", "To reading", "Being read"], "Having read", "Перфектный причастный оборот показывает более раннее действие."),
        # en-relative-clauses
        ("en-relative-clauses", "B1", "Syntax · Relative Clauses", "Выберите правильное относительное местоимение:", "The architect ___ designed this museum won an award.", ["who", "which", "whose", "where"], "who", "Для человека-подлежащего используется who."),
        ("en-relative-clauses", "B1", "Syntax · Relative Clauses", "Выберите правильное относительное местоимение:", "That is the colleague ___ laptop stopped working.", ["whose", "who", "whom", "which"], "whose", "Принадлежность выражается через whose."),
        ("en-relative-clauses", "B2", "Syntax · Relative Clauses", "Выберите правильное относительное местоимение:", "Vienna, ___ I studied last year, has great trams.", ["where", "which", "that", "who"], "where", "В non-defining clause для места используется where (без that)."),
        ("en-relative-clauses", "B2", "Syntax · Relative Clauses", "Выберите правильное относительное местоимение:", "My bike, ___ I bought second-hand, runs smoothly.", ["which", "that", "who", "what"], "which", "После запятой в non-defining clause нельзя ставить that — только which."),
        ("en-relative-clauses", "B2", "Syntax · Relative Clauses", "Выберите правильное относительное местоимение:", "The essay ___ you recommended was eye-opening.", ["that", "whose", "where", "whom"], "that", "Для неодушевлённого предмета в defining clause подходит that/which."),
        ("en-relative-clauses", "B2", "Syntax · Relative Clauses", "Выберите правильное относительное местоимение:", "She passed the test, ___ surprised nobody.", ["which", "that", "what", "who"], "which", "Для ссылки на всё предыдущее предложение ставится , which."),
        # en-gerund-infinitive
        ("en-gerund-infinitive", "B2", "Grammar · Gerund/Infinitive", "Выберите правильную форму глагола:", "I remember ___ the door before leaving the house.", ["locking", "to lock", "lock", "locked"], "locking", "remember + -ing означает воспоминание о уже сделанном действии."),
        ("en-gerund-infinitive", "B2", "Grammar · Gerund/Infinitive", "Выберите правильную форму глагола:", "Please remember ___ the lights off tonight.", ["to turn", "turning", "turn", "turned"], "to turn", "remember + to-infinitive = не забыть сделать."),
        ("en-gerund-infinitive", "B2", "Grammar · Gerund/Infinitive", "Выберите правильную форму глагола:", "We stopped ___ a quick coffee halfway through the drive.", ["to grab", "grabbing", "grab", "grabbed"], "to grab", "stop + to-infinitive = остановиться, чтобы сделать другое действие."),
        ("en-gerund-infinitive", "B2", "Grammar · Gerund/Infinitive", "Выберите правильную форму глагола:", "He stopped ___ late at night after his sleep improved.", ["working", "to work", "work", "worked"], "working", "stop + -ing = прекратить само действие."),
        # en-modals-deduction
        ("en-modals-deduction", "B2", "Grammar · Modals", "Выберите правильный модальный глагол:", "All the lights are off; they ___ already left.", ["must have", "can't have", "shouldn't have", "needn't have"], "must have", "Уверенный логический вывод о прошлом → must have + V3."),
        ("en-modals-deduction", "B2", "Grammar · Modals", "Выберите правильный модальный глагол:", "That ___ be Anna at the door — she is in Paris today.", ["can't", "must", "might", "should"], "can't", "Уверенное отрицательное предположение в настоящем → can't."),
        ("en-modals-deduction", "B2", "Grammar · Modals", "Выберите правильный модальный глагол:", "I'm not sure where my key is; I ___ left it in the car.", ["might have", "must have", "can't have", "would have"], "might have", "Неуверенное предположение о прошлом → might/could have + V3."),
        ("en-modals-deduction", "B2", "Grammar · Modals", "Выберите правильный модальный глагол:", "You look exhausted. You ___ get some rest.", ["should", "can't", "mustn't", "mightn't"], "should", "Дружеский совет → should + V1."),
        ("en-modals-deduction", "B2", "Grammar · Modals", "Выберите правильный модальный глагол:", "He ___ studied hard; he scored 98% on the test.", ["must have", "couldn't have", "wouldn't have", "mightn't"], "must have", "Логическая уверенность о прошлом по результату → must have + V3."),
        # en-conditionals-2-3
        ("en-conditionals-2-3", "B2", "Grammar · Conditionals", "Выберите правильную форму:", "If I ___ more free time, I would learn Italian.", ["had", "have", "will have", "would have"], "had", "Type 2 Conditional: If + Past Simple, would + V1."),
        ("en-conditionals-2-3", "B2", "Grammar · Conditionals", "Выберите правильную форму:", "If they ___ earlier, they wouldn't have missed the ferry.", ["had left", "left", "would leave", "have left"], "had left", "Type 3 Conditional: If + Past Perfect, would have + V3."),
        ("en-conditionals-2-3", "B2", "Grammar · Conditionals", "Выберите правильную форму:", "She would have joined us if she ___ sick.", ["hadn't been", "wasn't", "isn't", "wouldn't be"], "hadn't been", "Type 3 Conditional в отрицании: hadn't + V3."),
    ],
    "de": [
        # de-plusquamperfekt
        ("de-plusquamperfekt", "B2", "Tenses · Plusquamperfekt", "Выберите правильную форму (Plusquamperfekt):", "Nachdem er die E-Mail ___, schaltete er den Laptop aus.", ["geschrieben hatte", "schrieb", "geschrieben hat", "schreiben wird"], "geschrieben hatte", "После nachdem для более раннего действия в прошлом нужен Plusquamperfekt."),
        ("de-plusquamperfekt", "B2", "Tenses · Plusquamperfekt", "Выберите правильную форму (Plusquamperfekt):", "Wir kamen zu spät; der Zug ___ schon abgefahren.", ["war", "ist", "hatte", "wurde"], "war", "abfahren образует Plusquamperfekt с war."),
        ("de-plusquamperfekt", "B2", "Tenses · Plusquamperfekt", "Выберите правильную форму (Plusquamperfekt):", "Bevor sie nach Berlin zog, ___ sie zwei Jahre in Graz gewohnt.", ["hatte", "hat", "war", "ist"], "hatte", "wohnen образует Plusquamperfekt с hatte."),
        ("de-plusquamperfekt", "B2", "Tenses · Plusquamperfekt", "Выберите правильную форму (Plusquamperfekt):", "Er merkte, dass er seinen Schlüssel ___.", ["vergessen hatte", "vergaß", "vergessen hat", "vergessen wird"], "vergessen hatte", "Предшествование действию в Präteritum → Plusquamperfekt в конце придаточного."),
        ("de-plusquamperfekt", "B2", "Tenses · Plusquamperfekt", "Выберите правильную форму (Plusquamperfekt):", "Nachdem wir das Abendessen ___, gingen wir spazieren.", ["gekocht hatten", "gekocht haben", "kochten", "kochen würden"], "gekocht hatten", "В придаточном с nachdem глагол hat уходит в конец как hatten."),
        ("de-plusquamperfekt", "B2", "Tenses · Plusquamperfekt", "Выберите правильную форму (Plusquamperfekt):", "Sie war müde, weil sie die ganze Nacht kaum ___.", ["geschlafen hatte", "geschlafen hat", "schlief", "schlafen wird"], "geschlafen hatte", "Причина в более раннем прошлом → Plusquamperfekt."),
        ("de-plusquamperfekt", "B2", "Tenses · Plusquamperfekt", "Выберите правильную форму (Plusquamperfekt):", "Als ich anrief, ___ er das Haus bereits verlassen.", ["hatte", "ist", "war", "hat"], "hatte", "verlassen в Perfekt/Plusquamperfekt всегда с haben → hatte."),
        ("de-plusquamperfekt", "B2", "Tenses · Plusquamperfekt", "Выберите правильную форму (Plusquamperfekt):", "Nachdem die Gäste ___, räumten wir die Küche auf.", ["gegangen waren", "gegangen sind", "gingen", "gehen werden"], "gegangen waren", "gehen — глагол движения → Plusquamperfekt с waren."),
        # de-tekamolo
        ("de-tekamolo", "B1", "Syntax · TeKaMoLo", "Выберите порядок слов по правилу TeKaMoLo:", "Ich fahre ___ nach Hamburg.", ["morgen wegen eines Meetings mit dem Zug", "nach Hamburg morgen mit dem Zug", "mit dem Zug morgen wegen eines Meetings", "wegen eines Meetings mit dem Zug morgen"], "morgen wegen eines Meetings mit dem Zug", "TeKaMoLo: Temporal (morgen) → Kausal (wegen...) → Modal (mit dem Zug) → Lokal (nach Hamburg)."),
        ("de-tekamolo", "B1", "Syntax · TeKaMoLo", "Выберите порядок слов по правилу TeKaMoLo:", "Sie lernt ___ in der Bibliothek.", ["jeden Abend aus Interesse konzentriert", "konzentriert in der Bibliothek jeden Abend", "aus Interesse jeden Abend konzentriert", "in der Bibliothek konzentriert jeden Abend"], "jeden Abend aus Interesse konzentriert", "Порядок: Temporal → Kausal → Modal → Lokal."),
        ("de-tekamolo", "B1", "Syntax · TeKaMoLo", "Выберите порядок слов по правилу TeKaMoLo:", "Wir bleiben ___ zu Hause.", ["heute wegen des Regens gern", "gern heute wegen des Regens", "wegen des Regens gern heute", "zu Hause heute gern"], "heute wegen des Regens gern", "Temporal (heute) → Kausal (wegen des Regens) → Modal (gern) → Lokal (zu Hause)."),
        ("de-tekamolo", "B1", "Syntax · TeKaMoLo", "Выберите порядок слов по правилу TeKaMoLo:", "Der Techniker kam ___ ins Büro.", ["um neun Uhr trotz des Staus schnell", "schnell um neun Uhr trotz des Staus", "trotz des Staus schnell um neun Uhr", "ins Büro schnell um neun Uhr"], "um neun Uhr trotz des Staus schnell", "Temporal → Kausal/Konzessiv → Modal → Lokal."),
        ("de-tekamolo", "B1", "Syntax · TeKaMoLo", "Выберите порядок слов по правилу TeKaMoLo:", "Er fliegt ___ nach Wien.", ["am Montag geschäftlich allein", "allein am Montag geschäftlich", "geschäftlich allein am Montag", "nach Wien am Montag allein"], "am Montag geschäftlich allein", "Temporal (am Montag) стоит раньше остальных обстоятельств."),
        ("de-tekamolo", "B1", "Syntax · TeKaMoLo", "Выберите порядок слов по правилу TeKaMoLo:", "Ich gehe ___ in den Park.", ["nach der Arbeit zur Entspannung zu Fuß", "zu Fuß nach der Arbeit zur Entspannung", "zur Entspannung zu Fuß nach der Arbeit", "in den Park zu Fuß nach der Arbeit"], "nach der Arbeit zur Entspannung zu Fuß", "T (nach der Arbeit) → K (zur Entspannung) → M (zu Fuß) → L (in den Park)."),
        ("de-tekamolo", "B1", "Syntax · TeKaMoLo", "Выберите порядок слов по правилу TeKaMoLo:", "Maria liest ___ im Wohnzimmer.", ["sonntags aus Freude ruhig", "ruhig sonntags aus Freude", "aus Freude ruhig sonntags", "im Wohnzimmer ruhig sonntags"], "sonntags aus Freude ruhig", "Порядок обстоятельств: Temporal → Kausal → Modal → Lokal."),
        ("de-tekamolo", "B1", "Syntax · TeKaMoLo", "Выберите порядок слов по правилу TeKaMoLo:", "Die Kinder spielen ___ im Garten.", ["nachmittags vor Ferienfreude laut", "laut nachmittags vor Ferienfreude", "vor Ferienfreude laut nachmittags", "im Garten laut nachmittags"], "nachmittags vor Ferienfreude laut", "TeKaMoLo: когда → почему → как → где."),
        # de-nebensatz
        ("de-nebensatz", "B1", "Syntax · Nebensatz", "Выберите правильный порядок слов в придаточном:", "Ich bleibe zu Hause, weil ich heute ___.", ["sehr müde bin", "bin sehr müde", "müde sehr bin", "sehr bin müde"], "sehr müde bin", "В Nebensatz с weil спрягаемый глагол всегда стоит в самом конце."),
        ("de-nebensatz", "B1", "Syntax · Nebensatz", "Выберите правильный союз:", "Ich weiß nicht, ___ der Kurs morgen stattfindet.", ["ob", "dass", "weil", "denn"], "ob", "Косвенный вопрос (ли) вводится союзом ob."),
        ("de-nebensatz", "B1", "Syntax · Nebensatz", "Выберите правильный порядок слов:", "Er sagt, dass er morgen ___.", ["später kommt", "kommt später", "später kommen", "kommen später"], "später kommt", "После dass глагол уходит в конец предложения."),
        ("de-nebensatz", "B1", "Syntax · Nebensatz", "Выберите правильный союз:", "Sie geht spazieren, ___ es draußen regnet.", ["obwohl", "weil", "damit", "dass"], "obwohl", "Уступка (несмотря на то что) выражается союзом obwohl."),
        ("de-nebensatz", "B1", "Syntax · Nebensatz", "Выберите правильный порядок слов:", "Wenn ich Zeit ___, lese ich ein Buch.", ["habe", "hatte habe", "werde", "ich habe"], "habe", "В условном придаточном с wenn глагол стоит в конце."),
        ("de-nebensatz", "B1", "Syntax · Nebensatz", "Выберите правильный союз:", "Ich lerne fleißig, ___ ich die Prüfung bestehe.", ["damit", "obwohl", "ob", "weil"], "damit", "Цель с глаголом в конце вводится союзом damit (чтобы)."),
    ],
    "fr": [
        # fr-imparfait
        ("fr-imparfait", "A2", "Tenses · Imparfait", "Выберите правильную форму Imparfait:", "Quand j'étais petit, je ___ chez ma grand-mère.", ["habitais", "ai habité", "habite", "habiterai"], "habitais", "Привычка или длительное состояние в прошлом → Imparfait."),
        ("fr-imparfait", "A2", "Tenses · Imparfait", "Выберите правильную форму Imparfait:", "Il ___ beau quand nous sommes sortis.", ["faisait", "a fait", "fait", "fera"], "faisait", "Описание погоды (фон) в прошлом → Imparfait."),
        ("fr-imparfait", "A2", "Tenses · Imparfait", "Выберите правильную форму Imparfait:", "Tous les étés, nous ___ au bord de la mer.", ["allions", "sommes allés", "allons", "irons"], "allions", "Повторяющееся действие (tous les étés) → Imparfait."),
        ("fr-imparfait", "A2", "Tenses · Imparfait", "Выберите правильную форму Imparfait:", "Avant, elle ___ beaucoup de romans policiers.", ["lisait", "a lu", "lit", "lira"], "lisait", "Регулярная привычка в прошлом → Imparfait."),
        ("fr-imparfait", "A2", "Tenses · Imparfait", "Выберите правильную форму Imparfait:", "À cette époque, ils ___ un petit appartement.", ["avaient", "ont eu", "ont", "auront"], "avaient", "Состояние/владение в прошлом → Imparfait (avoir → av-)."),
        ("fr-imparfait", "A2", "Tenses · Imparfait", "Выберите правильную форму Imparfait:", "Tu ___ souvent de la musique en étudiant.", ["écoutais", "as écouté", "écoutes", "écouteras"], "écoutais", "Повторяющееся действие с souvent → Imparfait."),
        ("fr-imparfait", "A2", "Tenses · Imparfait", "Выберите правильную форму Imparfait:", "Il ___ déjà nuit quand le train est arrivé.", ["était", "a été", "est", "sera"], "était", "Фон повествования (была уже ночь) → Imparfait от être (ét-)."),
        # fr-plus-que-parfait
        ("fr-plus-que-parfait", "B1", "Tenses · Plus-que-parfait", "Выберите правильную форму Plus-que-parfait:", "J'ai mangé le gâteau qu'elle ___.", ["avait préparé", "a préparé", "préparait", "préparera"], "avait préparé", "Действие произошло раньше другого в прошлом → Plus-que-parfait."),
        ("fr-plus-que-parfait", "B1", "Tenses · Plus-que-parfait", "Выберите правильную форму Plus-que-parfait:", "Quand je suis arrivé, le bus ___ déjà parti.", ["était", "est", "avait", "sera"], "était", "partir спрягается с être → était déjà parti."),
        ("fr-plus-que-parfait", "B1", "Tenses · Plus-que-parfait", "Выберите правильную форму Plus-que-parfait:", "Il a dit qu'il ___ son téléphone.", ["avait perdu", "a perdu", "perdait", "perdra"], "avait perdu", "Предшествующее действие в косвенной речи → Plus-que-parfait."),
        ("fr-plus-que-parfait", "B1", "Tenses · Plus-que-parfait", "Выберите правильную форму Plus-que-parfait:", "Nous ___ déjà vu ce film avant hier.", ["avions", "avons", "étions", "serions"], "avions", "Plus-que-parfait для nous с avoir → avions vu."),
        ("fr-plus-que-parfait", "B1", "Tenses · Plus-que-parfait", "Выберите правильную форму Plus-que-parfait:", "Elle était fatiguée parce qu'elle ___ toute la journée.", ["avait marché", "a marché", "marchait", "marchera"], "avait marché", "Причина усталости в прошлом → Plus-que-parfait."),
        ("fr-plus-que-parfait", "B1", "Tenses · Plus-que-parfait", "Выберите правильную форму Plus-que-parfait:", "Tu m'as rendu le livre que je t'___ prêté.", ["avais", "ai", "étais", "aurai"], "avais", "Одолжил раньше, чем вернул → Plus-que-parfait (j'avais prêté)."),
        ("fr-plus-que-parfait", "B1", "Tenses · Plus-que-parfait", "Выберите правильную форму Plus-que-parfait:", "Ils ___ arrivés avant le début du concert.", ["étaient", "sont", "avaient", "seront"], "étaient", "arriver в Plus-que-parfait с être → étaient arrivés."),
        # fr-futur-simple
        ("fr-futur-simple", "B1", "Tenses · Futur Simple", "Выберите правильную форму Futur Simple:", "Demain, nous ___ tôt pour la gare.", ["partirons", "partions", "partons", "sommes partis"], "partirons", "Futur Simple: инфинитив + -ons → partirons."),
        ("fr-futur-simple", "B1", "Tenses · Futur Simple", "Выберите правильную форму Futur Simple:", "Un jour, il ___ un grand architecte.", ["sera", "est", "était", "a été"], "sera", "Неправильная основа être в Futur Simple: ser- → sera."),
        ("fr-futur-simple", "B1", "Tenses · Futur Simple", "Выберите правильную форму Futur Simple:", "Tu ___ certainement plus de temps la semaine prochaine.", ["auras", "as", "avais", "es"], "auras", "Основа avoir в Futur Simple: aur- → auras."),
        ("fr-futur-simple", "B1", "Tenses · Futur Simple", "Выберите правильную форму Futur Simple:", "Quand je serai à Lyon, je ___ te voir.", ["viendrai", "viens", "venais", "suis venu"], "viendrai", "После quand о будущем ставится Futur Simple; основа venir → viendr-."),
        # fr-gender-number
        ("fr-gender-number", "A1", "Grammar · Genre et Nombre", "Выберите правильную форму множественного числа:", "J'ai acheté deux ___ rouges.", ["journaux", "journals", "journales", "journaus"], "journaux", "Существительные на -al обычно образуют множественное на -aux."),
        ("fr-gender-number", "A1", "Grammar · Genre et Nombre", "Выберите правильную форму прилагательного:", "C'est une histoire très ___.", ["intéressante", "intéressant", "intéressants", "intéressantes"], "intéressante", "une histoire — женский род ед. число → intéressante."),
        ("fr-gender-number", "A1", "Grammar · Genre et Nombre", "Выберите правильный вариант рода:", "Le mot « maison » est ___.", ["féminin", "masculin", "pluriel", "neutre"], "féminin", "Во французском языке нет среднего рода: la maison — женский род."),
        ("fr-gender-number", "A1", "Grammar · Genre et Nombre", "Выберите правильную форму множественного числа:", "Les ___ jouent dans le parc.", ["enfants", "enfant", "enfantes", "enfan"], "enfants", "Стандартное множественное число добавляет -s."),
        ("fr-gender-number", "A2", "Grammar · Genre et Nombre", "Выберите правильную форму прилагательного:", "Elles sont ___ de leur résultat.", ["contentes", "content", "contente", "contents"], "contentes", "elles — женский род мн. число → contentes."),
        ("fr-gender-number", "A1", "Grammar · Genre et Nombre", "Выберите правильную форму множественного числа:", "Il a pris trois ___ ce matin.", ["bus", "buss", "bux", "buses"], "bus", "Слова, оканчивающиеся на -s/-x/-z, не меняются во множественном числе."),
        ("fr-gender-number", "A2", "Grammar · Genre et Nombre", "Выберите правильную форму прилагательного:", "Ce sont de ___ idées pour le projet.", ["bonnes", "bons", "bonne", "bon"], "bonnes", "idées — женский род мн. число → bonnes."),
        ("fr-gender-number", "A2", "Grammar · Genre et Nombre", "Выберите правильную форму множественного числа:", "Nous visitons plusieurs ___ célèbres.", ["châteaux", "château", "châteaus", "châtes"], "châteaux", "Слова на -eau принимают -x во множественном числе."),
        # fr-pronoms-cod-coi
        ("fr-pronoms-cod-coi", "B1", "Grammar · Pronoms", "Замените выделенное дополнение правильным местоимением:", "Je parle souvent à Paul. → Je ___ parle souvent.", ["lui", "le", "la", "leur"], "lui", "parler à + лицо (ед. ч.) = COI → lui."),
        ("fr-pronoms-cod-coi", "B1", "Grammar · Pronoms", "Замените выделенное дополнение правильным местоимением:", "Elle écrit une lettre à ses parents. → Elle ___ écrit.", ["leur", "les", "lui", "eux"], "leur", "écrire à + лица (мн. ч.) = COI → leur."),
        # fr-conditionnel-present
        ("fr-conditionnel-present", "B1", "Grammar · Conditionnel", "Выберите правильную форму Conditionnel:", "À ta place, je ___ le train.", ["prendrais", "prendrai", "prends", "ai pris"], "prendrais", "Гипотетический совет → Conditionnel Présent (-ais)."),
        ("fr-conditionnel-present", "B1", "Grammar · Conditionnel", "Выберите правильную форму Conditionnel:", "Si j'avais plus de temps, je ___ davantage.", ["lirais", "lirai", "lis", "ai lu"], "lirais", "Конструкция si + Imparfait → Conditionnel Présent."),
        ("fr-conditionnel-present", "B1", "Grammar · Conditionnel", "Выберите вежливую форму глагола vouloir:", "___-vous me passer le sel, s'il vous plaît ?", ["Pourriez", "Pouvez", "Pourrez", "Pouviez"], "Pourriez", "Вежливая просьба → Conditionnel Présent (pourriez-vous)."),
        ("fr-conditionnel-present", "B1", "Grammar · Conditionnel", "Выберите правильную форму Conditionnel:", "Nous ___ volontiers avec vous, mais nous travaillons.", ["viendrions", "viendrons", "venons", "sommes venus"], "viendrions", "Основа Futur simple (viendr-) + окончания Imparfait (-ions)."),
        ("fr-conditionnel-present", "B1", "Grammar · Conditionnel", "Выберите правильную форму Conditionnel:", "Il a dit qu'il ___ vers huit heures.", ["arriverait", "arrivera", "arrive", "est arrivé"], "arriverait", "Согласование времён в прошлом (futur dans le passé) → Conditionnel."),
        ("fr-conditionnel-present", "B1", "Grammar · Conditionnel", "Выберите правильную форму Conditionnel:", "S'il faisait beau, on ___ à la plage.", ["irait", "ira", "va", "allait"], "irait", "si + Imparfait → Conditionnel Présent (aller → irait)."),
        ("fr-conditionnel-present", "B1", "Grammar · Conditionnel", "Выберите правильную форму для совета:", "Tu ___ parler plus calmement au directeur.", ["devrais", "devras", "dois", "devais"], "devrais", "Мягкий совет → devoir в Conditionnel Présent (tu devrais)."),
    ],
    "bg": [
        # bg-present-tense
        ("bg-present-tense", "A1", "Tenses · Сегашно", "Выберите правильную форму глагола:", "Аз ___ кафе всяка сутрин.", ["пия", "пиеш", "пием", "пият"], "пия", "Для 1 лица ед. ч. (аз) правильная форма — пия."),
        ("bg-present-tense", "A1", "Tenses · Сегашно", "Выберите правильную форму глагола:", "Ти ___ ли добре български?", ["разбираш", "разбирам", "разбира", "разбираме"], "разбираш", "2 лицо ед. ч. (ти) → окончание -ш (разбираш)."),
        ("bg-present-tense", "A1", "Tenses · Сегашно", "Выберите правильную форму глагола:", "Ние ___ в малък апартамент в центъра.", ["живеем", "живея", "живеете", "живеят"], "живеем", "1 лицо мн. ч. (ние) → живеем."),
        # bg-future-tense
        ("bg-future-tense", "A2", "Tenses · Бъдеще", "Выберите правильное отрицание в будущем времени:", "Утре ___ да вали дъжд.", ["няма", "не ще", "не", "без"], "няма", "Отрицание будущего времени в болгарском: няма да + глагол."),
        ("bg-future-tense", "A2", "Tenses · Бъдеще", "Выберите правильную форму будущего времени:", "Довечера ___ се видим в кафенето.", ["ще", "да", "съм", "бях"], "ще", "Будущее время образуется частицей ще + форма настоящего времени."),
        # bg-aorist
        ("bg-aorist", "B1", "Tenses · Аорист", "Выберите правильную форму аориста:", "Вчера ние ___ до Пловдив с влак.", ["пътувахме", "пътуваме", "ще пътуваме", "пътувах"], "пътувахме", "Завершённое действие вчера (ние) → аорист пътувахме."),
        ("bg-aorist", "B1", "Tenses · Аорист", "Выберите правильную форму аориста:", "Миналата седмица тя ___ нова книга.", ["купи", "купува", "ще купи", "купих"], "купи", "Аорист от глагола купя в 3 л. ед. ч. → купи."),
        ("bg-aorist", "B1", "Tenses · Аорист", "Выберите правильную форму аориста:", "Снощи аз ___ дълго и спокойно.", ["спах", "спя", "ще спя", "спа"], "спах", "1 лицо ед. ч. аориста от спя → спах."),
        # bg-perfect
        ("bg-perfect", "B1", "Tenses · Перфект", "Выберите правильную форму перфекта:", "Аз вече ___ този филм.", ["съм гледал", "гледах", "гледам", "ще гледам"], "съм гледал", "Опыт к настоящему моменту (вече) → перфект (съм + л-причастие)."),
        ("bg-perfect", "B1", "Tenses · Перфект", "Выберите правильную форму перфекта:", "Те никога не ___ в София.", ["са били", "бяха", "са", "ще бъдат"], "са били", "Перфект для те (3 л. мн. ч.): са + били."),
        ("bg-perfect", "B1", "Tenses · Перфект", "Выберите правильную форму перфекта:", "Ти ___ ли домашната работа?", ["си написал", "написа", "пишеш", "ще пишеш"], "си написал", "Результат действия без указания точного времени → перфект (си написал)."),
        # bg-da-construction
        ("bg-da-construction", "A2", "Syntax · Да-конструкция", "Выберите правильную конструкцию (в болгарском нет инфинитива):", "Искам ___ по-бавно.", ["да говориш", "говорити", "да говоря", "говориш"], "да говориш", "В да-конструкции глагол согласуется с исполнителем (ти → да говориш)."),
        ("bg-da-construction", "A2", "Syntax · Да-конструкция", "Выберите правильную форму после искам да:", "Тя иска ___ в библиотеката.", ["да учи", "да уча", "да учиш", "учи"], "да учи", "Подлежащее тя (3 л. ед. ч.) → да учи."),
        ("bg-da-construction", "A2", "Syntax · Да-конструкция", "Выберите правильное место отрицания в да-конструкции:", "Можеш ли ___ закъсняваш?", ["да не", "не да", "няма да", "да няма"], "да не", "Частица не всегда ставится между да и глаголом: да не."),
        ("bg-da-construction", "A2", "Syntax · Да-конструкция", "Выберите правильную форму после трябва:", "Трябва ___ билети за утре.", ["да купим", "купувам", "купили", "ще купим"], "да купим", "Безличный глагол трябва всегда требует да-конструкцию."),
        # bg-renarrative
        ("bg-renarrative", "B2", "Grammar · Преизказно", "Выберите форму пересказывательного наклонения (с чужих слов):", "Казват, че той ___ много рано.", ["тръгнал", "тръгна", "тръгва", "е тръгнал"], "тръгнал", "В 3 л. ед. ч. пересказывательного наклонения вспомогательный глагол е опускается."),
        ("bg-renarrative", "B2", "Grammar · Преизказно", "Выберите форму пересказывательного наклонения:", "Според новините влакът ___ навреме.", ["пристигнал", "пристигна", "е пристигнал", "ще пристигне"], "пристигнал", "Сообщение со слов другого источника (Според новините) → пристигнал."),
        ("bg-renarrative", "B2", "Grammar · Преизказно", "Выберите форму пересказывательного наклонения:", "Чух, че те ___ нов магазин в квартала.", ["отворили", "отвориха", "са отворили", "отварят"], "отворили", "В 3 л. мн. ч. пересказывательного наклонения глагол са опускается → отворили."),
        ("bg-renarrative", "B2", "Grammar · Преизказно", "Выберите форму пересказывательного наклонения:", "Майка ми каза, че гостите вече ___.", ["дойдели", "дойдоха", "са дошли", "идват"], "дойдели", "Передача чужой речи в прошлом (3 л. мн. ч.) без са."),
    ],
}


def process_language(lang: str) -> None:
    rules_path = RULES_DIR / f"{lang}.json"
    exams_path = EXAMS_DIR / f"{lang}.json"

    rules = json.loads(rules_path.read_text(encoding="utf-8"))
    valid_rule_ids = {r["id"] for r in rules}
    rule_order = [r["id"] for r in rules]

    dataset = json.loads(exams_path.read_text(encoding="utf-8"))
    track_ids_all = [t["id"] for t in dataset["tracks"]]
    supp_re = SUPPLEMENT_RE_CACHE[lang]

    # Idempotent: drop previous supplements and re-tag all base questions
    base_questions = [q for q in dataset["questions"] if not supp_re.match(q["id"])]
    classifier = CLASSIFIERS[lang]
    counts: Counter[str] = Counter()

    for q in base_questions:
        q.pop("ruleId", None)
        rid = classifier(q)
        if rid:
            if rid not in valid_rule_ids:
                print(f"ERROR: classifier returned unknown ruleId '{rid}' for {q['id']}", file=sys.stderr)
                sys.exit(1)
            q["ruleId"] = rid
            counts[rid] += 1

    # Add curated supplements for rules below 8 questions (up to target >= 8)
    supp_idx = 1
    supplements_added: list[dict] = []
    for item in SUPPLEMENTS.get(lang, []):
        rid, level, category, prompt, sentence, options, correct, explanation = item
        if rid not in valid_rule_ids:
            print(f"ERROR: supplement uses unknown ruleId '{rid}'", file=sys.stderr)
            sys.exit(1)
        qid = f"{lang}-topic-{supp_idx:03d}"
        supp_idx += 1
        # Match tracks that include this level, else fallback to first track
        matching_tracks = [t["id"] for t in dataset["tracks"] if level in t.get("levels", [])]
        if not matching_tracks:
            matching_tracks = [track_ids_all[0]]
        supplements_added.append(
            make_supplement(qid, lang, matching_tracks, level, category, rid, prompt, sentence, options, correct, explanation)
        )
        counts[rid] += 1

    final_questions = base_questions + supplements_added

    # Validate zero duplicate IDs and valid ruleIds
    seen_ids: set[str] = set()
    for q in final_questions:
        qid = q["id"]
        if qid in seen_ids:
            print(f"ERROR: duplicate question id '{qid}' in {lang}", file=sys.stderr)
            sys.exit(1)
        seen_ids.add(qid)
        if "ruleId" in q and q["ruleId"] not in valid_rule_ids:
            print(f"ERROR: invalid ruleId '{q['ruleId']}' on {qid}", file=sys.stderr)
            sys.exit(1)

    dataset["questions"] = final_questions
    exams_path.write_text(json.dumps(dataset, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    tagged_total = sum(counts.values())
    print(f"=== {lang.upper()} ({len(final_questions)} total, {tagged_total} tagged, +{len(supplements_added)} supplements) ===")
    missing = []
    for rid in rule_order:
        c = counts[rid]
        mark = "OK" if c >= 8 else "LOW"
        if c < 8:
            missing.append((rid, c))
        print(f"  [{mark:3s}] {c:3d}  {rid}")
    if missing:
        print(f"WARNING [{lang.upper()}] rules below 8: {missing}", file=sys.stderr)


def main() -> None:
    for lang in ("en", "de", "fr", "bg"):
        process_language(lang)


if __name__ == "__main__":
    main()
