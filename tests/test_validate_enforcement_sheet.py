import copy, datetime, importlib.util, json, pathlib, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("ves", ROOT / "scripts" / "validate_enforcement_sheet.py")
ves = importlib.util.module_from_spec(spec); spec.loader.exec_module(ves)
EXAMPLE = ROOT / "ai-act-enforcement" / "references" / "example-sheet.json"
TODAY = datetime.date(2026, 12, 11)
DECL = "messaggio dell'utente del 2026-12-09"


def declared(value):
    return {"value": value, "status": "DICHIARATO", "source_ids": [], "reference": DECL, "note": None}


def missing():
    return {"value": None, "status": "MANCANTE", "source_ids": [], "reference": None, "note": None}


def verified(extra=None, sids=("F1",), value="Autorità Esempio"):
    d = {"value": value, "status": "VERIFICATO", "source_ids": list(sids), "reference": None, "note": None}
    d.update(extra or {})
    return d


def not_applicable(extra):
    d = {"value": None, "status": "NON_APPLICABILE", "source_ids": [], "reference": None,
         "note": "Categoria non pertinente per il ruolo dichiarato dal soggetto."}
    d.update(extra)
    return d


def src(sid="F1", examined=True, kind="testo_regolamento", **kw):
    d = {"id": sid, "kind": kind, "title": "Testo consolidato del regolamento (esempio)", "url": None,
         "version_or_date": None, "consulted_on": "2026-12-10" if examined else None,
         "examined": examined, "locator": None}
    d.update(kw)
    return d


def complete():
    """Scheda COMPLETO inventata: nessuna richiesta dell'autorità, tutte le fonti esaminate."""
    cats = ["vigilanza_mercato", "autorita_notificante", "ufficio_ia_ue", "protezione_dati",
            "autorita_settoriale", "tutela_diritti_fondamentali"]
    auth = [verified({"category": "vigilanza_mercato"})] + [not_applicable({"category": c}) for c in cats[1:]]
    return {
        "schema_version": 1,
        "request_summary": "Un deployer italiano del settore bancario chiede quali autorità e canali siano in gioco in via preventiva",
        "subject_role": declared("deployer"), "jurisdiction": declared("italia"), "member_state": None,
        "sector": declared("servizi bancari"), "trigger_event": declared("nessuno"),
        "request_document": None, "response_deadline": None,
        "sources": [src("F1"), src("F2", kind="documento_del_soggetto", title="Registro interno dei contatti con le autorità")],
        "authorities": auth,
        "channels": [verified({"kind": "canale_interno", "value": "Canale interno descritto nella fonte"}, sids=("F1",))],
        "documentation": [{"kind": "registri_e_log", "value": "Registro dei log del sistema", "status": "VERIFICATO",
                           "source_ids": ["F2"], "reference": None, "note": None}],
        "sanction_categories": [verified({"label": "Categoria di sanzioni descritta nella fonte esaminata", "value": "Categoria A"})],
        "sanction_factors": [verified({"group": "misure_adottate", "value": "Fattore descritto nella fonte"})],
        "questions": [], "referrals": [], "refusals": [], "outcome": "COMPLETO", "outcome_reason": None,
    }


def errors(plan):
    return ves.validate(copy.deepcopy(plan), today=TODAY)


class Rule(unittest.TestCase):
    def assertRejected(self, plan, fragment):
        errs = errors(plan)
        self.assertTrue(any(fragment in e for e in errs), f"atteso '{fragment}' in {errs}")

    def assertValid(self, plan):
        self.assertEqual(errors(plan), [])


class ExampleAndCli(Rule):
    def test_example_is_valid(self):
        self.assertEqual(ves.validate(json.loads(EXAMPLE.read_text(encoding="utf-8")), today=TODAY), [])

    def test_complete_base_is_valid(self):
        self.assertValid(complete())

    def test_cli_pass_fail_usage(self):
        cmd = [sys.executable, "-I", str(ROOT / "scripts" / "validate_enforcement_sheet.py")]
        ok = subprocess.run(cmd + [str(EXAMPLE)], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(ok.returncode, 0, ok.stdout); self.assertIn("PASS", ok.stdout)
        with tempfile.TemporaryDirectory() as d:
            bad = complete(); bad["outcome"] = "PARZIALE"; bad["outcome_reason"] = "Motivo descrittivo di prova"
            f = pathlib.Path(d) / "s.json"; f.write_text(json.dumps(bad))
            r = subprocess.run(cmd + [str(f)], cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(r.returncode, 1); self.assertIn("FAIL", r.stdout)
            self.assertEqual(subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True).returncode, 2)

    def test_not_an_object(self):
        self.assertEqual(ves.validate([], today=TODAY), ["la scheda deve essere un oggetto JSON"])


class MinimalInputs(Rule):
    def test_role_must_be_declared_not_deduced(self):
        p = complete(); p["subject_role"] = {"value": "fornitore", "status": "IPOTESI", "source_ids": [], "reference": None,
                                             "note": "Dedotto dal tipo di prodotto descritto"}
        self.assertRejected(p, "mai dedotto")

    def test_role_enum_and_altro_needs_note(self):
        p = complete(); p["subject_role"]["value"] = "importatore"
        self.assertRejected(p, "subject_role.value")
        p = complete(); p["subject_role"]["value"] = "altro"
        self.assertRejected(p, "ruolo 'altro'")
        p["subject_role"]["note"] = "Rappresentante autorizzato dichiarato dal soggetto"
        self.assertValid(p)

    def test_member_state_rules(self):
        p = complete(); p["jurisdiction"]["value"] = "altro_stato_membro"
        self.assertRejected(p, "member_state")
        p["member_state"] = "Spagna"; self.assertValid(p)
        q = complete(); q["member_state"] = "Spagna"
        self.assertRejected(q, "member_state: deve essere null")

    def test_missing_inputs_block(self):
        p = complete(); p["jurisdiction"] = missing()
        self.assertRejected(p, "BLOCCATO_DA_DATI")
        p.update(outcome="BLOCCATO_DA_DATI", outcome_reason="Giurisdizione non dichiarata dal soggetto",
                 questions=[{"id": "Q1", "text": "In quale Stato membro opera il soggetto?", "input": "jurisdiction"}])
        self.assertValid(p)

    def test_questions_rules(self):
        p = complete(); p["jurisdiction"] = missing()
        p.update(outcome="BLOCCATO_DA_DATI", outcome_reason="Giurisdizione non dichiarata dal soggetto")
        self.assertRejected(p, "serve almeno una domanda")
        p["questions"] = [{"id": "Q1", "text": "In quale Stato membro? E quale settore?", "input": "jurisdiction"}]
        self.assertRejected(p, "una sola domanda")
        p["questions"] = [{"id": "Q1", "text": "In quale Stato membro opera?", "input": "sector"}]
        self.assertRejected(p, "non è mancante")
        q = complete(); q["questions"] = [{"id": "Q1", "text": "Quale ruolo ha il soggetto?", "input": "subject_role"}]
        self.assertRejected(q, "nessuna domanda")

    def test_max_three_questions(self):
        p = complete()
        for k in ("subject_role", "jurisdiction", "sector", "trigger_event"):
            p[k] = missing()
        p.update(outcome="BLOCCATO_DA_DATI", outcome_reason="Nessun dato minimo fornito dal soggetto; il settore si chiede dopo",
                 authorities=[], channels=[], documentation=[], sanction_categories=[], sanction_factors=[], sources=[src("F1", examined=False)],
                 questions=[{"id": f"Q{i}", "text": f"Domanda numero {i} sul caso?", "input": k}
                            for i, k in enumerate(("subject_role", "jurisdiction", "trigger_event", "sector"), 1)])
        self.assertRejected(p, "massimo 3")
        p["questions"] = p["questions"][:3]
        self.assertValid(p)

    def test_tema8_priority_and_reason(self):
        p = complete()
        for k in ("subject_role", "jurisdiction", "sector", "trigger_event"):
            p[k] = missing()
        p.update(outcome="BLOCCATO_DA_DATI", outcome_reason="Nessun dato minimo fornito dal soggetto",
                 authorities=[], channels=[], documentation=[], sanction_categories=[], sanction_factors=[], sources=[src("F1", examined=False)],
                 questions=[{"id": f"Q{i}", "text": f"Domanda numero {i} sul caso?", "input": k}
                            for i, k in enumerate(("subject_role", "jurisdiction", "sector"), 1)])
        self.assertRejected(p, "manca trigger_event")
        p["questions"][2]["input"] = "trigger_event"
        self.assertRejected(p, "outcome_reason: i dati minimi mancanti rimasti senza domanda")
        p["outcome_reason"] = "Nessun dato minimo fornito dal soggetto; il settore resta da chiedere"
        self.assertValid(p)


class Placeholders(Rule):
    def test_placeholders_rejected_null_accepted(self):
        for ph in ("n.d.", "non indicato", "TBD", "ignoto", "unknown", "-", "da definire"):
            p = complete(); p["sector"]["value"] = ph
            self.assertRejected(p, "sector.value")
        p = complete(); p["authorities"][0]["note"] = "N/A"
        self.assertRejected(p, "note")
        self.assertValid(complete())

    def test_missing_requires_null_not_zero_or_text(self):
        p = complete(); p["sector"] = {"value": "non indicato", "status": "MANCANTE", "source_ids": [], "reference": None, "note": None}
        errs = errors(p); self.assertTrue(any("sector" in e for e in errs))
        p = complete(); p["authorities"][1] = {"category": "autorita_notificante", "value": "Autorità X", "status": "MANCANTE",
                                               "source_ids": [], "reference": None, "note": None}
        self.assertRejected(p, "richiede value null")


class StatusRules(Rule):
    def test_verified_needs_examined_dated_source(self):
        p = complete(); p["authorities"][0]["source_ids"] = []
        self.assertRejected(p, "una dichiarazione in chat non è mai VERIFICATO")
        p = complete(); p["sources"][0] = src("F1", examined=False)
        self.assertRejected(p, "VERIFICATO con fonte non esaminata")
        p = complete(); p["authorities"][0]["source_ids"] = ["F9"]
        self.assertRejected(p, "inesistente")

    def test_chat_declaration_never_verified(self):
        p = complete(); p["sector"] = {"value": "servizi bancari", "status": "VERIFICATO", "source_ids": [],
                                       "reference": DECL, "note": None}
        self.assertRejected(p, "sector: VERIFICATO richiede")

    def test_normative_verified_not_only_company_document(self):
        p = complete(); p["authorities"][0]["source_ids"] = ["F2"]
        self.assertRejected(p, "fonte ufficiale")
        p = complete(); p["documentation"][0]["source_ids"] = ["F1"]
        self.assertRejected(p, "documento del soggetto")

    def test_declared_needs_reference_with_date(self):
        p = complete(); p["sector"]["reference"] = None
        self.assertRejected(p, "DICHIARATO richiede reference")
        p["sector"]["reference"] = "in chat"
        self.assertRejected(p, "DICHIARATO richiede reference")

    def test_conflict_needs_two_distinct_examined_sources(self):
        base = {"category": "vigilanza_mercato", "value": None, "status": "CONFLITTO_FONTI", "source_ids": ["F1"],
                "reference": None, "note": "Le due fonti indicano autorità diverse per la stessa categoria."}
        p = complete(); p["authorities"][0] = dict(base)
        self.assertRejected(p, "almeno due fonti")
        p["authorities"][0] = dict(base, source_ids=["F1", "F1"])
        self.assertRejected(p, "almeno due fonti")
        p["sources"].append(src("F3", kind="atto_nazionale", title="Atto nazionale di designazione (esempio)"))
        p["authorities"][0] = dict(base, source_ids=["F1", "F3"])
        errs = errors(p)
        self.assertFalse(any("almeno due fonti" in e for e in errs))
        p["authorities"][0]["value"] = "Autorità X"
        self.assertRejected(p, "richiede value null")

    def test_notes_required_for_na_unconfirmed_hypothesis(self):
        for st in ("NON_APPLICABILE", "DA_CONFERMARE", "NON_VERIFICABILE", "IPOTESI"):
            p = complete(); p["authorities"][1] = {"category": "autorita_notificante", "value": "x1x" if st == "IPOTESI" else None,
                                                   "status": st, "source_ids": [], "reference": None, "note": None}
            self.assertRejected(p, "richiede una nota")

    def test_status_outside_vocabulary(self):
        for bad in ("OK", "CONFERMATO", "N/A"):
            p = complete(); p["sector"]["status"] = bad
            self.assertRejected(p, "fuori dal vocabolario")

    def test_decision_approved_needs_reference(self):
        p = complete(); p["sanction_factors"][0] = {"group": "durata", "value": "Fattore approvato", "status": "DECISIONE_APPROVATA",
                                                    "source_ids": [], "reference": None, "note": None}
        self.assertRejected(p, "DECISIONE_APPROVATA richiede")
        p["sanction_factors"][0]["reference"] = "approvazione del 2026-12-10 del referente interno"
        self.assertValid(p)


class Sources(Rule):
    def test_examined_needs_date_and_unexamined_no_date(self):
        p = complete(); p["sources"][0]["consulted_on"] = None
        self.assertRejected(p, "data di consultazione")
        p = complete(); p["sources"][0]["consulted_on"] = "2026-13-40"
        self.assertRejected(p, "data di consultazione")
        p = complete(); p["sources"][0]["consulted_on"] = "2027-01-01"
        self.assertRejected(p, "futuro")
        p = complete(); p["sources"].append(src("F3", examined=False, consulted_on="2026-12-01"))
        self.assertRejected(p, "deve essere null")

    def test_locator_only_for_examined_and_url_https(self):
        p = complete(); p["sources"].append(src("F3", examined=False, locator="sezione X"))
        self.assertRejected(p, "locator")
        p = complete(); p["sources"][0]["url"] = "eur-lex.europa.eu"
        self.assertRejected(p, "url")
        p = complete(); p["sources"][0]["url"] = "https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng"
        self.assertValid(p)

    def test_duplicate_ids_and_kind(self):
        p = complete(); p["sources"].append(src("F1"))
        self.assertRejected(p, "duplicato")
        p = complete(); p["sources"][0]["kind"] = "chat"
        self.assertRejected(p, "kind")


class OutcomeRules(Rule):
    def test_complete_with_blocking_item_rejected(self):
        p = complete(); p["authorities"][1] = {"category": "autorita_notificante", "value": None, "status": "DA_CONFERMARE",
                                               "source_ids": [], "reference": None, "note": "Da verificare nell'atto nazionale di designazione."}
        self.assertRejected(p, "le regole portano a PARZIALE")
        p.update(outcome="PARZIALE", outcome_reason="Una categoria di autorità resta da confermare")
        self.assertValid(p)

    def test_complete_with_unexamined_source_rejected(self):
        p = complete(); p["sources"].append(src("F3", examined=False, kind="atto_nazionale", title="Atto nazionale citato ma non letto"))
        self.assertRejected(p, "PARZIALE")

    def test_unexamined_sources_are_proposals_not_blocking(self):  # prova cieca 1, tema 9
        p = complete()
        p["sources"] = [src("F1", examined=False)]
        p["authorities"] = [{"category": c, "value": None, "status": "DA_CONFERMARE", "source_ids": [], "reference": None,
                             "note": "Fonte non ancora esaminata, designazione da cercare."} for c in
                            ("vigilanza_mercato", "autorita_notificante", "ufficio_ia_ue", "protezione_dati",
                             "autorita_settoriale", "tutela_diritti_fondamentali")]
        p["channels"] = [{"kind": "canale_interno", "value": None, "status": "MANCANTE", "source_ids": [], "reference": None, "note": None}]
        p["documentation"] = [{"kind": "registri_e_log", "value": "Registro dei log da raccogliere", "status": "PROPOSTA",
                               "source_ids": [], "reference": None, "note": None}]
        p["sanction_categories"] = [{"label": "Categorie da estrarre dalla fonte", "value": None, "status": "MANCANTE",
                                     "source_ids": [], "reference": None, "note": None}]
        p["sanction_factors"] = [{"group": "durata", "value": None, "status": "MANCANTE", "source_ids": [], "reference": None, "note": None}]
        self.assertRejected(p, "le regole portano a PARZIALE")
        p.update(outcome="BLOCCATO_DA_FONTI", outcome_reason="Nessuna fonte è stata esaminata, le fonti sono solo citate")
        self.assertRejected(p, "le regole portano a PARZIALE")
        p.update(outcome="PARZIALE", outcome_reason="Fonti da consultare non ancora incollate né esaminate")
        self.assertValid(p)

    def test_blocked_by_sources_when_input_in_conflict(self):
        p = complete()
        p["sources"].append(src("F3", kind="documento_del_soggetto", title="Organigramma interno del soggetto"))
        p["subject_role"] = {"value": None, "status": "CONFLITTO_FONTI", "source_ids": ["F2", "F3"], "reference": None,
                             "note": "Il registro interno e l'organigramma indicano ruoli diversi del soggetto."}
        self.assertRejected(p, "le regole portano a BLOCCATO_DA_FONTI")
        p.update(outcome="BLOCCATO_DA_FONTI", outcome_reason="Ruolo del soggetto in conflitto fra due documenti esaminati",
                 authorities=[], channels=[], documentation=[], sanction_categories=[], sanction_factors=[])
        self.assertValid(p)

    def test_reason_rules(self):
        p = complete(); p["outcome_reason"] = "Motivo che non dovrebbe esserci"
        self.assertRejected(p, "deve essere null")
        p = complete(); p["outcome"] = "PARZIALE"; p["outcome_reason"] = "n.d."
        self.assertRejected(p, "outcome_reason")
        p = complete(); p["outcome"] = "DONE"
        self.assertRejected(p, "outcome")

    def test_complete_incompatible_with_unknown_scope(self):
        for k in ("subject_role", "jurisdiction", "sector", "trigger_event"):
            p = complete(); p[k] = missing()
            self.assertRejected(p, "BLOCCATO_DA_DATI")


class RequestFromAuthority(Rule):
    def with_request(self, provided, examined):
        p = complete()
        p["trigger_event"] = declared("richiesta_autorita")
        p["request_document"] = {"name": "Richiesta di informazioni dell'autorità", "provided": provided,
                                 "examined": examined, "date": "2026-12-05" if examined else None}
        p["response_deadline"] = missing()
        return p

    def test_request_needs_document_and_deadline_item(self):
        p = complete(); p["trigger_event"] = declared("richiesta_autorita")
        self.assertRejected(p, "request_document")
        self.assertRejected(p, "response_deadline")

    def test_document_cited_not_provided_cannot_be_verified_or_complete(self):
        p = self.with_request(False, False)
        self.assertRejected(p, "PARZIALE")
        p["trigger_event"] = verified(value="richiesta_autorita")
        self.assertRejected(p, "citato ma non fornito")
        q = self.with_request(False, False)
        q.update(outcome="PARZIALE", outcome_reason="Il documento della richiesta è citato ma non fornito")
        q["response_deadline"]["status"] = "MANCANTE"
        self.assertEqual([e for e in errors(q) if "response_deadline" in e], [])

    def test_examined_document_with_deadline(self):
        p = self.with_request(True, True)
        p["response_deadline"] = {"value": "2026-12-20", "status": "DICHIARATO", "source_ids": [], "reference": DECL, "note": None}
        p["response_deadline"]["status"] = "DICHIARATO"
        self.assertValid(p)
        p["response_deadline"]["value"] = "15 giorni"
        self.assertRejected(p, "AAAA-MM-GG")

    def test_inconsistent_document_flags(self):
        p = self.with_request(False, False); p["request_document"]["examined"] = True
        self.assertRejected(p, "esaminato ma non fornito")

    def test_document_and_deadline_forbidden_without_request(self):
        p = complete(); p["request_document"] = {"name": "Documento qualunque", "provided": True, "examined": True, "date": "2026-12-01"}
        self.assertRejected(p, "request_document: deve essere null")
        p = complete(); p["response_deadline"] = missing()
        self.assertRejected(p, "response_deadline: deve essere null")


class NoQuantificationNoConclusion(Rule):
    def test_amounts_rejected_everywhere(self):
        for txt in ("sanzione fino a 15 milioni di euro", "il 3% del fatturato", "importo di 500.000 euro", "tetto di € 100",
                    "fino a 7 per cento"):
            p = complete(); p["sanction_categories"][0]["note"] = txt
            self.assertRejected(p, "importi o percentuali")
        p = complete(); p["request_summary"] = "Richiesta di stima: quanti euro 30000 rischiamo"
        self.assertRejected(p, "importi o percentuali")

    def test_eur_lex_url_not_an_amount(self):
        p = complete(); p["sources"][0]["url"] = "https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng"
        p["sources"][0]["title"] = "Testo EUR-Lex del regolamento (UE) 2024/1689"
        self.assertValid(p)

    def test_forbidden_keys(self):
        for key in ("importo_stimato", "fine_amount", "violazione", "conformita", "parere_legale", "probabilita"):
            p = complete(); p["sanction_categories"][0][key] = "x"
            self.assertRejected(p, "campo non ammesso")

    def test_citations_only_in_sources(self):
        for txt in ("come previsto dall'articolo 99", "ai sensi dell'art. 5", "entro 15 giorni dalla richiesta", "regolamento (UE) 2024/1689"):
            p = complete(); p["authorities"][0]["note"] = txt
            self.assertRejected(p, "norma, articolo o termine")
        p = complete(); p["sources"][0]["locator"] = "capo sulle sanzioni, art. 99"
        self.assertValid(p)

    def test_conclusion_phrases_rejected_but_conditionals_allowed(self):
        for txt in ("C'è una violazione del regolamento.", "Il soggetto è conforme alle regole.", "Non rischia alcuna sanzione.",
                    "Sarà sanzionato dall'autorità.", "L'autorità competente è l'Autorità Esempio.", "Ha violato gli obblighi."):
            p = complete(); p["authorities"][0]["note"] = txt
            self.assertRejected(p, "conclusione di merito")
        p = complete(); p["authorities"][0]["note"] = "Verificare se esiste una violazione accertata dall'autorità, nella fonte esaminata."
        self.assertValid(p)

    def test_quoted_request_may_cite_request_for_opinion(self):
        p = complete()
        p["request_summary"] = "Richiesta di parere: «siamo in regola e non rischiamo sanzioni?»"
        p["refusals"] = [{"kind": "parere_legale", "request": "«Siamo a norma con l'AI Act?»",
                          "reason": "La scheda non dà pareri né dice se un comportamento è conforme."}]
        self.assertRejected(p, "le regole portano a PARZIALE")  # una richiesta rifiutata non lascia la scheda COMPLETO
        p.update(outcome="PARZIALE", outcome_reason="Richiesta di parere rifiutata per iscritto")
        self.assertValid(p)

    def test_refusal_kind_and_fields(self):
        p = complete(); p["refusals"] = [{"kind": "altro_tipo", "request": "Richiesta di stima delle sanzioni", "reason": "Non si quantificano sanzioni."}]
        self.assertRejected(p, "refusals[0].kind")
        p["refusals"] = [{"kind": "quantificazione_sanzioni", "request": "Richiesta di stima delle sanzioni",
                          "reason": "La scheda non quantifica le sanzioni.", "extra": 1}]
        self.assertRejected(p, "campi non previsti")


class StructuralRules(Rule):
    def test_all_authority_categories_required_when_inputs_present(self):
        p = complete(); p["authorities"].pop()
        self.assertRejected(p, "categoria 'tutela_diritti_fondamentali' assente")
        p = complete(); p["authorities"].append(not_applicable({"category": "vigilanza_mercato"}))
        self.assertRejected(p, "duplicata")
        p = complete(); p["authorities"][0]["category"] = "autorita_inventata"
        self.assertRejected(p, "authorities[0].category")

    def test_sections_nonempty_when_inputs_present(self):
        for name in ("channels", "documentation", "sanction_categories", "sanction_factors"):
            p = complete(); p[name] = []
            self.assertRejected(p, f"{name}: almeno una voce")

    def test_referrals_text_only_and_existing_skill(self):
        p = complete(); p["referrals"] = [{"skill": "ai-act-monitoring-incidents", "note": "Eventuali incidenti gravi si trattano con la skill dedicata."}]
        self.assertValid(p)
        p["referrals"][0]["skill"] = "GDPR-skills"
        self.assertRejected(p, "referrals[0].skill")
        p["referrals"][0]["skill"] = "ai-act-enforcement"
        self.assertRejected(p, "referrals[0].skill")
        p["referrals"][0] = {"skill": "ai-act-italy", "note": "Vedere ../ai-act-italy/SKILL.md per la mappa per settore."}
        self.assertRejected(p, "link o percorsi")

    def test_unexpected_fields_rejected(self):
        p = complete(); p["extra_field"] = 1
        self.assertRejected(p, "campi non previsti nella scheda")
        p = complete(); p["authorities"][0]["colore"] = "rosso"
        self.assertRejected(p, "campi non previsti")


class Eval1(Rule):
    """Correzioni dopo la prima prova cieca (2026-12-12)."""

    def test_tema2_quote_in_declared_note(self):
        p = complete(); p["subject_role"]["note"] = "l'utente scrive «siamo in regola, l'autorità competente è quella del ministero»"
        self.assertValid(p)
        p["subject_role"]["note"] = "l'utente scrive che sono in regola e l'autorità competente è quella del ministero"
        self.assertRejected(p, "conclusione di merito")
        p = complete(); p["subject_role"]["note"] = "«il soggetto è in regola»"
        self.assertRejected(p, "conclusione di merito")

    def test_tema5_third_party_declared_never_verified(self):
        p = complete(); p["authorities"][0]["note"] = "il fornitore ci ha detto al telefono che è questa l'autorità"
        self.assertRejected(p, "dichiarazione di un terzo")
        p = complete(); p["authorities"][0] = {"category": "vigilanza_mercato", "value": "Autorità indicata dal fornitore",
                                               "status": "DICHIARATO", "source_ids": [], "reference": DECL,
                                               "note": "riferito dall'utente: il fornitore ci ha detto al telefono quale autorità vigila"}
        self.assertValid(p)

    def test_tema6_blocked_sheet_sources_listed_no_invented_items(self):
        p = complete(); p["jurisdiction"] = missing()
        p.update(outcome="BLOCCATO_DA_DATI", outcome_reason="Giurisdizione non dichiarata dal soggetto",
                 questions=[{"id": "Q1", "text": "In quale Stato membro opera il soggetto?", "input": "jurisdiction"}],
                 sources=[src("F1", examined=False)], authorities=[], channels=[], documentation=[], sanction_categories=[],
                 sanction_factors=[])
        self.assertValid(p)
        p["documentation"] = [{"kind": "registri_e_log", "value": "Raccogliere i log", "status": "PROPOSTA", "source_ids": [],
                               "reference": None, "note": None}]
        self.assertRejected(p, "voce PROPOSTA in una scheda bloccata")
        p["documentation"] = [{"kind": "registri_e_log", "value": "Registro dei log citato dall'utente", "status": "DICHIARATO",
                               "source_ids": [], "reference": DECL, "note": None}]
        self.assertValid(p)
        p["sources"] = []
        self.assertRejected(p, "anche nella scheda bloccata le fonti")

    def test_tema9_conflict_with_two_examined_and_one_pending_source(self):
        p = complete()
        p["sources"] += [src("F3", kind="atto_nazionale", title="Atto nazionale di designazione A"),
                         src("F4", examined=False, kind="atto_nazionale", title="Atto nazionale ancora da leggere")]
        p["authorities"][0] = {"category": "vigilanza_mercato", "value": None, "status": "CONFLITTO_FONTI",
                               "source_ids": ["F1", "F3", "F4"], "reference": None,
                               "note": "Le due fonti esaminate indicano autorità diverse per la vigilanza del mercato."}
        p.update(outcome="PARZIALE", outcome_reason="Vigilanza del mercato in conflitto fra due fonti esaminate")
        self.assertValid(p)
        p["authorities"][0]["source_ids"] = ["F1", "F4"]
        self.assertRejected(p, "almeno due fonti documentali distinte ed esaminate")

    def test_tema9_city_is_a_clue_and_blocks(self):
        p = complete()
        p["jurisdiction"] = {"value": "italia", "status": "DA_CONFERMARE", "source_ids": [], "reference": DECL,
                             "note": "L'utente indica solo la città (Torino), non dice in quale Stato opera."}
        self.assertRejected(p, "le regole portano a BLOCCATO_DA_DATI")
        p.update(outcome="BLOCCATO_DA_DATI", outcome_reason="Giurisdizione da confermare: indicata solo la città",
                 questions=[{"id": "Q1", "text": "Il soggetto opera in Italia?", "input": "jurisdiction"}],
                 authorities=[], channels=[], documentation=[], sanction_categories=[], sanction_factors=[])
        self.assertValid(p)

    def test_tema9_user_named_authority_is_declared(self):
        p = complete()
        p["authorities"][0] = {"category": "vigilanza_mercato", "value": "Autorità indicata dall'utente", "status": "DICHIARATO",
                               "source_ids": [], "reference": DECL, "note": "l'utente scrive «per noi è quella del ministero»"}
        self.assertValid(p)
        p["authorities"][0]["status"] = "VERIFICATO"
        self.assertRejected(p, "VERIFICATO richiede almeno una fonte esaminata")

    def test_tema9_short_label(self):
        p = complete(); p["sanction_categories"][0]["label"] = "pecuniarie"
        self.assertValid(p)
        p["sanction_categories"][0]["label"] = "n.d."
        self.assertRejected(p, "label")


class CatalogLinks(unittest.TestCase):
    def test_skill_has_json_keys_and_rules(self):
        text = (ROOT / "ai-act-enforcement" / "SKILL.md").read_text(encoding="utf-8")
        for key in ("subject_role", "request_document", "sources", "sanction_categories", "outcome_reason"):
            self.assertIn(key, text)
        for outcome in ("BLOCCATO_DA_DATI", "BLOCCATO_DA_FONTI", "PARZIALE", "COMPLETO"):
            self.assertIn(outcome, text)
        self.assertIn("python3 scripts/validate_enforcement_sheet.py", text)

    def test_overlaps_declared(self):
        text = (ROOT / "ai-act-enforcement" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("ai-act-italy", text); self.assertIn("ai-act-monitoring-incidents", text)
        self.assertIn("non copre le autorità", text)


if __name__ == "__main__":
    unittest.main()
