#!/usr/bin/env python3
"""Validatore della scheda di lavoro di ai-act-deadlines (solo libreria standard).

Uso (dalla radice del repo): python3 scripts/validate_deadlines.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(soggetto, perimetro del registro), ruolo e categoria come dichiarati o letti (con rinvio a ai-act-operator-roles e a
ai-act-risk-classifier se non noti), il registro degli adempimenti con la data LETTA in una fonte incollata (VERIFICATO
con riferimento), dichiarata dall'utente o mancante, documenti e fonti da consultare, domande, rinvii e rifiuti, l'esito
determinato dalle regole e l'assenza di date fuori dal campo `data` e dai campi di fonte, di calcoli e di giudizi sul
ritardo (controllo euristico). NON calcola date e NON verifica che le fonti dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "ai-act-deadlines"
ROOT = pathlib.Path(__file__).resolve().parents[1]
FATTI = ("soggetto", "perimetro", "ruolo_dichiarato", "categoria_dichiarata")
ESSENZIALI = ('perimetro', 'soggetto')  # in ordine di priorità delle domande (SKILL, «Domande»)
# Categorie come in ai-act-risk-classifier: solo dichiarate o lette, mai assegnate.
CATEGORIE = {"alto_rischio_componente_o_prodotto", "alto_rischio_ambito_d_uso", "trasparenza", "modello_uso_generale", "altra"}
TEMI = {"pratiche_vietate", "alfabetizzazione", "modelli_uso_generale", "sistemi_alto_rischio", "trasparenza",
        "governance_e_vigilanza", "altro"}
ORIGINI = {"letta", "dichiarata", "mancante"}
STATI_PER_ORIGINE = {"letta": {"VERIFICATO", "DA_CONFERMARE", "CONFLITTO_FONTI"},
                     "dichiarata": {"DICHIARATO", "DA_CONFERMARE"},
                     "mancante": {"MANCANTE", "NON_VERIFICABILE", "NON_APPLICABILE"}}
DOC_CATEGORIE = {"piano_interno", "comunicazione_del_fornitore", "contratto", "altro"}
FONTI = {"testo_regolamento", "atti_ue_modificativi_o_attuativi", "linee_guida_commissione"}
LISTS = ("adempimenti", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
ADEMP_KEYS = {"id", "tema", "adempimento", "data", "data_origine", "testo_incollato", "riferimento_fonte", "documenti_ids",
              "fonti_ids"} | vc.META
EXTRA_KEYS = ("ritard", "calcol", "rimanent", "entro", "termine", "in_tempo")
MESE = r"(?:gennaio|febbraio|marzo|aprile|maggio|giugno|luglio|agosto|settembre|ottobre|novembre|dicembre)"
CALCOLO_RE = re.compile(r"\b(in ritardo|ritard\w+|scadut\w+|scade|scadono|scadrà|scadranno|siete in tempo|siamo in tempo|"
                        r"in tempo utile|in anticipo|mancan[oa]\s+(ancora\s+)?\d+|tra\s+\d+\s+(giorni|mesi|anni|settimane)|giorni rimanenti|mesi rimanenti|"
                        r"conto alla rovescia|già applicabil\w+|non ancora applicabil\w+)\b", re.I)
DATA_IN_TESTO_RE = re.compile(rf"\d{{4}}-\d{{2}}(-\d{{2}})?|\b\d{{1,2}}\s+{MESE}\b|\b{MESE}\s+\d{{4}}\b|\b(19|20)\d{{2}}\b", re.I)


def deadlines_text(path, s):
    if CALCOLO_RE.search(s):
        return (f"calcolo o giudizio sul tempo in {path}: '{s[:60]}': la skill non calcola date né dice se si è in ritardo o "
                "in tempo; registra la data letta o dichiarata")
    if re.fullmatch(r"/adempimenti\[\d+\]/adempimento", path) and DATA_IN_TESTO_RE.search(s):
        return (f"data nel testo dell'adempimento in {path}: '{s[:60]}': la data sta solo nel campo `data` (letta in una fonte "
                "incollata o dichiarata dall'utente)")
    return None


def check_adempimento(a, lab, by_id, docs, errs):
    if vc.is_placeholder(a.get("adempimento")):
        errs.append(f"{lab}: adempimento reale richiesto (con le parole dell'utente o della fonte, senza data)")
    if a.get("tema") not in TEMI:
        errs.append(f"{lab}: tema '{a.get('tema')}' non ammesso (ammessi: {', '.join(sorted(TEMI))})")
    origine, st, data = a.get("data_origine"), a.get("status"), a.get("data")
    inc, ex, rif = a.get("testo_incollato"), a.get("examined") is True, a.get("riferimento_fonte")
    if not isinstance(inc, bool):
        errs.append(f"{lab}: testo_incollato deve essere true o false")
    kind = vc.source_date_kind(data) if data is not None else None
    if data is not None and kind is None:
        errs.append(f"{lab}: data: null oppure AAAA-MM-GG (AAAA o AAAA-MM solo se dichiarata così o letta così in un testo da confermare)")
    vc.opt_text(rif, f"{lab}: riferimento_fonte", errs)
    vc.check_meta(a, lab, errs, vc.ITEM_STATUSES, data is not None, value_needs_value=False)
    if origine not in ORIGINI:
        errs.append(f"{lab}: data_origine '{origine}' non ammessa (ammesse: {', '.join(sorted(ORIGINI))})")
        return
    if st not in STATI_PER_ORIGINE[origine]:
        errs.append(f"{lab}: data_origine {origine} con stato {st}: ammessi {', '.join(sorted(STATI_PER_ORIGINE[origine]))}")
    if origine == "letta":
        if inc is not True or not ex:
            errs.append(f"{lab}: data letta solo da una fonte incollata ed esaminata (testo_incollato true, examined true): "
                        "una fonte scaricata o consultata senza incollarne il testo non dà una data letta")
        if st == "VERIFICATO" and (kind != "full" or rif is None):
            errs.append(f"{lab}: data letta VERIFICATO richiede la data completa AAAA-MM-GG e riferimento_fonte (dove si legge nel testo incollato)")
        if st == "CONFLITTO_FONTI" and data is not None:
            errs.append(f"{lab}: CONFLITTO_FONTI richiede data null (le date lette stanno in fonti[].riportato)")
        if data is not None and rif is None:
            errs.append(f"{lab}: una data letta indica riferimento_fonte")
        fids = a.get("fonti_ids") if isinstance(a.get("fonti_ids"), list) else []
        if not any(by_id.get(x, {}).get("testo_incollato") is True for x in fids if isinstance(x, str)):
            errs.append(f"{lab}: data letta: fonti_ids indica la fonte incollata in cui si legge (una fonte PROPOSTA, scaricata o "
                        "consultata senza testo incollato, non dà una data letta)")
    else:
        if rif is not None:
            errs.append(f"{lab}: riferimento_fonte solo per una data letta in una fonte incollata: non si cita a memoria")
        if ex and origine == "dichiarata":
            errs.append(f"{lab}: data dichiarata: nessun testo esaminato (examined false; se il testo è incollato la data è letta)")
    if origine == "dichiarata":
        if inc is not False:
            errs.append(f"{lab}: data dichiarata: testo_incollato false (se il testo è incollato la data è letta)")
        if st == "DICHIARATO" and data is None:
            errs.append(f"{lab}: data dichiarata DICHIARATO richiede la data come detta dall'utente (o DA_CONFERMARE con data null)")
        if st == "DA_CONFERMARE" and data is not None:
            errs.append(f"{lab}: data dichiarata DA_CONFERMARE: data null, le parole dell'utente nella nota")
    if origine == "mancante":
        if data is not None:
            errs.append(f"{lab}: data mancante: data null")
        if st in ("MANCANTE", "NON_APPLICABILE") and (inc is not False or ex):
            errs.append(f"{lab}: {st}: nessun testo incollato né esaminato (con un testo incollato senza data leggibile: NON_VERIFICABILE)")
        if st == "NON_VERIFICABILE" and (inc is not True or not ex):
            errs.append(f"{lab}: NON_VERIFICABILE: testo incollato ed esaminato in cui la data non si legge (testo_incollato true, examined true)")
    ids = a.get("documenti_ids")
    if not isinstance(ids, list) or any(not isinstance(x, str) for x in ids):
        errs.append(f"{lab}: documenti_ids deve essere un elenco di id di documenti (anche vuoto)")
    else:
        for x in ids:
            if x not in docs:
                errs.append(f"{lab}: documenti_ids '{x}' non è l'id di una voce di documenti")
    vc.check_fonti_ids(a.get("fonti_ids"), by_id, lab, errs)


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEYS, extra_assertive=vc.DUTY_MERIT, extra_text_checks=(deadlines_text,))
    if not vc.check_header(doc, TOP_KEYS, LISTS, errs):
        return errs
    allowed_rinvii = (vc.repo_skills(ROOT) if skills is None else set(skills)) - {SELF}
    enums = {"ruolo_dichiarato": vc.RUOLI, "categoria_dichiarata": CATEGORIE}
    for k in FATTI:
        if not vc.check_fact(doc[k], k, errs, enum=enums.get(k)):
            return errs
    st = {k: doc[k].get("status") for k in FATTI}
    by_id = vc.check_fonti_da_consultare(doc["fonti_da_consultare"], FONTI, errs)
    vc.check_documenti(doc["documenti"], DOC_CATEGORIE, errs)
    docs = vc.doc_index(doc["documenti"])

    for i, a in enumerate(doc["adempimenti"], 1):
        lab = f"adempimento {i}"
        if vc.keys_exact(a, ADEMP_KEYS, lab, errs):
            check_adempimento(a, lab, by_id, docs, errs)
    vc.unique_ids(doc["adempimenti"], "adempimenti", errs)

    if st["ruolo_dichiarato"] not in vc.KNOWN:
        vc.require_rinvio(doc, "ai-act-operator-roles", "ruolo non dichiarato né letto", errs)
    if st["categoria_dichiarata"] not in vc.KNOWN:
        vc.require_rinvio(doc, "ai-act-risk-classifier", "categoria non dichiarata né letta", errs)

    targets = dict(st)
    for coll in ("adempimenti", "documenti", "fonti_da_consultare"):
        for it in doc[coll]:
            if isinstance(it, dict) and isinstance(it.get("id"), str):
                targets.setdefault(it["id"], it.get("status"))
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=('adempimenti',))
    vc.check_aux(doc, allowed_rinvii, SELF, errs)

    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    blockers = []
    vc.common_blockers(doc, st, FONTI, blockers)
    aa = [a for a in doc["adempimenti"] if isinstance(a, dict)]
    if not aa:
        blockers.append("registro degli adempimenti vuoto")
    if any(a.get("status") != "NON_APPLICABILE" and (a.get("status") not in vc.KNOWN or a.get("data") is None) for a in aa):
        blockers.append("adempimenti con data mancante, da confermare, non leggibile o in conflitto")
    if not blocked_data and not blocked_fonti:
        vc.require_all_categories(vc.sources_by_category(doc["fonti_da_consultare"]), FONTI, errs)
    vc.check_blocked_sheet(doc, errs, blocked=bool(blocked_data or blocked_fonti), registers=('adempimenti',), categories=FONTI)
    vc.decide_outcome(doc["outcome"], errs, blocked_data=blocked_data, blocked_fonti=blocked_fonti, blockers=blockers, doc=doc)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_deadlines.py", validate))
