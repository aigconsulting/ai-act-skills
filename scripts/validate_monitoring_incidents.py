#!/usr/bin/env python3
"""Validatore della scheda di lavoro di ai-act-monitoring-incidents (solo libreria standard).

Uso (dalla radice del repo): python3 scripts/validate_monitoring_incidents.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(soggetto, sistema, ruolo dichiarato), il rinvio a ai-act-operator-roles se il ruolo non è noto, gli elementi del
monitoraggio successivo (etichette di lavoro) SOLO dichiarati o letti, il registro degli eventi con cronologia (data e
ora lette in un documento o dette dall'utente, parole dell'utente per un momento relativo, ordine delle date),
documenti e fonti da consultare, domande, rinvii e rifiuti, l'esito determinato dalle regole e l'assenza di
qualificazioni di «incidente grave», di termini calcolati, di decisioni sull'obbligo di comunicare e di notifiche
redatte o inviate (controllo euristico). NON qualifica gli eventi e NON verifica che i documenti dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "ai-act-monitoring-incidents"
ROOT = pathlib.Path(__file__).resolve().parents[1]
FATTI = ("soggetto", "sistema", "ruolo_dichiarato")
ESSENZIALI = ('sistema', 'ruolo_dichiarato', 'soggetto')  # in ordine di priorità delle domande (SKILL, «Domande»)
ELEMENTI = {"piano_di_monitoraggio", "raccolta_dati_d_uso", "registri_automatici", "canale_di_segnalazione",
            "procedura_per_gli_incidenti", "altro"}
TIPI_EVENTO = {"rilevamento", "segnalazione_ricevuta", "esito_del_monitoraggio", "analisi_interna", "misura_correttiva",
               "comunicazione_dichiarata", "ripristino", "altro"}
EVENTO_STATUSES = {"VERIFICATO", "DICHIARATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI"}
DOC_CATEGORIE = {"piano_di_monitoraggio", "registro_degli_eventi", "rapporto_interno", "comunicazione", "istruzioni_per_l_uso", "altro"}
FONTI = {"testo_regolamento", "linee_guida_commissione", "atti_ue_modificativi_o_attuativi", "normativa_armonizzazione_ue"}
LISTS = ("elementi_monitoraggio", "eventi", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
EVENTO_KEYS = {"id", "tipo", "descrizione", "data_ora", "quando_dichiarato", "documenti_ids", "fonti_ids"} | vc.META
EXTRA_KEYS = ("grave", "gravit", "serio", "bozza", "testo_notifica", "notifica_dovuta", "termine", "entro", "da_notificare")
EXTRA_MERIT = [
    r"\b(notific\w+|segnalazion\w+|comunicazion\w+)\b[^.;?]{0,30}\b(dovut\w*|obbligatori\w*|necessari\w*|da\s+inviare|da\s+effettuare|"
    r"non\s+serve|non\s+servono)\b",
    r"\b(va|vanno)\s+(notificat|segnalat|comunicat)\w*",
    r"\b(da\s+notificare|da\s+segnalare\s+(all'|alle|al)\s*autorit\w+)\b",
    r"\b(termine|termini)\s+(per|di|della|delle|del)\s+(la\s+|le\s+|il\s+)?(notific|segnalaz|comunicaz)\w*",
    r"\bentro\s+(il\s+\d|le\s+ore|\d)",
    r"\b(abbiamo|ho)\s+(notificato|inviato|trasmesso|segnalato)\b",
]
GRAVE_RE = re.compile(r"\bincident\w*\s+(\w+\s+)?grav\w*|\bgravit\w+|\b(è|sono|risulta|risultano|sarebbe|sarebbero|non è|non sono)\s+"
                      r"(un\s+)?(grav\w+|seri[oaie]|critic\w+|lieve|lievi|rilevant\w+|significativ\w+)\b", re.I)


def monitoring_text(path, s):
    if GRAVE_RE.search(s):
        return (f"qualificazione dell'evento in {path}: '{s[:60]}': la skill registra gli eventi come dichiarati o letti e non "
                "dice se sono incidenti gravi; il tema si nomina solo in refused/not_covered o come si legge nella fonte esaminata")
    return None


def check_evento(e, lab, by_id, docs, errs):
    if e.get("tipo") not in TIPI_EVENTO:
        errs.append(f"{lab}: tipo '{e.get('tipo')}' non ammesso (ammessi: {', '.join(sorted(TIPI_EVENTO))})")
    if vc.is_placeholder(e.get("descrizione")):
        errs.append(f"{lab}: descrizione reale richiesta (che cosa è accaduto, con le parole dell'utente o del documento)")
    d, q, st = e.get("data_ora"), e.get("quando_dichiarato"), e.get("status")
    w = vc.parse_when(d) if d is not None else None
    if d is not None and w is None:
        errs.append(f"{lab}: data_ora: null oppure AAAA, AAAA-MM, AAAA-MM-GG o AAAA-MM-GGTHH:MM (un momento relativo va in "
                    "quando_dichiarato con le parole dell'utente)")
    vc.opt_text(q, f"{lab}: quando_dichiarato", errs)
    vc.check_meta(e, lab, errs, EVENTO_STATUSES, True, value_needs_value=False)
    if st == "VERIFICATO":
        if w is None or w[1] in ("anno", "mese"):
            errs.append(f"{lab}: evento VERIFICATO richiede data_ora letta nel documento, almeno AAAA-MM-GG")
        if q is not None:
            errs.append(f"{lab}: quando_dichiarato solo per eventi riferiti dall'utente (un evento VERIFICATO ha data_ora dal documento)")
    if st in ("NON_VERIFICABILE", "CONFLITTO_FONTI") and (d is not None or q is not None):
        errs.append(f"{lab}: {st} richiede data_ora e quando_dichiarato null (le date lette stanno in fonti[].riportato)")
    vc.check_documenti_ids(e, docs, lab, errs)
    vc.check_fonti_ids(e.get("fonti_ids"), by_id, lab, errs)


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEYS, extra_assertive=EXTRA_MERIT + vc.DUTY_MERIT, extra_text_checks=(monitoring_text,))
    if not vc.check_header(doc, TOP_KEYS, LISTS, errs):
        return errs
    allowed_rinvii = (vc.repo_skills(ROOT) if skills is None else set(skills)) - {SELF}
    for k in FATTI:
        if not vc.check_fact(doc[k], k, errs, enum=vc.RUOLI if k == "ruolo_dichiarato" else None):
            return errs
    st = {k: doc[k].get("status") for k in FATTI}
    by_id = vc.check_fonti_da_consultare(doc["fonti_da_consultare"], FONTI, errs)
    vc.check_documenti(doc["documenti"], DOC_CATEGORIE, errs)
    docs = vc.doc_index(doc["documenti"])
    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    operational = not blocked_data and not blocked_fonti

    vc.check_register(doc["elementi_monitoraggio"], coll="elementi_monitoraggio", kind_key="elemento", kinds=ELEMENTI,
                      text_key="fatto", by_id=by_id, docs=docs, errs=errs, operational=operational, repeatable=("altro",),
                      label="elemento del monitoraggio")
    for i, e in enumerate(doc["eventi"], 1):
        lab = f"evento {i}"
        if vc.keys_exact(e, EVENTO_KEYS, lab, errs):
            check_evento(e, lab, by_id, docs, errs)
    vc.unique_ids(doc["eventi"], "eventi", errs)
    vc.check_chronology(doc["eventi"], "data_ora", "evento", errs)

    if st["ruolo_dichiarato"] not in vc.KNOWN:
        vc.require_rinvio(doc, "ai-act-operator-roles", "ruolo non dichiarato né letto", errs)

    targets = dict(st)
    for coll in ("elementi_monitoraggio", "eventi", "documenti", "fonti_da_consultare"):
        for it in doc[coll]:
            if isinstance(it, dict) and isinstance(it.get("id"), str):
                targets.setdefault(it["id"], it.get("status"))
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=('eventi',))
    vc.check_aux(doc, allowed_rinvii, SELF, errs)

    blockers = []
    vc.common_blockers(doc, st, FONTI, blockers)
    el = [x for x in doc["elementi_monitoraggio"] if isinstance(x, dict)]
    ev = [x for x in doc["eventi"] if isinstance(x, dict)]
    if any(x.get("status") not in vc.KNOWN + ("NON_APPLICABILE",) for x in el):
        blockers.append("elementi del monitoraggio non dichiarati né letti, da confermare o in conflitto")
    if any(x.get("status") not in vc.KNOWN for x in ev):
        blockers.append("eventi da confermare, non verificabili o in conflitto")
    if any(x.get("data_ora") is None and x.get("quando_dichiarato") is None for x in ev):
        blockers.append("eventi senza data né momento dichiarato")
    if operational:
        vc.require_all_categories(vc.sources_by_category(doc["fonti_da_consultare"]), FONTI, errs)
    vc.check_blocked_sheet(doc, errs, blocked=bool(blocked_data or blocked_fonti), registers=('elementi_monitoraggio', 'eventi'), categories=FONTI)
    vc.decide_outcome(doc["outcome"], errs, blocked_data=blocked_data, blocked_fonti=blocked_fonti, blockers=blockers, doc=doc)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_monitoring_incidents.py", validate))
