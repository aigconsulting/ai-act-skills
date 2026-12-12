#!/usr/bin/env python3
"""Validatore della scheda di lavoro di ai-act-fria (solo libreria standard).

Uso (dalla radice del repo): python3 scripts/validate_fria.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(soggetto, sistema, processo in cui il sistema è usato), gli altri fatti (ruolo dichiarato, periodo e frequenza d'uso,
valutazione d'impatto sulla protezione dei dati dichiarata), il rinvio a ai-act-operator-roles se il ruolo non è noto e
il rinvio a GDPR-skills/gdpr-dpia SOLO se la sovrapposizione con una DPIA è dichiarata, le categorie di persone, i rischi
dichiarati, letti o proposti dalla skill SENZA valori (niente gravità, probabilità, livelli o numeri), le misure e la
sorveglianza dichiarate o lette (etichette di lavoro), documenti e fonti da consultare, domande, rinvii e rifiuti, l'esito
determinato dalle regole e l'assenza di giudizi sull'obbligo di svolgere la valutazione, sulla gravità o
sull'accettabilità dei rischi (controllo euristico). NON valuta l'impatto e NON verifica che le fonti dicano quanto
riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "ai-act-fria"
ROOT = pathlib.Path(__file__).resolve().parents[1]
DPIA = "GDPR-skills/gdpr-dpia"
EXTERNAL = (DPIA,)
FATTI = ("soggetto", "sistema", "processo", "ruolo_dichiarato", "periodo_uso", "frequenza_uso", "dpia_dichiarata")
ESSENZIALI = ('sistema', 'processo', 'soggetto')  # in ordine di priorità delle domande (SKILL, «Domande»)
CAT_STATUSES = {"VERIFICATO", "DICHIARATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI"}
RISCHIO_STATUSES = CAT_STATUSES | {"PROPOSTA"}
TIPI_MISURA = {"sorveglianza_umana", "meccanismo_di_reclamo", "governance_interna", "misura_di_mitigazione", "altro"}
TIPI_RIPETIBILI = ("misura_di_mitigazione", "altro")
DOC_CATEGORIE = {"descrizione_del_processo", "istruzioni_per_l_uso", "valutazione_precedente", "valutazione_protezione_dati",
                 "procedura_interna", "altro"}
FONTI = {"testo_regolamento", "linee_guida_commissione", "atti_ue_modificativi_o_attuativi"}
LISTS = ("categorie_persone", "rischi", "misure", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
CAT_KEYS = {"id", "descrizione", "documenti_ids", "fonti_ids"} | vc.META
RISCHIO_KEYS = {"id", "descrizione", "categorie_ids", "documenti_ids", "fonti_ids"} | vc.META
EXTRA_KEYS = ("gravit", "severit", "accettab", "tollerab", "valore", "peso", "impatto_", "necessar", "dovut")
# Obbligo di svolgere la valutazione, sovrapposizione con la DPIA decisa dalla skill, oltre ai giudizi comuni.
FRIA = r"(?:fria|valutazion\w+\s+d'impatto(?:\s+sui\s+diritti\s+fondamentali)?)"
EXTRA_MERIT = [
    rf"\b{FRIA}\b[^.;?]{{0,40}}\b(obbligatori\w*|dovut\w*|necessari\w*|non\s+serve|non\s+servono|esclus\w+|esent\w+|"
    r"richiest\w+\s+(dal|dalla|dalle)\s+(regolamento|legge|norm\w+))",
    rf"\b(serve|non\s+serve|va\s+svolt\w+|va\s+fatt\w+|vanno\s+svolt\w+|siete\s+esent\w+|è\s+esent\w+)\b[^.;?]{{0,20}}\b{FRIA}",
    rf"\b(dpia|valutazion\w+\s+d'impatto\s+sulla\s+protezione\s+dei\s+dati)\b[^.;?]{{0,40}}\b(sostituisc\w+|assorb\w+|copre|coprono|"
    r"basta|bastano|vale\s+come|equival\w+|tiene\s+luogo)",
]
GRAVITA_RE = re.compile(r"\b(gravit\w+|grav[ei]|accettabil\w+|inaccettabil\w+|tollerabil\w+|intollerabil\w+|trascurabil\w+|"
                        r"lieve|lievi|moderat[oaie]|elevat[oaie]|marginal[ei])\b", re.I)
DIGIT_RE = re.compile(r"\d")


def fria_text(path, s):
    if GRAVITA_RE.search(s):
        return (f"giudizio di gravità o accettabilità in {path}: '{s[:60]}': la skill registra rischi e misure come dichiarati, "
                "letti o proposti, senza valori né giudizi")
    if re.fullmatch(r"/rischi\[\d+\]/descrizione", path) and DIGIT_RE.search(s):
        return (f"valore numerico nella descrizione di un rischio in {path}: '{s[:60]}': nessun valore, punteggio o scala "
                "(il rischio si descrive con le parole dell'utente o del documento)")
    return None


def check_ids(ids, valid, field, label, errs):
    if not isinstance(ids, list) or any(not isinstance(x, str) for x in ids):
        errs.append(f"{label}: {field} deve essere un elenco di id")
        return []
    for x in ids:
        if x not in valid:
            errs.append(f"{label}: {field} '{x}' non è un id valido")
    return ids


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEYS, extra_assertive=EXTRA_MERIT + vc.DUTY_MERIT, extra_text_checks=(fria_text,))
    if not vc.check_header(doc, TOP_KEYS, LISTS, errs):
        return errs
    allowed_rinvii = (vc.repo_skills(ROOT) if skills is None else set(skills)) - {SELF}
    for k in FATTI:
        if not vc.check_fact(doc[k], k, errs, enum=vc.RUOLI if k == "ruolo_dichiarato" else None,
                             boolean=(k == "dpia_dichiarata")):
            return errs
    st = {k: doc[k].get("status") for k in FATTI}
    by_id = vc.check_fonti_da_consultare(doc["fonti_da_consultare"], FONTI, errs)
    vc.check_documenti(doc["documenti"], DOC_CATEGORIE, errs)
    docs = vc.doc_index(doc["documenti"])
    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    operational = not blocked_data and not blocked_fonti

    cats = {}
    for i, c in enumerate(doc["categorie_persone"], 1):
        lab = f"categoria di persone {i}"
        if not vc.keys_exact(c, CAT_KEYS, lab, errs):
            continue
        if vc.is_placeholder(c.get("descrizione")):
            errs.append(f"{lab}: descrizione reale richiesta (categoria di persone, mai nomi o dati di persone)")
        vc.check_meta(c, lab, errs, CAT_STATUSES, True, value_needs_value=False)
        vc.check_documenti_ids(c, docs, lab, errs)
        vc.check_fonti_ids(c.get("fonti_ids"), by_id, lab, errs)
        if isinstance(c.get("id"), str):
            cats[c["id"]] = c
    vc.unique_ids(doc["categorie_persone"], "categorie_persone", errs)

    rischi = {}
    for i, r in enumerate(doc["rischi"], 1):
        lab = f"rischio {i}"
        if not vc.keys_exact(r, RISCHIO_KEYS, lab, errs):
            continue
        if vc.is_placeholder(r.get("descrizione")):
            errs.append(f"{lab}: descrizione reale richiesta (il rischio con le parole dell'utente o del documento, senza valori)")
        vc.check_meta(r, lab, errs, RISCHIO_STATUSES, True, value_needs_value=False)
        if r.get("status") == "PROPOSTA":
            if r.get("examined") is not False or r.get("note") is None:
                errs.append(f"{lab}: un rischio PROPOSTA dalla skill ha examined false e una nota che dice che è una proposta da "
                            "confermare o scartare (non è un fatto dichiarato né letto)")
        check_ids(r.get("categorie_ids"), cats, "categorie_ids", lab, errs)
        vc.check_documenti_ids(r, docs, lab, errs)
        vc.check_fonti_ids(r.get("fonti_ids"), by_id, lab, errs)
        if isinstance(r.get("id"), str):
            rischi[r["id"]] = r
    vc.unique_ids(doc["rischi"], "rischi", errs)

    vc.check_register(doc["misure"], coll="misure", kind_key="tipo", kinds=TIPI_MISURA, text_key="descrizione", by_id=by_id,
                      docs=docs, errs=errs, operational=operational, repeatable=TIPI_RIPETIBILI, extra_keys={"rischi_ids"},
                      label="misura")
    for i, m in enumerate(doc["misure"], 1):
        if isinstance(m, dict) and "rischi_ids" in m:
            check_ids(m.get("rischi_ids"), rischi, "rischi_ids", f"misura {i}", errs)

    if st["ruolo_dichiarato"] not in vc.KNOWN:
        vc.require_rinvio(doc, "ai-act-operator-roles", "ruolo non dichiarato né letto", errs)
    dpia = doc["dpia_dichiarata"]
    vc.require_rinvio_if(doc, DPIA, dpia.get("status") in vc.KNOWN and dpia.get("value") is True,
                         "l'utente dichiara una valutazione d'impatto sulla protezione dei dati sullo stesso uso", errs)

    targets = dict(st)
    for coll in ("categorie_persone", "rischi", "misure", "documenti", "fonti_da_consultare"):
        for it in doc[coll]:
            if isinstance(it, dict) and isinstance(it.get("id"), str):
                targets.setdefault(it["id"], it.get("status"))
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=('categorie_persone', 'rischi'))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=EXTERNAL)

    blockers = []
    vc.common_blockers(doc, st, FONTI, blockers)
    cc = [c for c in doc["categorie_persone"] if isinstance(c, dict)]
    rr = [r for r in doc["rischi"] if isinstance(r, dict)]
    mm = [m for m in doc["misure"] if isinstance(m, dict)]
    if not cc or any(c.get("status") not in vc.KNOWN for c in cc):
        blockers.append("categorie di persone assenti, da confermare o in conflitto")
    if not rr or any(r.get("status") not in vc.KNOWN for r in rr):
        blockers.append("rischi assenti, proposti e non confermati, da confermare o in conflitto")
    if any(not r.get("categorie_ids") for r in rr):
        blockers.append("rischi non collegati ad alcuna categoria di persone")
    if any(m.get("status") not in vc.KNOWN + ("NON_APPLICABILE",) for m in mm):
        blockers.append("misure o sorveglianza non dichiarate né lette, da confermare o in conflitto")
    if operational:
        vc.require_all_categories(vc.sources_by_category(doc["fonti_da_consultare"]), FONTI, errs)
    vc.check_blocked_sheet(doc, errs, blocked=bool(blocked_data or blocked_fonti), registers=('categorie_persone', 'rischi', 'misure'), categories=FONTI)
    vc.decide_outcome(doc["outcome"], errs, blocked_data=blocked_data, blocked_fonti=blocked_fonti, blockers=blockers, doc=doc)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_fria.py", validate))
