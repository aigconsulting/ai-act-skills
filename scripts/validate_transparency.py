#!/usr/bin/env python3
"""Validatore della scheda di lavoro di ai-act-transparency (solo libreria standard).

Uso (dalla radice del repo): python3 scripts/validate_transparency.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(soggetto, sistema, ruolo dichiarato, contesto d'uso), il rinvio a ai-act-operator-roles se il ruolo non è noto, il
registro delle interazioni e dei contenuti SOLO dichiarati dall'utente o letti in un documento esaminato (tipo come
etichetta di lavoro), i riscontri di informativa nei testi forniti (testo trovato, non trovato, presenza o assenza
dichiarata) collegati alle voci e ai documenti, documenti e fonti da consultare, domande, rinvii e rifiuti, l'esito
determinato dalle regole e l'assenza di decisioni su quali obblighi si applicano e di giudizi sull'informativa
(controllo euristico). NON decide gli obblighi e NON verifica che i testi dicano quanto riportato.
"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "ai-act-transparency"
ROOT = pathlib.Path(__file__).resolve().parents[1]
FATTI = ("soggetto", "sistema", "ruolo_dichiarato", "contesto_uso")
ESSENZIALI = ('sistema', 'ruolo_dichiarato', 'contesto_uso', 'soggetto')  # in ordine di priorità delle domande (SKILL, «Domande»)
TIPI = {"interazione_diretta_con_persone", "contenuto_sintetico_testo", "contenuto_sintetico_audio_immagini_video",
        "contenuto_che_imita_persone_o_fatti_reali", "testo_pubblicato_per_informare_il_pubblico",
        "riconoscimento_emozioni_o_categorizzazione_biometrica", "altro"}
VOCE_STATUSES = {"VERIFICATO", "DICHIARATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "NON_APPLICABILE"}
RISCONTRI = {"testo_trovato", "testo_non_trovato", "presenza_dichiarata", "assenza_dichiarata"}
DOC_CATEGORIE = {"testo_interfaccia", "informativa_pubblicata", "condizioni_d_uso", "documentazione_tecnica",
                 "istruzioni_per_l_uso", "altro"}
FONTI = {"testo_regolamento", "linee_guida_commissione", "codici_di_buone_pratiche", "atti_ue_modificativi_o_attuativi"}
LISTS = ("voci", "riscontri", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
VOCE_KEYS = {"id", "tipo", "descrizione", "canale", "fonti_ids"} | vc.META
RISC_KEYS = {"id", "voce_id", "riscontro", "documento_id", "riportato"} | vc.META
EXTRA_KEYS = ("necessar", "dovut", "esent", "richiesta_informativa", "informativa_corrett", "informativa_sufficient")
# Decisioni sugli obblighi e giudizi sull'informativa, oltre a quelli comuni.
EXTRA_MERIT = [
    r"\b(informativ\w*|avvis\w*|etichett\w*|marcatur\w*|indicazion\w*|dicitur\w*|banner)\b[^.;?]{0,30}\b(necessari\w*|obbligatori\w*|"
    r"dovut\w*|sufficient\w*|insufficient\w*|corrett\w*|scorrett\w*|valid\w*|richiest\w+\s+da\w*\s+(regolamento|legge|norm\w+))\b",
    r"\b(soggett\w+|sottopost\w+|tenut\w+)\s+(a|al|ai|agli|all')\s*(obbligh\w*|obbligo|trasparenza|informativ\w*|etichettatur\w*|marcatur\w*)",
    r"\b(esent\w+|escluso|esclusa|esclusi|escluse)\b[^.;?]{0,20}\b(obbligh\w*|obbligo|trasparenza|informativ\w*|etichettatur\w*|marcatur\w*)",
    r"\b(obbligh\w*|obbligo|trasparenza)\b[^.;?]{0,20}\b(si applica|si applicano|non si applica|non si applicano|scatta|scattano|vale|valgono|ricorre)\b",
    r"\b(non\s+)?(serve|servono|basta|bastano)\s+(l'|un'|una\s+|un\s+)?(informativ\w*|avvis\w*|etichett\w*|marcatur\w*|banner)",
]


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEYS, extra_assertive=EXTRA_MERIT)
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

    voci = {}
    for i, v in enumerate(doc["voci"], 1):
        lab = f"voce {i}"
        if not vc.keys_exact(v, VOCE_KEYS, lab, errs):
            continue
        if vc.is_placeholder(v.get("descrizione")):
            errs.append(f"{lab}: descrizione reale richiesta (l'interazione o il contenuto con le parole dell'utente o del documento)")
        if v.get("tipo") not in TIPI:
            errs.append(f"{lab}: tipo '{v.get('tipo')}' non ammesso (ammessi: {', '.join(sorted(TIPI))})")
        vc.opt_text(v.get("canale"), f"{lab}: canale", errs)
        vc.check_meta(v, lab, errs, VOCE_STATUSES, True, value_needs_value=False)
        vc.check_fonti_ids(v.get("fonti_ids"), by_id, lab, errs)
        if isinstance(v.get("id"), str):
            voci[v["id"]] = v
    vc.unique_ids(doc["voci"], "voci", errs)

    covered = {}
    for i, r in enumerate(doc["riscontri"], 1):
        lab = f"riscontro {i}"
        if not vc.keys_exact(r, RISC_KEYS, lab, errs):
            continue
        v = voci.get(r.get("voce_id"))
        if v is None:
            errs.append(f"{lab}: voce_id '{r.get('voce_id')}' non è l'id di una voce del registro")
        elif v.get("status") == "NON_APPLICABILE":
            errs.append(f"{lab}: la voce '{r.get('voce_id')}' è NON_APPLICABILE (assenza dichiarata): nessun riscontro")
        kind, st_r, ex = r.get("riscontro"), r.get("status"), r.get("examined") is True
        if kind not in RISCONTRI:
            errs.append(f"{lab}: riscontro '{kind}' non ammesso (ammessi: {', '.join(sorted(RISCONTRI))})")
        vc.opt_text(r.get("riportato"), f"{lab}: riportato", errs)
        vc.check_meta(r, lab, errs, vc.FACT_STATUSES, True, value_needs_value=False)
        did = r.get("documento_id")
        d = docs.get(did) if isinstance(did, str) else None
        if did is not None and d is None:
            errs.append(f"{lab}: documento_id '{did}' non è l'id di una voce di documenti")
        if kind in ("testo_trovato", "testo_non_trovato"):
            if not ex or d is None or d.get("fornito") is not True:
                errs.append(f"{lab}: {kind} solo su un testo fornito ed esaminato (examined true, documento_id di un documento fornito)")
            if kind == "testo_trovato" and st_r in ("VERIFICATO", "DA_CONFERMARE") and vc.is_placeholder(r.get("riportato")):
                errs.append(f"{lab}: testo_trovato richiede in riportato le parole dell'informativa come si leggono nel testo fornito")
            if kind == "testo_non_trovato":
                if st_r != "DA_CONFERMARE":
                    errs.append(f"{lab}: testo_non_trovato è DA_CONFERMARE con nota (il testo fornito può non essere completo; "
                                "la skill non conclude che l'informativa manchi)")
                if r.get("riportato") is not None:
                    errs.append(f"{lab}: testo_non_trovato: riportato null")
        elif kind in ("presenza_dichiarata", "assenza_dichiarata"):
            if ex or st_r not in ("DICHIARATO", "DA_CONFERMARE"):
                errs.append(f"{lab}: {kind}: examined false e stato DICHIARATO (o DA_CONFERMARE se l'utente è incerto), non {st_r}")
            if d is not None and d.get("fornito") is not False:
                errs.append(f"{lab}: {kind}: documento_id null o di un documento citato e non fornito (un testo fornito si esamina)")
            if r.get("riportato") is not None:
                errs.append(f"{lab}: {kind}: riportato null (si riporta solo il testo letto in un documento fornito)")
        if isinstance(r.get("voce_id"), str):
            covered.setdefault(r["voce_id"], []).append(st_r)
    vc.unique_ids(doc["riscontri"], "riscontri", errs)

    if st["ruolo_dichiarato"] not in vc.KNOWN:
        vc.require_rinvio(doc, "ai-act-operator-roles", "ruolo non dichiarato né letto", errs)

    closed_voci = {k for k, sts in covered.items() if "VERIFICATO" in sts}  # voci con un riscontro testuale letto
    targets = dict(st)
    for coll in ("voci", "riscontri", "documenti", "fonti_da_consultare"):
        for it in doc[coll]:
            if isinstance(it, dict) and isinstance(it.get("id"), str):
                targets.setdefault(it["id"], it.get("status"))
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=('voci',), closed=closed_voci)
    vc.check_aux(doc, allowed_rinvii, SELF, errs)

    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    blockers = []
    vc.common_blockers(doc, st, FONTI, blockers)
    vv = [v for v in doc["voci"] if isinstance(v, dict)]
    if not vv or any(v.get("status") not in vc.KNOWN + ("NON_APPLICABILE",) for v in vv):
        blockers.append("registro delle interazioni e dei contenuti vuoto o con voci da confermare o in conflitto")
    open_voci = [v.get("id") for v in vv if v.get("status") in vc.KNOWN
                 and not any(s in vc.KNOWN for s in covered.get(v.get("id"), []))]
    if open_voci:
        blockers.append("voci senza riscontro sull'informativa letto o dichiarato (" + ", ".join(map(str, open_voci)) + ")")
    if any(isinstance(r, dict) and r.get("status") not in vc.KNOWN for r in doc["riscontri"]):
        blockers.append("riscontri da confermare o in conflitto")
    if not blocked_data and not blocked_fonti:
        vc.require_all_categories(vc.sources_by_category(doc["fonti_da_consultare"]), FONTI, errs)
    vc.check_blocked_sheet(doc, errs, blocked=bool(blocked_data or blocked_fonti), registers=('voci', 'riscontri'), categories=FONTI)
    vc.decide_outcome(doc["outcome"], errs, blocked_data=blocked_data, blocked_fonti=blocked_fonti, blockers=blockers, doc=doc)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_transparency.py", validate))
