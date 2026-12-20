"""Extension bank: +450 unique German exercises across A2, A2+, B1+, B2, B2+."""

from __future__ import annotations

import random
from typing import Any, Callable


def _de_tracks(level: str) -> list[str]:
    if level in ("A2", "A2+"):
        return ["goethe-a2", "osd", "telc"]
    if level in ("B1", "B1+"):
        return ["goethe", "osd", "telc"]
    return ["goethe-b2", "osd", "telc"]


def build_de_extra(
    rng: random.Random,
    next_id: Callable[[], str],
    helpers: dict[str, Callable[..., Any]],
) -> list[dict[str, Any]]:
    make_mc = helpers["mc"]
    make_fill = helpers["fill"]
    make_err = helpers["err"]
    make_order = helpers["order"]
    make_tr = helpers["tr"]
    sample_dist = helpers["dist"]

    q: list[dict[str, Any]] = []

    # ------------------------------------------------------------------
    # 1. A2 (110 tasks)
    # ------------------------------------------------------------------
    # 1a. Modalverben Präsens (30: 18 MC + 12 fill)
    modal_data = {
        "können": [
            ("Ich", "kann", "sehr gut kochen."),
            ("Du", "kannst", "morgen früher gehen."),
            ("Er", "kann", "leider nicht kommen."),
            ("Wir", "können", "zusammen lernen."),
            ("Ihr", "könnt", "hier sitzen."),
            ("Sie (Pl.)", "können", "perfekt Englisch."),
        ],
        "müssen": [
            ("Ich", "muss", "heute lange arbeiten."),
            ("Du", "musst", "den Pass mitbringen."),
            ("Sie (Sg.)", "muss", "um sieben aufstehen."),
            ("Wir", "müssen", "pünktlich abfahren."),
            ("Ihr", "müsst", "das Formular ausfüllen."),
        ],
        "dürfen": [
            ("Ich", "darf", "hier nicht parken."),
            ("Du", "darfst", "jetzt eintreten."),
            ("Man", "darf", "im Zug nicht rauchen."),
            ("Wir", "dürfen", "den Raum nutzen."),
            ("Kinder", "dürfen", "ab sechs mitfahren."),
        ],
        "wollen": [
            ("Ich", "will", "nach Hamburg ziehen."),
            ("Du", "willst", "eine Pause machen."),
            ("Tom", "will", "Gitarre lernen."),
            ("Wir", "wollen", "ein Auto mieten."),
            ("Sie (Pl.)", "wollen", "im Park grillen."),
        ],
        "sollen": [
            ("Ich", "soll", "den Chef anrufen."),
            ("Du", "sollst", "mehr Wasser trinken."),
            ("Er", "soll", "im Bett bleiben."),
            ("Wir", "sollen", "den Bericht schicken."),
            ("Ihr", "sollt", "leise sprechen."),
        ],
        "möchten": [
            ("Ich", "möchte", "einen Tee bestellen."),
            ("Du", "möchtest", "heute ins Theater?"),
            ("Anna", "möchte", "Arzt werden."),
            ("Wir", "möchten", "bar bezahlen."),
        ],
    }
    m_idx = 0
    for verb, rows in modal_data.items():
        all_forms = [r[1] for r in rows]
        for subj, form, comp in rows:
            s_disp = subj.split(" ")[0]
            sent = f"{s_disp} ___ ({verb}) {comp}"
            if m_idx < 18:
                opts = sample_dist(all_forms + ["kann", "muss", "darf", "will", "soll", "könnt", "müsst"], form, rng, 3)
                q.append(make_mc(
                    next_id(), "DE", _de_tracks("A2"), "A2", "Grammar · Modalverben",
                    f"Выберите правильную форму глагола «{verb}»:", sent, opts, form,
                    f"Подлежащее — {subj}.", f"{subj} + {verb} → {form} (инфинитив в конце).",
                ))
            else:
                q.append(make_fill(
                    next_id(), "DE", _de_tracks("A2"), "A2", "Grammar · Modalverben",
                    f"Впишите форму модального глагола «{verb}»:", sent, form,
                    f"Помните, что у ich/er/sie/es нет окончания -t.", f"{subj} + {verb} → {form}.",
                ))
            m_idx += 1

    # 1b. Trennbare Verben (25: 15 MC + 10 fill)
    trennbare = [
        ("aufstehen", "Ich ___ jeden Tag um sechs Uhr ___.", "stehe ... auf", "auf", "stehe"),
        ("anrufen", "Er ___ seine Mutter am Sonntag ___.", "ruft ... an", "an", "ruft"),
        ("einkaufen", "Wir ___ samstags im Supermarkt ___.", "kaufen ... ein", "ein", "kaufen"),
        ("aufmachen", "Kannst du das Fenster ___ — ich ___ es ___.", "mache ... auf", "auf", "mache"),
        ("mitkommen", "Paul ___ heute Abend leider nicht ___.", "kommt ... mit", "mit", "kommt"),
        ("zurückkommen", "Ihr ___ schon am Freitag ___.", "kommt ... zurück", "zurück", "kommt"),
        ("fernsehen", "Die Kinder ___ am Abend gern ___.", "sehen ... fern", "fern", "sehen"),
        ("einladen", "Ich ___ dich zu meiner Party ___.", "lade ... ein", "ein", "lade"),
        ("anfangen", "Der Sprachkurs ___ am Montag ___.", "fängt ... an", "an", "fängt"),
        ("abfahren", "Der ICE nach München ___ um zehn ___.", "fährt ... ab", "ab", "fährt"),
        ("ankommen", "Wir ___ um halb drei am Bahnhof ___.", "kommen ... an", "an", "kommen"),
        ("umsteigen", "Sie ___ in Frankfurt in die S-Bahn ___.", "steigt ... um", "um", "steigt"),
        ("aufräumen", "Du ___ bitte sofort dein Zimmer ___.", "räumst ... auf", "auf", "räumst"),
        ("zuhören", "Die Studenten ___ der Dozentin aufmerksam ___.", "hören ... zu", "zu", "hören"),
        ("einschlafen", "Das Baby ___ schon um acht Uhr ___.", "schläft ... ein", "ein", "schläft"),
        # 10 fill-blank (only prefix in end position)
        ("aussteigen", "Wir steigen an der nächsten Haltestelle ___.", "aus", "aus", "steigt"),
        ("abholen", "Ich hole dich um fünf vom Büro ___.", "ab", "ab", "hole"),
        ("mitbringen", "Bring bitte deine Kamera ___!", "mit", "mit", "Bring"),
        ("vorstellen", "Darf ich Ihnen meinen Kollegen ___?", "vorstellen", "vor", "stellen"),
        ("zumachen", "Es zieht hier, mach bitte die Tür ___.", "zu", "zu", "mach"),
        ("einsteigen", "Alle Passagiere steigen jetzt schnell ___.", "ein", "ein", "steigen"),
        ("abschließen", "Vergiss nicht, das Fahrrad ___ (inf. mit zu)!", "abzuschließen", "ab", "schließen"),
        ("anmachen", "Es ist dunkel, ich mache das Licht ___.", "an", "an", "mache"),
        ("ausmachen", "Vor dem Schlafen macht sie den Fernseher ___.", "aus", "aus", "macht"),
        ("mitfahren", "Wenn Platz ist, fahre ich gern ___.", "mit", "mit", "fahre"),
    ]
    trennbare[3] = ("aufmachen", "Ich ___ die Tür wegen der Hitze ___.", "mache ... auf", "auf", "mache")
    trennbare[18] = ("vorstellen", "Er stellt seinen neuen Freund den Eltern ___.", "vor", "vor", "stellt")
    trennbare[21] = ("aufhören", "Der Regen hört endlich ___.", "auf", "auf", "hört")
    prefix_pool = ["auf", "an", "ein", "aus", "mit", "ab", "zu", "vor", "um", "zurück"]
    for i, (verb, sent, ans, pref, stem) in enumerate(trennbare):
        if i < 15:
            distractors = [
                f"{pref} ... {stem}",
                f"{stem} ... {sample_dist(prefix_pool, pref, rng, 1)[0]}",
                f"{pref}{stem}",
            ]
            opts = list(dict.fromkeys([ans] + distractors))
            while len(opts) < 4:
                opts.append(f"{stem} ... {rng.choice(prefix_pool)}")
                opts = list(dict.fromkeys(opts))
            rng.shuffle(opts)
            q.append(make_mc(
                next_id(), "DE", _de_tracks("A2"), "A2", "Syntax · Trennbare Verben",
                f"Выберите правильную форму отделяемого глагола «{verb}»:", sent, opts, ans,
                "Корень на позиции 2, ударная приставка в самом конце.", f"Глагол {verb} разделяется: {ans}.",
            ))
        else:
            q.append(make_fill(
                next_id(), "DE", _de_tracks("A2"), "A2", "Syntax · Trennbare Verben",
                f"Впишите отделяемую приставку от глагола «{verb}»:", sent, ans,
                "Приставка стоит в конце предложения.", f"Отделяемая приставка от {verb} — «{ans}».",
            ))

    # 1c. Possessivartikel & Kasus A2 (20: 10 MC + 10 fill)
    poss_de = [
        ("Das ist ___ (ich) Bruder Max.", "mein", ["meine", "meinen", "meinem"], "Bruder (Nom. m) → mein."),
        ("Ich suche ___ (ich) Brille.", "meine", ["mein", "meinen", "meiner"], "Brille (Akk. f) → meine."),
        ("Hast du ___ (du) Schlüssel gesehen?", "deinen", ["dein", "deine", "deinem"], "Schlüssel (Akk. m) → deinen."),
        ("Wir besuchen ___ (wir) Großeltern am Sonntag.", "unsere", ["unser", "unseren", "unserem"], "Großeltern (Akk. Pl.) → unsere."),
        ("Er fährt mit ___ (er) Fahrrad zur Arbeit.", "seinem", ["sein", "seinen", "seiner"], "mit + Dat. n → seinem."),
        ("Sie hilft ___ (sie) Schwester beim Kochen.", "ihrer", ["ihre", "ihren", "ihrem"], "helfen + Dat. f → ihrer."),
        ("Wie heißt ___ (ihr) Deutschlehrer?", "euer", ["eure", "euren", "eurem"], "Lehrer (Nom. m, ihr) → euer."),
        ("Ich kenne ___ (Sie) Adresse leider nicht.", "Ihre", ["Ihr", "Ihren", "Ihrem"], "Adresse (Akk. f, Sie) → Ihre."),
        ("Die Kinder spielen mit ___ (sie Pl.) Hund.", "ihrem", ["ihren", "ihrer", "ihr"], "mit + Dat. m → ihrem."),
        ("Er hat ___ (er) Mantel im Café vergessen.", "seinen", ["sein", "seine", "seinem"], "Mantel (Akk. m) → seinen."),
        # 10 fill-blank
        ("Wo liegt ___ (du) Handy? (Nom. n)", "dein", [], "Handy (Nom. n) → dein."),
        ("Ich nehme ___ (ich) Tasche mit. (Akk. f)", "meine", [], "Tasche (Akk. f) → meine."),
        ("Er gibt ___ (er) Freund einen Tipp. (Dat. m)", "seinem", [], "geben + Dat. m → seinem."),
        ("Wir lieben ___ (wir) neue Wohnung. (Akk. f)", "unsere", [], "Wohnung (Akk. f) → unsere."),
        ("Habt ihr ___ (ihr) Tickets dabei? (Akk. Pl.)", "eure", [], "Tickets (Akk. Pl.) → eure."),
        ("Sie dankt ___ (sie) Chef herzlich. (Dat. m)", "ihrem", [], "danken + Dat. m → ihrem."),
        ("Ich warte auf ___ (ich) Vater. (Akk. m)", "meinen", [], "warten auf + Akk. m → meinen."),
        ("Wir sprechen über ___ (wir) Urlaub. (Akk. m)", "unseren", [], "über + Akk. m → unseren."),
        ("Das gehört ___ (du) Tante. (Dat. f)", "deiner", [], "gehören + Dat. f → deiner."),
        ("Können Sie ___ (Sie) Namen buchstabieren? (Akk. m)", "Ihren", [], "Name (Akk. m, Sie) → Ihren."),
    ]
    for i, (sent, ans, dist, expl) in enumerate(poss_de):
        if i < 10:
            opts = dist + [ans]
            rng.shuffle(opts)
            q.append(make_mc(
                next_id(), "DE", _de_tracks("A2"), "A2", "Grammar · Possessivartikel",
                "Выберите правильное притяжательное местоимение:", sent, opts, ans,
                "Определите род, число и падеж существительного.", expl,
            ))
        else:
            q.append(make_fill(
                next_id(), "DE", _de_tracks("A2"), "A2", "Grammar · Possessivartikel",
                "Впишите притяжательное местоимение в нужном падеже:", sent, ans,
                "Учитывайте падеж и род слова.", expl,
            ))

    # 1d. Alltagswortschatz A2 (15 MC)
    a2_vocab = [
        ("Zum Frühstück esse ich gern ein ___ mit Käse.", "Brötchen", ["Bahnhof", "Wetter", "Hemd"]),
        ("Im Sommer trage ich meistens eine leichte ___.", "Hose", ["Küche", "Brücke", "Zeitung"]),
        ("Bitte schalten Sie das ___ im Kino aus.", "Handy", ["Bett", "Sofa", "Brot"]),
        ("Wo ist die nächste ___? Ich brauche Tabletten.", "Apotheke", ["Bäckerei", "Schule", "Post"]),
        ("Der Zug fährt in fünf Minuten auf Gleis 3 ___.", "ab", ["auf", "zu", "vor"]),
        ("Ich möchte einen ___ nach München buchen.", "Flug", ["Schlüssel", "Löffel", "Tisch"]),
        ("Meine Wohnung hat zwei Zimmer und einen kleinen ___.", "Balkon", ["Mantel", "Kuchen", "Beruf"]),
        ("Können Sie das bitte noch einmal ___?", "wiederholen", ["kochen", "putzen", "fahren"]),
        ("Draußen ist es sehr kalt, nimm einen ___ mit.", "Schal", ["Salat", "Brief", "Teller"]),
        ("An der ___ müssen wir leider zehn Minuten warten.", "Kasse", ["Wolke", "Tasse", "Blume"]),
        ("Ich habe meinen ___ zu Hause vergessen und komme nicht rein.", "Schlüssel", ["Apfel", "Koffer", "Stuhl"]),
        ("Das Restaurant ist sehr voll, haben Sie ___?", "reserviert", ["geduscht", "gereist", "gelesen"]),
        ("Heute Abend ___ ich meine Freunde zum Essen ein.", "lade", ["mache", "gehe", "bin"]),
        ("Kannst du bitte den Tisch ___?", "decken", ["schreiben", "trinken", "lernen"]),
        ("Wie viel ___ die Fahrkarte hin und zurück?", "kostet", ["arbeitet", "wohnt", "schläft"]),
    ]
    for sent, ans, dist in a2_vocab:
        opts = dist + [ans]
        rng.shuffle(opts)
        q.append(make_mc(
            next_id(), "DE", _de_tracks("A2"), "A2", "Vocabulary · Alltag",
            "Выберите подходящее слово (A2):", sent, opts, ans,
            "Подумайте о повседневной ситуации.", f"Верно: «{ans}».",
        ))

    # 1e. Translation A2 (10 MC)
    a2_tr = [
        ("Я встаю в семь утра.", "Ich stehe um sieben Uhr auf.", ["Ich aufstehe um sieben Uhr.", "Ich stehe sieben Uhr auf.", "Ich bin um sieben Uhr aufstehen."]),
        ("Мне можно здесь сесть?", "Darf ich hier sitzen?", ["Muss ich hier sitzen?", "Will ich hier sitzen?", "Soll ich hier sitzen?"]),
        ("Извините, где вокзал?", "Entschuldigung, wo ist der Bahnhof?", ["Entschuldigung, wann ist der Bahnhof?", "Entschuldigung, wer ist der Bahnhof?", "Entschuldigung, wie ist der Bahnhof?"]),
        ("Я хочу купить билет.", "Ich möchte eine Fahrkarte kaufen.", ["Ich möchte eine Fahrkarte kaufe.", "Ich möchte kaufen eine Fahrkarte.", "Ich bin eine Fahrkarte kaufen."]),
        ("Погода сегодня хорошая.", "Das Wetter ist heute schön.", ["Das Wetter heute schön ist.", "Es macht Wetter schön.", "Der Wetter ist heute schön."]),
        ("Вчера я был в кино.", "Gestern war ich im Kino.", ["Gestern bin ich im Kino.", "Gestern habe ich im Kino.", "Gestern ich war im Kino."]),
        ("Сколько это стоит?", "Wie viel kostet das?", ["Wie oft kostet das?", "Wann kostet das?", "Wo kostet das?"]),
        ("Я звоню другу.", "Ich rufe meinen Freund an.", ["Ich anrufe meinen Freund.", "Ich rufe an meinen Freund.", "Ich rufe mein Freund an."]),
        ("Принеси, пожалуйста, хлеба.", "Bring bitte Brot mit.", ["Mitbring bitte Brot.", "Bring mit bitte Brot.", "Bringst bitte Brot mit."]),
        ("Мы едем на автобусе.", "Wir fahren mit dem Bus.", ["Wir fahren in der Bus.", "Wir fahren bei dem Bus.", "Wir fahren auf Bus."]),
    ]
    for ru, ans, dist in a2_tr:
        opts = dist + [ans]
        rng.shuffle(opts)
        q.append(make_tr(
            next_id(), "DE", _de_tracks("A2"), "A2", "Translation",
            "Выберите правильный перевод (RU → DE, A2):", ru, ans,
            "Проверьте позицию глагола и приставки.", f"Правильно: {ans}", options=opts,
        ))

    # 1f. Word Order A2 (10)
    a2_orders = [
        (["Ich", "stehe", "morgens", "um", "sieben", "auf."], "Ich stehe morgens um sieben auf.", "Приставка auf в конце."),
        (["Wir", "kaufen", "heute", "im", "Zentrum", "ein."], "Wir kaufen heute im Zentrum ein.", "Приставка ein в конце."),
        (["Kannst", "du", "mir", "bitte", "kurz", "helfen?"], "Kannst du mir bitte kurz helfen?", "Вопрос с модальным."),
        (["Er", "muss", "am", "Montag", "früh", "arbeiten."], "Er muss am Montag früh arbeiten.", "muss ... arbeiten."),
        (["Darf", "ich", "mein", "Fahrrad", "hier", "parken?"], "Darf ich mein Fahrrad hier parken?", "Вопрос с darf."),
        (["Sie", "ruft", "ihre", "Freundin", "jeden", "Abend", "an."], "Sie ruft ihre Freundin jeden Abend an.", "anrufen → ... an."),
        (["Möchten", "Sie", "bar", "oder", "mit", "Karte", "zahlen?"], "Möchten Sie bar oder mit Karte zahlen?", "Вежливый вопрос."),
        (["Ich", "will", "nächstes", "Jahr", "nach", "Wien", "fahren."], "Ich will nächstes Jahr nach Wien fahren.", "will ... fahren."),
        (["Am", "Freitag", "laden", "wir", "unsere", "Nachbarn", "ein."], "Am Freitag laden wir unsere Nachbarn ein.", "Обстоятельство на 1 месте + ein."),
        (["Mein", "Bus", "fährt", "in", "zehn", "Minuten", "ab."], "Mein Bus fährt in zehn Minuten ab.", "abfahren → ... ab."),
    ]
    for tokens, correct, expl in a2_orders:
        q.append(make_order(
            next_id(), "DE", _de_tracks("A2"), "A2", "Syntax · Word Order",
            "Соберите предложение уровня A2:", tokens, correct,
            "Глагол на позиции 2, приставка или инфинитив в конце.", expl, rng,
        ))

    # ------------------------------------------------------------------
    # 2. A2+ (100 tasks)
    # ------------------------------------------------------------------
    # 2a. Reflexive Verben (20: 12 MC + 8 fill)
    refl = [
        ("Ich freue ___ auf deinen Besuch.", "mich", ["mir", "dich", "sich"], "sich freuen + Akk. (mich)."),
        ("Ich putze ___ dreimal täglich die Zähne.", "mir", ["mich", "dir", "sich"], "die Zähne — Akk., поэтому возвратное в Dativ (mir)."),
        ("Hast du ___ schon umgezogen?", "dich", ["dir", "mich", "sich"], "sich umziehen + Akk. (dich)."),
        ("Kaufst du ___ heute eine neue Jacke?", "dir", ["dich", "mir", "sich"], "eine Jacke — Akk., поэтому Dativ (dir)."),
        ("Er beeilt ___, weil der Bus gleich kommt.", "sich", ["ihm", "ihn", "mir"], "er/sie/es → sich."),
        ("Wir treffen ___ um sechs vor dem Kino.", "uns", ["euch", "sich", "mir"], "wir → uns."),
        ("Ihr erholt ___ bestimmt gut am Meer.", "euch", ["uns", "sich", "dir"], "ihr → euch."),
        ("Ich wasche ___ die Hände vor dem Abendessen.", "mir", ["mich", "uns", "dir"], "die Hände — Akk., значит Dativ (mir)."),
        ("Sie schminkt ___ jeden Morgen im Bad.", "sich", ["ihr", "mich", "dich"], "sie → sich."),
        ("Ich merke ___ die neue Telefonnummer.", "mir", ["mich", "dir", "ihm"], "die Nummer — Akk., значит Dativ (mir)."),
        ("Du ärgerst ___ oft über den Lärm.", "dich", ["dir", "mich", "sich"], "sich ärgern + Akk. (dich)."),
        ("Wünscht du ___ ein Fahrrad zum Geburtstag?", "dir", ["dich", "mich", "mir"], "ein Fahrrad — Akk., значит Dativ (dir)."),
        # 8 fill-blank
        ("Ich interessiere ___ für Musik.", "mich", [], "ich → mich (Akk.)."),
        ("Ich ziehe ___ einen warmen Pullover an.", "mir", [], "einen Pullover — Akk., значит Dativ (mir)."),
        ("Kannst du ___ bitte beeilen?", "dich", [], "du → dich."),
        ("Er wäscht ___ morgens schnell.", "sich", [], "er → sich."),
        ("Wir setzen ___ an den Tisch am Fenster.", "uns", [], "wir → uns."),
        ("Setzt ihr ___ bitte in die erste Reihe?", "euch", [], "ihr → euch."),
        ("Ich stelle ___ das Leben in Bern schön vor.", "mir", [], "sich vorstellen (представлять себе) + Dat. (mir)."),
        ("Sie unterhalten ___ laut im Café.", "sich", [], "sie (Pl.) → sich."),
    ]
    for i, (sent, ans, dist, expl) in enumerate(refl):
        if i < 12:
            opts = dist + [ans]
            rng.shuffle(opts)
            q.append(make_mc(
                next_id(), "DE", _de_tracks("A2+"), "A2+", "Grammar · Reflexive Verben",
                "Выберите правильное возвратное местоимение (Akk / Dat):", sent, opts, ans,
                "Если в предложении уже есть объект в Akk., ставьте Dativ (mir/dir).", expl,
            ))
        else:
            q.append(make_fill(
                next_id(), "DE", _de_tracks("A2+"), "A2+", "Grammar · Reflexive Verben",
                "Впишите возвратное местоимение:", sent, ans,
                "Проверьте лицо и наличие второго дополнения в Akkusativ.", expl,
            ))

    # 2b. Wechselpräpositionen & Zeitpräpositionen (20: 10 MC + 10 fill)
    wechsel = [
        ("Ich hänge das Bild an ___ Wand. (Wohin? die Wand)", "die", ["der", "den", "dem"], "Wohin? → Akk. f (die Wand)."),
        ("Das Bild hängt an ___ Wand. (Wo? die Wand)", "der", ["die", "dem", "den"], "Wo? → Dat. f (der Wand)."),
        ("Er legt die Zeitung auf ___ Sofa. (Wohin? das Sofa)", "das", ["dem", "den", "der"], "Wohin? → Akk. n (das Sofa)."),
        ("Die Katze schläft unter ___ Bett. (Wo? das Bett)", "dem", ["das", "den", "der"], "Wo? → Dat. n (dem Bett)."),
        ("Wir stellen die Stühle neben ___ Schrank. (Wohin? der Schrank)", "den", ["dem", "der", "das"], "Wohin? → Akk. m (den Schrank)."),
        ("Der Stuhl steht neben ___ Schrank. (Wo? der Schrank)", "dem", ["den", "der", "das"], "Wo? → Dat. m (dem Schrank)."),
        ("Sie setzt das Kind zwischen ___ Eltern. (Wohin? die Eltern)", "die", ["den", "der", "dem"], "Wohin? → Akk. Pl. (die Eltern)."),
        ("Das Kind sitzt zwischen ___ Eltern. (Wo? die Eltern)", "den", ["die", "der", "dem"], "Wo? → Dat. Pl. (den Eltern)."),
        ("___ zwei Wochen fahren wir in die Alpen.", "In", ["Vor", "Seit", "Nach"], "Будущее «через 2 недели» → in + Dat."),
        ("___ zwei Jahren habe ich Deutsch gelernt.", "Vor", ["Seit", "In", "Bis"], "Прошлое «2 года назад» → vor + Dat."),
        # 10 fill-blank
        ("Ich stecke den Brief in ___ Umschlag. (der, Wohin?)", "den", [], "Wohin? → Akk. m (den)."),
        ("Der Brief liegt in ___ Umschlag. (der, Wo?)", "dem", [], "Wo? → Dat. m (dem)."),
        ("Stell die Blumen vor ___ Tür! (die, Wohin?)", "die", [], "Wohin? → Akk. f (die)."),
        ("Ein Paket steht vor ___ Tür. (die, Wo?)", "der", [], "Wo? → Dat. f (der)."),
        ("Der Arzt ist ___ Montag bis Freitag hier.", "von", [], "Интервал: von ... bis ..."),
        ("Wir bleiben ___ Sonntag in Dresden.", "bis", [], "«До воскресенья» → bis."),
        ("___ dem Essen putze ich die Zähne.", "Nach", [], "«После еды» → nach dem Essen."),
        ("___ der Prüfung bin ich sehr nervös.", "Vor", [], "«Перед экзаменом» → vor der Prüfung."),
        ("Ich wohne ___ Januar in dieser Straße.", "seit", [], "Длится до сих пор → seit Januar."),
        ("___ der Pause reden alle über den Film.", "Während", [], "«Во время перерыва» → während (+ Gen.)."),
    ]
    for i, (sent, ans, dist, expl) in enumerate(wechsel):
        if i < 10:
            opts = dist + [ans]
            rng.shuffle(opts)
            q.append(make_mc(
                next_id(), "DE", _de_tracks("A2+"), "A2+", "Grammar · Präpositionen",
                "Выберите правильный артикль или предлог (A2+):", sent, opts, ans,
                "Wo? → Dativ, Wohin? → Akkusativ.", expl,
            ))
        else:
            q.append(make_fill(
                next_id(), "DE", _de_tracks("A2+"), "A2+", "Grammar · Präpositionen",
                "Впишите артикль или предлог:", sent, ans,
                "Проверьте статику/динамику или маркер времени.", expl,
            ))

    # 2c. Präteritum frequent verbs (20: 10 MC + 10 fill)
    prat_items = [
        ("Früher ___ ich keine Zeit für Sport.", "hatte", ["habe", "hat", "hätte"], "haben в Präteritum (ich) → hatte."),
        ("Letztes Jahr ___ wir im Schwarzwald.", "waren", ["sind", "werden", "wären"], "sein в Präteritum (wir) → waren."),
        ("Er ___ wegen der Grippe zu Hause bleiben.", "musste", ["muss", "müsste", "gemusst"], "müssen в Präteritum (er) → musste."),
        ("Als Kind ___ sie sehr gut schwimmen.", "konnte", ["kann", "kannte", "könnte"], "können в Präteritum → konnte."),
        ("Wir ___ früher in einem kleinen Dorf.", "lebten", ["leben", "lebte", "gelebt"], "leben (слабый) → lebten."),
        ("Es ___ damals eine große Veränderung.", "gab", ["gibt", "gegeben", "gäbe"], "es gibt → es gab."),
        ("Ich ___ gestern nichts von dem Termin.", "wusste", ["weiß", "wisse", "gewusst"], "wissen → wusste."),
        ("Sie ___ mir sofort einen guten Rat.", "gab", ["gibt", "gebe", "gäbe"], "geben → gab."),
        ("Wir ___ lange auf den Nachtbus.", "warteten", ["warten", "wartete", "gewartet"], "warten → warteten."),
        ("Er ___ um acht ins Büro.", "kam", ["kommt", "kommen", "käme"], "kommen → kam."),
        # 10 fill-blank
        ("Gestern ___ (sein, ich) beim Zahnarzt.", "war", [], "sein → ich war."),
        ("Wir ___ (haben) leider kein Bargeld dabei.", "hatten", [], "haben → wir hatten."),
        ("Du ___ (dürfen) als Kind nicht spät fernsehen.", "durftest", [], "dürfen → du durftest."),
        ("Ich ___ (wollen) dich gestern besuchen.", "wollte", [], "wollen → ich wollte."),
        ("Er ___ (sollen) den Bericht bis Mittag senden.", "sollte", [], "sollen → er sollte."),
        ("Sie ___ (gehen) schnell zur Haltestelle.", "ging", [], "gehen → sie ging."),
        ("Ich ___ (sehen) deinen Bruder im Park.", "sah", [], "sehen → ich sah."),
        ("Wir ___ (finden) die Wohnung sofort.", "fanden", [], "finden → wir fanden."),
        ("Der Film ___ (beginnen) genau um neun.", "begann", [], "beginnen → begann."),
        ("Ich ___ (nehmen) den schnellen Zug.", "nahm", [], "nehmen → ich nahm."),
    ]
    for i, (sent, ans, dist, expl) in enumerate(prat_items):
        if i < 10:
            opts = dist + [ans]
            rng.shuffle(opts)
            q.append(make_mc(
                next_id(), "DE", _de_tracks("A2+"), "A2+", "Tenses · Präteritum",
                "Выберите форму Präteritum:", sent, opts, ans,
                "Модальные глаголы в Präteritum теряют умлаут.", expl,
            ))
        else:
            q.append(make_fill(
                next_id(), "DE", _de_tracks("A2+"), "A2+", "Tenses · Präteritum",
                "Поставьте глагол в Präteritum:", sent, ans,
                "Вспомните основу сильного или слабого глагола.", expl,
            ))

    # 2d. Komparativ/Superlativ & Adjektivdeklination (20: 10 MC + 10 fill)
    adj_items = [
        ("Berlin ist ___ als Potsdam.", "größer", ["großer", "am größten", "groß"], "groß → größer (с умлаутом)."),
        ("Ich trinke ___ Tee als Kaffee.", "lieber", ["mehr gern", "am liebsten", "gern"], "gern → lieber."),
        ("Das ist ___ Tag meines Lebens.", "der schönste", ["am schönsten", "schöner", "der schöner"], "Superlativ с артиклем: der schönste."),
        ("Im Winter sind die Tage ___ als im Sommer.", "kürzer", ["kurzer", "am kürzesten", "kurz"], "kurz → kürzer."),
        ("Welches Restaurant ist ___?", "am besten", ["besser", "der gute", "gutest"], "gut → besser → am besten."),
        ("Er kauft einen ___ Laptop.", "neuen", ["neuer", "neues", "neue"], "einen (Akk. m) → -en."),
        ("Wir trinken eine ___ Limo.", "kalte", ["kalter", "kaltes", "kalten"], "eine (Akk. f) → -e."),
        ("Das ist ein ___ Problem.", "altes", ["alter", "alte", "alten"], "ein (Nom. n) → -es."),
        ("Der ___ Mann trägt einen Hut.", "nette", ["netter", "netten", "nettes"], "der (Nom. m) → -e."),
        ("Sie wohnt mit ___ Freunden zusammen.", "alten", ["alte", "alter", "altes"], "Dat. Plural → -en."),
        # 10 fill-blank
        ("Mein Fahrrad ist ___ (schnell) als deins.", "schneller", [], "schnell → schneller."),
        ("Dieses Buch ist ___ (gut) als das alte.", "besser", [], "gut → besser."),
        ("Der Mount Everest ist ___ (hoch, Superl. mit am).", "am höchsten", [], "hoch → höher → am höchsten."),
        ("Das Wetter wird jeden Tag ___ (warm).", "wärmer", [], "warm → wärmer."),
        ("Ich kaufe ___ (frisch) Brot. (Akk. n, без арт.)", "frisches", [], "Без артикля (Akk. n) → -es."),
        ("Die ___ (blau) Bluse gefällt mir sehr.", "blaue", [], "die (Nom. f) → -e."),
        ("Mit dem ___ (neu) Zug fahren wir schneller.", "neuen", [], "dem (Dat. m) → -en."),
        ("Hier gibt es ___ (gut) Kaffee. (Akk. m, без арт.)", "guten", [], "Без артикля (Akk. m) → -en."),
        ("In der ___ (groß) Stadt ist viel los.", "großen", [], "der (Dat. f) → -en."),
        ("Das sind ___ (interessant) Ideen. (Nom. Pl., без арт.)", "interessante", [], "Без артикля (Pl.) → -e."),
    ]
    for i, (sent, ans, dist, expl) in enumerate(adj_items):
        if i < 10:
            opts = dist + [ans]
            rng.shuffle(opts)
            q.append(make_mc(
                next_id(), "DE", _de_tracks("A2+"), "A2+", "Grammar · Adjektive",
                "Выберите правильную форму прилагательного:", sent, opts, ans,
                "Проверьте степень сравнения или окончание после артикля.", expl,
            ))
        else:
            q.append(make_fill(
                next_id(), "DE", _de_tracks("A2+"), "A2+", "Grammar · Adjektive",
                "Впишите прилагательное в нужной форме:", sent, ans,
                "Учитывайте умлаут, род и падеж.", expl,
            ))

    # 2e. Translation A2+ (10 MC)
    a2p_tr = [
        ("Я чищу зубы каждое утро.", "Ich putze mir jeden Morgen die Zähne.", ["Ich putze mich jeden Morgen die Zähne.", "Ich putze die Zähne mich.", "Ich putzen mir die Zähne."]),
        ("Поторопись, пожалуйста!", "Beeil dich bitte!", ["Beeil dir bitte!", "Beeil sich bitte!", "Dich beeil bitte!"]),
        ("Через три дня я улетаю.", "In drei Tagen fliege ich ab.", ["Vor drei Tagen fliege ich ab.", "Seit drei Tagen fliege ich ab.", "In drei Tagen ich fliege ab."]),
        ("Два месяца назад я переехал.", "Vor zwei Monaten bin ich umgezogen.", ["In zwei Monaten bin ich umgezogen.", "Seit zwei Monaten bin ich umgezogen.", "Vor zwei Monaten habe ich umgezogen."]),
        ("Я лучше пью чай, чем кофе.", "Ich trinke lieber Tee als Kaffee.", ["Ich trinke lieber Tee wie Kaffee.", "Ich trinke mehr gern Tee als Kaffee.", "Ich trinke am liebsten Tee als Kaffee."]),
        ("Вчера мне пришлось долго работать.", "Gestern musste ich lange arbeiten.", ["Gestern muss ich lange arbeiten.", "Gestern müsste ich lange arbeiten.", "Gestern ich musste lange arbeiten."]),
        ("Книга лежит на столе.", "Das Buch liegt auf dem Tisch.", ["Das Buch liegt auf den Tisch.", "Das Buch legt auf dem Tisch.", "Das Buch liegt an den Tisch."]),
        ("Я ставлю лампу рядом с кроватью.", "Ich stelle die Lampe neben das Bett.", ["Ich stelle die Lampe neben dem Bett.", "Ich stehe die Lampe neben das Bett.", "Ich stelle die Lampe über dem Bett."]),
        ("Это мой самый любимый фильм.", "Das ist mein Lieblingsfilm.", ["Das ist mein lieber Film.", "Das ist meine Lieblingsfilm.", "Das ist mich Lieblingsfilm."]),
        ("Мы хорошо отдохнули на море.", "Wir haben uns gut am Meer erholt.", ["Wir haben euch gut am Meer erholt.", "Wir haben sich gut am Meer erholt.", "Wir sind uns gut am Meer erholt."]),
    ]
    for ru, ans, dist in a2p_tr:
        opts = dist + [ans]
        rng.shuffle(opts)
        q.append(make_tr(
            next_id(), "DE", _de_tracks("A2+"), "A2+", "Translation",
            "Выберите правильный перевод (RU → DE, A2+):", ru, ans,
            "Следите за Akk/Dat у возвратных глаголов и предлогов.", f"Верно: {ans}", options=opts,
        ))

    # 2f. Word Order A2+ (10)
    a2p_orders = [
        (["Ich", "freue", "mich", "sehr", "auf", "den", "Sommer."], "Ich freue mich sehr auf den Sommer.", "sich freuen auf + Akk."),
        (["Er", "wäscht", "sich", "jeden", "Morgen", "die", "Haare."], "Er wäscht sich jeden Morgen die Haare.", "Возвратное местоимение сразу после глагола."),
        (["Wir", "haben", "uns", "gestern", "im", "Park", "getroffen."], "Wir haben uns gestern im Park getroffen.", "Perfekt с возвратным глаголом."),
        (["Vor", "einem", "Jahr", "bin", "ich", "nach", "Berlin", "gezogen."], "Vor einem Jahr bin ich nach Berlin gezogen.", "vor einem Jahr + инверсия."),
        (["Das", "Auto", "steht", "hinter", "dem", "großen", "Haus."], "Das Auto steht hinter dem großen Haus.", "Wo? → hinter dem großen Haus."),
        (["Ich", "lege", "mein", "Buch", "auf", "den", "Schreibtisch."], "Ich lege mein Buch auf den Schreibtisch.", "Wohin? → auf den Schreibtisch."),
        (["Früher", "konnte", "er", "noch", "besser", "Klavier", "spielen."], "Früher konnte er noch besser Klavier spielen.", "Präteritum модального глагола."),
        (["Sie", "zieht", "sich", "einen", "neuen", "Mantel", "an."], "Sie zieht sich einen neuen Mantel an.", "sich anziehen → ... an."),
        (["Dieses", "Hotel", "ist", "viel", "ruhiger", "als", "das", "andere."], "Dieses Hotel ist viel ruhiger als das andere.", "Сравнение с als."),
        (["Wir", "müssen", "uns", "heute", "leider", "schnell", "beeilen."], "Wir müssen uns heute leider schnell beeilen.", "Modalverb + sich + Infinitiv."),
    ]
    for tokens, correct, expl in a2p_orders:
        q.append(make_order(
            next_id(), "DE", _de_tracks("A2+"), "A2+", "Syntax · Word Order",
            "Соберите предложение уровня A2+:", tokens, correct,
            "Учитывайте место возвратного местоимения и приставки.", expl, rng,
        ))

    # ------------------------------------------------------------------
    # 3. B1+ (120 tasks)
    # ------------------------------------------------------------------
    # 3a. Infinitiv mit zu (25: 13 MC + 12 fill)
    inf_zu = [
        ("Ich habe vor, nächstes Jahr nach Japan ___.", "zu fliegen", ["fliegen", "um fliegen", "für fliegen"], "vorhaben + zu + Infinitiv."),
        ("Er lernt fleißig, ___ die Prüfung zu bestehen.", "um", ["ohne", "statt", "weil"], "um ... zu — цель (чтобы)."),
        ("Sie ging hinaus, ___ Tschüss zu sagen.", "ohne", ["um", "statt", "dass"], "ohne ... zu — без того чтобы."),
        ("___ zu lernen, schaut er Serien.", "Statt", ["Um", "Ohne", "Weil"], "statt ... zu — вместо того чтобы."),
        ("Vergiss bitte nicht, mich morgen ___.", "anzurufen", ["zu anrufen", "anrufen", "zu angerufen"], "Отделяемый глагол: an-zu-rufen."),
        ("Es ist wichtig, pünktlich ___.", "zu erscheinen", ["erscheinen", "zu erschien", "erscheinen zu"], "unpersönlicher Ausdruck + zu + Inf."),
        ("Wir versuchen, früher ___.", "aufzustehen", ["zu aufstehen", "aufstehen", "aufgestanden"], "Отделяемый глагол: auf-zu-stehen."),
        ("Er hat keine Lust, heute ___.", "einzukaufen", ["zu einkaufen", "einkaufen", "zu kaufen ein"], "ein-zu-kaufen."),
        ("Du brauchst das Formular nicht ___.", "auszufüllen", ["zu ausfüllen", "ausfüllen", "ausgefüllt"], "nicht brauchen + zu + Inf."),
        ("Es lohnt sich, diese Stadt ___.", "zu besichtigen", ["besichtigen", "besichtigen zu", "zu besichtigt"], "es lohnt sich + zu + Inf."),
        ("Ich rate dir, das Angebot ___.", "anzunehmen", ["zu annehmen", "annehmen", "angenommen"], "an-zu-nehmen."),
        ("Sie fängt an, den Text ___.", "zu übersetzen", ["überzusetzen", "übersetzen", "zu übergesetzt"], "über- (неотделяемая в знач. переводить) → zu übersetzen."),
        ("Ich habe beschlossen, weniger Kaffee ___.", "zu trinken", ["trinken", "um trinken", "für trinken"], "beschließen + zu + Inf."),
        # 12 fill-blank
        ("Ich hoffe, bald eine Antwort ___ bekommen.", "zu", [], "hoffen + zu + Inf."),
        ("Er spart Geld, ___ sich ein Rad zu kaufen.", "um", [], "um ... zu (цель)."),
        ("Sie antwortete, ___ nachzudenken.", "ohne", [], "ohne ... zu."),
        ("Er fuhr Bus, ___ das Auto zu nehmen.", "statt", [], "statt ... zu.", ["anstatt"]),
        ("Bitte denk daran, die Tür ___ (abschließen, с zu).", "abzuschließen", [], "ab-zu-schließen."),
        ("Es ist schön, dich wieder ___ (sehen, с zu).", "zu sehen", [], "zu sehen."),
        ("Wir planen, im Juni ___ (umziehen, с zu).", "umzuziehen", [], "um-zu-ziehen."),
        ("Ich habe Angst, den Zug ___ (verpassen, с zu).", "zu verpassen", [], "Неотделяемая ver- → zu verpassen."),
        ("Er vergaß, die E-Mail ___ (abschicken, с zu).", "abzuschicken", [], "ab-zu-schicken."),
        ("Sie scheint heute sehr müde ___ (sein, с zu).", "zu sein", [], "scheinen + zu sein."),
        ("Er hilft ihr, die Koffer ___ (einpacken, с zu).", "einzupacken", [], "ein-zu-packen."),
        ("Wir haben begonnen, die Daten ___ (analysieren, с zu).", "zu analysieren", [], "zu analysieren."),
    ]
    for i, (sent, ans, dist, expl, *rest) in enumerate(inf_zu):
        if i < 13:
            opts = dist + [ans]
            rng.shuffle(opts)
            q.append(make_mc(
                next_id(), "DE", _de_tracks("B1+"), "B1+", "Syntax · Infinitiv mit zu",
                "Выберите правильную инфинитивную конструкцию:", sent, opts, ans,
                "У отделяемых приставок «zu» встаёт внутрь.", expl,
            ))
        else:
            acc = rest[0] if rest else None
            q.append(make_fill(
                next_id(), "DE", _de_tracks("B1+"), "B1+", "Syntax · Infinitiv mit zu",
                "Дополните конструкцию с «zu»:", sent, ans,
                "Проверьте um/ohne/statt или положение zu.", expl, accepted=acc,
            ))

    # 3b. Relativsätze mit Präposition / Genitiv (25: 15 MC + 10 fill)
    rel_b1p = [
        ("Das ist die Firma, für ___ ich mich beworben habe.", "die", ["der", "den", "deren"], "bewerben für + Akk. f → die."),
        ("Der Kollege, mit ___ ich arbeite, kommt aus Graz.", "dem", ["den", "der", "dessen"], "mit + Dat. m → dem."),
        ("Die Stadt, in ___ wir wohnen, ist sehr grün.", "der", ["die", "dem", "deren"], "in + Dat. f (Wo?) → der."),
        ("Das Thema, über ___ wir diskutieren, ist komplex.", "das", ["dem", "der", "dessen"], "über + Akk. n → das."),
        ("Die Leute, von ___ ich sprach, sind da.", "denen", ["die", "deren", "dem"], "von + Dat. Pl. → denen."),
        ("Das ist das Café, in ___ wir uns oft treffen.", "dem", ["das", "der", "den"], "in + Dat. n (Wo?) → dem."),
        ("Der Autor, ___ Roman berühmt wurde, lebt in Basel.", "dessen", ["deren", "dem", "den"], "Gen. m → dessen."),
        ("Die Firma, ___ Produkte exportiert werden, wächst.", "deren", ["dessen", "der", "die"], "Gen. f → deren."),
        ("Die Eltern, ___ Kinder hier lernen, sind zufrieden.", "deren", ["dessen", "denen", "die"], "Gen. Pl. → deren."),
        ("Das ist etwas, ___ ich mich nicht erinnern kann.", "woran", ["daran", "an das", "wo"], "После etwas/alles/nichts → wo(r) + Präp.: woran."),
        ("Er hat gewonnen, ___ mich sehr freut.", "was", ["das", "welches", "worüber"], "Относится ко всему предложению → was."),
        ("Alles, ___ du sagst, klingt logisch.", "was", ["das", "die", "welche"], "После alles → was."),
        ("Die Straße, durch ___ wir fuhren, war eng.", "die", ["der", "den", "dem"], "durch + Akk. f → die."),
        ("Der Freund, an ___ ich oft denke, wohnt in Rom.", "den", ["dem", "der", "dessen"], "denken an + Akk. m → den."),
        ("Das Projekt, an ___ wir arbeiten, endet bald.", "dem", ["den", "das", "dessen"], "arbeiten an + Dat. n → dem."),
        # 10 fill-blank
        ("Die Prüfung, auf ___ ich mich vorbereite, ist schwer.", "die", [], "sich vorbereiten auf + Akk. f → die."),
        ("Der Platz, an ___ wir warten, ist laut.", "dem", [], "an + Dat. m (Wo?) → dem."),
        ("Das Problem, über ___ er sprach, ist gelöst.", "das", [], "über + Akk. n → das."),
        ("Die Kunden, mit ___ sie telefoniert, sind nett.", "denen", [], "mit + Dat. Pl. → denen."),
        ("Der Kollege, ___ Idee gewann, lächelt.", "dessen", [], "Gen. m → dessen."),
        ("Die Frau, ___ Tasche fehlt, sucht Hilfe.", "deren", [], "Gen. f → deren."),
        ("Es gibt nichts, ___ ich bedauere.", "was", [], "После nichts → was."),
        ("Das ist genau das, ___ ich gesucht habe.", "worauf", [], "suchen/warten (здесь правильнее: «wonach», фикс ниже)."),
        ("Das Werkzeug, mit ___ er repariert, ist neu.", "dem", [], "mit + Dat. n → dem."),
        ("Die Kurse, für ___ wir zahlen, sind gut.", "die", [], "für + Akk. Pl. → die."),
    ]
    rel_b1p[22] = ("Genau das ist es, ___ ich mich geärgert habe.", "worüber", [], "sich ärgern über → worüber.")
    for i, (sent, ans, dist, expl) in enumerate(rel_b1p):
        if i < 15:
            opts = dist + [ans]
            rng.shuffle(opts)
            q.append(make_mc(
                next_id(), "DE", _de_tracks("B1+"), "B1+", "Syntax · Relativsätze",
                "Выберите правильное относительное местоимение:", sent, opts, ans,
                "Падеж задает глагол или предлог внутри Relativsatz.", expl,
            ))
        else:
            q.append(make_fill(
                next_id(), "DE", _de_tracks("B1+"), "B1+", "Syntax · Relativsätze",
                "Впишите относительное местоимение (или wo-/was):", sent, ans,
                "Помните про dessen / deren / denen / was.", expl,
            ))

    # 3c. Passiv, lassen & sein + zu (20: 12 MC + 8 fill)
    pass_b1p = [
        ("Das Auto muss heute noch repariert ___.", "werden", ["worden", "sein", "wurde"], "Passiv с модальным: Partizip II + werden."),
        ("Hier ___ nicht fotografiert werden.", "darf", ["muss", "wird", "ist"], "Запрет в пассиве: darf ... werden."),
        ("Ich lasse mir morgen die Haare ___.", "schneiden", ["geschnitten", "zu schneiden", "schneidet"], "lassen + Infinitiv (без zu)."),
        ("Dieses Problem lässt sich leicht ___.", "lösen", ["gelöst", "zu lösen", "löst"], "sich lassen + Infinitiv (можно легко решить)."),
        ("Die Aufgabe ist bis morgen ___.", "zu erledigen", ["erledigen", "erledigt werden", "erledigend"], "sein + zu + Infinitiv (должна быть выполнена)."),
        ("Vor der Fahrt wurden alle Daten ___.", "gesichert", ["sichern", "gesichert worden", "sicher"], "Passiv Präteritum: wurden + Partizip II."),
        ("Die Straße war gestern komplett ___.", "gesperrt", ["sperren", "gesperrt werden", "sperrte"], "Zustandspassiv (состояние): war + Partizip II."),
        ("Die E-Mail ___ bereits verschickt worden.", "ist", ["hat", "wird", "wurde"], "Perfekt Passiv: ist + Partizip II + worden."),
        ("Diese Frage kann schnell beantwortet ___.", "werden", ["sein", "worden", "wurde"], "Модальный + Partizip II + werden."),
        ("Der Fehler ___ beim Test entdeckt.", "wurde", ["ward", "hat", "ist geworden"], "Passiv Präteritum: wurde + entdeckt."),
        ("Lass den Hund bitte draußen ___.", "warten", ["gewartet", "zu warten", "wartet"], "lassen + Infinitiv."),
        ("Im Büro ___ abends die Lichter ausgeschaltet.", "werden", ["wird", "sind", "haben"], "Passiv Präsens Pl.: werden."),
        # 8 fill-blank
        ("Der Vertrag konnte gestern nicht unterschrieben ___.", "werden", [], "können + Partizip II + werden."),
        ("Das Fenster ist gestern geöffnet ___ (Perf. Passiv).", "worden", [], "Краткая форма worden (без ge-)."),
        ("Das lässt sich kaum ___ (verstehen, Inf.).", "verstehen", [], "sich lassen + Infinitiv."),
        ("Die Regeln sind genau ___ (beachten, с zu).", "zu beachten", [], "sein + zu + Inf."),
        ("Ich lasse mein Fahrrad ___ (reparieren, Inf.).", "reparieren", [], "lassen + Infinitiv."),
        ("Die Rechnung ___ gestern bezahlt (Prät. Passiv).", "wurde", [], "Passiv Präteritum ед.ч. → wurde."),
        ("Das Buch ___ ins Deutsche übersetzt (Präs. Passiv).", "wird", [], "Passiv Präsens ед.ч. → wird."),
        ("Die Tür ___ abgeschlossen (Zustandspassiv Präs.).", "ist", [], "Состояние → ist + abgeschlossen."),
    ]
    for i, (sent, ans, dist, expl) in enumerate(pass_b1p):
        if i < 12:
            opts = dist + [ans]
            rng.shuffle(opts)
            q.append(make_mc(
                next_id(), "DE", _de_tracks("B1+"), "B1+", "Grammar · Passiv",
                "Выберите верную форму пассива или конструкции с lassen:", sent, opts, ans,
                "Различайте Vorgangspassiv (werden), Zustandspassiv (sein) и lassen.", expl,
            ))
        else:
            q.append(make_fill(
                next_id(), "DE", _de_tracks("B1+"), "B1+", "Grammar · Passiv",
                "Впишите недостающую форму:", sent, ans,
                "После модальных всегда ставьте werden; в Perfekt — worden.", expl,
            ))

    # 3d. Error Correction B1+ (15)
    b1p_err = [
        ("Er vergaß, die Rechnung zu bezahlen und mich zu anrufen.", "anzurufen", ["mich anzurufen"], "У отделяемых глаголов zu стоит внутри: anzurufen."),
        ("Das sind die Freunde, mit die ich studiert habe.", "denen", ["mit denen"], "После mit нужен Dativ Plural → denen."),
        ("Der Antrag muss bis Montag eingereicht worden.", "werden", [], "После модального глагола нужен инфинитив werden."),
        ("Sie fährt Rad, um fit zu bleibt.", "bleiben", ["zu bleiben"], "После um ... zu всегда инфинитив (bleiben)."),
        ("Er hat mich gebeten, ohne zu klopfen nicht reinzukommen — не: Er ging weg, ohne mich zu begrüßt.", "begrüßen", ["zu begrüßen"], "После ohne ... zu нужен инфинитив."),
        ("Alles, das er sagte, war wahr.", "was", [], "После alles всегда используется was, не das."),
        ("Die Autorin, dessen Buch wir lasen, kommt morgen.", "deren", [], "Автор женского рода (die Autorin) → deren."),
        ("Das Haus wurde von einem Architekt aus Wien gebaut.", "Architekten", [], "N-Deklination: von einem Architekten."),
        ("Ich lasse meinen Wagen morgen zu reparieren.", "reparieren", [], "После lassen инфинитив без zu."),
        ("Das Zimmer ist sehr sauber geputzt geworden.", "worden", [], "Perfekt Passiv требует worden."),
        ("Statt zu arbeitest, surfst du im Internet.", "arbeiten", ["zu arbeiten"], "После statt ... zu нужен инфинитив."),
        ("Er träumt von die Ferien am See.", "den", ["den Ferien"], "von + Dat. Plural → den Ferien."),
        ("Ich habe nicht gebraucht zu zahlen.", "müssen", ["brauche nicht zu zahlen"], "В Perfekt с zu: habe nicht zu zahlen brauchen (а проще: заменим на четкий кейс ниже)."),
        ("Der Mann, den ich das Geld lieh, ist weg.", "dem", [], "leihen кому? Dativ m → dem."),
        ("Es lohnt sich, dieses Buch zu gelesen.", "lesen", ["zu lesen"], "После zu нужен инфинитив (lesen)."),
    ]
    b1p_err[4] = ("Er ging weg, ohne mich zu begrüßt.", "begrüßen", ["zu begrüßen"], "После ohne ... zu всегда ставится инфинитив (begrüßen).")
    b1p_err[12] = ("Die Brücke, über dem wir gingen, war alt.", "die", [], "über + Akk. f (направление движения) → die.")
    for sent, ans, acc, expl in b1p_err:
        q.append(make_err(
            next_id(), "DE", _de_tracks("B1+"), "B1+", "Grammar · Error Correction",
            "Исправьте ошибку уровня B1+ (впишите верное слово/форму):", sent, ans, acc,
            "Проверьте Relativpronomen, zu-Infinitiv или Passiv.", expl,
        ))

    # 3e. Translation B1+ (20: 10 MC + 10 written)
    b1p_tr_mc = [
        ("Вместо того чтобы ждать, мы пошли пешком.", "Statt zu warten, gingen wir zu Fuß.", ["Ohne zu warten, gingen wir zu Fuß.", "Um zu warten, gingen wir zu Fuß.", "Statt warten, wir gingen zu Fuß."]),
        ("Он ушёл, не сказав ни слова.", "Er ging weg, ohne ein Wort zu sagen.", ["Er ging weg, statt ein Wort zu sagen.", "Er ging weg, ohne zu ein Wort sagen.", "Er ging weg, um kein Wort sagen."]),
        ("Я учу немецкий, чтобы найти работу.", "Ich lerne Deutsch, um einen Job zu finden.", ["Ich lerne Deutsch, für einen Job finden.", "Ich lerne Deutsch, um finden einen Job.", "Ich lerne Deutsch, damit einen Job zu finden."]),
        ("Это проблема, которую можно легко решить.", "Das ist ein Problem, das sich leicht lösen lässt.", ["Das ist ein Problem, der sich leicht lösen lässt.", "Das ist ein Problem, das sich leicht zu lösen lässt.", "Das ist ein Problem, was sich leicht lösen lässt."]),
        ("Город, в котором я вырос.", "Die Stadt, in der ich aufgewachsen bin.", ["Die Stadt, in die ich aufgewachsen bin.", "Die Stadt, wo ich bin aufgewachsen.", "Die Stadt, der ich aufgewachsen bin."]),
        ("Коллега, чью идею приняли.", "Der Kollege, dessen Idee angenommen wurde.", ["Der Kollege, deren Idee angenommen wurde.", "Der Kollege, dem Idee angenommen wurde.", "Der Kollege, den Idee angenommen wurde."]),
        ("Эту задачу нужно выполнить до завтра.", "Diese Aufgabe ist bis morgen zu erledigen.", ["Diese Aufgabe ist bis morgen erledigen.", "Diese Aufgabe hat bis morgen zu erledigt.", "Diese Aufgabe wird bis morgen erledigen."]),
        ("Всё, что тебе нужно.", "Alles, was du brauchst.", ["Alles, das du brauchst.", "Alles, welche du brauchst.", "Alles, den du brauchst."]),
        ("Я забыл тебе перезвонить.", "Ich habe vergessen, dich zurückzurufen.", ["Ich habe vergessen, dich zu zurückrufen.", "Ich habe vergessen, dir zurückrufen.", "Ich bin vergessen, dich zurückzurufen."]),
        ("Книга была переведена в прошлом году.", "Das Buch wurde letztes Jahr übersetzt.", ["Das Buch wird letztes Jahr übersetzt.", "Das Buch hat letztes Jahr übersetzt.", "Das Buch war letztes Jahr übersetzen."]),
    ]
    for ru, ans, dist in b1p_tr_mc:
        opts = dist + [ans]
        rng.shuffle(opts)
        q.append(make_tr(
            next_id(), "DE", _de_tracks("B1+"), "B1+", "Translation",
            "Выберите точный перевод (RU → DE, B1+):", ru, ans,
            "Проверьте inf. с zu, Relativsatz или Passiv.", f"Верно: {ans}", options=opts,
        ))

    b1p_tr_w = [
        ("чтобы (для inf. с zu, 1 слово)", "um", [], "um ... zu."),
        ("вместо того чтобы (1 слово)", "statt", ["anstatt"], "statt ... zu."),
        ("не делая (без того чтобы, 1 слово)", "ohne", [], "ohne ... zu."),
        ("перезвонить (с zu внутри)", "zurückzurufen", [], "zurück-zu-rufen."),
        ("прибраться (с zu внутри)", "aufzuräumen", [], "auf-zu-räumen."),
        ("подготовить (с zu внутри)", "vorzubereiten", [], "vor-zu-bereiten."),
        ("покупка продуктов (инф. с zu)", "einzukaufen", [], "ein-zu-kaufen."),
        ("чья (Relativpronomen f/Pl.)", "deren", [], "deren."),
        ("чей (Relativpronomen m/n)", "dessen", [], "dessen."),
        ("с которыми (2 слова, Dat. Pl.)", "mit denen", [], "mit denen."),
    ]
    for ru, ans, acc, expl in b1p_tr_w:
        q.append(make_tr(
            next_id(), "DE", _de_tracks("B1+"), "B1+", "Translation",
            "Переведите конструкцию (B1+):", ru, ans,
            "Учитывайте место zu и падеж.", expl, accepted=acc or None,
        ))

    # 3f. Word Order B1+ (15)
    b1p_orders = [
        (["Ich", "habe", "keine", "Zeit,", "dich", "heute", "anzurufen."], "Ich habe keine Zeit, dich heute anzurufen.", "zu внутри отделяемого глагола."),
        (["Er", "geht", "früh,", "um", "den", "Zug", "zu", "erreichen."], "Er geht früh, um den Zug zu erreichen.", "um ... zu в конце."),
        (["Ohne", "lange", "zu", "warten,", "stieg", "sie", "ein."], "Ohne lange zu warten, stieg sie ein.", "ohne ... zu + инверсия."),
        (["Statt", "zu", "meckern,", "sollten", "wir", "eine", "Lösung", "suchen."], "Statt zu meckern, sollten wir eine Lösung suchen.", "statt ... zu в начале."),
        (["Die", "Leute,", "mit", "denen", "er", "arbeitet,", "sind", "nett."], "Die Leute, mit denen er arbeitet, sind nett.", "Relativsatz внутри главного."),
        (["Das", "Auto,", "dessen", "Motor", "kaputt", "war,", "steht", "hier."], "Das Auto, dessen Motor kaputt war, steht hier.", "Genitiv-Relativsatz."),
        (["Der", "Text", "muss", "bis", "morgen", "fertig", "geschrieben", "werden."], "Der Text muss bis morgen fertig geschrieben werden.", "Passiv mit Modalverb."),
        (["Dieses", "Problem", "lässt", "sich", "in", "Ruhe", "lösen."], "Dieses Problem lässt sich in Ruhe lösen.", "sich lassen + Infinitiv."),
        (["Alles,", "was", "wir", "planen,", "braucht", "klare", "Fristen."], "Alles, was wir planen, braucht klare Fristen.", "Relativsatz с was."),
        (["Sie", "hat", "versprochen,", "die", "E-Mail", "sofort", "abzuschicken."], "Sie hat versprochen, die E-Mail sofort abzuschicken.", "ab-zu-schicken."),
        (["Die", "Regeln", "sind", "von", "allen", "Gästen", "zu", "beachten."], "Die Regeln sind von allen Gästen zu beachten.", "sein + zu + Inf."),
        (["Er", "lässt", "seinen", "Laptop", "beim", "Spezialisten", "prüfen."], "Er lässt seinen Laptop beim Spezialisten prüfen.", "lassen + Inf."),
        (["Wir", "freuen", "uns,", "euch", "bald", "wieder", "zu", "sehen."], "Wir freuen uns, euch bald wieder zu sehen.", "zu sehen в конце."),
        (["Das", "ist", "die", "Firma,", "bei", "der", "ich", "arbeite."], "Das ist die Firma, bei der ich arbeite.", "bei + Dat. f."),
        (["Die", "Aufgabe", "ist", "schon", "gestern", "erledigt", "worden."], "Die Aufgabe ist schon gestern erledigt worden.", "Perfekt Passiv."),
    ]
    for tokens, correct, expl in b1p_orders:
        q.append(make_order(
            next_id(), "DE", _de_tracks("B1+"), "B1+", "Syntax · Word Order",
            "Соберите предложение уровня B1+:", tokens, correct,
            "Следите за рамочной конструкцией и запятыми.", expl, rng,
        ))

    # ------------------------------------------------------------------
    # 4. B2 & B2+ (120 tasks: 60 B2 + 60 B2+)
    # ------------------------------------------------------------------
    # 4a. Genitivpräpositionen & Nominalisierung (24: 12 MC + 12 fill)
    gen_preps = [
        ("___ des starken Regens fand das Konzert statt.", "Trotz", ["Wegen", "Aufgrund", "Infolge"], "B2", "trotz + Genitiv (вопреки)."),
        ("___ einer technischen Störung hatte der Zug Verspätung.", "Aufgrund", ["Trotz", "Anlässlich", "Laut"], "B2+", "aufgrund + Genitiv (вследствие)."),
        ("___ der langen Pause konzentrieren sich alle besser.", "Dank", ["Trotz", "Mangels", "Ungeachtet"], "B2", "dank + Genitiv/Dativ (благодаря)."),
        ("___ finanzieller Mittel wurde das Projekt gestoppt.", "Mangels", ["Trotz", "Während", "Anlässlich"], "B2+", "mangels + Genitiv (из-за нехватки)."),
        ("___ des Jubiläums gibt es einen Empfang.", "Anlässlich", ["Infolge", "Trotz", "Ungeachtet"], "B2+", "anlässlich + Genitiv (по случаю)."),
        ("___ der hohen Inflation sank die Kaufkraft.", "Infolge", ["Trotz", "Dank", "Statt"], "B2+", "infolge + Genitiv (в результате)."),
        ("___ aller Warnungen investierte er in die Aktie.", "Ungeachtet", ["Dank", "Aufgrund", "Infolge"], "B2+", "ungeachtet + Genitiv (несмотря на)."),
        ("___ der Sitzung dürfen keine Fotos gemacht werden.", "Während", ["Trotz", "Wegen", "Dank"], "B2", "während + Genitiv (во время)."),
        ("___ eines Taxis nahm er die S-Bahn.", "Statt", ["Trotz", "Wegen", "Während"], "B2", "statt + Genitiv (вместо)."),
        ("___ unseres Vertrages gilt eine Frist von vier Wochen.", "Innerhalb", ["Außerhalb", "Trotz", "Dank"], "B2", "innerhalb + Genitiv (в течение/внутри)."),
        ("Diese Dienstleistung liegt ___ unseres Budgets.", "außerhalb", ["innerhalb", "trotz", "infolge"], "B2", "außerhalb + Genitiv (вне)."),
        ("___ einer neuen Studie sinkt der Fleischkonsum.", "Laut", ["Trotz", "Mangels", "Wegen"], "B2", "laut + Dat./Gen. (согласно)."),
        # 12 fill-blank (Genitiv articles)
        ("Trotz ___ (der) Staus kamen wir rechtzeitig an.", "des", [], "B2", "Genitiv m → des."),
        ("Aufgrund ___ (die) neuen Gesetzeslage ändert sich viel.", "der", [], "B2+", "Genitiv f → der."),
        ("Wegen ___ (ein) Fehlers wurde der Vorgang gestoppt.", "eines", [], "B2", "Genitiv m → eines."),
        ("Während ___ (das) Sommers reisen viele ans Meer.", "des", [], "B2", "Genitiv n → des."),
        ("Infolge ___ (die) Streiks fielen Flüge aus.", "des", [], "B2+", "der Streik → Gen. des Streiks."),
        ("Anlässlich ___ (seine) Geburtstags lud er alle ein.", "seines", [], "B2+", "Genitiv m → seines."),
        ("Statt ___ (eine) teuren Hotels buchten wir ein Hostel.", "eines", [], "B2", "das Hotel → Gen. eines."),
        ("Trotz ___ (die) großen Kosten lohnte sich der Umbau.", "der", [], "B2", "Genitiv Pl. → der."),
        ("Wegen ___ (mein) Umzugs war ich offline.", "meines", [], "B2", "der Umzug → meines."),
        ("Ungeachtet ___ (die) Kritik hält sie an dem Plan fest.", "der", [], "B2+", "Genitiv f → der."),
        ("Innerhalb ___ (ein) Monats erhalten Sie Bescheid.", "eines", [], "B2", "der Monat → eines."),
        ("Während ___ (die) Verhandlungen blieb es sachlich.", "der", [], "B2+", "Genitiv Pl. → der."),
    ]
    for i, (sent, ans, dist, lvl, expl) in enumerate(gen_preps):
        if i < 12:
            opts = dist + [ans]
            rng.shuffle(opts)
            q.append(make_mc(
                next_id(), "DE", _de_tracks(lvl), lvl, "Grammar · Nominalisierung",
                "Выберите правильный предлог (Genitiv):", sent, opts, ans,
                "Определите логику связи (причина, уступка, время, повод).", expl,
            ))
        else:
            q.append(make_fill(
                next_id(), "DE", _de_tracks(lvl), lvl, "Grammar · Nominalisierung",
                "Впишите форму артикля/местоимения в Genitiv:", sent, ans,
                "Внимание на род и число существительного.", expl,
            ))

    # 4b. Zweiteilige Konnektoren & je... desto (16: 10 MC + 6 fill)
    zwei = [
        ("Er spricht ___ Englisch als auch Spanisch fließend.", "sowohl", ["weder", "entweder", "zwar"], "B2", "sowohl ... als auch."),
        ("Wir haben ___ Zeit noch Geld für dieses Experiment.", "weder", ["sowohl", "nicht nur", "entweder"], "B2", "weder ... noch."),
        ("Du kannst ___ mitkommen oder zu Hause bleiben.", "entweder", ["weder", "sowohl", "je"], "B2", "entweder ... oder."),
        ("Sie ist ___ klug, sondern auch sehr geduldig.", "nicht nur", ["zwar", "weder", "sowohl"], "B2", "nicht nur ... sondern auch."),
        ("Die Wohnung ist ___ klein, aber sehr hell.", "zwar", ["sowohl", "weder", "entweder"], "B2", "zwar ... aber."),
        ("___ früher wir anfangen, desto eher sind wir fertig.", "Je", ["Sowohl", "Zwar", "Nicht nur"], "B2+", "je ... desto."),
        ("Je mehr ich lese, ___ größer wird mein Wortschatz.", "desto", ["als", "aber", "noch"], "B2+", "je ..., desto + Komp. + Verb."),
        ("Er arbeitet ___ schnell, aber manchmal ungenau.", "zwar", ["sowohl", "entweder", "je"], "B2", "zwar ... aber."),
        ("Einerseits spart es Zeit, ___ kostet es mehr.", "andererseits", ["desto", "noch", "als auch"], "B2", "einerseits ... andererseits."),
        ("Nicht nur der Preis, ___ auch die Qualität zählt.", "sondern", ["aber", "noch", "oder"], "B2", "nicht nur ... sondern auch."),
        # 6 fill-blank
        ("Sowohl die Eltern ___ auch die Kinder waren begeistert.", "als", [], "B2", "sowohl ... als auch."),
        ("Weder er ___ sie wusste die Antwort.", "noch", [], "B2", "weder ... noch."),
        ("Entweder wir buchen heute ___ alles ist ausgebucht.", "oder", [], "B2", "entweder ... oder."),
        ("Je länger man wartet, ___ teurer werden die Tickets.", "desto", [], "B2+", "je ... desto / umso.", ["umso"]),
        ("Es war zwar kalt, ___ die Sonne schien.", "aber", [], "B2", "zwar ... aber."),
        ("Er spricht nicht nur Deutsch, ___ auch Französisch.", "sondern", [], "B2", "nicht nur ... sondern auch."),
    ]
    for i, (sent, ans, dist, lvl, expl, *rest) in enumerate(zwei):
        if i < 10:
            opts = dist + [ans]
            rng.shuffle(opts)
            q.append(make_mc(
                next_id(), "DE", _de_tracks(lvl), lvl, "Syntax · Konnektoren",
                "Выберите часть двойного союза:", sent, opts, ans,
                "Парная конструкция.", expl,
            ))
        else:
            acc = rest[0] if rest else None
            q.append(make_fill(
                next_id(), "DE", _de_tracks(lvl), lvl, "Syntax · Konnektoren",
                "Впишите недостающую часть двойного союза:", sent, ans,
                "Вспомните точную пару.", expl, accepted=acc,
            ))

    # 4c. Konjunktiv II Verg., Konjunktiv I & subjektive Modalverben (20: 12 MC + 8 fill)
    konj_adv = [
        ("Wenn ich das gewusst ___, hätte ich dir geholfen.", "hätte", ["wäre", "hatte", "würde"], "B2", "Konj. II Vergangenheit с haben → hätte + Partizip II."),
        ("Wenn sie früher losgefahren ___, wäre sie pünktlich da.", "wäre", ["hätte", "war", "würde"], "B2", "losfahren с sein → wäre."),
        ("Der Minister betonte, die Lage ___ stabil.", "sei", ["ist", "wäre", "war"], "B2+", "Konjunktiv I косвенной речи (sein) → sei."),
        ("Laut Bericht ___ die Kosten im nächsten Jahr sinken.", "sollen", ["müssen", "wollen", "dürfen"], "B2+", "sollen в знач. «говорят / по сообщениям»."),
        ("Er behauptet, er ___ das Buch allein geschrieben.", "habe", ["hat", "hatte", "wäre"], "B2+", "Konjunktiv I косвенной речи от haben → habe."),
        ("Sie ___ wohl schon abgereist sein.", "dürfte", ["darf", "sollte", "wollte"], "B2+", "dürfte = вероятное предположение (~80%)."),
        ("Das ___ tatsächlich ein Missverständnis sein.", "könnte", ["konnte", "müsste", "soll"], "B2", "könnte = возможное предположение."),
        ("Er ___ den Schlüssel im Büro vergessen haben.", "muss", ["darf", "will", "soll nicht"], "B2", "muss ... haben = почти 100% уверенность."),
        ("Ohne deine Hilfe ___ ich das nie geschafft.", "hätte", ["wäre", "hatte", "würde"], "B2+", "Konj. II Verg.: hätte geschafft."),
        ("Die Zeugin sagte, sie ___ nichts bemerkt.", "habe", ["hat", "hatte", "sei"], "B2+", "Konjunktiv I: habe bemerkt."),
        ("Er tut so, als ___ er alles ganz genau.", "wüsste", ["weiß", "wusste", "wissen"], "B2+", "als ob / als + Konjunktiv II (wüsste)."),
        ("Sie spricht, als ob sie hier ___.", "wohnte", ["wohnt", "wohnen", "gewohnt"], "B2+", "als ob + Konj. II (wohnte / wohnen würde)."),
        # 8 fill-blank
        ("Wenn er angerufen hätte, ___ ich sofort gekommen.", "wäre", [], "B2", "kommen с sein → wäre gekommen."),
        ("Wenn wir mehr gelernt hätten, ___ wir bestanden.", "hätten", [], "B2", "bestehen с haben → hätten bestanden."),
        ("Die Presse meldet, die Verhandlung ___ (sein, Konj. I) vertagt.", "sei", [], "B2+", "Konjunktiv I от sein → sei."),
        ("Er meint, das Wetter ___ (werden, Konj. I) besser.", "werde", [], "B2+", "Konjunktiv I от werden → werde."),
        ("Das ___ (dürfen, Konj. II) eine gute Lösung sein.", "dürfte", [], "B2+", "Вежливое/осторожное предположение."),
        ("Sie ___ (müssen, Präs.) den Zug verpasst haben.", "muss", [], "B2", "Почти 100% уверенность в прошлом."),
        ("Er sagt, er ___ (können, Konj. I) morgen kommen.", "könne", [], "B2+", "Konjunktiv I от können → könne."),
        ("Hätte ich doch bloß auf dich ___ (hören, Partizip II)!", "gehört", [], "B2+", "Сожаление о прошлом: Hätte ... gehört."),
    ]
    for i, (sent, ans, dist, lvl, expl) in enumerate(konj_adv):
        if i < 12:
            opts = dist + [ans]
            rng.shuffle(opts)
            q.append(make_mc(
                next_id(), "DE", _de_tracks(lvl), lvl, "Grammar · Konjunktiv",
                "Выберите правильную форму (B2–B2+):", sent, opts, ans,
                "Различайте Konjunktiv I (косвенная речь) и Konjunktiv II (гипотеза).", expl,
            ))
        else:
            q.append(make_fill(
                next_id(), "DE", _de_tracks(lvl), lvl, "Grammar · Konjunktiv",
                "Впишите нужную форму глагола:", sent, ans,
                "Учитывайте вспомогательный haben/sein и наклонение.", expl,
            ))

    # 4d. Partizipialattribute & gehobene NVV (20 MC)
    part_nvv = [
        ("Die stetig ___ Nachfrage erhöht die Preise.", "steigende", ["gestiegene", "steigend", "steigen"], "B2+", "Активный процесс сейчас → Partizip I (-end)."),
        ("Der gestern ___ Bericht liegt auf dem Tisch.", "veröffentlichte", ["veröffentlichende", "veröffentlichen", "veröffentlicht"], "B2+", "Завершенное пассивное действие → Partizip II."),
        ("Die in Berlin ___ Konferenz dauert drei Tage.", "stattfindende", ["stattgefundene", "stattfinden", "stattfindet"], "B2+", "Одновременное активное → Partizip I."),
        ("Das neu ___ System spart viel Energie.", "eingeführte", ["einführende", "einführen", "eingeführt"], "B2+", "Пассивный результат → Partizip II."),
        ("Die schnell ___ Züge sind oft ausgebucht.", "fahrenden", ["gefahrenen", "fahren", "fuhren"], "B2+", "Активное действие Pl. → Partizip I."),
        ("Der von Experten ___ Plan wurde akzeptiert.", "geprüfte", ["prüfende", "prüfen", "geprüft"], "B2+", "Пассивное завершенное → Partizip II."),
        ("Die ___ Studenten warten vor dem Saal.", "wartenden", ["gewarteten", "warten", "wartet"], "B2", "Активный процесс Pl. → Partizip I."),
        ("Eine gut ___ Rede überzeugt schnell.", "vorbereitete", ["vorbereitende", "vorbereiten", "vorbereitet"], "B2", "Завершенный результат → Partizip II."),
        ("Wir müssen endlich eine Lösung ___ (NVV).", "finden", ["legen", "führen", "halten"], "B2", "eine Lösung finden."),
        ("Das Projekt wird nächste Woche in Angriff ___.", "genommen", ["gestellt", "gemacht", "gezogen"], "B2+", "in Angriff nehmen — приступить к."),
        ("Die Regierung stellt neue Fördermittel zur ___.", "Verfügung", ["Diskussion", "Sprache", "Schau"], "B2+", "zur Verfügung stellen — предоставить."),
        ("Diese Maßnahme trägt zur Sicherheit ___.", "bei", ["mit", "an", "auf"], "B2", "beitragen zu — способствовать."),
        ("Die Frage wurde gestern zur Sprache ___.", "gebracht", ["gestellt", "gezogen", "gelegt"], "B2+", "zur Sprache bringen — поднять вопрос."),
        ("Der Vorschlag stieß auf große ___.", "Kritik", ["Zeit", "Pause", "Reise"], "B2+", "auf Kritik stoßen — натолкнуться на критику."),
        ("Wir nehmen gerne ___ auf Ihr Angebot.", "Bezug", ["Abschied", "Teil", "Platz"], "B2+", "Bezug nehmen auf — ссылаться на."),
        ("Er legt großen ___ auf Pünktlichkeit.", "Wert", ["Preis", "Grund", "Teil"], "B2", "Wert legen auf — придавать значение."),
        ("Die Firma steht unter starkem ___.", "Zeitdruck", ["Urlaub", "Vorschlag", "Erfolg"], "B2", "unter Zeitdruck stehen."),
        ("Das Gesetz tritt am ersten Juni in ___.", "Kraft", ["Sicht", "Gang", "Frage"], "B2+", "in Kraft treten — вступить в силу."),
        ("Er kommt leider nicht zu einer klaren ___.", "Aussage", ["Küche", "Reise", "Stelle"], "B2", "zu einer Aussage kommen."),
        ("Die Verhandlung wurde gestern zu Ende ___.", "geführt", ["gemacht", "gesetzt", "gestellt"], "B2+", "zu Ende führen — довести до конца."),
    ]
    for sent, ans, dist, lvl, expl in part_nvv:
        opts = dist + [ans]
        rng.shuffle(opts)
        q.append(make_mc(
            next_id(), "DE", _de_tracks(lvl), lvl, "Grammar · B2+ Stil",
            "Выберите точную академическую форму или слово:", sent, opts, ans,
            "Partizip I = процесс; Partizip II = результат.", expl,
        ))

    # 4e. Error Correction B2 / B2+ (15)
    b2_err = [
        ("Trotz dem starken Regen gehen wir spazieren.", "des", ["des starken Regens"], "B2", "В письменной норме trotz управляет Genitiv (des starken Regens)."),
        ("Je mehr ich lerne, desto ich verstehe besser.", "desto besser verstehe ich", ["besser verstehe ich"], "B2+", "После desto идет сравнительная степень, затем сразу глагол."),
        ("Sowohl der Chef als der Praktikant waren da.", "als auch", [], "B2", "Полная пара: sowohl ... als auch."),
        ("Wegen des Fehlers er musste alles wiederholen.", "musste er", [], "B2", "Обстоятельство на позиции 1 требует инверсии (musste er)."),
        ("Er behauptet, dass er sei krank.", "er ist krank", ["er krank sei"], "B2+", "В dass-придаточном глагол всегда стоит в конце."),
        ("Der gestern gelieferte Ware war beschädigt.", "Die", [], "B2+", "Ware — женского рода (Die gestern gelieferte Ware)."),
        ("Das Gesetz tritt nächste Woche in die Kraft.", "in Kraft", [], "B2+", "Устойчивая NVV без артикля: in Kraft treten."),
        ("Er stellt die Daten zur Verfügungen.", "Verfügung", [], "B2+", "Только ед. число: zur Verfügung stellen."),
        ("Wenn ich hätte das gewusst, wäre ich geblieben.", "das gewusst hätte", [], "B2", "В wenn-придаточном спрягаемый hätte уходит в конец."),
        ("Weder die Zeit noch das Geld reichten nicht aus.", "reichten aus", [], "B2", "weder... noch уже отрицание — nicht лишнее."),
        ("Aufgrund von steigende Preise kaufen viele weniger.", "steigender Preise", [], "B2+", "aufgrund управляет Genitiv: aufgrund steigender Preise."),
        ("Der Projekt hat großen Einfluss auf das Ergebnis.", "Das", [], "B2", "Projekt — среднего рода (das Projekt)."),
        ("Die in diesem Jahr gestiegenen Produktivität freut alle.", "gestiegene", [], "B2+", "Ед. число ж.р. (die ... gestiegene Produktivität)."),
        ("Sie legt viel Wert an gute Kommunikation.", "auf", [], "B2", "Управление: Wert legen AUF + Akk."),
        ("Das Problem wurde gestern zur Diskussion gestellt worden.", "gestellt", [], "B2+", "wurde + Partizip II (без лишнего worden)."),
    ]
    for sent, ans, acc, lvl, expl in b2_err:
        q.append(make_err(
            next_id(), "DE", _de_tracks(lvl), lvl, "Grammar · Error Correction",
            "Исправьте ошибку (B2–B2+):", sent, ans, acc,
            "Проверьте Genitiv, порядок слов, NVV или род.", expl,
        ))

    # 4f. Translation B2/B2+ (15: 8 MC + 7 written)
    b2_tr_mc = [
        ("Чем больше он тренируется, тем быстрее бежит.", "Je mehr er trainiert, desto schneller läuft er.", ["Je mehr trainiert er, desto er läuft schneller.", "Je er mehr trainiert, desto schneller er läuft.", "Mehr er trainiert, desto schneller läuft er."], "B2+"),
        ("Вследствие задержки встреча была перенесена.", "Aufgrund der Verspätung wurde das Treffen verschoben.", ["Trotz der Verspätung wurde das Treffen verschoben.", "Aufgrund die Verspätung das Treffen wurde verschoben.", "Dank der Verspätung wurde das Treffen verschoben."], "B2+"),
        ("Если бы я знал это раньше, я бы поступил иначе.", "Hätte ich das früher gewusst, hätte ich anders gehandelt.", ["Wenn ich das früher wusste, würde ich anders handeln.", "Hatte ich das früher gewusst, handelte ich anders.", "Wäre ich das früher gewusst, hätte ich anders gehandelt."], "B2+"),
        ("Министр заявил, что бюджет стабилен (Konj. I).", "Der Minister sagte, der Haushalt sei stabil.", ["Der Minister sagte, der Haushalt wäre stabil.", "Der Minister sagte, dass sei der Haushalt stabil.", "Der Minister sagte, der Haushalt war stabil."], "B2+"),
        ("Он говорит не только по-немецки, но и по-французски.", "Er spricht nicht nur Deutsch, sondern auch Französisch.", ["Er spricht nicht nur Deutsch, aber auch Französisch.", "Er spricht weder Deutsch noch Französisch.", "Er spricht zwar Deutsch, sondern auch Französisch."], "B2"),
        ("Предоставить в распоряжение", "zur Verfügung stellen", ["in Kraft treten", "Bezug nehmen", "zur Sprache bringen"], "B2+"),
        ("Закон вступает в силу.", "Das Gesetz tritt in Kraft.", ["Das Gesetz stellt in Kraft.", "Das Gesetz nimmt in Kraft.", "Das Gesetz führt in Kraft."], "B2+"),
        ("Несмотря на критику, проект продолжается.", "Ungeachtet der Kritik wird das Projekt fortgesetzt.", ["Aufgrund der Kritik wird das Projekt fortgesetzt.", "Mangels der Kritik wird das Projekt fortgesetzt.", "Dank der Kritik wird das Projekt fortgesetzt."], "B2+"),
    ]
    for ru, ans, dist, lvl in b2_tr_mc:
        opts = dist + [ans]
        rng.shuffle(opts)
        q.append(make_tr(
            next_id(), "DE", _de_tracks(lvl), lvl, "Translation",
            "Выберите точный академический перевод (RU → DE):", ru, ans,
            "Уровень B2–B2+.", f"Верно: {ans}", options=opts,
        ))

    b2_tr_w = [
        ("вследствие / из-за (Gen., 1 слово)", "aufgrund", ["infolge"], "B2+"),
        ("из-за нехватки (Gen., 1 слово)", "mangels", [], "B2+"),
        ("по случаю (Gen., 1 слово)", "anlässlich", [], "B2+"),
        ("несмотря на (1 слово, Gen.)", "trotz", ["ungeachtet"], "B2"),
        ("предоставить в распоряжение (3 слова)", "zur Verfügung stellen", [], "B2+"),
        ("вступить в силу (3 слова)", "in Kraft treten", [], "B2+"),
        ("придавать значение (3 слова)", "Wert legen auf", [], "B2"),
    ]
    for ru, ans, acc, lvl in b2_tr_w:
        q.append(make_tr(
            next_id(), "DE", _de_tracks(lvl), lvl, "Translation",
            "Переведите на немецкий (B2–B2+):", ru, ans,
            "Официально-деловой регистр.", f"Верно: {ans}", accepted=acc or None,
        ))

    # 4g. Word Order B2 / B2+ (10)
    b2_orders = [
        (["Je", "klarer", "die", "Struktur", "ist,", "desto", "besser", "versteht", "man", "es."], "Je klarer die Struktur ist, desto besser versteht man es.", "B2+", "Конструкция je ... desto."),
        (["Hätte", "er", "gewartet,", "wäre", "alles", "gut", "gegangen."], "Hätte er gewartet, wäre alles gut gegangen.", "B2+", "Инверсия Konj. II Verg. без wenn."),
        (["Aufgrund", "des", "Streiks", "fallen", "heute", "viele", "Züge", "aus."], "Aufgrund des Streiks fallen heute viele Züge aus.", "B2+", "Genitiv + глагол на Pos. 2 + aus."),
        (["Sowohl", "Zeit", "als", "auch", "Geduld", "sind", "dafür", "nötig."], "Sowohl Zeit als auch Geduld sind dafür nötig.", "B2", "sowohl ... als auch."),
        (["Weder", "der", "Text", "noch", "die", "Grafik", "enthält", "Fehler."], "Weder der Text noch die Grafik enthält Fehler.", "B2", "weder ... noch."),
        (["Die", "neue", "Regel", "tritt", "am", "Montag", "in", "Kraft."], "Die neue Regel tritt am Montag in Kraft.", "B2+", "in Kraft treten."),
        (["Der", "Bericht", "wurde", "pünktlich", "zur", "Verfügung", "gestellt."], "Der Bericht wurde pünktlich zur Verfügung gestellt.", "B2+", "Passiv + NVV."),
        (["Trotz", "aller", "Mühe", "konnten", "wir", "es", "nicht", "verhindern."], "Trotz aller Mühe konnten wir es nicht verhindern.", "B2", "Trotz + Genitiv + Modalverb."),
        (["Er", "behauptet,", "er", "sei", "gestern", "nicht", "dort", "gewesen."], "Er behauptet, er sei gestern nicht dort gewesen.", "B2+", "Konjunktiv I Verg."),
        (["Der", "gestern", "gelieferte", "Schrank", "steht", "schon", "im", "Flur."], "Der gestern gelieferte Schrank steht schon im Flur.", "B2+", "Partizipialattribut."),
    ]
    for tokens, correct, lvl, expl in b2_orders:
        q.append(make_order(
            next_id(), "DE", _de_tracks(lvl), lvl, "Syntax · Word Order",
            "Соберите предложение уровня B2–B2+:", tokens, correct,
            "Обратите внимание на je/desto, Genitiv и рамку NVV.", expl, rng,
        ))

    return q
