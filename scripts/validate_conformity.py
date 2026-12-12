#!/usr/bin/env python3
"""Validatore della scheda di lavoro di ai-act-conformity (solo libreria standard).

Uso (dalla radice del repo): python3 scripts/validate_conformity.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(soggetto, sistema, ruolo dichiarato, categoria ad alto rischio dichiarata o letta), il rinvio a ai-act-risk-classifier
se la categoria non è nota e a ai-act-operator-roles se il ruolo non è noto, i cinque elementi (percorso di
valutazione, organismo notificato, dichiarazione UE, marcatura, registrazione) SOLO come fatti dichiarati dall'utente o
letti in un documento esaminato, documenti e fonti da consultare, domande, rinvii e rifiuti, l'esito determinato dalle
regole e l'assenza di scelte del percorso, di affermazioni sulla necessità di un organismo notificato e di giudizi di
conformità (controllo euristico). NON sceglie il percorso e NON verifica che i documenti dicano quanto riportato.
"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "ai-act-conformity"
ROOT = pathlib.Path(__file__).resolve().parents[1]
FATTI = ("soggetto", "sistema", "ruolo_dichiarato", "categoria_dichiarata")
ESSENZIALI = ('sistema', 'ruolo_dichiarato', 'categoria_dichiarata', 'soggetto')  # in ordine di priorità delle domande (SKILL, «Domande»)
ELEMENTI = {"percorso_di_valutazione", "organismo_notificato", "dichiarazione_ue", "marcatura", "registrazione"}
DOC_CATEGORIE = {"dichiarazione_ue", "certificato_dell_organismo", "documentazione_tecnica", "procedura_interna",
                 "ricevuta_di_registrazione", "contratto", "altro"}
FONTI = {"testo_regolamento", "linee_guida_commissione", "atti_ue_modificativi_o_attuativi", "normativa_armonizzazione_ue"}
LISTS = ("elementi", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
EXTRA_KEYS = ("necessar", "percorso_scelt", "percorso_corrett", "percorso_da_seguire", "da_seguire", "serve_organismo",
              "valid")
# Scelta del percorso e necessità dell'organismo notificato, oltre ai giudizi comuni.
EXTRA_MERIT = [
    r"\b(serve|servono|non serve|non servono|necessari\w*|obbligatori\w*|indispensabil\w*|occorr\w+)\b[^.;?]{0,40}\borganism\w+\s+notificat\w+",
    r"\borganism\w+\s+notificat\w+[^.;?]{0,30}\b(necessari\w*|obbligatori\w*|indispensabil\w*|non serve|serve|da coinvolgere|va coinvolt\w+)\b",
    r"\b(percors\w+|procedur\w+)\b[^.;?]{0,30}\b(corrett\w+|giust\w+|da seguire|da scegliere|appropriat\w+|applicabil\w+|prescritt\w+)\b",
    r"\b(va|vanno|può|possono|potete|puoi|potrete)\s+(essere\s+)?(seguit\w+|scelt\w+|appost\w+|apporre|rilasciat\w+|firmat\w+|firmare|"
    r"registrat\w+|registrare|immess\w+|immettere)\b",
    r"\b(marcatur\w+|dichiarazion\w+|certificat\w+|registrazion\w+)\b[^.;?]{0,30}\b(valid\w+|corrett\w+|regolar\w+|legittim\w+|in regola)\b",
]


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEYS, extra_assertive=EXTRA_MERIT, allowed_names=vc.CONFORMITY_NAMES)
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

    vc.check_register(doc["elementi"], coll="elementi", kind_key="elemento", kinds=ELEMENTI, text_key="fatto",
                      by_id=by_id, docs=docs, errs=errs, operational=operational, label="elemento")

    if st["categoria_dichiarata"] not in vc.KNOWN:
        vc.require_rinvio(doc, "ai-act-risk-classifier", "categoria ad alto rischio non dichiarata né letta", errs)
    if st["ruolo_dichiarato"] not in vc.KNOWN:
        vc.require_rinvio(doc, "ai-act-operator-roles", "ruolo non dichiarato né letto", errs)

    targets = dict(st)
    for coll in ("elementi", "documenti", "fonti_da_consultare"):
        for it in doc[coll]:
            if isinstance(it, dict) and isinstance(it.get("id"), str):
                targets.setdefault(it["id"], it.get("status"))
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc)
    vc.check_aux(doc, allowed_rinvii, SELF, errs)

    blockers = []
    vc.common_blockers(doc, st, FONTI, blockers)
    el = [e for e in doc["elementi"] if isinstance(e, dict)]
    if any(e.get("status") not in vc.KNOWN + ("NON_APPLICABILE",) for e in el):
        blockers.append("elementi non dichiarati né letti, da confermare o in conflitto")
    if operational:
        vc.require_all_categories(vc.sources_by_category(doc["fonti_da_consultare"]), FONTI, errs)
    vc.check_blocked_sheet(doc, errs, blocked=bool(blocked_data or blocked_fonti), registers=('elementi',), categories=FONTI)
    vc.decide_outcome(doc["outcome"], errs, blocked_data=blocked_data, blocked_fonti=blocked_fonti, blockers=blockers, doc=doc)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_conformity.py", validate))
