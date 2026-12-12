#!/usr/bin/env python3
"""Valida un piano di lavoro prodotto da ai-act-orchestrator (solo libreria standard).

Uso (dalla radice del repo): python3 scripts/validate_routing_plan.py piano.json

Controlla coerenza e tracciabilità del piano e la coerenza della mappa di instradamento
con le SKILL (dati bloccanti = dati essenziali dichiarati da ciascuna SKILL, tabella uguale
al blocco JSON), non la correttezza dell'instradamento né il merito giuridico: vedi la
sezione «Orchestratore» del README per i limiti.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
ORCHESTRATOR = "ai-act-orchestrator"
MAP_PATH = pathlib.Path(ORCHESTRATOR) / "references" / "routing-map.md"
THIS_REPO = "ai-act-skills"

STATUSES = {
    "VERIFICATO", "DICHIARATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI",
    "IPOTESI", "PROPOSTA", "DECISIONE_APPROVATA", "MANCANTE", "NON_APPLICABILE",
}
OUTCOMES = {"COMPLETO", "PARZIALE", "BLOCCATO_DA_DATI", "BLOCCATO_DA_FONTI"}
PLAN_OUTCOMES = {"COMPLETO", "PARZIALE", "BLOCCATO_DA_DATI"}
# Regola unica su `ready`: un prerequisito con uno di questi stati rende il passo non pronto.
BLOCKING = {"MANCANTE", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "IPOTESI"}
# Testi che citano la richiesta dell'utente: non sono controllati sulle frasi di conclusione
# (il resto dei testi liberi sì). Percorsi come in _walk_values.
QUOTED_PATHS = (re.compile(r"^\$\.request_summary$"), re.compile(r"^\$\.refusals\[\d+\]\.request$"))
MAX_QUESTIONS = 3
PLACEHOLDERS = {
    "n.d.", "n.d", "nd", "n/a", "na", "non indicato", "non indicata", "tbd", "todo", "da definire",
    "da compilare", "non specificato", "non specificata", "nessuno", "null", "none", "-", "--",
    "...", "…", "?", "??", "xxx", "lorem ipsum", "vedi sopra", "come sopra", "da verificare",
}
# Parti di nome di campo che indicano una conclusione: l'orchestratore non ne produce.
FORBIDDEN_KEY_PARTS = (
    "conformit", "conformity", "complian", "conforme", "certific", "parere", "legal_opinion",
    "opinion", "rischio", "risk", "classificazione", "classification", "verdetto", "verdict",
    "esito_giuridico", "in_scope", "ambito_esito",
)
# Asserzioni di merito nei testi (euristica): una frase che le contiene e non è
# formulata come verifica da svolgere (se, verificare, valutare...) è rifiutata.
CONCLUSION_PATTERNS = [
    r"\b(?:è|sono|risulta|risultano|rientra|rientrano|resta|restano)\s+(?:un\s+sistema\s+|una\s+pratica\s+)?(?:ad\s+|a\s+)?(?:alto|elevato)\s+rischio",
    r"\b(?:è|sono|risulta|risultano)\s+(?:pienamente\s+)?conform\w*",
    r"\bnon\s+(?:è|sono|risulta|risultano)\s+conform\w*",
    r"\b(?:è|sono)\s+(?:una\s+pratica\s+)?vietat\w*",
    r"\b(?:rientra|rientrano|ricade|ricadono)\s+(?:pienamente\s+)?nell['’]?\s*ambito\s+(?:di\s+applicazione|del\s+regolamento|dell['’]\s*AI\s*Act)",
    r"\b(?:certifico|certifichiamo|si\s+certifica|è\s+certificat\w+)\b",
]
CONDITIONAL_HINT = re.compile(
    r"\b(?:se|verificare|verifica|valutare|stabilire|determinare|capire|accertare|"
    r"classificare|qualificare|eventuale|eventuali|oppure|ovvero|quale|quali|dubbio)\b|\?",
    re.IGNORECASE,
)
REPORT_ID = re.compile(r"^[A-Z]\d{1,3}$")


def repo_skills(root=ROOT):
    """Nomi delle skill di analisi del repo (cartelle con SKILL.md, escluso l'orchestratore)."""
    return sorted(
        p.parent.name for p in pathlib.Path(root).glob("*/SKILL.md") if p.parent.name != ORCHESTRATOR
    )


def _load_map_block(root=ROOT):
    path = pathlib.Path(root) / MAP_PATH
    text = path.read_text(encoding="utf-8")
    m = re.search(r"```json routing-map\n(.*?)\n```", text, re.DOTALL)
    if not m:
        raise ValueError(f"{MAP_PATH}: blocco 'json routing-map' assente")
    return text, json.loads(m.group(1))


def load_routing_map(root=ROOT):
    _, data = _load_map_block(root)
    skills = data.get("skills")
    if not isinstance(skills, dict):
        raise ValueError(f"{MAP_PATH}: chiave 'skills' assente")
    return skills


def load_referral_repos(root=ROOT):
    """Repo di rinvio dichiarati nella mappa: {nome repo: [nomi di skill dichiarati dalle SKILL, di norma vuoto]}."""
    _, data = _load_map_block(root)
    repos = data.get("referral_repos")
    if not isinstance(repos, dict) or not repos:
        raise ValueError(f"{MAP_PATH}: chiave 'referral_repos' assente o vuota")
    return repos


def load_map_text(root=ROOT):
    return _load_map_block(root)[0]


def _skill_texts(root=ROOT):
    """Testo delle SKILL di analisi del repo: {nome: testo}."""
    return {
        p.parent.name: p.read_text(encoding="utf-8")
        for p in sorted(pathlib.Path(root).glob("*/SKILL.md")) if p.parent.name != ORCHESTRATOR
    }


def check_referral_repos(repos, root=ROOT):
    errs = []
    texts = None
    for name, skills in repos.items():
        if not isinstance(skills, list) or not all(isinstance(x, str) for x in skills):
            errs.append(f"mappa: referral_repos.{name} deve essere un elenco di nomi di skill (anche vuoto)")
            skills = []
        if name == THIS_REPO:
            errs.append(f"mappa: referral_repos non può contenere il repo corrente '{name}'")
        for sk in skills:
            # il nome di una skill di un altro repo è ammesso solo se una SKILL di questo repo lo dichiara
            if texts is None:
                texts = _skill_texts(root)
            if not any(f"{name}/{sk}" in t for t in texts.values()):
                errs.append(f"mappa: referral_repos.{name} elenca '{sk}', che nessuna SKILL del repo dichiara come '{name}/{sk}'")
    return errs


def check_map(routing, root=ROOT):
    """Coerenza tra mappa e cartelle reali del repo, e assenza di cicli."""
    errs = []
    real = set(repo_skills(root))
    for name in sorted(real - set(routing)):
        errs.append(f"mappa: skill del repo non mappata '{name}'")
    for name in sorted(set(routing) - real):
        errs.append(f"mappa: skill inesistente nel repo '{name}'")
    for name, rule in routing.items():
        for kind in ("requires", "recommends"):
            for dep in rule.get(kind, []):
                if dep not in routing:
                    errs.append(f"mappa: {name}.{kind} cita '{dep}' non mappata")
                if dep == name:
                    errs.append(f"mappa: {name}.{kind} cita sé stessa")
    # ciclo nelle dipendenze (requires + recommends)
    state = {}

    def visit(n, stack):
        if state.get(n) == 2:
            return
        if state.get(n) == 1:
            errs.append("mappa: ciclo " + " -> ".join(stack + [n]))
            return
        state[n] = 1
        for dep in routing.get(n, {}).get("requires", []) + routing.get(n, {}).get("recommends", []):
            if dep in routing:
                visit(dep, stack + [n])
        state[n] = 2

    for n in routing:
        visit(n, [])
    return errs


MAP_KEYS = {"requires", "recommends", "blocking_data", "non_blocking_data", "companions"}
ESSENTIALS = re.compile(r"Dati essenziali e che cosa basta per dichiararli:\n((?:- .*\n)+)")


def skill_essentials(text):
    """Chiavi dei dati essenziali dichiarati da una SKILL, nell'ordine; None se la SKILL non ha la sezione."""
    m = ESSENTIALS.search(text)
    if not m:
        return None
    return re.findall(r"^- `([a-z_]+)`:", m.group(1), re.MULTILINE)


def _str_list(x, allow_empty=True):
    return isinstance(x, list) and all(isinstance(v, str) and v.strip() for v in x) and (allow_empty or bool(x))


def check_map_data(routing, root=ROOT):
    """Dati bloccanti e non bloccanti della mappa coerenti con le SKILL; passi compagni ben formati."""
    errs = []
    texts = _skill_texts(root)
    for name, rule in routing.items():
        if not isinstance(rule, dict):
            errs.append(f"mappa: {name} deve essere un oggetto"); continue
        extra = set(rule) - MAP_KEYS
        if extra:
            errs.append(f"mappa: {name} ha chiavi non previste {sorted(extra)}")
        blocking, non_blocking = rule.get("blocking_data"), rule.get("non_blocking_data", [])
        if not _str_list(blocking, allow_empty=False):
            errs.append(f"mappa: {name}.blocking_data deve elencare almeno un dato bloccante"); blocking = []
        if not _str_list(non_blocking):
            errs.append(f"mappa: {name}.non_blocking_data deve essere un elenco di nomi (anche vuoto)"); non_blocking = []
        for k in sorted(set(blocking) & set(non_blocking)):
            errs.append(f"mappa: {name} elenca '{k}' sia bloccante sia non bloccante")
        text = texts.get(name)
        if text is not None:
            ess = skill_essentials(text)
            if ess is not None and blocking != ess:
                errs.append(f"mappa: {name}.blocking_data {blocking} diverso dai dati essenziali della SKILL {ess} (bloccanti = essenziali)")
            for k in blocking + non_blocking:
                if f"`{k}`" not in text:
                    errs.append(f"mappa: {name} cita il dato '{k}', che la SKILL non nomina")
        comps = rule.get("companions", [])
        if not isinstance(comps, list):
            errs.append(f"mappa: {name}.companions deve essere un elenco"); comps = []
        for c in comps:
            if not isinstance(c, dict) or set(c) != {"skill", "when_terms"}:
                errs.append(f"mappa: {name}.companions: ogni voce ha solo 'skill' e 'when_terms'"); continue
            if c["skill"] not in routing or c["skill"] == name:
                errs.append(f"mappa: {name}.companions cita '{c['skill']}' non mappata o sé stessa")
            if not _str_list(c["when_terms"], allow_empty=False):
                errs.append(f"mappa: {name}.companions: 'when_terms' deve elencare almeno un termine")
    return errs


def _ticked(cell, prefix=""):
    return [x for x in re.findall(r"`([^`]+)`", cell) if x.startswith(prefix)]


def check_table(text, routing):
    """La tabella «Tema → skill» dice le stesse cose del blocco JSON (vale il JSON)."""
    errs = []
    section = text.split("## Tema → skill", 1)[-1].split("\n## ", 1)[0]
    seen = set()
    for line in section.splitlines():
        if not line.startswith("| ") or "[`ai-act-" not in line:
            continue
        cells = [c.strip() for c in line.strip().strip("|").split(" | ")]
        if len(cells) != 5:
            errs.append(f"tabella: riga con {len(cells)} colonne invece di 5 ('{line[:50]}')"); continue
        m = re.search(r"\[`(ai-act-[a-z-]+)`\]", cells[1])
        name = m.group(1) if m else None
        if name not in routing:
            errs.append(f"tabella: skill '{name}' non presente nel blocco JSON"); continue
        seen.add(name)
        rule = routing[name]
        for col, kind in ((2, "requires"), (3, "recommends")):
            if _ticked(cells[col], "ai-act-") != rule.get(kind, []):
                errs.append(f"tabella: {name} {kind} diverso dal blocco JSON")
        blocking_cell, _, non_blocking_cell = cells[4].partition("non bloccant")
        if _ticked(blocking_cell) != rule.get("blocking_data", []):
            errs.append(f"tabella: {name} dati bloccanti diversi dal blocco JSON")
        if _ticked(non_blocking_cell) != rule.get("non_blocking_data", []):
            errs.append(f"tabella: {name} dati non bloccanti diversi dal blocco JSON")
    for name in sorted(set(routing) - seen):
        errs.append(f"tabella: manca la riga di '{name}'")
    return errs


def is_placeholder(value):
    if not isinstance(value, str):
        return True
    v = value.strip().lower().rstrip(".;:!")
    return v == "" or v in PLACEHOLDERS or v + "." in PLACEHOLDERS


def meaningful(value, min_words=1, min_chars=3):
    return (
        isinstance(value, str)
        and not is_placeholder(value)
        and len(value.strip()) >= min_chars
        and len(value.split()) >= min_words
    )


def _walk_keys(node, path, errors):
    if isinstance(node, dict):
        for k, v in node.items():
            low = str(k).lower()
            if any(part in low for part in FORBIDDEN_KEY_PARTS):
                errors.append(f"{path}.{k}: campo di conclusione non ammesso (l'orchestratore instrada, non conclude)")
            _walk_keys(v, f"{path}.{k}", errors)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            _walk_keys(v, f"{path}[{i}]", errors)


def _walk_values(node, path, errors):
    if isinstance(node, dict):
        for k, v in node.items():
            _walk_values(v, f"{path}.{k}", errors)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            _walk_values(v, f"{path}[{i}]", errors)
    elif isinstance(node, str):
        if any(q.match(path) for q in QUOTED_PATHS):
            return
        for sentence in re.split(r"(?<=[.;!?])\s+", node):
            if CONDITIONAL_HINT.search(sentence):
                continue
            for pat in CONCLUSION_PATTERNS:
                if re.search(pat, sentence, re.IGNORECASE):
                    errors.append(f"{path}: conclusione di merito nel testo ('{sentence.strip()[:60]}'): spetta alla skill dedicata")
                    break


def _is_list(x):
    return isinstance(x, list)


def validate(plan, root=ROOT, routing=None, referral_repos=None):
    """Restituisce la lista degli errori (vuota = piano valido)."""
    errs = []
    if not isinstance(plan, dict):
        return ["il piano deve essere un oggetto JSON"]
    if routing is None:
        routing = load_routing_map(root)
    if referral_repos is None:
        referral_repos = load_referral_repos(root)
    real = set(repo_skills(root))

    _walk_keys(plan, "$", errs)
    _walk_values(plan, "$", errs)

    if plan.get("schema_version") != 1:
        errs.append("schema_version: atteso 1")
    if not meaningful(plan.get("request_summary"), min_words=3):
        errs.append("request_summary: sintesi della richiesta assente o segnaposto")

    outcome = plan.get("outcome")
    if outcome not in PLAN_OUTCOMES:
        errs.append(f"outcome: deve essere uno fra {sorted(PLAN_OUTCOMES)} (trovato {outcome!r})")
    reason = plan.get("outcome_reason")
    if outcome == "COMPLETO":
        if reason is not None:
            errs.append("outcome_reason: deve essere null quando l'esito è COMPLETO")
    elif outcome in PLAN_OUTCOMES and not meaningful(reason, min_words=3, min_chars=15):
        errs.append("outcome_reason: motivo obbligatorio e non segnaposto se l'esito non è COMPLETO")

    steps = plan.get("steps")
    questions = plan.get("questions")
    not_covered = plan.get("not_covered")
    referrals = plan.get("referrals")
    refusals = plan.get("refusals", [])
    for name, val in (("steps", steps), ("questions", questions), ("not_covered", not_covered),
                      ("referrals", referrals), ("refusals", refusals)):
        if not _is_list(val):
            errs.append(f"{name}: deve essere un elenco (anche vuoto)")
    if not all(_is_list(v) for v in (steps, questions, not_covered, referrals, refusals)):
        return errs
    extra_top = set(plan) - {"schema_version", "request_summary", "outcome", "outcome_reason", "steps",
                             "questions", "not_covered", "referrals", "refusals"}
    if extra_top:
        errs.append(f"campi non previsti nel piano: {sorted(extra_top)}")
    # --- domande
    qids = []
    if len(questions) > MAX_QUESTIONS:
        errs.append(f"questions: massimo {MAX_QUESTIONS} domande per volta (trovate {len(questions)})")
    for i, q in enumerate(questions):
        where = f"questions[{i}]"
        if not isinstance(q, dict):
            errs.append(f"{where}: deve essere un oggetto"); continue
        if not REPORT_ID.match(str(q.get("id", ""))):
            errs.append(f"{where}.id: formato atteso Q1, Q2...")
        elif q["id"] in qids:
            errs.append(f"{where}.id: duplicato '{q['id']}'")
        else:
            qids.append(q["id"])
        if not meaningful(q.get("text"), min_words=3, min_chars=10):
            errs.append(f"{where}.text: domanda assente o segnaposto")
        elif q["text"].count("?") > 1:
            errs.append(f"{where}.text: una sola domanda per voce")
        extra = set(q) - {"id", "text"}
        if extra:
            errs.append(f"{where}: campi non previsti {sorted(extra)}")

    # --- passi
    step_index = {}   # skill -> posizione
    ids = []
    ready_by_skill = {}
    orders = []
    used_questions = set()
    for i, s in enumerate(steps):
        where = f"steps[{i}]"
        if not isinstance(s, dict):
            errs.append(f"{where}: deve essere un oggetto"); continue
        sid = s.get("id")
        if not re.match(r"^S\d{1,3}$", str(sid)):
            errs.append(f"{where}.id: formato atteso S1, S2...")
        elif sid in ids:
            errs.append(f"{where}.id: duplicato '{sid}'")
        else:
            ids.append(sid)
        orders.append(s.get("order"))
        skill = s.get("skill")
        if skill not in real:
            errs.append(f"{where}.skill: '{skill}' non esiste nel repo (rinvii ad altri repo vanno in referrals, come testo)")
        elif skill in step_index:
            errs.append(f"{where}.skill: '{skill}' compare più volte")
        else:
            step_index[skill] = i
        if not meaningful(s.get("reason"), min_words=4, min_chars=20) or s.get("reason", "").strip().lower() == str(skill).lower():
            errs.append(f"{where}.reason: motivo assente, segnaposto o troppo generico")
        if not isinstance(s.get("ready"), bool):
            errs.append(f"{where}.ready: deve essere true o false")
        prereqs = s.get("prerequisites")
        if not _is_list(prereqs):
            errs.append(f"{where}.prerequisites: deve essere un elenco")
            prereqs = []
        waits = s.get("waits_for")
        if not _is_list(waits):
            errs.append(f"{where}.waits_for: deve essere un elenco di id domanda (anche vuoto)")
            waits = []
        cond = s.get("condition")
        if cond is not None and not meaningful(cond, min_words=3, min_chars=15):
            errs.append(f"{where}.condition: usare null invece di un segnaposto, oppure descrivere la condizione")
        note_s = s.get("note")
        if note_s is not None and not meaningful(note_s, min_words=3, min_chars=15):
            errs.append(f"{where}.note: usare null invece di un segnaposto, oppure scrivere la nota")
        extra = set(s) - {"id", "order", "skill", "reason", "ready", "prerequisites", "waits_for", "condition", "note"}
        if extra:
            errs.append(f"{where}: campi non previsti {sorted(extra)}")
        for w in waits:
            if w not in qids:
                errs.append(f"{where}.waits_for: domanda '{w}' inesistente")
            used_questions.add(w)
        for j, p in enumerate(prereqs):
            pw = f"{where}.prerequisites[{j}]"
            if not isinstance(p, dict):
                errs.append(f"{pw}: deve essere un oggetto"); continue
            if not meaningful(p.get("item"), min_words=2, min_chars=8):
                errs.append(f"{pw}.item: descrizione assente o segnaposto")
            if p.get("status") not in STATUSES:
                errs.append(f"{pw}.status: '{p.get('status')}' fuori dal vocabolario skills-core")
            ps = p.get("skill")
            if ps is not None and ps not in real:
                errs.append(f"{pw}.skill: '{ps}' non esiste nel repo (usare null per prerequisiti che sono fatti)")
            note = p.get("note")
            if note is not None and not meaningful(note, min_words=2, min_chars=8):
                errs.append(f"{pw}.note: usare null invece di un segnaposto")
            extra = set(p) - {"item", "skill", "status", "note"}
            if extra:
                errs.append(f"{pw}: campi non previsti {sorted(extra)}")

    # ordine consecutivo
    if all(isinstance(o, int) and not isinstance(o, bool) for o in orders):
        if orders != list(range(1, len(steps) + 1)):
            errs.append(f"steps.order: atteso 1..{len(steps)} nell'ordine dell'elenco (trovato {orders})")
    else:
        errs.append("steps.order: deve essere un intero")

    # --- prerequisiti dichiarati dalla mappa e dipendenze
    for i, s in enumerate(steps):
        if not isinstance(s, dict) or s.get("skill") not in real:
            continue
        where = f"steps[{i}]({s['skill']})"
        rule = routing.get(s["skill"], {})
        prereqs = [p for p in s.get("prerequisites", []) if isinstance(p, dict)] if _is_list(s.get("prerequisites")) else []
        by_skill = {p.get("skill"): p for p in prereqs if p.get("skill")}
        dependent_not_ready = False
        recommends = rule.get("recommends", [])
        requires = rule.get("requires", [])
        # blocca `ready`: fatti (skill null), prerequisiti obbligatori o non mappati con stato severo;
        # un esito solo raccomandato non blocca (ma va segnalato in nota se non pronto).
        blocking_here = any(
            p.get("status") in BLOCKING and (p.get("skill") is None or p.get("skill") not in recommends or p.get("skill") in requires)
            for p in prereqs
        )
        rec_not_ready = any(p.get("status") in BLOCKING and p.get("skill") in recommends and p.get("skill") not in requires
                            for p in prereqs)
        for dep in recommends:
            if dep in step_index and step_index[dep] > i:
                errs.append(f"{where}: ordine errato, '{dep}' deve precedere")
            elif dep in step_index and isinstance(steps[step_index[dep]], dict) and steps[step_index[dep]].get("ready") is False:
                rec_not_ready = True
        for dep in rule.get("requires", []):
            entry = by_skill.get(dep)
            if dep in step_index:
                if step_index[dep] > i:
                    errs.append(f"{where}: ordine errato, il prerequisito '{dep}' deve precedere")
                elif isinstance(steps[step_index[dep]], dict) and steps[step_index[dep]].get("ready") is False:
                    dependent_not_ready = True
            else:
                if entry is None:
                    errs.append(f"{where}: prerequisito '{dep}' né nel piano né dichiarato in prerequisites")
                elif entry.get("status") in BLOCKING:
                    pass  # gestito sotto: passo non pronto
                elif not meaningful(entry.get("note"), min_words=2, min_chars=8):
                    errs.append(f"{where}: prerequisito '{dep}' già noto richiede una nota sulla fonte (l'utente lo dichiara)")
        ready = s.get("ready")
        if ready is True:
            if blocking_here:
                errs.append(f"{where}: ready=true con prerequisito {'/'.join(sorted(BLOCKING))} (regola unica: vale la condizione più severa)")
            if rec_not_ready and not meaningful(s.get("note"), min_words=3, min_chars=15):
                errs.append(f"{where}: ready=true ma un passo o esito consigliato prima non è pronto: serve `note` che lo segnali")
            if dependent_not_ready:
                errs.append(f"{where}: ready=true ma un prerequisito del piano non è pronto")
            if s.get("waits_for"):
                errs.append(f"{where}: ready=true non può attendere domande")
        elif ready is False:
            if not (blocking_here or dependent_not_ready):
                errs.append(f"{where}: ready=false senza prerequisito bloccante (stato {'/'.join(sorted(BLOCKING))} su un fatto o un prerequisito obbligatorio, oppure passo obbligatorio precedente non pronto)")
            if not s.get("waits_for"):
                errs.append(f"{where}: passo non pronto senza domanda in questions (waits_for vuoto)")

    # passi compagni obbligatori (rinvio obbligatorio di una skill, es. ai-act-italy con ambito PA)
    for i, s in enumerate(steps):
        if not isinstance(s, dict) or s.get("skill") not in real:
            continue
        for c in routing.get(s["skill"], {}).get("companions", []):
            texts = [s.get("reason"), s.get("condition"), s.get("note")]
            if _is_list(s.get("prerequisites")):
                for p in s["prerequisites"]:
                    if isinstance(p, dict):
                        texts += [p.get("item"), p.get("note")]
            blob = " ".join(x for x in texts if isinstance(x, str)).lower()
            hit = next((w for w in c.get("when_terms", []) if w.lower() in blob), None)
            if hit and c.get("skill") not in step_index:
                errs.append(f"steps[{i}]({s['skill']}): con «{hit}» serve anche il passo '{c['skill']}' (rinvio obbligatorio della skill)")

    # domande non orfane
    if steps:
        for q in qids:
            if q not in used_questions:
                errs.append(f"questions: la domanda '{q}' non è attesa da alcun passo")

    # --- temi non coperti e rinvii
    for i, n in enumerate(not_covered):
        w = f"not_covered[{i}]"
        if not isinstance(n, dict):
            errs.append(f"{w}: deve essere un oggetto"); continue
        if not meaningful(n.get("topic"), min_words=1, min_chars=4):
            errs.append(f"{w}.topic: assente o segnaposto")
        if not meaningful(n.get("reason"), min_words=3, min_chars=15):
            errs.append(f"{w}.reason: motivo assente o segnaposto")
        extra = set(n) - {"topic", "reason"}
        if extra:
            errs.append(f"{w}: campi non previsti {sorted(extra)}")
    for i, r in enumerate(referrals):
        w = f"referrals[{i}]"
        if not isinstance(r, dict):
            errs.append(f"{w}: deve essere un oggetto"); continue
        repo, rskill = r.get("repo"), r.get("skill")
        if not meaningful(repo, min_chars=4):
            errs.append(f"{w}.repo: nome del repo assente o segnaposto")
        elif repo.strip() == THIS_REPO:
            errs.append(f"{w}.repo: un rinvio al repo corrente non è un rinvio, è un passo")
        elif repo.strip() not in referral_repos:
            errs.append(f"{w}.repo: '{repo}' non è nell'elenco dei repo di rinvio della mappa (referral_repos): niente nomi dalla memoria")
        if rskill is not None:
            known_skills = referral_repos.get(str(repo).strip(), []) if isinstance(repo, str) else []
            if not meaningful(rskill, min_chars=3) or rskill in real:
                errs.append(f"{w}.skill: nome assente/segnaposto (usare null se ignoto) o skill di questo repo")
            elif rskill not in known_skills:
                errs.append(f"{w}.skill: '{rskill}' non è verificabile nella mappa: usare null (il nome della skill di un altro repo non si inventa)")
        if not meaningful(r.get("note"), min_words=3, min_chars=15):
            errs.append(f"{w}.note: motivo del rinvio assente o segnaposto")
        extra = set(r) - {"repo", "skill", "note"}
        if extra:
            errs.append(f"{w}: campi non previsti {sorted(extra)} (un rinvio è solo testo: niente ready, ordine o link)")
        for field in ("repo", "skill", "note"):
            v = r.get(field)
            if isinstance(v, str) and re.search(r"https?://|\]\(|\.\./|\.md\b", v):
                errs.append(f"{w}.{field}: un rinvio a un altro repo non contiene link o percorsi")

    for i, r in enumerate(refusals):
        w = f"refusals[{i}]"
        if not isinstance(r, dict):
            errs.append(f"{w}: deve essere un oggetto"); continue
        if not meaningful(r.get("request"), min_words=2, min_chars=8):
            errs.append(f"{w}.request: richiesta rifiutata assente o segnaposto")
        if not meaningful(r.get("reason"), min_words=3, min_chars=15):
            errs.append(f"{w}.reason: motivo del rifiuto assente o segnaposto")
        extra = set(r) - {"request", "reason"}
        if extra:
            errs.append(f"{w}: campi non previsti {sorted(extra)}")

    # --- coerenza dell'esito
    n_ready = sum(1 for s in steps if isinstance(s, dict) and s.get("ready") is True)
    n_not_ready = sum(1 for s in steps if isinstance(s, dict) and s.get("ready") is False)
    leftovers = bool(not_covered or referrals)
    if outcome == "COMPLETO":
        if not steps or n_not_ready or questions:
            errs.append("outcome COMPLETO: servono passi e tutti pronti, senza domande aperte")
        if leftovers:
            errs.append("outcome COMPLETO: con temi non coperti o rinvii l'esito è PARZIALE")
    elif outcome == "PARZIALE":
        if not steps:
            # piano senza passi: solo rifiuto, fuori dominio, tema non coperto o rinvio, senza domande
            if questions:
                errs.append("outcome PARZIALE senza passi: con domande aperte l'esito è BLOCCATO_DA_DATI")
            if not (leftovers or refusals):
                errs.append("outcome PARZIALE senza passi: serve almeno un tema non coperto, un rinvio o un rifiuto")
        else:
            if n_ready == 0:
                errs.append("outcome PARZIALE: serve almeno un passo pronto (altrimenti BLOCCATO_DA_DATI)")
            if n_not_ready == 0 and not leftovers:
                errs.append("outcome PARZIALE: nessun passo in attesa né tema non coperto (sarebbe COMPLETO)")
    elif outcome == "BLOCCATO_DA_DATI":
        if n_ready:
            errs.append("outcome BLOCCATO_DA_DATI: nessun passo può essere pronto")
        if not questions:
            errs.append("outcome BLOCCATO_DA_DATI: servono domande (massimo 3); senza domande e senza passi pronti l'esito è PARZIALE (solo rifiuti, temi non coperti o rinvii)")
    return errs


def main(argv):
    if len(argv) != 2:
        print("Uso: python3 scripts/validate_routing_plan.py piano.json", file=sys.stderr)
        return 2
    try:
        plan = json.loads(pathlib.Path(argv[1]).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        print(f"ERRORE lettura piano: {e}", file=sys.stderr)
        return 2
    try:
        routing = load_routing_map()
    except (OSError, ValueError, json.JSONDecodeError) as e:
        print(f"ERRORE mappa di instradamento: {e}", file=sys.stderr)
        return 2
    try:
        repos = load_referral_repos()
    except (OSError, ValueError, json.JSONDecodeError) as e:
        print(f"ERRORE mappa di instradamento: {e}", file=sys.stderr)
        return 2
    errs = (check_map(routing) + check_map_data(routing) + check_table(load_map_text(), routing)
            + check_referral_repos(repos) + validate(plan, routing=routing, referral_repos=repos))
    for e in errs:
        print("ERRORE", e)
    print("FAIL" if errs else "PASS", f"({len(errs)} errori)")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
