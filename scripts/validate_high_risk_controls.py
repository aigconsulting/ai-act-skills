#!/usr/bin/env python3
"""Validatore della scheda di lavoro di ai-act-high-risk-controls (solo libreria standard).

Uso (dalla radice del repo): python3 scripts/validate_high_risk_controls.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(soggetto, sistema, ruolo dichiarato, categoria ad alto rischio dichiarata o letta), il rinvio a ai-act-risk-classifier
se la categoria non è nota e a ai-act-operator-roles se il ruolo non è noto, le otto aree di requisito (etichette di
lavoro) ciascuna con lo stato dell'evidenza (esaminata, dichiarata, mancante), i documenti e le fonti da consultare,
domande, rinvii e rifiuti, l'esito determinato dalle regole e l'assenza di giudizi di conformità o adeguatezza, di
requisiti «soddisfatti», di priorità e di punteggi (controllo euristico). NON valuta i requisiti e NON verifica che le
evidenze dicano quanto riportato.
"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "ai-act-high-risk-controls"
ROOT = pathlib.Path(__file__).resolve().parents[1]
FATTI = ("soggetto", "sistema", "ruolo_dichiarato", "categoria_dichiarata")
ESSENZIALI = ('sistema', 'ruolo_dichiarato', 'categoria_dichiarata', 'soggetto')  # in ordine di priorità delle domande (SKILL, «Domande»)
AREE = {"gestione_dei_rischi", "dati_e_governance_dei_dati", "documentazione_tecnica", "registrazione_degli_eventi",
        "trasparenza_verso_i_deployer", "sorveglianza_umana", "accuratezza_robustezza_cibersicurezza",
        "sistema_di_gestione_della_qualita"}
EVIDENZA = {"esaminata", "dichiarata", "mancante"}
DOC_CATEGORIE = {"valutazione_dei_rischi", "documentazione_tecnica", "registro_degli_eventi", "istruzioni_per_l_uso",
                 "procedura_interna", "rapporto_di_prova", "altro"}
FONTI = {"testo_regolamento", "linee_guida_commissione", "atti_ue_modificativi_o_attuativi", "norme_armonizzate_o_specifiche_comuni"}
LISTS = ("aree", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
EXTRA_KEYS = ("soddisf", "rispett", "gap", "priorit", "lacun", "adegua", "copertura_area", "esito_area")
# Giudizi sull'area oltre a quelli comuni: requisito soddisfatto o rispettato, area completa o coperta, priorità, lacune.
EXTRA_MERIT = [
    r"\brequisit\w*\b[^.;?]{0,30}\b(soddisfatt\w*|rispettat\w*|assolt\w*|copert\w*|ottemperat\w*|disattes\w*|violat\w*)",
    r"\b(soddisfa|soddisfano|rispetta|rispettano|assolve|assolvono|ottempera|ottemperano)\b",
    r"\barea\s+(complet\w+|incomplet\w+|copert\w+|scopert\w+|chius\w+)\b",
    r"\bpriorità\s+(alta|media|bassa|elevata|massima|minima)\b",
    r"\b(lacun\w+|gap|criticit\w+)\b",
]


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEYS, extra_assertive=EXTRA_MERIT)
    if not vc.check_header(doc, TOP_KEYS, LISTS, errs):
        return errs
    allowed_rinvii = (vc.repo_skills(ROOT) if skills is None else set(skills)) - {SELF}
    enums = {"ruolo_dichiarato": vc.RUOLI, "categoria_dichiarata": vc.CATEGORIE_ALTO_RISCHIO}
    for k in FATTI:
        if not vc.check_fact(doc[k], k, errs, enum=enums.get(k)):
            return errs
    st = {k: doc[k].get("status") for k in FATTI}
    by_id = vc.check_fonti_da_consultare(doc["fonti_da_consultare"], FONTI, errs)
    vc.check_documenti(doc["documenti"], DOC_CATEGORIE, errs)
    docs = vc.doc_index(doc["documenti"])
    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    operational = not blocked_data and not blocked_fonti

    vc.check_register(doc["aree"], coll="aree", kind_key="area", kinds=AREE, text_key="descrizione_evidenza",
                      extra_keys={"evidenza"}, by_id=by_id, docs=docs, errs=errs, operational=operational, label="area")
    for i, a in enumerate(doc["aree"], 1):
        if not isinstance(a, dict) or "evidenza" not in a:
            continue
        lab, ev, s, ex = f"area {i}", a.get("evidenza"), a.get("status"), a.get("examined") is True
        if s == "NON_APPLICABILE":
            if ev is not None:
                errs.append(f"{lab}: area NON_APPLICABILE (dichiarata non pertinente dall'utente): evidenza null")
            continue
        if ev not in EVIDENZA:
            errs.append(f"{lab}: evidenza '{ev}' non ammessa (ammesse: {', '.join(sorted(EVIDENZA))}; null solo con NON_APPLICABILE)")
        elif ev == "esaminata" and not ex:
            errs.append(f"{lab}: evidenza esaminata richiede un documento fornito ed esaminato (examined true)")
        elif ev == "dichiarata" and (ex or s not in ("DICHIARATO", "DA_CONFERMARE")):
            errs.append(f"{lab}: evidenza dichiarata: examined false e stato DICHIARATO (o DA_CONFERMARE se l'utente è incerto), non {s}")
        elif ev == "mancante" and s != "MANCANTE":
            errs.append(f"{lab}: evidenza mancante: stato MANCANTE e descrizione_evidenza null, non {s}")
        if ev in ("esaminata", "dichiarata") and s == "MANCANTE":
            errs.append(f"{lab}: stato MANCANTE solo con evidenza mancante")

    if st["categoria_dichiarata"] not in vc.KNOWN:
        vc.require_rinvio(doc, "ai-act-risk-classifier", "categoria ad alto rischio non dichiarata né letta", errs)
    if st["ruolo_dichiarato"] not in vc.KNOWN:
        vc.require_rinvio(doc, "ai-act-operator-roles", "ruolo non dichiarato né letto", errs)

    targets = dict(st)
    for coll in ("aree", "documenti", "fonti_da_consultare"):
        for it in doc[coll]:
            if isinstance(it, dict) and isinstance(it.get("id"), str):
                targets.setdefault(it["id"], it.get("status"))
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc)
    vc.check_aux(doc, allowed_rinvii, SELF, errs)

    blockers = []
    vc.common_blockers(doc, st, FONTI, blockers)
    ar = [a for a in doc["aree"] if isinstance(a, dict)]
    if any(a.get("status") not in vc.KNOWN + ("NON_APPLICABILE",) for a in ar):
        blockers.append("aree con evidenza mancante, da confermare o in conflitto")
    if operational:
        vc.require_all_categories(vc.sources_by_category(doc["fonti_da_consultare"]), FONTI, errs)
    vc.check_blocked_sheet(doc, errs, blocked=bool(blocked_data or blocked_fonti), registers=('aree',), categories=FONTI)
    vc.decide_outcome(doc["outcome"], errs, blocked_data=blocked_data, blocked_fonti=blocked_fonti, blockers=blockers, doc=doc)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_high_risk_controls.py", validate))
