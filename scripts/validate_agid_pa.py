#!/usr/bin/env python3
"""Validatore della scheda di lavoro di ai-act-agid-pa (solo libreria standard).

Uso (dalla radice del repo): python3 scripts/validate_agid_pa.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(soggetto, natura di pubblica amministrazione italiana SOLO se dichiarata, perimetro), l'esito per un soggetto che
dichiara di non essere una pubblica amministrazione italiana (la skill non si applica), i fatti su procedure di
adozione, acquisti, sistemi in uso, strategia e pianificazione, ruoli e referenti, competenze (etichette di lavoro)
SOLO dichiarati o letti, documenti e linee guida o fonti da consultare per categoria, domande, rinvii (anche a
design-italia-skills, solo per nome) e rifiuti, l'esito determinato dalle regole e l'assenza di contenuti delle linee
guida riportati a memoria (che cosa prevedono, quale prescrizione è obbligo o facoltà, stato o versione delle linee
guida), di paragrafi e pagine fuori dai campi di fonte e di conclusioni sugli obblighi dell'ente (controllo euristico).
NON applica le linee guida e NON verifica che le fonti dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "ai-act-agid-pa"
ROOT = pathlib.Path(__file__).resolve().parents[1]
EXTERNAL = ("design-italia-skills",)
FATTI = ("soggetto", "pubblica_amministrazione_italiana", "perimetro")
ESSENZIALI = ('pubblica_amministrazione_italiana', 'perimetro', 'soggetto')  # in ordine di priorità delle domande (SKILL, «Domande»)
ELEMENTI = {"procedure_di_adozione", "acquisti", "sistemi_in_uso", "strategia_e_pianificazione", "ruoli_e_referenti",
            "competenze_e_formazione", "altro"}
DOC_CATEGORIE = {"atto_di_adozione", "contratto_o_capitolato", "piano_o_strategia", "inventario", "atto_organizzativo", "altro"}
FONTI = {"linee_guida_agid_adozione", "linee_guida_agid_sviluppo_e_acquisto", "testo_regolamento", "normativa_nazionale"}
LISTS = ("fatti_pa", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
OPERATIONAL = ("fatti_pa", "fonti_da_consultare", "questions")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
EXTRA_KEYS = ("prescrizion", "modalita_prescrittiv", "categoria_prescrittiv", "requisit", "vincolant", "facoltativ", "stato_linee")
_LG = r"(?:le\s+)?linee\s+guida(?:\s+agid)?"
EXTRA_MERIT = [
    rf"\b{_LG}\s+(prevedono|impongono|richiedono|vietano|consentono|stabiliscono|prescrivono|raccomandano|dispongono|chiedono|"
    r"si applicano|non si applicano|valgono)\b",
    r"\b(linee\s+guida|prescrizion\w+|indicazion\w+|adempiment\w+|misur\w+|nomin\w+|piano|strategia|registro)\b[^.;?]{0,30}\b"
    r"(obbligatori\w*|facoltativ\w*|vincolant\w*|cogent\w*|raccomandat\w*)\b",
    r"\b(è|sono|costituisce|costituiscono)\s+(un\s+|una\s+)?(obbligo|obblighi|divieto|divieti|raccomandazion\w+|facoltà)\b",
    r"\b(l'ente|il comune|l'amministrazione|la pa|le pa|le amministrazioni)\s+(è|sono)\s+(tenut\w+|obbligat\w+|esent\w+)\b",
]
POS_RE = re.compile(r"§\s*\d|\bpar\.\s*\d|\bpagin[ae]\s+\d|\bpag\.\s*\d|\bdeterminazion\w+\s+(n\.?\s*)?\d", re.I)
STATO_LG_RE = re.compile(r"\blinee\s+guida\b[^.;?]{0,40}\b(definitiv\w+|bozz\w+|in consultazione|approvat\w+|adottat\w+|pubblicat\w+\s+il)\b", re.I)


def agid_text(path, s):
    if POS_RE.search(s):
        return (f"paragrafo, pagina o atto delle linee guida fuori dai campi di fonte in {path}: '{s[:60]}': i riferimenti "
                "puntuali stanno in source_ref, riferimento_fonte o riportato, come si leggono nel testo incollato")
    if STATO_LG_RE.search(s):
        return (f"stato o versione delle linee guida fuori dai campi di fonte in {path}: '{s[:60]}': lo stato (definitive, "
                "bozza, data) si legge nella fonte incollata, non si scrive a memoria")
    return None


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEYS, extra_assertive=EXTRA_MERIT + vc.DUTY_MERIT,
                              extra_text_checks=(agid_text,))
    if not vc.check_header(doc, TOP_KEYS, LISTS, errs):
        return errs
    allowed_rinvii = (vc.repo_skills(ROOT) if skills is None else set(skills)) - {SELF}
    for k in FATTI:
        if not vc.check_fact(doc[k], k, errs, boolean=(k == "pubblica_amministrazione_italiana")):
            return errs
    st = {k: doc[k].get("status") for k in FATTI}
    pa = doc["pubblica_amministrazione_italiana"]
    na = ("il soggetto dichiara di non essere una pubblica amministrazione italiana: la skill non si applica"
          if pa.get("status") in vc.KNOWN and pa.get("value") is False else None)
    by_id = vc.check_fonti_da_consultare(doc["fonti_da_consultare"], FONTI, errs)
    vc.check_documenti(doc["documenti"], DOC_CATEGORIE, errs)
    docs = vc.doc_index(doc["documenti"])
    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    operational = not na and not blocked_data and not blocked_fonti

    vc.check_register(doc["fatti_pa"], coll="fatti_pa", kind_key="elemento", kinds=ELEMENTI, text_key="fatto", by_id=by_id,
                      docs=docs, errs=errs, operational=operational, repeatable=("altro",), label="fatto della PA")

    targets = dict(st)
    for coll in ("fatti_pa", "documenti", "fonti_da_consultare"):
        for it in doc[coll]:
            if isinstance(it, dict) and isinstance(it.get("id"), str):
                targets.setdefault(it["id"], it.get("status"))
    vc.check_questions(doc["questions"], targets, [] if na else list(ESSENZIALI), errs, doc=doc)
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=EXTERNAL)

    blockers = []
    vc.common_blockers(doc, st, FONTI, blockers)
    fp = [x for x in doc["fatti_pa"] if isinstance(x, dict)]
    if any(x.get("status") not in vc.KNOWN + ("NON_APPLICABILE",) for x in fp):
        blockers.append("fatti su procedure, acquisti, sistemi, pianificazione, ruoli o competenze non dichiarati né letti")
    if operational:
        vc.require_all_categories(vc.sources_by_category(doc["fonti_da_consultare"]), FONTI, errs)
    vc.check_blocked_sheet(doc, errs, blocked=(blocked_data or blocked_fonti) and not na, registers=('fatti_pa',), categories=FONTI)
    vc.decide_outcome(doc["outcome"], errs, blocked_data=blocked_data, blocked_fonti=blocked_fonti, blockers=blockers, doc=doc,
                      not_applicable=na, operational_lists=OPERATIONAL)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_agid_pa.py", validate))
