#!/usr/bin/env python3
"""Validatore della scheda di lavoro di ai-act-prohibited-practices (solo libreria standard).

Uso (dalla radice del repo): python3 scripts/validate_prohibited_practices.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(soggetto, sistema, finalità, contesto d'uso), il registro delle funzionalità SOLO dichiarate dall'utente o lette
in un documento esaminato, ciascuna con il tipo (etichetta di lavoro) e le fonti da consultare, documenti citati,
domande, rinvii e rifiuti, l'esito determinato dalle regole e l'assenza di giudizi su «pratica vietata», su
eccezioni e deroghe. NON giudica se una pratica è vietata e NON verifica che le fonti dicano quanto riportato.
"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "ai-act-prohibited-practices"
ROOT = pathlib.Path(__file__).resolve().parents[1]
FATTI = ("soggetto", "sistema", "finalita", "contesto_uso")
ESSENZIALI = ('sistema', 'finalita', 'contesto_uso', 'soggetto')  # in ordine di priorità delle domande (SKILL, «Domande»)
TIPI = {"elaborazione_dati_biometrici", "analisi_di_emozioni_o_stati_d_animo", "valutazione_o_classificazione_di_persone",
        "previsione_su_comportamenti_di_persone", "influenza_su_scelte_o_comportamenti", "raccolta_di_immagini_del_volto",
        "identificazione_di_persone_a_distanza", "altro"}
FUNZ_STATUSES = {"VERIFICATO", "DICHIARATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "NON_APPLICABILE"}
DOC_CATEGORIE = {"scheda_prodotto", "documentazione_tecnica", "istruzioni_per_l_uso", "contratto", "altro"}
FONTI = {"testo_regolamento", "linee_guida_commissione", "atti_ue_modificativi_o_attuativi", "normativa_nazionale"}
LISTS = ("funzionalita", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
FUNZ_KEYS = {"id", "descrizione", "tipo", "fonti_ids"} | vc.META
# Giudizi sui divieti oltre a quelli comuni: aggettivo senza verbo («funzionalità vietata»), «integra / viola il divieto».
EXTRA_MERIT = [
    r"\b(funzionalit\w+|uso|usi|utilizzo|sistem\w+|pratic\w+)\s+(vietat|proibit|illecit|consentit|lecit)\w*",
    r"\b(integr\w+|viol\w+|configur\w+|realizz\w+)\s+(il\s+|un\s+|i\s+|uno\s+dei\s+)?divie\w+",
    r"\b(non\s+)?(soggett\w+|sottopost\w+)\s+(al|ai)\s+divie\w+",
]


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_assertive=EXTRA_MERIT)
    if not vc.check_header(doc, TOP_KEYS, LISTS, errs):
        return errs
    allowed_rinvii = (vc.repo_skills(ROOT) if skills is None else set(skills)) - {SELF}
    for k in FATTI:
        if not vc.check_fact(doc[k], k, errs):
            return errs
    st = {k: doc[k].get("status") for k in FATTI}
    by_id = vc.check_fonti_da_consultare(doc["fonti_da_consultare"], FONTI, errs)
    vc.check_documenti(doc["documenti"], DOC_CATEGORIE, errs)

    for i, f in enumerate(doc["funzionalita"], 1):
        lab = f"funzionalità {i}"
        if not vc.keys_exact(f, FUNZ_KEYS, lab, errs):
            continue
        if vc.is_placeholder(f.get("descrizione")):
            errs.append(f"{lab}: descrizione reale richiesta (la funzionalità con le parole dell'utente o del documento)")
        if f.get("tipo") not in TIPI:
            errs.append(f"{lab}: tipo '{f.get('tipo')}' non ammesso (ammessi: {', '.join(sorted(TIPI))})")
        vc.check_meta(f, lab, errs, FUNZ_STATUSES, True, value_needs_value=False)
        vc.check_fonti_ids(f.get("fonti_ids"), by_id, lab, errs)
    vc.unique_ids(doc["funzionalita"], "funzionalita", errs)

    targets = dict(st)
    for coll in ("funzionalita", "documenti", "fonti_da_consultare"):
        for it in doc[coll]:
            if isinstance(it, dict) and isinstance(it.get("id"), str):
                targets.setdefault(it["id"], it.get("status"))
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=('funzionalita',))
    vc.check_aux(doc, allowed_rinvii, SELF, errs)

    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    blockers = []
    vc.common_blockers(doc, st, FONTI, blockers)
    fz = [f for f in doc["funzionalita"] if isinstance(f, dict)]
    if not fz or any(f.get("status") not in vc.KNOWN + ("NON_APPLICABILE",) for f in fz):
        blockers.append("registro delle funzionalità vuoto o con voci da confermare o in conflitto")
    if not blocked_data and not blocked_fonti:
        vc.require_all_categories(vc.sources_by_category(doc["fonti_da_consultare"]), FONTI, errs)
    vc.check_blocked_sheet(doc, errs, blocked=bool(blocked_data or blocked_fonti), registers=('funzionalita',), categories=FONTI)
    vc.decide_outcome(doc["outcome"], errs, blocked_data=blocked_data, blocked_fonti=blocked_fonti, blockers=blockers, doc=doc)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_prohibited_practices.py", validate))
