#!/usr/bin/env python3
"""Validatore della scheda di lavoro di ai-act-scope (solo libreria standard).

Uso (dalla radice del repo): python3 scripts/validate_scope.py scheda.json

Controlla struttura (chiavi esatte, null al posto dei segnaposto), stati del vocabolario skills-core 0.4.0,
coerenza fra stato ed evidenza, i dati essenziali (soggetto, sistema, mercato) e i fatti sull'ambito SOLO
dichiarati dall'utente o letti in un documento esaminato, gli elementi di fatto per tema (etichette di lavoro,
non l'elenco normativo), documenti citati e fonti da consultare per categoria, domande, rinvii e rifiuti,
l'esito determinato dalle regole e l'assenza di conclusioni su «rientra / non rientra», sulla definizione di
sistema di IA e sulle esclusioni. NON conclude sull'ambito e NON verifica che le fonti dicano quanto riportato.
"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "ai-act-scope"
ROOT = pathlib.Path(__file__).resolve().parents[1]
FATTI = ("soggetto", "sistema", "mercato", "finalita", "stabilimento")
ESSENZIALI = ('sistema', 'mercato', 'soggetto')  # in ordine di priorità delle domande (SKILL, «Domande»)
TEMI = ("funzionamento_dichiarato", "immissione_o_messa_in_servizio", "uso_nell_unione", "output_usato_nell_unione",
        "difesa_o_sicurezza_nazionale", "ricerca_e_sviluppo", "uso_personale_non_professionale", "licenza_libera",
        "autorita_paesi_terzi_o_organizzazioni_internazionali")
TEMI_ALL = set(TEMI) | {"altro"}
DOC_CATEGORIE = {"descrizione_tecnica", "documentazione_commerciale", "contratto", "istruzioni_per_l_uso", "altro"}
FONTI = {"testo_regolamento", "linee_guida_commissione", "atti_ue_modificativi_o_attuativi", "normativa_nazionale"}
LISTS = ("elementi_ambito", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
ELEM_KEYS = {"id", "categoria", "fatto"} | vc.META


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc)
    if not vc.check_header(doc, TOP_KEYS, LISTS, errs):
        return errs
    allowed_rinvii = (vc.repo_skills(ROOT) if skills is None else set(skills)) - {SELF}
    for k in FATTI:
        if not vc.check_fact(doc[k], k, errs):
            return errs
    st = {k: doc[k].get("status") for k in FATTI}
    vc.check_fonti_da_consultare(doc["fonti_da_consultare"], FONTI, errs)
    vc.check_documenti(doc["documenti"], DOC_CATEGORIE, errs)

    seen = []
    for i, e in enumerate(doc["elementi_ambito"], 1):
        lab = f"elemento {i}"
        if not vc.keys_exact(e, ELEM_KEYS, lab, errs):
            continue
        if e.get("categoria") not in TEMI_ALL:
            errs.append(f"{lab}: categoria '{e.get('categoria')}' non ammessa (ammesse: {', '.join(sorted(TEMI_ALL))})")
        elif e["categoria"] != "altro":
            if e["categoria"] in seen:
                errs.append(f"{lab}: tema '{e['categoria']}' duplicato (una voce per tema, salvo 'altro')")
            seen.append(e["categoria"])
        vc.opt_text(e.get("fatto"), f"{lab}: fatto", errs)
        vc.check_meta(e, lab, errs, vc.ITEM_STATUSES, e.get("fatto") is not None)
    vc.unique_ids(doc["elementi_ambito"], "elementi_ambito", errs)

    targets = dict(st)
    for coll in ("elementi_ambito", "documenti", "fonti_da_consultare"):
        for it in doc[coll]:
            if isinstance(it, dict) and isinstance(it.get("id"), str):
                targets.setdefault(it["id"], it.get("status"))
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc)
    vc.check_aux(doc, allowed_rinvii, SELF, errs)

    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    blockers = []
    vc.common_blockers(doc, st, FONTI, blockers)
    el = [e for e in doc["elementi_ambito"] if isinstance(e, dict)]
    if any(e.get("status") not in vc.KNOWN + ("NON_APPLICABILE",) for e in el):
        blockers.append("elementi di fatto sull'ambito mancanti, da confermare o in conflitto")
    if not blocked_data and not blocked_fonti:
        vc.require_all_categories(vc.sources_by_category(doc["fonti_da_consultare"]), FONTI, errs)
        missing = [t for t in TEMI if t not in seen]
        if missing:
            errs.append("elementi_ambito: la scheda operativa ha una voce per ciascun tema (anche MANCANTE); mancano: " + ", ".join(missing))
    vc.check_blocked_sheet(doc, errs, blocked=bool(blocked_data or blocked_fonti), registers=('elementi_ambito',), categories=FONTI)
    vc.decide_outcome(doc["outcome"], errs, blocked_data=blocked_data, blocked_fonti=blocked_fonti, blockers=blockers, doc=doc)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_scope.py", validate))
