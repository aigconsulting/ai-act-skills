#!/usr/bin/env python3
"""Validatore della scheda di lavoro di ai-act-gpai (solo libreria standard).

Uso (dalla radice del repo): python3 scripts/validate_gpai.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(soggetto, modello, ruolo dichiarato rispetto al modello), il rinvio a ai-act-operator-roles se il ruolo non è noto, i
fatti sul modello (fornitore, modalità di rilascio, documentazione, policy sul diritto d'autore, sintesi dei dati di
addestramento, altri fatti) SOLO come dichiarati dall'utente o letti in un documento esaminato, documenti e fonti da
consultare, domande, rinvii e rifiuti, l'esito determinato dalle regole e l'assenza di qualificazioni del modello, di
riferimenti al «rischio sistemico», a soglie e a valori di calcolo fuori dai campi di fonte (controllo euristico).
NON qualifica il modello e NON verifica che i documenti dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "ai-act-gpai"
ROOT = pathlib.Path(__file__).resolve().parents[1]
FATTI = ("soggetto", "modello", "ruolo_dichiarato")
ESSENZIALI = ('modello', 'ruolo_dichiarato', 'soggetto')  # in ordine di priorità delle domande (SKILL, «Domande»)
RUOLI_MODELLO = {"fornitore_del_modello", "fornitore_a_valle", "rappresentante_autorizzato", "deployer"}
ELEMENTI = {"fornitore_del_modello", "modalita_di_rilascio", "documentazione_del_modello", "policy_sul_diritto_d_autore",
            "sintesi_dei_dati_di_addestramento", "altro"}
DOC_CATEGORIE = {"scheda_del_modello", "documentazione_del_modello", "policy_diritto_d_autore", "sintesi_dati_addestramento",
                 "licenza", "condizioni_d_uso", "altro"}
FONTI = {"testo_regolamento", "linee_guida_commissione", "codici_di_buone_pratiche", "atti_ue_modificativi_o_attuativi"}
LISTS = ("fatti_modello", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
EXTRA_KEYS = ("sistemic", "soglia", "flop", "calcolo", "designaz", "esenzion", "open_source_esente")
# Qualificazione del modello ed esenzioni, oltre ai giudizi comuni.
GENERALE = r"modell\w+\s+(?:di\s+)?(?:ia\s+|intelligenza artificiale\s+)?(?:per\s+|ad\s+|a\s+)?(?:finalità|uso|scopo|scopi)\s+general\w+"
EXTRA_MERIT = [
    rf"\b(è|sono|risulta|risultano|sarebbe|sarebbero|si qualifica\w*|va qualificat\w+|costituisce|costituiscono|rientra\s+tra\s+i)\s+"
    rf"(come\s+)?(un\s+|i\s+|dei\s+)?{GENERALE}",
    rf"\bnon\s+(è|sono|risulta|risultano|costituisce)\s+(un\s+)?{GENERALE}",
    r"\b(open\s*source|licenz\w+\s+(libera|aperta|gratuita))\b[^.;?]{0,40}\b(esent\w+|esoner\w+|escluso|esclusa|non soggett\w+|basta|bastano)\b",
    r"\b(esent\w+|esoner\w+)\b[^.;?]{0,30}\b(obbligh\w*|obbligo|documentazione|policy|sintesi)\b",
]
SISTEMICO_RE = re.compile(r"\brischi\w*\s+sistemic\w*", re.I)
CALCOLO_RE = re.compile(r"\bflops?\b|\b10\s*(\^|\*\*)\s*\d{1,2}\b|\b\d+(?:[.,]\d+)?\s*[eE]\s*\+?\d{2}\b|\bsogli\w+", re.I)


def gpai_text(path, s):
    if SISTEMICO_RE.search(s):
        return (f"riferimento al rischio sistemico fuori da un campo di fonte in {path}: la skill non qualifica il modello; "
                "il tema si nomina solo in refused/not_covered o come si legge nella fonte esaminata")
    if CALCOLO_RE.search(s):
        return (f"soglia o valore di calcolo fuori da un campo di fonte in {path}: nessuna soglia a memoria; un valore si riporta "
                "solo come si legge nella fonte esaminata (source_ref, riferimento_fonte, riportato)")
    return None


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEYS, extra_assertive=EXTRA_MERIT, extra_text_checks=(gpai_text,))
    if not vc.check_header(doc, TOP_KEYS, LISTS, errs):
        return errs
    allowed_rinvii = (vc.repo_skills(ROOT) if skills is None else set(skills)) - {SELF}
    for k in FATTI:
        if not vc.check_fact(doc[k], k, errs, enum=RUOLI_MODELLO if k == "ruolo_dichiarato" else None):
            return errs
    st = {k: doc[k].get("status") for k in FATTI}
    by_id = vc.check_fonti_da_consultare(doc["fonti_da_consultare"], FONTI, errs)
    vc.check_documenti(doc["documenti"], DOC_CATEGORIE, errs)
    docs = vc.doc_index(doc["documenti"])
    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    operational = not blocked_data and not blocked_fonti

    vc.check_register(doc["fatti_modello"], coll="fatti_modello", kind_key="elemento", kinds=ELEMENTI, text_key="fatto",
                      by_id=by_id, docs=docs, errs=errs, operational=operational, repeatable=("altro",), label="fatto sul modello")

    if st["ruolo_dichiarato"] not in vc.KNOWN:
        vc.require_rinvio(doc, "ai-act-operator-roles", "ruolo rispetto al modello non dichiarato né letto", errs)

    targets = dict(st)
    for coll in ("fatti_modello", "documenti", "fonti_da_consultare"):
        for it in doc[coll]:
            if isinstance(it, dict) and isinstance(it.get("id"), str):
                targets.setdefault(it["id"], it.get("status"))
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc)
    vc.check_aux(doc, allowed_rinvii, SELF, errs)

    blockers = []
    vc.common_blockers(doc, st, FONTI, blockers)
    fm = [f for f in doc["fatti_modello"] if isinstance(f, dict)]
    if any(f.get("status") not in vc.KNOWN + ("NON_APPLICABILE",) for f in fm):
        blockers.append("fatti sul modello non dichiarati né letti, da confermare o in conflitto")
    if operational:
        vc.require_all_categories(vc.sources_by_category(doc["fonti_da_consultare"]), FONTI, errs)
    vc.check_blocked_sheet(doc, errs, blocked=bool(blocked_data or blocked_fonti), registers=('fatti_modello',), categories=FONTI)
    vc.decide_outcome(doc["outcome"], errs, blocked_data=blocked_data, blocked_fonti=blocked_fonti, blockers=blockers, doc=doc)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_gpai.py", validate))
