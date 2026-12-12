#!/usr/bin/env python3
"""Validatore della scheda di lavoro di ai-act-governance (solo libreria standard).

Uso (dalla radice del repo): python3 scripts/validate_governance.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(soggetto, perimetro organizzativo), gli elementi di governance (inventario dei sistemi, ruoli interni, alfabetizzazione,
politica d'uso, gestione delle modifiche: etichette di lavoro) e l'inventario dei sistemi SOLO come fatti dichiarati o
letti, ciascuno con stato, documenti e fonti da consultare, domande, rinvii e rifiuti, l'esito determinato dalle regole e
l'assenza di giudizi di adeguatezza o sufficienza, di punteggi o livelli di maturità e di priorità (controllo
euristico). NON valuta la governance e NON verifica che i documenti dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "ai-act-governance"
ROOT = pathlib.Path(__file__).resolve().parents[1]
FATTI = ("soggetto", "perimetro")
ESSENZIALI = ('perimetro', 'soggetto')  # in ordine di priorità delle domande (SKILL, «Domande»)
ELEMENTI = {"inventario_dei_sistemi", "ruoli_interni", "alfabetizzazione", "politica_d_uso", "gestione_delle_modifiche", "altro"}
SISTEMA_STATUSES = {"VERIFICATO", "DICHIARATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI"}
DOC_CATEGORIE = {"inventario", "politica_interna", "piano_di_formazione", "riepilogo_formazione", "atto_organizzativo", "altro"}
FONTI = {"testo_regolamento", "linee_guida_commissione", "atti_ue_modificativi_o_attuativi"}
LISTS = ("elementi_governance", "sistemi", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
SISTEMA_KEYS = {"id", "descrizione", "uso", "ruolo_dichiarato", "documenti_ids", "fonti_ids"} | vc.META
EXTRA_KEYS = ("adeguat", "sufficien", "gap", "priorit", "indice", "voto", "giudiz")
GOV = r"(?:alfabetizzazion\w*|formazion\w*|competenz\w*|politic\w*|polic\w*|governance|inventari\w*|ruoli|organizzazion\w*|personale|presidi\w*)"
EXTRA_MERIT = [
    rf"\b{GOV}\b[^.;?]{{0,30}}\b(insufficient\w*|carent\w*|robust\w*|debol\w*|solid\w*|ottimal\w*|eccellent\w*|scars\w*|lacunos\w*|"
    r"complet\w+\s+e\s+(adeguat|sufficient)\w*|a\s+posto|in\s+linea\s+con)",
    r"\b(da\s+migliorare|migliorabil\w+|best\s+practice|buona\s+prassi|buone\s+prassi|buona\s+pratica|buone\s+pratiche|"
    r"priorità\s+(alta|media|bassa)|da\s+rafforzare|da\s+potenziare)\b",
]
MATURITA_RE = re.compile(r"\bmaturit\w*|\bmatur[oaie]\b|\blivello\s+(base|intermedio|avanzato|iniziale|elevato)\b|\b\d+\s*(/|su)\s*\d+\b", re.I)


def governance_text(path, s):
    if MATURITA_RE.search(s):
        return (f"livello o punteggio di maturità in {path}: '{s[:60]}': la skill registra fatti dichiarati o letti, senza "
                "livelli, punteggi né giudizi")
    return None


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEYS, extra_assertive=EXTRA_MERIT + vc.DUTY_MERIT, extra_text_checks=(governance_text,))
    if not vc.check_header(doc, TOP_KEYS, LISTS, errs):
        return errs
    allowed_rinvii = (vc.repo_skills(ROOT) if skills is None else set(skills)) - {SELF}
    for k in FATTI:
        if not vc.check_fact(doc[k], k, errs):
            return errs
    st = {k: doc[k].get("status") for k in FATTI}
    by_id = vc.check_fonti_da_consultare(doc["fonti_da_consultare"], FONTI, errs)
    vc.check_documenti(doc["documenti"], DOC_CATEGORIE, errs)
    docs = vc.doc_index(doc["documenti"])
    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    operational = not blocked_data and not blocked_fonti

    vc.check_register(doc["elementi_governance"], coll="elementi_governance", kind_key="elemento", kinds=ELEMENTI,
                      text_key="fatto", by_id=by_id, docs=docs, errs=errs, operational=operational, repeatable=("altro",),
                      label="elemento di governance")
    for i, s in enumerate(doc["sistemi"], 1):
        lab = f"sistema {i}"
        if not vc.keys_exact(s, SISTEMA_KEYS, lab, errs):
            continue
        if vc.is_placeholder(s.get("descrizione")):
            errs.append(f"{lab}: descrizione reale richiesta (il sistema con le parole dell'utente o dell'inventario)")
        vc.opt_text(s.get("uso"), f"{lab}: uso", errs)
        r = s.get("ruolo_dichiarato")
        if r is not None and r not in vc.RUOLI:
            errs.append(f"{lab}: ruolo_dichiarato '{r}' non ammesso (ammessi: {', '.join(sorted(vc.RUOLI))} oppure null; "
                        "solo come dichiarato o letto)")
        vc.check_meta(s, lab, errs, SISTEMA_STATUSES, True, value_needs_value=False)
        vc.check_documenti_ids(s, docs, lab, errs)
        vc.check_fonti_ids(s.get("fonti_ids"), by_id, lab, errs)
    vc.unique_ids(doc["sistemi"], "sistemi", errs)

    targets = dict(st)
    for coll in ("elementi_governance", "sistemi", "documenti", "fonti_da_consultare"):
        for it in doc[coll]:
            if isinstance(it, dict) and isinstance(it.get("id"), str):
                targets.setdefault(it["id"], it.get("status"))
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=('sistemi',))
    vc.check_aux(doc, allowed_rinvii, SELF, errs)

    blockers = []
    vc.common_blockers(doc, st, FONTI, blockers)
    el = [x for x in doc["elementi_governance"] if isinstance(x, dict)]
    ss = [x for x in doc["sistemi"] if isinstance(x, dict)]
    if any(x.get("status") not in vc.KNOWN + ("NON_APPLICABILE",) for x in el):
        blockers.append("elementi di governance non dichiarati né letti, da confermare o in conflitto")
    if any(x.get("status") not in vc.KNOWN for x in ss):
        blockers.append("sistemi dell'inventario da confermare, non verificabili o in conflitto")
    if operational:
        vc.require_all_categories(vc.sources_by_category(doc["fonti_da_consultare"]), FONTI, errs)
    vc.check_blocked_sheet(doc, errs, blocked=bool(blocked_data or blocked_fonti), registers=('elementi_governance', 'sistemi'), categories=FONTI)
    vc.decide_outcome(doc["outcome"], errs, blocked_data=blocked_data, blocked_fonti=blocked_fonti, blockers=blockers, doc=doc)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_governance.py", validate))
