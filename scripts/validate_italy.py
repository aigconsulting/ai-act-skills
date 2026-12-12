#!/usr/bin/env python3
"""Validatore della scheda di lavoro di ai-act-italy (solo libreria standard).

Uso (dalla radice del repo): python3 scripts/validate_italy.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(soggetto, Stato membro: Italia SOLO se dichiarata; ambiti dichiarati), gli ambiti di lavoro (etichette, non
classificazioni normative) con il fatto dichiarato o letto e le fonti nazionali collegate per id esistente, le fonti da
consultare per CATEGORIA (testo del regolamento, normativa nazionale sull'IA, normativa di settore, indicazioni delle
autorità nazionali), il rinvio a ai-act-agid-pa con un ambito di pubblica amministrazione, l'esito per uno Stato membro
dichiarato diverso dall'Italia (la skill non si applica), l'esito determinato dalle regole e l'assenza di contenuti
normativi nazionali a memoria (che cosa prevede la legge, età, obblighi), di nomi di autorità nazionali dati per certi
fuori dai campi di fonte, di riferimenti a leggi nazionali fuori dai campi di fonte e di giudizi (controllo euristico).
NON valuta la disciplina italiana e NON verifica che le fonti esistano o dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "ai-act-italy"
PA_SKILL = "ai-act-agid-pa"
ROOT = pathlib.Path(__file__).resolve().parents[1]
FATTI = ("soggetto", "stato_membro")
ESSENZIALI = ('stato_membro', 'ambiti', 'soggetto')  # in ordine di priorità delle domande (SKILL, «Domande»)
STATO_STATUSES = vc.FACT_STATUSES | {"NON_APPLICABILE"}
AMBITI = {"pubblica_amministrazione", "sanita", "lavoro", "professioni_intellettuali", "giustizia", "minori",
          "diritto_d_autore", "altro_dichiarato"}  # etichette di lavoro
DOC_CATEGORIE = {"atto_interno", "contratto", "comunicazione_ricevuta", "altro"}
FONTI = {"testo_regolamento", "normativa_nazionale", "normativa_di_settore", "indicazioni_autorita_nazionali"}
FONTI_ESSENZIALI = ("normativa_nazionale",)
LISTS = ("ambiti", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
OPERATIONAL = ("ambiti", "fonti_da_consultare", "questions")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
AMBITO_KEYS = {"id", "etichetta", "fatto", "documenti_ids", "fonti_ids"}
EXTRA_KEYS = ("contenuto_norm", "sintesi_norm", "cosa_prevede", "requisit", "autorita_designat", "autorita_competent", "lecit")
_SUBJ = (r"(la\s+|le\s+|il\s+|lo\s+|l')?(normativa|disciplina|legge|leggi|legislazione|decreto|decreti|autorità|provvediment\w+|"
         r"linee guida|ordinamento)")
EXTRA_MERIT = [
    rf"\b{_SUBJ}\s*(italian\w+\s+|nazional\w+\s+|di settore\s+)?(prevede|prevedono|impone|impongono|richiede|richiedono|vieta|vietano|"
    r"consente|consentono|stabilisce|stabiliscono|prescrive|prescrivono|ammette|ammettono|esige|dispone|dispongono|sancisce|"
    r"ha stabilito|ha previsto|ha vietato|ha prescritto)\b",
    r"\b(in italia|nel nostro ordinamento|per la pubblica amministrazione|nella sanità|nel lavoro|per i minori|per i professionisti)\s+"
    r"(è|sono|vige|vigono|serve|occorre|va|vanno)\s+(\w+\s+)?(obbligator\w+|vietat\w+|permess\w+|consentit\w+|ammess\w+|necessari\w+|"
    r"richiest\w+|dovut\w+|lecit\w+|illecit\w+)",
    r"\b\d+\s*anni\b|\b(a partire dai|dai|prima dei|sotto i|oltre i|compiuti i|fino ai)\s+\w+\s+anni\b",
    r"\b(è|sono|risulta|risultano)\s+(non\s+)?(lecit\w+|illecit\w+|legittim\w+)\b",
    r"\b(la\s+)?(normativa|disciplina|legge)\s+(nazionale\s+|italiana\s+)?(non\s+)?(si applica|si estende|è applicabile)\b",
    r"\bautorit\w+\s+(nazional\w+\s+)?(designat\w+|competent\w+|di vigilanza|di notifica)\b[^.;?]{0,25}\b(è|sono|sarà|saranno|risulta)\b",
    r"\b(è|sono|sarà|saranno)\s+(l'|le\s+)?autorit\w+\s+(nazional\w+\s+)?(designat\w+|competent\w+|di vigilanza|di notifica)\b",
]
AUTORITA_RE = re.compile(r"\b(agid|agenzia per l'italia digitale|acn|agenzia per la cybersicurezza nazionale|garante per la protezione dei dati"
                         r"(?: personali)?|garante privacy|banca d'italia|consob|ivass|agcom|agcm)\b", re.I)
LEGGE_RE = re.compile(r"\blegge\s+\d+\s*/\s*\d{4}|\bl\.\s*\d+\s*/\s*\d{4}|\bd\.?\s?lgs\.?\s*\d|\bdecreto\s+legislativo\s+\d", re.I)
FONTE_IT_RE = re.compile(r"\b(normattiva|gazzetta ufficiale della repubblica|gazzetta ufficiale italiana)\b", re.I)


def italy_text(path, s):
    s = vc.SKILL_NAME_RE.sub(" ", s)  # il nome di una skill («ai-act-agid-pa») non è il nome di un'autorità
    if AUTORITA_RE.search(s):
        return (f"nome di un'autorità nazionale ('{AUTORITA_RE.search(s).group(0)}') fuori dai campi di fonte in {path}: la skill non "
                "indica autorità designate o competenti; si leggono nelle fonti incollate (source_ref, riferimento_fonte, riportato)")
    if LEGGE_RE.search(s):
        return (f"riferimento a una legge o a un decreto nazionale fuori dai campi di fonte in {path}: '{s[:60]}': indicare la "
                "categoria («legge nazionale sull'intelligenza artificiale, versione vigente»)")
    return None


def is_italy(fact):
    v = fact.get("value")
    return fact.get("status") in vc.KNOWN and isinstance(v, str) and re.match(r"\s*ital", v, re.I) is not None


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEYS, extra_assertive=EXTRA_MERIT + vc.DUTY_MERIT,
                              extra_text_checks=(italy_text,))
    if not vc.check_header(doc, TOP_KEYS, LISTS, errs):
        return errs
    allowed_rinvii = (vc.repo_skills(ROOT) if skills is None else set(skills)) - {SELF}
    if not vc.check_fact(doc["soggetto"], "soggetto", errs):
        return errs
    if not vc.check_fact(doc["stato_membro"], "stato_membro", errs, STATO_STATUSES):
        return errs
    sm = doc["stato_membro"]
    st = {k: doc[k].get("status") for k in FATTI}
    italy = is_italy(sm)
    other_state = sm.get("status") in vc.KNOWN and not italy
    if sm.get("status") == "NON_APPLICABILE":
        na = "Stato membro NON_APPLICABILE (l'utente dichiara di non operare nell'Unione)"
    elif other_state:
        na = "Stato membro dichiarato diverso dall'Italia: la skill riguarda solo la disciplina italiana"
    else:
        na = None
    by_id = vc.check_fonti_da_consultare(doc["fonti_da_consultare"], FONTI, errs)
    vc.check_documenti(doc["documenti"], DOC_CATEGORIE, errs)
    docs = vc.doc_index(doc["documenti"])
    if not italy:
        for i, f in enumerate(doc["fonti_da_consultare"], 1):
            if isinstance(f, dict) and isinstance(f.get("descrizione"), str) and FONTE_IT_RE.search(f["descrizione"]):
                errs.append(f"fonte {i}: descrizione: nome di una fonte italiana con Stato membro non dichiarato come Italia: "
                            "indicare la categoria")

    fatti_ambiti, ambiti_status, pa = {}, {}, False
    closed = True
    for i, a in enumerate(doc["ambiti"], 1):
        lab = f"ambito {i}"
        if not vc.keys_exact(a, AMBITO_KEYS, lab, errs):
            closed = False
            continue
        if a.get("etichetta") not in AMBITI:
            errs.append(f"{lab}: etichetta '{a.get('etichetta')}' non ammessa (etichette di lavoro: {', '.join(sorted(AMBITI))})")
        pa = pa or a.get("etichetta") == "pubblica_amministrazione"
        fs = a["fatto"].get("status") if vc.check_fact(a["fatto"], f"{lab}, fatto", errs, vc.ITEM_STATUSES) else None
        vc.check_documenti_ids({"documenti_ids": a.get("documenti_ids"), "examined": a["fatto"].get("examined")
                                if isinstance(a.get("fatto"), dict) else False}, docs, lab, errs)
        vc.check_fonti_ids(a.get("fonti_ids"), by_id, lab, errs)
        links = a.get("fonti_ids") if isinstance(a.get("fonti_ids"), list) else []
        if not any(by_id.get(x, {}).get("status") == "VERIFICATO" for x in links if isinstance(x, str)):
            closed = False
        if fs not in vc.KNOWN + ("NON_APPLICABILE",):
            closed = False
        if isinstance(a.get("id"), str):
            ambiti_status[a["id"]] = fs
    vc.unique_ids(doc["ambiti"], "ambiti", errs)
    amb_known = bool([a for a in doc["ambiti"] if isinstance(a, dict)])

    if pa and not na:
        vc.require_rinvio(doc, PA_SKILL, "ambito di pubblica amministrazione dichiarato", errs)

    targets = dict(st)
    targets["ambiti"] = "DICHIARATO" if amb_known else "MANCANTE"
    for k, s in ambiti_status.items():
        targets.setdefault(k, s)
    for coll in ("documenti", "fonti_da_consultare"):
        for it in doc[coll]:
            if isinstance(it, dict) and isinstance(it.get("id"), str):
                targets.setdefault(it["id"], it.get("status"))
    vc.check_questions(doc["questions"], targets, [] if na else list(ESSENZIALI), errs, doc=doc)
    vc.check_aux(doc, allowed_rinvii, SELF, errs)

    cats = vc.sources_by_category(doc["fonti_da_consultare"])
    blocked_data, blocked_fonti = vc.blocked_by(st, FATTI)
    if blocked_data is None and not amb_known:
        blocked_data = "nessun ambito dichiarato: perimetro ignoto"
    stuck = [c for c in FONTI_ESSENZIALI if any(s in ("CONFLITTO_FONTI", "NON_VERIFICABILE") for s in cats.get(c, []))]
    if blocked_fonti is None and stuck:
        blocked_fonti = "fonte nazionale essenziale in CONFLITTO_FONTI o NON_VERIFICABILE (" + ", ".join(stuck) + ")"
    blockers = []
    vc.common_blockers(doc, st, FONTI, blockers)
    if not closed:
        blockers.append("ambiti con fatti aperti o senza una fonte nazionale collegata esaminata")
    if not na and not blocked_data and not blocked_fonti:
        vc.require_all_categories(cats, FONTI, errs)
    vc.check_blocked_sheet(doc, errs, blocked=(blocked_data or blocked_fonti) and not na, registers=(), categories=FONTI)
    vc.decide_outcome(doc["outcome"], errs, blocked_data=blocked_data, blocked_fonti=blocked_fonti, blockers=blockers, doc=doc,
                      not_applicable=na, operational_lists=OPERATIONAL)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_italy.py", validate))
