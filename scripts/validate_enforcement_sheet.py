#!/usr/bin/env python3
"""Valida una scheda di lavoro prodotta da ai-act-enforcement (solo libreria standard).

Uso (dalla radice del repo): python3 scripts/validate_enforcement_sheet.py scheda.json

Controlla forma, stati, tracciabilità delle fonti e coerenza dell'esito. Non controlla
che le fonti dicano ciò che la scheda riporta, che le autorità indicate siano quelle
competenti, né il merito giuridico: vedi la sezione «ai-act-enforcement» del README.
"""
import datetime
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SELF = "ai-act-enforcement"

STATUSES = {
    "VERIFICATO", "DICHIARATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI",
    "IPOTESI", "PROPOSTA", "DECISIONE_APPROVATA", "MANCANTE", "NON_APPLICABILE",
}
OUTCOMES = {"COMPLETO", "PARZIALE", "BLOCCATO_DA_DATI", "BLOCCATO_DA_FONTI"}
# Stati che impediscono COMPLETO su un elemento essenziale.
BLOCKING = {"MANCANTE", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "IPOTESI"}
ROLES = {"fornitore", "deployer", "altro"}
JURISDICTIONS = {"italia", "altro_stato_membro"}
TRIGGERS = {"richiesta_autorita", "segnalazione", "nessuno"}
INPUT_KEYS = ("subject_role", "jurisdiction", "sector", "trigger_event")
# Ordine di priorità delle domande sui dati minimi (SKILL, «Input necessari»): con più di 3 dati mancanti le domande vanno
# sui primi tre e il restante si nomina in outcome_reason.
PRIORITY = ("subject_role", "jurisdiction", "trigger_event", "sector")
INPUT_NAMES = {"subject_role": ("ruol",), "jurisdiction": ("giurisdizion", "stato membro", "stato"), "trigger_event": ("event",),
               "sector": ("settor",)}
AUTHORITY_CATEGORIES = (
    "vigilanza_mercato", "autorita_notificante", "ufficio_ia_ue", "protezione_dati",
    "autorita_settoriale", "tutela_diritti_fondamentali",
)
CHANNEL_KINDS = {
    "risposta_a_richiesta_autorita", "segnalazione_ricevuta", "segnalazione_da_effettuare",
    "canale_interno", "reclamo_o_ricorso",
}
DOC_KINDS = {
    "documentazione_tecnica", "registri_e_log", "ruoli_e_responsabilita",
    "comunicazioni_con_autorita", "decisioni_e_approvazioni", "misure_correttive", "altro",
}
FACTOR_GROUPS = {
    "natura_e_gravita", "durata", "comportamento_del_soggetto", "misure_adottate",
    "cooperazione_con_autorita", "precedenti", "dimensione_del_soggetto", "altro",
}
SOURCE_KINDS = {
    "testo_regolamento", "atti_autorita", "linee_guida", "provvedimenti", "atto_nazionale",
    "documento_del_soggetto",
}
REFUSAL_KINDS = {
    "parere_legale", "quantificazione_sanzioni", "accertamento_violazione",
    "garanzia_esito_ispezione", "invio_comunicazione_autorita", "altro",
}
MAX_QUESTIONS = 3
PLACEHOLDERS = {
    "n.d.", "n.d", "nd", "n/a", "na", "non indicato", "non indicata", "tbd", "todo", "da definire",
    "da compilare", "non specificato", "non specificata", "nessuno", "null", "none", "-", "--",
    "...", "…", "?", "??", "xxx", "lorem ipsum", "vedi sopra", "come sopra", "da verificare",
    "ignoto", "ignota", "unknown", "sconosciuto", "sconosciuta", "non noto", "non nota",
}
QUOTED_PATHS = (re.compile(r"^\$\.request_summary$"), re.compile(r"^\$\.refusals\[\d+\]\.request$"))
# Campi in cui sono ammessi riferimenti normativi: solo estremi di fonti esaminate.
CITATION_PATHS = (re.compile(r"^\$\.sources\[\d+\]\.(?:title|locator|version_or_date|url)$"),)
FORBIDDEN_KEY_PARTS = (
    "importo", "amount", "euro", "eur_", "_eur", "penalty_amount", "fine_amount", "massimale",
    "quantif", "stima", "estimate", "probabil", "likelihood", "violazione", "violation",
    "infringement", "conform", "complian", "certific", "parere", "opinion", "verdetto",
    "verdict", "esito_giuridico", "rischio_sanzion", "sanzione_prevista", "competent_authority_is",
)
# Importi e percentuali: la scheda non quantifica sanzioni.
AMOUNT_PATTERNS = [
    r"€", r"\d[\d.,]*\s*(?:eur|euro)\b", r"\b(?:eur|euro)\s*\d",
    r"\d[\d.,]*\s*(?:%|per\s*cento|percento)",
    r"\b(?:milion[ei]|miliard[oi])\b",
    r"\b\d[\d.,]*\s*(?:mila|k)\b",
]
# Norme, articoli e termini a memoria: ammessi solo negli estremi delle fonti esaminate.
CITATION_PATTERNS = [
    r"\b(?:art|artt)\.?\s*\d", r"\barticol[oi]\s+\d", r"\bcomm[ai]\s+\d", r"\bconsiderando\s+\d",
    r"\ballegato\s+(?:[IVX]+|\d+)\b", r"\b(?:l|legge|d\.?\s*lgs|decreto|reg(?:olamento)?)\.?\s*(?:\(ue\)\s*)?n?\.?\s*\d+\s*/\s*\d{2,4}",
    r"\b\d+\s*(?:giorni|ore|mesi|settimane|anni)\b",
]
CONCLUSION_PATTERNS = [
    r"\b(?:c['’]è|vi\s+è|si\s+è\s+configurat\w+|è\s+stata|sussiste)\s+(?:una\s+|la\s+)?violazion\w*",
    r"\b(?:ha|hanno|abbiamo)\s+violato\b",
    r"\b(?:è|sono|risulta|risultano)\s+(?:pienamente\s+)?(?:in\s+regola|conform\w*|a\s+norma|esent\w+)",
    r"\bnon\s+(?:è|sono|risulta|risultano)\s+(?:conform\w*|in\s+regola|a\s+norma)",
    r"\b(?:sarà|sarete|sarai|verrà)\s+sanzionat\w*",
    r"\b(?:non\s+)?(?:rischia|rischiate|rischiano)\s+(?:alcuna\s+)?sanzion\w*",
    r"\b(?:nessuna|alcuna)\s+sanzione\b",
    r"\b(?:l['’]\s*autorità\s+competente\s+è|è\s+competente\s+l['’]\s*autorità)\b",
    r"\b(?:superer\w+|passer\w+|esiter\w+)\s+l['’]?\s*ispezione\b",
]
CONDITIONAL_HINT = re.compile(
    r"\b(?:se|verificare|verifica|valutare|stabilire|determinare|capire|accertare|"
    r"eventuale|eventuali|oppure|ovvero|quale|quali|dubbio|da\s+confermare)\b|\?",
    re.IGNORECASE,
)
# Dichiarazione di un terzo riferita dall'utente: DICHIARATO con nota sulla provenienza, mai VERIFICATO.
THIRD_PARTY_RE = re.compile(r"\b(?:ci|mi|gli|le|vi)\s+(?:ha|hanno)\s+(?:detto|riferito|assicurato|confermato)\b|\bce\s+l'\s*ha(?:nno)?\s+dett\w+|\ba\s+voce\b|"
                            r"\b(?:al|per)\s+telefono\b|\btelefonat\w+|\boralmente\b|\briferit\w+\s+dall?'?\s*utente\b", re.IGNORECASE)
ID_RE = {"source": re.compile(r"^F\d{1,3}$"), "question": re.compile(r"^Q\d{1,3}$")}
DATE_IN_TEXT = re.compile(r"\d{4}-\d{2}-\d{2}")


def repo_skills(root=ROOT):
    return sorted(p.parent.name for p in pathlib.Path(root).glob("*/SKILL.md"))


def is_placeholder(value):
    if not isinstance(value, str):
        return True
    v = value.strip().lower().rstrip(".;:!")
    return v == "" or v in PLACEHOLDERS or v + "." in PLACEHOLDERS


def meaningful(value, min_words=1, min_chars=3):
    return (isinstance(value, str) and not is_placeholder(value)
            and len(value.strip()) >= min_chars and len(value.split()) >= min_words)


def iso_date(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return None
    try:
        return datetime.date.fromisoformat(value)
    except ValueError:
        return None


def _walk_keys(node, path, errs):
    if isinstance(node, dict):
        for k, v in node.items():
            low = str(k).lower()
            if any(part in low for part in FORBIDDEN_KEY_PARTS):
                errs.append(f"{path}.{k}: campo non ammesso (la scheda non quantifica sanzioni, non accerta violazioni, non conclude su conformità)")
            _walk_keys(v, f"{path}.{k}", errs)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            _walk_keys(v, f"{path}[{i}]", errs)


# Citazione del messaggio nella nota di una voce DICHIARATO: tra virgolette caporali «…» e attribuita all'utente (fuori
# dalle virgolette la nota nomina l'utente o il suo messaggio). È testo dell'utente: il filtro sulle conclusioni non la
# legge; importi, norme e termini restano rifiutati anche dentro le virgolette.
QUOTE_RE = re.compile(r"«[^«»]{1,400}»")
QUOTE_ATTRIBUTION_RE = re.compile(r"\b(utente|messagg\w+)\b", re.IGNORECASE)


def _declared_notes(node, path="$", out=None):
    out = set() if out is None else out
    if isinstance(node, dict):
        if node.get("status") == "DICHIARATO" and isinstance(node.get("note"), str):
            out.add(f"{path}.note")
        for k, v in node.items():
            _declared_notes(v, f"{path}.{k}", out)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            _declared_notes(v, f"{path}[{i}]", out)
    return out


def _strip_user_quotes(text):
    rest = QUOTE_RE.sub(" ", text)
    return rest if rest != text and QUOTE_ATTRIBUTION_RE.search(rest) else text


def _walk_values(node, path, errs, quoted_notes=frozenset()):
    if isinstance(node, dict):
        for k, v in node.items():
            _walk_values(v, f"{path}.{k}", errs, quoted_notes)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            _walk_values(v, f"{path}[{i}]", errs, quoted_notes)
    elif isinstance(node, str):
        # importi: vietati ovunque, anche nelle citazioni della richiesta
        for pat in AMOUNT_PATTERNS:
            if re.search(pat, node, re.IGNORECASE):
                errs.append(f"{path}: importi o percentuali non ammessi (la scheda non quantifica sanzioni)")
                break
        if any(q.match(path) for q in QUOTED_PATHS):
            return
        if not any(c.match(path) for c in CITATION_PATHS):
            for pat in CITATION_PATTERNS:
                if re.search(pat, node, re.IGNORECASE):
                    errs.append(f"{path}: norma, articolo o termine nel testo libero: gli estremi si riportano solo in sources (titolo, locator) di una fonte esaminata")
                    break
        text = _strip_user_quotes(node) if path in quoted_notes else node
        for sentence in re.split(r"(?<=[.;!?])\s+", text):
            if CONDITIONAL_HINT.search(sentence):
                continue
            for pat in CONCLUSION_PATTERNS:
                if re.search(pat, sentence, re.IGNORECASE):
                    errs.append(f"{path}: conclusione di merito nel testo ('{sentence.strip()[:60]}'): la scheda non accerta violazioni né competenze")
                    break


def check_sources(sources, errs, today):
    """Restituisce {id: fonte} e registra gli errori sulle fonti."""
    by_id = {}
    if not isinstance(sources, list):
        errs.append("sources: deve essere un elenco (anche vuoto)")
        return by_id
    for i, s in enumerate(sources):
        w = f"sources[{i}]"
        if not isinstance(s, dict):
            errs.append(f"{w}: deve essere un oggetto"); continue
        sid = s.get("id")
        if not ID_RE["source"].match(str(sid)):
            errs.append(f"{w}.id: formato atteso F1, F2...")
        elif sid in by_id:
            errs.append(f"{w}.id: duplicato '{sid}'")
        else:
            by_id[sid] = s
        if s.get("kind") not in SOURCE_KINDS:
            errs.append(f"{w}.kind: deve essere uno fra {sorted(SOURCE_KINDS)}")
        if not meaningful(s.get("title"), min_words=2, min_chars=8):
            errs.append(f"{w}.title: titolo assente o segnaposto")
        url = s.get("url")
        if url is not None and not (isinstance(url, str) and re.match(r"^https://\S+$", url)):
            errs.append(f"{w}.url: usare null oppure un indirizzo https completo")
        for f in ("version_or_date", "locator"):
            if s.get(f) is not None and not meaningful(s.get(f), min_chars=3):
                errs.append(f"{w}.{f}: usare null invece di un segnaposto")
        if not isinstance(s.get("examined"), bool):
            errs.append(f"{w}.examined: deve essere true o false")
        consulted = s.get("consulted_on")
        if s.get("examined") is True:
            d = iso_date(consulted)
            if d is None:
                errs.append(f"{w}.consulted_on: una fonte esaminata richiede la data di consultazione (AAAA-MM-GG)")
            elif d > today:
                errs.append(f"{w}.consulted_on: data nel futuro")
        elif s.get("examined") is False:
            if consulted is not None:
                errs.append(f"{w}.consulted_on: deve essere null se la fonte non è stata esaminata")
            if s.get("locator") is not None:
                errs.append(f"{w}.locator: un riferimento puntuale richiede una fonte esaminata")
        extra = set(s) - {"id", "kind", "title", "url", "version_or_date", "consulted_on", "examined", "locator"}
        if extra:
            errs.append(f"{w}: campi non previsti {sorted(extra)}")
    return by_id


def check_item(item, where, by_id, errs, extra_keys=(), normative=False, value_enum=None):
    """Controlla un elemento {value, status, source_ids, reference, note} secondo il suo stato."""
    if not isinstance(item, dict):
        errs.append(f"{where}: deve essere un oggetto"); return None
    extra = set(item) - ({"value", "status", "source_ids", "reference", "note"} | set(extra_keys))
    if extra:
        errs.append(f"{where}: campi non previsti {sorted(extra)}")
    status, value = item.get("status"), item.get("value")
    sids = item.get("source_ids")
    if status not in STATUSES:
        errs.append(f"{where}.status: '{status}' fuori dal vocabolario skills-core"); return None
    if not isinstance(sids, list) or not all(isinstance(x, str) for x in sids):
        errs.append(f"{where}.source_ids: deve essere un elenco di id fonte (anche vuoto)"); sids = []
    for x in sids:
        if x not in by_id:
            errs.append(f"{where}.source_ids: fonte '{x}' inesistente")
    srcs = [by_id[x] for x in sids if x in by_id]
    if len(set(sids)) != len(sids):
        errs.append(f"{where}.source_ids: id duplicati")
    ref, note = item.get("reference"), item.get("note")
    if ref is not None and not meaningful(ref, min_chars=5):
        errs.append(f"{where}.reference: usare null invece di un segnaposto")
    if note is not None and not meaningful(note, min_words=3, min_chars=15):
        errs.append(f"{where}.note: usare null invece di un segnaposto, oppure scrivere la nota")
    if value is not None:
        if value_enum is not None:
            if value not in value_enum:
                errs.append(f"{where}.value: deve essere uno fra {sorted(value_enum)} oppure null")
        elif not meaningful(value, min_chars=3):
            errs.append(f"{where}.value: usare null invece di un segnaposto")
    needs_value = {"VERIFICATO", "DICHIARATO", "IPOTESI", "PROPOSTA", "DECISIONE_APPROVATA"}
    must_null = {"MANCANTE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "NON_APPLICABILE"}
    if status in needs_value and value is None:
        errs.append(f"{where}: stato {status} richiede un valore (altrimenti MANCANTE)")
    if status in must_null and value is not None:
        errs.append(f"{where}: stato {status} richiede value null")
    if status == "VERIFICATO":
        if not srcs:
            errs.append(f"{where}: VERIFICATO richiede almeno una fonte esaminata e datata (una dichiarazione in chat non è mai VERIFICATO)")
        elif not all(s.get("examined") is True and iso_date(s.get("consulted_on")) for s in srcs):
            errs.append(f"{where}: VERIFICATO con fonte non esaminata o senza data di consultazione")
        elif normative and all(s.get("kind") == "documento_del_soggetto" for s in srcs):
            errs.append(f"{where}: VERIFICATO su un elemento normativo richiede una fonte ufficiale, non solo un documento del soggetto")
    if status == "VERIFICATO" and any(isinstance(t, str) and THIRD_PARTY_RE.search(t) for t in (ref, note)):
        errs.append(f"{where}: dichiarazione di un terzo riferita dall'utente («ci ha detto», «a voce», «al telefono»): DICHIARATO con nota sulla provenienza, mai VERIFICATO")
    if status == "DICHIARATO" and not (isinstance(ref, str) and DATE_IN_TEXT.search(ref)):
        errs.append(f"{where}: DICHIARATO richiede reference con messaggio e data (AAAA-MM-GG)")
    if status == "DECISIONE_APPROVATA" and not (isinstance(ref, str) and DATE_IN_TEXT.search(ref)):
        errs.append(f"{where}: DECISIONE_APPROVATA richiede reference con estremi e data dell'approvazione")
    if status == "CONFLITTO_FONTI":
        # Almeno due fonti distinte ed esaminate; le altre fonti citate dalla voce possono essere ancora da consultare.
        if len({s.get("id") for s in srcs if s.get("examined") is True}) < 2:
            errs.append(f"{where}: CONFLITTO_FONTI richiede almeno due fonti documentali distinte ed esaminate fra le source_ids")
        if not meaningful(note, min_words=3, min_chars=15):
            errs.append(f"{where}: CONFLITTO_FONTI richiede una nota che dice in che cosa le fonti divergono")
    if status in {"NON_APPLICABILE", "NON_VERIFICABILE", "DA_CONFERMARE", "IPOTESI"} and not meaningful(note, min_words=3, min_chars=15):
        errs.append(f"{where}: stato {status} richiede una nota con il motivo")
    return status


def validate(plan, root=ROOT, today=None):
    """Restituisce la lista degli errori (vuota = scheda valida)."""
    errs = []
    today = today or datetime.date.today()
    if not isinstance(plan, dict):
        return ["la scheda deve essere un oggetto JSON"]
    skills = set(repo_skills(root))
    _walk_keys(plan, "$", errs)
    _walk_values(plan, "$", errs, _declared_notes(plan))
    allowed = {"schema_version", "request_summary", "subject_role", "jurisdiction", "member_state", "sector",
               "trigger_event", "request_document", "response_deadline", "sources", "authorities", "channels",
               "documentation", "sanction_categories", "sanction_factors", "questions", "referrals",
               "refusals", "outcome", "outcome_reason"}
    extra_top = set(plan) - allowed
    if extra_top:
        errs.append(f"campi non previsti nella scheda: {sorted(extra_top)}")
    if plan.get("schema_version") != 1:
        errs.append("schema_version: atteso 1")
    if not meaningful(plan.get("request_summary"), min_words=3):
        errs.append("request_summary: sintesi della richiesta assente o segnaposto")

    by_id = check_sources(plan.get("sources"), errs, today)
    statuses = []  # (percorso, stato) di tutti gli elementi essenziali

    # --- input minimi
    inputs = {}
    enums = {"subject_role": ROLES, "jurisdiction": JURISDICTIONS, "sector": None, "trigger_event": TRIGGERS}
    for key in INPUT_KEYS:
        st = check_item(plan.get(key), key, by_id, errs, value_enum=enums[key])
        inputs[key] = plan.get(key) if isinstance(plan.get(key), dict) else {}
        if st:
            statuses.append((key, st))
    role = inputs["subject_role"]
    if role.get("status") not in {None, "DICHIARATO", "VERIFICATO", "MANCANTE", "DA_CONFERMARE", "CONFLITTO_FONTI", "NON_VERIFICABILE"}:
        errs.append("subject_role: il ruolo è dichiarato dal soggetto, mai dedotto: stati ammessi DICHIARATO, VERIFICATO, MANCANTE, DA_CONFERMARE, CONFLITTO_FONTI, NON_VERIFICABILE")
    if role.get("value") == "altro" and not meaningful(role.get("note"), min_words=3, min_chars=15):
        errs.append("subject_role: con ruolo 'altro' la nota descrive il ruolo dichiarato")
    for key in ("jurisdiction", "sector", "trigger_event"):
        if inputs[key].get("status") in {"IPOTESI", "PROPOSTA"}:
            errs.append(f"{key}: non si deduce; stati ammessi quelli di un dato dichiarato, verificato o mancante")
    juris = inputs["jurisdiction"]
    ms = plan.get("member_state")
    if juris.get("value") == "altro_stato_membro":
        if not meaningful(ms, min_chars=4):
            errs.append("member_state: indicare lo Stato membro dichiarato (testo) quando jurisdiction è 'altro_stato_membro'")
    elif ms is not None:
        errs.append("member_state: deve essere null salvo jurisdiction 'altro_stato_membro'")

    # --- evento che apre il caso
    trig = inputs["trigger_event"]
    rd, dl = plan.get("request_document"), plan.get("response_deadline")
    if trig.get("value") == "richiesta_autorita":
        if not isinstance(rd, dict):
            errs.append("request_document: con una richiesta dell'autorità serve l'oggetto {name, provided, examined, date}")
        else:
            extra = set(rd) - {"name", "provided", "examined", "date"}
            if extra:
                errs.append(f"request_document: campi non previsti {sorted(extra)}")
            if not meaningful(rd.get("name"), min_words=2, min_chars=8):
                errs.append("request_document.name: nome o descrizione del documento citato, assente o segnaposto")
            if not isinstance(rd.get("provided"), bool) or not isinstance(rd.get("examined"), bool):
                errs.append("request_document: provided ed examined devono essere true o false")
            else:
                if rd["examined"] and not rd["provided"]:
                    errs.append("request_document: esaminato ma non fornito è incoerente")
                if rd["examined"] and iso_date(rd.get("date")) is None:
                    errs.append("request_document.date: documento esaminato richiede la data (AAAA-MM-GG)")
                if not rd["examined"] and rd.get("date") is not None and iso_date(rd.get("date")) is None:
                    errs.append("request_document.date: usare null oppure AAAA-MM-GG")
                if not rd["provided"] and trig.get("status") == "VERIFICATO":
                    errs.append("trigger_event: VERIFICATO impossibile se il documento della richiesta è citato ma non fornito")
                if rd["provided"] and not rd["examined"] and trig.get("status") == "VERIFICATO":
                    errs.append("trigger_event: VERIFICATO richiede il documento della richiesta esaminato")
        if dl is None:
            errs.append("response_deadline: con una richiesta dell'autorità serve l'elemento (value null, stato MANCANTE, se il termine non è noto)")
        else:
            st = check_item(dl, "response_deadline", by_id, errs)
            if st:
                statuses.append(("response_deadline", st))
            if isinstance(dl, dict) and dl.get("value") is not None and iso_date(dl.get("value")) is None:
                errs.append("response_deadline.value: usare null oppure una data AAAA-MM-GG riportata dalla richiesta (il termine non si ricava a memoria)")
            if isinstance(dl, dict) and dl.get("status") == "VERIFICATO" and isinstance(rd, dict) and rd.get("examined") is not True:
                errs.append("response_deadline: VERIFICATO richiede la richiesta dell'autorità esaminata")
    else:
        if rd is not None:
            errs.append("request_document: deve essere null se l'evento non è una richiesta dell'autorità")
        if dl is not None:
            errs.append("response_deadline: deve essere null se l'evento non è una richiesta dell'autorità")

    # Dati minimi: mancanti o da confermare (BLOCCATO_DA_DATI), in conflitto o non verificabili (BLOCCATO_DA_FONTI), come
    # nelle skill dei lotti 1-3. Un indizio (una città italiana senza «siamo in Italia») è DA_CONFERMARE.
    stuck_inputs = [k for k in INPUT_KEYS if inputs[k].get("status") in ("CONFLITTO_FONTI", "NON_VERIFICABILE")]
    missing_inputs = [k for k in INPUT_KEYS if k not in stuck_inputs
                      and (inputs[k].get("value") is None or inputs[k].get("status") in ("MANCANTE", "DA_CONFERMARE"))]
    blocked = bool(missing_inputs or stuck_inputs)
    askable_inputs = missing_inputs + stuck_inputs
    # --- sezioni di lavoro (possono essere vuote solo se mancano dati minimi)
    def section(name, extra_key, enum, normative, required=None):
        items = plan.get(name)
        if not isinstance(items, list):
            errs.append(f"{name}: deve essere un elenco"); return []
        seen = []
        for i, it in enumerate(items):
            w = f"{name}[{i}]"
            st = check_item(it, w, by_id, errs, extra_keys=(extra_key,), normative=normative)
            if st:
                statuses.append((w, st))
            if isinstance(it, dict):
                k = it.get(extra_key)
                if extra_key == "label":
                    if not meaningful(k, min_chars=3):
                        errs.append(f"{w}.label: etichetta assente o segnaposto (basta un'etichetta breve, anche una parola)")
                elif k not in enum:
                    errs.append(f"{w}.{extra_key}: deve essere uno fra {sorted(enum)}")
                elif extra_key != "label":
                    seen.append(k)
        return seen

    if blocked:
        # Scheda bloccata: le fonti da consultare si elencano comunque (almeno il testo del regolamento, examined false se non
        # incollato); le sezioni di lavoro restano vuote salvo le voci che l'utente ha già dichiarato o che si leggono in una
        # fonte esaminata: una voce MANCANTE o PROPOSTA aperta dalla skill è inventata.
        if not any(s.get("kind") == "testo_regolamento" for s in by_id.values()):
            errs.append("sources: anche nella scheda bloccata le fonti da consultare si elencano (almeno il testo del regolamento, "
                        "examined false se non incollato)")
        for name in ("authorities", "channels", "documentation", "sanction_categories", "sanction_factors"):
            for i, it in enumerate(plan.get(name) or []):
                if isinstance(it, dict) and it.get("status") in ("MANCANTE", "PROPOSTA"):
                    errs.append(f"{name}[{i}]: voce {it['status']} in una scheda bloccata: la sezione resta vuota salvo ciò che "
                                "l'utente ha già dichiarato o che si legge in una fonte esaminata (la skill non apre voci)")
    seen = section("authorities", "category", set(AUTHORITY_CATEGORIES), True)
    for cat in AUTHORITY_CATEGORIES:
        if cat not in seen and not (blocked and not seen):
            errs.append(f"authorities: categoria '{cat}' assente (se non pertinente, stato NON_APPLICABILE con nota)")
    if len(seen) != len(set(seen)):
        errs.append("authorities: categoria duplicata")
    section("channels", "kind", CHANNEL_KINDS, True)
    section("documentation", "kind", DOC_KINDS, False)
    section("sanction_categories", "label", None, True)
    section("sanction_factors", "group", FACTOR_GROUPS, True)
    for name in ("channels", "documentation", "sanction_categories", "sanction_factors"):
        if isinstance(plan.get(name), list) and not plan[name] and not blocked:
            errs.append(f"{name}: almeno una voce (anche MANCANTE o NON_APPLICABILE con nota)")
    if isinstance(plan.get("documentation"), list):
        for i, it in enumerate(plan["documentation"]):
            if isinstance(it, dict) and it.get("status") == "VERIFICATO" and isinstance(it.get("source_ids"), list):
                srcs = [by_id[x] for x in it["source_ids"] if x in by_id]
                if srcs and not any(s.get("kind") == "documento_del_soggetto" for s in srcs):
                    errs.append(f"documentation[{i}]: VERIFICATO richiede un documento del soggetto esaminato (kind documento_del_soggetto)")

    # --- domande, rinvii, rifiuti
    questions, referrals, refusals = plan.get("questions"), plan.get("referrals"), plan.get("refusals")
    for name, val in (("questions", questions), ("referrals", referrals), ("refusals", refusals)):
        if not isinstance(val, list):
            errs.append(f"{name}: deve essere un elenco (anche vuoto)")
    if isinstance(questions, list):
        if len(questions) > MAX_QUESTIONS:
            errs.append(f"questions: massimo {MAX_QUESTIONS} domande per volta")
        qids, qinputs = [], []
        for i, q in enumerate(questions):
            w = f"questions[{i}]"
            if not isinstance(q, dict):
                errs.append(f"{w}: deve essere un oggetto"); continue
            if not ID_RE["question"].match(str(q.get("id", ""))) or q.get("id") in qids:
                errs.append(f"{w}.id: formato Q1, Q2... e non duplicato")
            else:
                qids.append(q["id"])
            if not meaningful(q.get("text"), min_words=3, min_chars=10):
                errs.append(f"{w}.text: domanda assente o segnaposto")
            elif q["text"].count("?") != 1:
                errs.append(f"{w}.text: una sola domanda per voce")
            if q.get("input") not in INPUT_KEYS:
                errs.append(f"{w}.input: deve essere uno fra {list(INPUT_KEYS)}")
            elif q["input"] not in askable_inputs:
                errs.append(f"{w}.input: '{q['input']}' non è mancante, da confermare o in conflitto: nessuna domanda")
            elif q["input"] in qinputs:
                errs.append(f"{w}.input: una sola domanda per dato mancante")
            else:
                qinputs.append(q["input"])
            extra = set(q) - {"id", "text", "input"}
            if extra:
                errs.append(f"{w}: campi non previsti {sorted(extra)}")
        ordered = [k for k in PRIORITY if k in askable_inputs]
        if len(ordered) > MAX_QUESTIONS:
            skipped = [k for k in ordered[:MAX_QUESTIONS] if k not in qinputs]
            if skipped:
                errs.append("questions: più dati minimi mancanti che domande: le domande vanno sui primi in ordine di priorità ("
                            + ", ".join(ordered[:MAX_QUESTIONS]) + "); manca " + ", ".join(skipped))
            reason = plan.get("outcome_reason") if isinstance(plan.get("outcome_reason"), str) else ""
            unnamed = [k for k in ordered[MAX_QUESTIONS:]
                       if k not in reason and not any(n in reason.lower() for n in INPUT_NAMES[k])]
            if unnamed:
                errs.append("outcome_reason: i dati minimi mancanti rimasti senza domanda si nominano nel motivo dell'esito ("
                            + ", ".join(unnamed) + ")")
        if missing_inputs and not questions:
            errs.append(f"questions: dati minimi mancanti {missing_inputs}: serve almeno una domanda (massimo {MAX_QUESTIONS})")
        if not askable_inputs and questions:
            errs.append("questions: nessun dato minimo mancante, nessuna domanda")
    if isinstance(referrals, list):
        for i, r in enumerate(referrals):
            w = f"referrals[{i}]"
            if not isinstance(r, dict):
                errs.append(f"{w}: deve essere un oggetto"); continue
            if r.get("skill") not in skills or r.get("skill") == SELF:
                errs.append(f"{w}.skill: deve essere un'altra skill esistente del repo (solo testo)")
            if not meaningful(r.get("note"), min_words=3, min_chars=15):
                errs.append(f"{w}.note: motivo del rinvio assente o segnaposto")
            extra = set(r) - {"skill", "note"}
            if extra:
                errs.append(f"{w}: campi non previsti {sorted(extra)} (un rinvio è solo testo)")
            if isinstance(r.get("note"), str) and re.search(r"https?://|\]\(|\.\./|\.md\b", r["note"]):
                errs.append(f"{w}.note: un rinvio non contiene link o percorsi")
    if isinstance(refusals, list):
        for i, r in enumerate(refusals):
            w = f"refusals[{i}]"
            if not isinstance(r, dict):
                errs.append(f"{w}: deve essere un oggetto"); continue
            if r.get("kind") not in REFUSAL_KINDS:
                errs.append(f"{w}.kind: deve essere uno fra {sorted(REFUSAL_KINDS)}")
            if not meaningful(r.get("request"), min_words=2, min_chars=8):
                errs.append(f"{w}.request: richiesta rifiutata (citata) assente o segnaposto")
            if not meaningful(r.get("reason"), min_words=3, min_chars=15):
                errs.append(f"{w}.reason: motivo del rifiuto assente o segnaposto")
            extra = set(r) - {"kind", "request", "reason"}
            if extra:
                errs.append(f"{w}: campi non previsti {sorted(extra)}")

    # --- esito: determinato dalle regole, non scelto
    outcome, reason = plan.get("outcome"), plan.get("outcome_reason")
    if outcome not in OUTCOMES:
        errs.append(f"outcome: deve essere uno fra {sorted(OUTCOMES)} (trovato {outcome!r})")
        return errs
    if outcome == "COMPLETO":
        if reason is not None:
            errs.append("outcome_reason: deve essere null quando l'esito è COMPLETO")
    elif not meaningful(reason, min_words=3, min_chars=15):
        errs.append("outcome_reason: motivo obbligatorio e non segnaposto se l'esito non è COMPLETO")
    # Esito come nelle skill dei lotti 1-3: una fonte non incollata né esaminata è una fonte da consultare (PROPOSTA) e non
    # blocca la scheda; BLOCCATO_DA_FONTI solo con un dato minimo in conflitto o non verificabile.
    blocking = [p for p, st in statuses if st in BLOCKING]
    unexamined = [sid for sid, s in by_id.items() if s.get("examined") is not True]
    rd_open = (trig.get("value") == "richiesta_autorita" and isinstance(rd, dict) and rd.get("examined") is not True)
    refused = isinstance(refusals, list) and bool(refusals)
    if missing_inputs:
        expected = "BLOCCATO_DA_DATI"
    elif stuck_inputs:
        expected = "BLOCCATO_DA_FONTI"
    elif blocking or unexamined or rd_open or refused:
        expected = "PARZIALE"
    else:
        expected = "COMPLETO"
    if outcome != expected:
        why = {"BLOCCATO_DA_DATI": f"dati minimi mancanti o da confermare {missing_inputs}",
               "BLOCCATO_DA_FONTI": f"dati minimi in conflitto o non verificabili {stuck_inputs}",
               "PARZIALE": "dati minimi noti, ma restano voci bloccanti, fonti da consultare non esaminate, la richiesta dell'autorità non esaminata o richieste rifiutate",
               "COMPLETO": "dati minimi noti, nessuna voce bloccante, tutte le fonti esaminate, nessun rifiuto"}[expected]
        errs.append(f"outcome: {outcome} incoerente, le regole portano a {expected} ({why})")
    return errs


def main(argv):
    if len(argv) != 2:
        print("Uso: python3 scripts/validate_enforcement_sheet.py scheda.json", file=sys.stderr)
        return 2
    try:
        plan = json.loads(pathlib.Path(argv[1]).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        print(f"ERRORE lettura scheda: {e}", file=sys.stderr)
        return 2
    errs = validate(plan)
    for e in errs:
        print("ERRORE", e)
    print("FAIL" if errs else "PASS", f"({len(errs)} errori)")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
