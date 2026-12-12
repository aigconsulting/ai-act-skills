#!/usr/bin/env python3
"""Validatore della scheda di lavoro di ai-act-risk-classifier (solo libreria standard).

Uso (dalla radice del repo): python3 scripts/validate_risk_classifier.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(soggetto, sistema, finalità prevista, settore), i fatti pertinenti, le categorie con la classificazione SOLO
dichiarata dall'utente o letta in un documento esaminato (mai decisa dalla skill), ciascuna con i fatti e le fonti
da consultare, documenti citati, domande, rinvii e rifiuti, l'esito determinato dalle regole e l'assenza di
classificazioni decise dalla skill, di eccezioni applicate e di elenchi di ambiti scritti a memoria (controllo
euristico). NON classifica il sistema e NON verifica che le fonti dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "ai-act-risk-classifier"
ROOT = pathlib.Path(__file__).resolve().parents[1]
FATTI = ("soggetto", "sistema", "finalita_prevista", "settore")
ESSENZIALI = ('sistema', 'finalita_prevista', 'settore', 'soggetto')  # in ordine di priorità delle domande (SKILL, «Domande»)
FATTI_CATEGORIE = {"componente_di_sicurezza_o_prodotto_normato", "ambito_d_uso", "persone_interessate", "effetti_su_decisioni",
                   "profilazione", "interazione_con_persone", "contenuti_generati_o_manipolati", "capacita_generali_del_modello",
                   "altro"}
CATEGORIE = ("alto_rischio_componente_o_prodotto", "alto_rischio_ambito_d_uso", "trasparenza", "modello_uso_generale")
CATEGORIE_ALL = set(CATEGORIE) | {"altra"}
DICHIARAZIONI = {"dichiarata_applicabile", "dichiarata_non_applicabile"}
DOC_CATEGORIE = {"valutazione_interna", "documentazione_tecnica", "dichiarazione_del_fornitore", "istruzioni_per_l_uso", "altro"}
FONTI = {"testo_regolamento", "linee_guida_commissione", "atti_ue_modificativi_o_attuativi", "normativa_armonizzazione_ue"}
LISTS = ("fatti_pertinenti", "dichiarazioni_categoria", "documenti", "fonti_da_consultare", "questions", "rinvii",
         "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
FATTO_KEYS = {"id", "categoria", "fatto"} | vc.META
DICH_KEYS = {"id", "categoria", "dichiarazione", "deroga_dichiarata", "fatti_ids", "fonti_ids"} | vc.META

# Elenco di ambiti scritto a memoria: tre o più ambiti nominati nello stesso testo (euristico). Un settore dichiarato
# dall'utente nomina un ambito solo; l'elenco si legge nella fonte esaminata (campi di fonte).
AREE = [r"biometri\w+", r"infrastruttur\w+\s+critic\w+", r"\bistruzione\b|formazione professionale",
        r"\boccupazione\b|selezione del personale|gestione dei lavoratori", r"servizi\s+(pubblici\s+)?essenziali|prestazioni sociali",
        r"merito creditizio|affidabilità creditizia", r"\bassicura\w+", r"attività di contrasto|forze dell'ordine",
        r"migrazion\w+|\basilo\b|frontier\w+", r"amministrazione della giustizia|autorità giudiziari\w+",
        r"elezion\w+|processi democratici"]


def annex_list(path, s):
    if sum(1 for a in AREE if re.search(a, s, re.I)) >= 3:
        return (f"elenco di ambiti scritto a memoria in {path}: la scheda non riporta l'elenco degli ambiti del regolamento; "
                "si indica la fonte da consultare e si riporta solo ciò che l'utente dichiara o che si legge nella fonte esaminata")
    return None


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_text_checks=(annex_list,))
    if not vc.check_header(doc, TOP_KEYS, LISTS, errs):
        return errs
    allowed_rinvii = (vc.repo_skills(ROOT) if skills is None else set(skills)) - {SELF}
    for k in FATTI:
        if not vc.check_fact(doc[k], k, errs):
            return errs
    st = {k: doc[k].get("status") for k in FATTI}
    by_id = vc.check_fonti_da_consultare(doc["fonti_da_consultare"], FONTI, errs)
    vc.check_documenti(doc["documenti"], DOC_CATEGORIE, errs)

    for i, f in enumerate(doc["fatti_pertinenti"], 1):
        lab = f"fatto pertinente {i}"
        if not vc.keys_exact(f, FATTO_KEYS, lab, errs):
            continue
        if f.get("categoria") not in FATTI_CATEGORIE:
            errs.append(f"{lab}: categoria '{f.get('categoria')}' non ammessa (ammesse: {', '.join(sorted(FATTI_CATEGORIE))})")
        vc.opt_text(f.get("fatto"), f"{lab}: fatto", errs)
        vc.check_meta(f, lab, errs, vc.ITEM_STATUSES, f.get("fatto") is not None)
    fatti_ids = vc.unique_ids(doc["fatti_pertinenti"], "fatti_pertinenti", errs)

    seen = []
    for i, d in enumerate(doc["dichiarazioni_categoria"], 1):
        lab = f"categoria {i}"
        if not vc.keys_exact(d, DICH_KEYS, lab, errs):
            continue
        cat = d.get("categoria")
        if cat not in CATEGORIE_ALL:
            errs.append(f"{lab}: categoria '{cat}' non ammessa (ammesse: {', '.join(sorted(CATEGORIE_ALL))})")
        elif cat != "altra":
            if cat in seen:
                errs.append(f"{lab}: categoria '{cat}' duplicata (una voce per categoria, salvo 'altra')")
            seen.append(cat)
        dv = d.get("dichiarazione")
        if dv is not None and dv not in DICHIARAZIONI:
            errs.append(f"{lab}: dichiarazione '{dv}' non ammessa (ammesse: {', '.join(sorted(DICHIARAZIONI))} oppure null): "
                        "la skill registra solo la classificazione dichiarata o letta")
        vc.check_meta(d, lab, errs, vc.FACT_STATUSES, dv is not None)
        dg = d.get("deroga_dichiarata")
        if dg is not None and not isinstance(dg, bool):
            errs.append(f"{lab}: deroga_dichiarata deve essere true, false o null (come dichiarata o letta)")
        elif dg is not None and d.get("status") not in vc.KNOWN:
            errs.append(f"{lab}: deroga_dichiarata solo con una classificazione dichiarata o letta (DICHIARATO o VERIFICATO); "
                        "la skill non applica eccezioni né deroghe")
        ids = d.get("fatti_ids")
        if not isinstance(ids, list) or any(not isinstance(x, str) for x in ids):
            errs.append(f"{lab}: fatti_ids deve essere un elenco di id di fatti_pertinenti (anche vuoto)")
        else:
            for x in ids:
                if x not in fatti_ids:
                    errs.append(f"{lab}: fatti_ids '{x}' non è l'id di un fatto pertinente")
        vc.check_fonti_ids(d.get("fonti_ids"), by_id, lab, errs)
    vc.unique_ids(doc["dichiarazioni_categoria"], "dichiarazioni_categoria", errs)

    targets = dict(st)
    for coll in ("fatti_pertinenti", "dichiarazioni_categoria", "documenti", "fonti_da_consultare"):
        for it in doc[coll]:
            if isinstance(it, dict) and isinstance(it.get("id"), str):
                targets.setdefault(it["id"], it.get("status"))
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=('fatti_pertinenti',))
    vc.check_aux(doc, allowed_rinvii, SELF, errs)

    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    blockers = []
    vc.common_blockers(doc, st, FONTI, blockers)
    fp = [f for f in doc["fatti_pertinenti"] if isinstance(f, dict)]
    if any(f.get("status") not in vc.KNOWN + ("NON_APPLICABILE",) for f in fp):
        blockers.append("fatti pertinenti mancanti, da confermare o in conflitto")
    dc = [d for d in doc["dichiarazioni_categoria"] if isinstance(d, dict)]
    if any(d.get("status") not in vc.KNOWN for d in dc):
        blockers.append("classificazione non dichiarata né letta, da confermare o in conflitto per almeno una categoria")
    if not blocked_data and not blocked_fonti:
        vc.require_all_categories(vc.sources_by_category(doc["fonti_da_consultare"]), FONTI, errs)
        missing = [c for c in CATEGORIE if c not in seen]
        if missing:
            errs.append("dichiarazioni_categoria: la scheda operativa ha una voce per ciascuna categoria (anche MANCANTE); mancano: "
                        + ", ".join(missing))
    vc.check_blocked_sheet(doc, errs, blocked=bool(blocked_data or blocked_fonti), registers=('fatti_pertinenti', 'dichiarazioni_categoria'), categories=FONTI)
    vc.decide_outcome(doc["outcome"], errs, blocked_data=blocked_data, blocked_fonti=blocked_fonti, blockers=blockers, doc=doc)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_risk_classifier.py", validate))
