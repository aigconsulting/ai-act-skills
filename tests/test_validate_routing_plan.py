import copy, importlib.util, json, pathlib, shutil, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("vrp", ROOT / "scripts" / "validate_routing_plan.py")
vrp = importlib.util.module_from_spec(spec); spec.loader.exec_module(vrp)
EXAMPLE = ROOT / "ai-act-orchestrator" / "references" / "example-plan.json"
ROUTING = vrp.load_routing_map()


def base():
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


def step(sid, order, skill, ready=True, prereqs=None, waits=None, reason="Motivo concreto legato alla richiesta dell'utente."):
    return {"id": sid, "order": order, "skill": skill, "reason": reason, "ready": ready,
            "prerequisites": prereqs or [], "waits_for": waits or []}


def known(skill, status="DICHIARATO", note="Esito riferito dall'utente nel messaggio"):
    return {"item": f"Esito già noto di {skill}", "skill": skill, "status": status, "note": note}


def simple(steps, outcome="COMPLETO", reason=None, questions=None, **extra):
    plan = {"schema_version": 1, "request_summary": "Richiesta di prova su un singolo tema", "outcome": outcome,
            "outcome_reason": reason, "steps": steps, "questions": questions or [], "not_covered": [],
            "referrals": [], "refusals": []}
    plan.update(extra)
    return plan


def errors(plan):
    return vrp.validate(copy.deepcopy(plan), routing=ROUTING)


class Rule(unittest.TestCase):
    def assertRejected(self, plan, fragment):
        errs = errors(plan)
        self.assertTrue(any(fragment in e for e in errs), f"atteso '{fragment}' in {errs}")

    def assertValid(self, plan):
        self.assertEqual(errors(plan), [])


class ExampleAndMap(Rule):
    def test_example_is_valid(self):
        self.assertValid(base())

    def test_cli_pass_and_fail(self):
        cmd = [sys.executable, "-I", str(ROOT / "scripts" / "validate_routing_plan.py")]
        ok = subprocess.run(cmd + [str(EXAMPLE)], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(ok.returncode, 0, ok.stdout)
        self.assertIn("PASS", ok.stdout)
        with tempfile.TemporaryDirectory() as d:
            bad = base(); bad["steps"][0]["skill"] = "ai-act-inesistente"
            f = pathlib.Path(d) / "p.json"; f.write_text(json.dumps(bad))
            r = subprocess.run(cmd + [str(f)], cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(r.returncode, 1); self.assertIn("FAIL", r.stdout)
            self.assertEqual(subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True).returncode, 2)

    def test_map_matches_repo(self):
        self.assertEqual(vrp.check_map(ROUTING), [])
        self.assertEqual(sorted(ROUTING), vrp.repo_skills())
        self.assertEqual(len(vrp.repo_skills()), 15)

    def test_map_out_of_sync_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d)
            (root / "ai-act-nuova").mkdir(); (root / "ai-act-nuova" / "SKILL.md").write_text("x")
            errs = vrp.check_map({"ai-act-vecchia": {"requires": [], "recommends": []}}, root)
            self.assertTrue(any("non mappata" in e for e in errs))
            self.assertTrue(any("inesistente" in e for e in errs))

    def test_map_cycle_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d)
            for n in ("a", "b"):
                (root / n).mkdir(); (root / n / "SKILL.md").write_text("x")
            cyc = {"a": {"requires": ["b"], "recommends": []}, "b": {"requires": ["a"], "recommends": []}}
            self.assertTrue(any("ciclo" in e for e in vrp.check_map(cyc, root)))

    def test_table_in_map_lists_every_skill(self):
        text = (ROOT / "ai-act-orchestrator" / "references" / "routing-map.md").read_text(encoding="utf-8")
        for name in vrp.repo_skills():
            self.assertIn(f"[`{name}`](../../{name}/SKILL.md)", text)

    def test_test_cases_file(self):
        text = (ROOT / "ai-act-orchestrator" / "references" / "test-cases.md").read_text(encoding="utf-8")
        rows = [l for l in text.splitlines() if l[:1] == "|" and l.split("|")[1].strip().isdigit()]
        self.assertEqual(len(rows), 10)
        self.assertIn("eseguiti una volta con agente isolato", text)
        self.assertIn("restano non eseguiti", text)
        import re
        for name in set(re.findall(r"`(ai-act-[a-z-]+)`", text)):
            self.assertIn(name, vrp.repo_skills() + ["ai-act-orchestrator"])


class EnforcementRouting(Rule):
    """Instradamento di vigilanza, autorità e sanzioni verso ai-act-enforcement."""
    MIN = ("Ruolo dichiarato dal soggetto", "Giurisdizione dichiarata (Italia o altro Stato membro)",
           "Settore in cui il sistema è usato", "Evento che apre il caso (richiesta, segnalazione, nessuno)")

    def prereqs(self, status="DICHIARATO", missing=()):
        return [{"item": t, "skill": None, "status": "MANCANTE" if t in missing else status, "note": None} for t in self.MIN]

    def test_map_has_enforcement_without_requires(self):
        self.assertEqual(ROUTING["ai-act-enforcement"]["requires"], [])
        self.assertEqual(ROUTING["ai-act-enforcement"]["recommends"], [])

    def test_map_no_longer_lists_sanctions_as_not_covered(self):
        text = (ROOT / "ai-act-orchestrator" / "references" / "routing-map.md").read_text(encoding="utf-8")
        not_covered = text.split("## Temi NON_COPERTO")[1].split("## Repo di rinvio")[0]
        self.assertNotIn("Sanzioni, poteri", not_covered)
        self.assertNotIn("Autorità di vigilanza e assetto", not_covered)
        self.assertIn("sandbox", not_covered)

    def test_accepted_ready_with_four_declared_minimums(self):
        self.assertValid(simple([step("S1", 1, "ai-act-enforcement", prereqs=self.prereqs())]))

    def test_accepted_alone_without_scope_or_roles(self):
        plan = simple([step("S1", 1, "ai-act-enforcement", prereqs=self.prereqs())])
        self.assertValid(plan)

    def test_accepted_not_ready_with_question_per_missing_minimum(self):
        q = [{"id": "Q1", "text": "Qual è il ruolo dichiarato del soggetto?"}]
        plan = simple([step("S1", 1, "ai-act-enforcement", ready=False,
                            prereqs=self.prereqs(missing=(self.MIN[0],)), waits=["Q1"])],
                      outcome="BLOCCATO_DA_DATI", reason="Manca il ruolo dichiarato dal soggetto.", questions=q)
        self.assertValid(plan)

    def test_rejected_ready_with_missing_minimum(self):
        for i in range(4):
            plan = simple([step("S1", 1, "ai-act-enforcement", prereqs=self.prereqs(missing=(self.MIN[i],)))])
            self.assertRejected(plan, "ready=true con prerequisito")

    def test_rejected_not_ready_without_question(self):
        plan = simple([step("S1", 1, "ai-act-enforcement", ready=False, prereqs=self.prereqs(missing=(self.MIN[1],)))],
                      outcome="BLOCCATO_DA_DATI", reason="Manca la giurisdizione dichiarata.",
                      questions=[{"id": "Q1", "text": "In quale Stato membro opera il soggetto?"}])
        self.assertRejected(plan, "senza domanda")

    def test_accepted_with_sandbox_not_covered_and_refusal(self):
        q = [{"id": "Q1", "text": "Qual è il ruolo dichiarato del soggetto?"}]
        plan = simple([step("S1", 1, "ai-act-enforcement", ready=False,
                            prereqs=self.prereqs(missing=self.MIN), waits=["Q1"])],
                      outcome="BLOCCATO_DA_DATI", reason="Mancano i dati minimi della scheda su vigilanza e sanzioni.",
                      questions=q,
                      not_covered=[{"topic": "Sandbox regolatoria", "reason": "Nessuna skill del repo copre le sandbox."}],
                      refusals=[{"request": "richiesta di valutare quanto si rischia", "reason": "La scheda non quantifica sanzioni."}])
        self.assertValid(plan)

    def test_rejected_enforcement_as_referral(self):
        plan = simple([], outcome="PARZIALE", reason="Rinvio di prova senza passi",
                      referrals=[{"repo": "ai-act-enforcement", "skill": None, "note": "Vigilanza e sanzioni, rinvio di prova."}])
        self.assertRejected(plan, "referral_repos")

    def test_test_case_4_routes_sanctions(self):
        text = (ROOT / "ai-act-orchestrator" / "references" / "test-cases.md").read_text(encoding="utf-8")
        row4 = [l for l in text.splitlines() if l.startswith("| 4 |")][0]
        self.assertIn("ai-act-enforcement", row4)


class SkillsExist(Rule):
    def test_accepted(self):
        self.assertValid(simple([step("S1", 1, "ai-act-scope", prereqs=[
            {"item": "Descrizione del sistema", "skill": None, "status": "DICHIARATO", "note": None}])]))

    def test_rejected_unknown_skill(self):
        self.assertRejected(simple([step("S1", 1, "gdpr-dpia")]), "non esiste nel repo")

    def test_rejected_orchestrator_as_step(self):
        self.assertRejected(simple([step("S1", 1, "ai-act-orchestrator")]), "non esiste nel repo")

    def test_rejected_duplicate_skill(self):
        self.assertRejected(simple([step("S1", 1, "ai-act-scope"), step("S2", 2, "ai-act-scope")]), "più volte")


class Ordering(Rule):
    def test_accepted_order(self):
        self.assertValid(simple([step("S1", 1, "ai-act-scope"), step("S2", 2, "ai-act-operator-roles")]))

    def test_rejected_required_after(self):
        self.assertRejected(simple([step("S1", 1, "ai-act-operator-roles"), step("S2", 2, "ai-act-scope"),
                                    step("S3", 3, "ai-act-risk-classifier")]), "ordine errato")

    def test_rejected_risk_classifier_before_roles(self):
        plan = simple([step("S1", 1, "ai-act-scope"), step("S2", 2, "ai-act-risk-classifier"),
                       step("S3", 3, "ai-act-operator-roles")])
        self.assertRejected(plan, "ordine errato")

    def test_rejected_recommended_after(self):
        plan = simple([step("S1", 1, "ai-act-scope"), step("S2", 2, "ai-act-operator-roles"),
                       step("S3", 3, "ai-act-risk-classifier"), step("S4", 4, "ai-act-prohibited-practices")])
        self.assertRejected(plan, "ordine errato")

    def test_accepted_recommended_before(self):
        plan = simple([step("S1", 1, "ai-act-scope"), step("S2", 2, "ai-act-prohibited-practices"),
                       step("S3", 3, "ai-act-operator-roles"), step("S4", 4, "ai-act-risk-classifier")])
        self.assertValid(plan)

    def test_rejected_missing_required_not_declared(self):
        self.assertRejected(simple([step("S1", 1, "ai-act-high-risk-controls")]), "né nel piano né dichiarato")

    def test_accepted_required_declared_by_user(self):
        prereqs = [known("ai-act-scope"), known("ai-act-operator-roles"), known("ai-act-risk-classifier")]
        self.assertValid(simple([step("S1", 1, "ai-act-high-risk-controls", prereqs=prereqs)]))

    def test_rejected_declared_without_source_note(self):
        prereqs = [known("ai-act-scope"), known("ai-act-operator-roles"), known("ai-act-risk-classifier", note=None)]
        self.assertRejected(simple([step("S1", 1, "ai-act-high-risk-controls", prereqs=prereqs)]), "nota sulla fonte")

    def test_rejected_order_numbers(self):
        self.assertRejected(simple([step("S1", 2, "ai-act-scope")]), "steps.order")


class ReasonAndPrereqs(Rule):
    def test_rejected_placeholder_reason(self):
        for bad in ("n.d.", "non indicato", "TBD", "", "ai-act-scope"):
            self.assertRejected(simple([step("S1", 1, "ai-act-scope", reason=bad)]), "reason")

    def test_rejected_status_outside_vocabulary(self):
        prereq = [{"item": "Descrizione del sistema", "skill": None, "status": "NON" + "_VERIFICATO", "note": None}]
        self.assertRejected(simple([step("S1", 1, "ai-act-scope", prereqs=prereq)]), "fuori dal vocabolario")

    def test_accepted_all_vocabulary_statuses_for_facts(self):
        for st in vrp.STATUSES - vrp.BLOCKING:
            prereq = [{"item": "Descrizione del sistema", "skill": None, "status": st, "note": None}]
            self.assertValid(simple([step("S1", 1, "ai-act-scope", prereqs=prereq)]))

    def test_rejected_placeholder_note_instead_of_null(self):
        prereq = [{"item": "Descrizione del sistema", "skill": None, "status": "DICHIARATO", "note": "n.d."}]
        self.assertRejected(simple([step("S1", 1, "ai-act-scope", prereqs=prereq)]), "usare null")

    def test_rejected_placeholder_condition(self):
        s = step("S1", 1, "ai-act-scope"); s["condition"] = "TBD"
        self.assertRejected(simple([s]), "condition")

    def test_accepted_condition(self):
        s = step("S1", 1, "ai-act-scope"); s["condition"] = "Solo se l'utente conferma l'uso nell'Unione"
        self.assertValid(simple([s]))


class ReadyRules(Rule):
    def blocked(self, status, ready, waits):
        prereq = [{"item": "Dato essenziale richiesto", "skill": None, "status": status, "note": None}]
        q = [{"id": "Q1", "text": "Qual è la finalità prevista del sistema?"}]
        return simple([step("S1", 1, "ai-act-scope", ready=ready, prereqs=prereq, waits=waits)],
                      outcome="BLOCCATO_DA_DATI", reason="Manca la finalità del sistema per instradare.", questions=q)

    def test_accepted_not_ready_with_question(self):
        for st in ("MANCANTE", "DA_CONFERMARE"):
            self.assertValid(self.blocked(st, False, ["Q1"]))

    def test_rejected_ready_with_blocking_prerequisite(self):
        for st in ("MANCANTE", "DA_CONFERMARE"):
            self.assertRejected(self.blocked(st, True, []), "ready=true con prerequisito")

    def test_rejected_not_ready_without_question(self):
        self.assertRejected(self.blocked("MANCANTE", False, []), "senza domanda")

    def test_rejected_waits_for_unknown_question(self):
        self.assertRejected(self.blocked("MANCANTE", False, ["Q9"]), "inesistente")

    def test_rejected_not_ready_without_reason_to_wait(self):
        plan = simple([step("S1", 1, "ai-act-scope", ready=False, waits=["Q1"])],
                      outcome="BLOCCATO_DA_DATI", reason="Serve una conferma dell'utente.",
                      questions=[{"id": "Q1", "text": "Qual è la finalità prevista del sistema?"}])
        self.assertRejected(plan, "senza prerequisito bloccante")

    def test_rejected_ready_depending_on_not_ready_step(self):
        prereq = [{"item": "Sistema non ancora indicato", "skill": None, "status": "MANCANTE", "note": None}]
        cls = step("S3", 3, "ai-act-risk-classifier"); cls["note"] = "Pronto; la scheda sui ruoli (S2) attende Q1."
        plan = simple([step("S1", 1, "ai-act-scope"),
                       step("S2", 2, "ai-act-operator-roles", ready=False, prereqs=prereq, waits=["Q1"]),
                       cls, step("S4", 4, "ai-act-high-risk-controls", ready=True)],
                      outcome="PARZIALE", reason="Il sistema dell'azienda non è indicato.",
                      questions=[{"id": "Q1", "text": "Quale sistema deve coprire la scheda sui ruoli?"}])
        self.assertRejected(plan, "un prerequisito del piano non è pronto")

    def test_rejected_ready_true_with_waits_for(self):
        plan = simple([step("S1", 1, "ai-act-scope", waits=["Q1"])],
                      questions=[{"id": "Q1", "text": "Qual è la finalità prevista del sistema?"}])
        self.assertRejected(plan, "non può attendere")


class Questions(Rule):
    def plan(self, n, multi=False):
        qs = [{"id": f"Q{i}", "text": f"Domanda numero {i} sul sistema in esame?"} for i in range(1, n + 1)]
        prereq = [{"item": "Dato essenziale richiesto", "skill": None, "status": "MANCANTE", "note": None}]
        return simple([step("S1", 1, "ai-act-scope", ready=False, prereqs=prereq, waits=[q["id"] for q in qs])],
                      outcome="BLOCCATO_DA_DATI", reason="Mancano dati essenziali sul sistema.", questions=qs)

    def test_accepted_three(self):
        self.assertValid(self.plan(3))

    def test_rejected_four(self):
        self.assertRejected(self.plan(4), "massimo 3")

    def test_rejected_placeholder_question(self):
        p = self.plan(1); p["questions"][0]["text"] = "TBD"
        self.assertRejected(p, "domanda assente")

    def test_rejected_two_questions_in_one(self):
        p = self.plan(1); p["questions"][0]["text"] = "Chi è il fornitore? E chi usa il sistema?"
        self.assertRejected(p, "una sola domanda")

    def test_rejected_orphan_question(self):
        p = self.plan(1); p["questions"].append({"id": "Q2", "text": "Altra domanda non attesa da nessuno?"})
        self.assertRejected(p, "non è attesa")


class NoConclusions(Rule):
    def test_rejected_conclusion_fields(self):
        for key in ("conformita", "certificazione", "parere_legale", "risk_class", "classificazione_rischio",
                    "compliance_status", "livello_rischio", "legal_opinion", "risk_level"):
            p = base(); p[key] = "x"
            self.assertRejected(p, "campo di conclusione")
            p = base(); p["steps"][0][key] = "x"
            self.assertRejected(p, "campo di conclusione")

    def test_rejected_conclusion_sentences(self):
        for text in ("Il sistema è ad alto rischio e va classificato di conseguenza.",
                     "Il sistema è conforme all'AI Act.", "Il sistema non è conforme ai requisiti.",
                     "La pratica è vietata dall'articolo 5.", "Il sistema rientra nell'ambito del Regolamento.",
                     "Certifico la conformità del sistema."):
            p = base(); p["steps"][0]["reason"] = text + " Motivo aggiuntivo per la prova."
            self.assertRejected(p, "conclusione di merito")

    def test_accepted_verification_wording(self):
        for text in ("Serve verificare se il sistema è ad alto rischio con la skill dedicata.",
                     "La skill stabilisce se la pratica è vietata nel contesto descritto.",
                     "Valutare se il sistema rientra nell'ambito del Regolamento."):
            p = base(); p["steps"][0]["reason"] = text
            self.assertValid(p)

    def test_refusal_is_accepted(self):
        plan = simple([], outcome="PARZIALE", reason="Richiesta di certificazione non instradabile.",
                      refusals=[{"request": "Dichiarazione di conformità firmata", "reason": "Le skill non rilasciano certificazioni né pareri legali."}])
        self.assertValid(plan)


class OutcomeRules(Rule):
    def test_completo_accepted(self):
        self.assertValid(simple([step("S1", 1, "ai-act-scope")]))

    def test_completo_with_reason_rejected(self):
        self.assertRejected(simple([step("S1", 1, "ai-act-scope")], reason="Nessun motivo necessario qui."), "deve essere null")

    def test_completo_without_steps_rejected(self):
        self.assertRejected(simple([]), "outcome COMPLETO")

    def test_completo_with_not_ready_rejected(self):
        p = base(); p["outcome"] = "COMPLETO"; p["outcome_reason"] = None
        self.assertRejected(p, "outcome COMPLETO")

    def test_parziale_requires_reason(self):
        p = base(); p["outcome_reason"] = None
        self.assertRejected(p, "outcome_reason")
        p = base(); p["outcome_reason"] = "n.d."
        self.assertRejected(p, "outcome_reason")

    def test_parziale_needs_ready_step(self):
        p = base()
        for s in p["steps"]:
            s["ready"] = False; s["waits_for"] = ["Q1"]; s.pop("note", None)
            s["prerequisites"] = [{"item": "Dato non ancora fornito", "skill": None, "status": "MANCANTE", "note": None}]
        self.assertRejected(p, "almeno un passo pronto")

    def test_parziale_without_waiting_rejected(self):
        p = simple([step("S1", 1, "ai-act-scope")], outcome="PARZIALE", reason="Tutto pronto, nessuna attesa.")
        self.assertRejected(p, "sarebbe COMPLETO")

    def test_parziale_with_not_covered_accepted(self):
        p = simple([step("S1", 1, "ai-act-scope")], outcome="PARZIALE", reason="Un tema della richiesta non è coperto.",
                   not_covered=[{"topic": "Sandbox regolatoria", "reason": "Nessuna skill del repo copre il tema."}])
        self.assertValid(p)

    def test_completo_with_not_covered_rejected(self):
        p = simple([step("S1", 1, "ai-act-scope")],
                   not_covered=[{"topic": "Sandbox regolatoria", "reason": "Nessuna skill del repo copre il tema."}])
        self.assertRejected(p, "PARZIALE")

    def test_bloccato_without_questions_rejected(self):
        p = simple([], outcome="BLOCCATO_DA_DATI", reason="Mancano i dati minimi per instradare.")
        self.assertRejected(p, "BLOCCATO_DA_DATI")

    def test_bloccato_with_ready_step_rejected(self):
        p = simple([step("S1", 1, "ai-act-scope")], outcome="BLOCCATO_DA_DATI", reason="Mancano dati minimi.",
                   questions=[{"id": "Q1", "text": "Qual è la finalità del sistema?"}])
        self.assertRejected(p, "nessun passo può essere pronto")

    def test_bloccato_da_fonti_not_allowed(self):
        p = simple([], outcome="BLOCCATO_DA_FONTI", reason="Fonti non disponibili.")
        self.assertRejected(p, "outcome")

    def test_bloccato_only_questions_accepted(self):
        p = simple([], outcome="BLOCCATO_DA_DATI", reason="Mancano i dati minimi per instradare.",
                   questions=[{"id": "Q1", "text": "Che cosa fa il sistema e per chi?"}])
        self.assertValid(p)


class NotCoveredAndReferrals(Rule):
    def out(self, **kw):
        return simple([], outcome="PARZIALE", reason="Nessuna skill del repo è instradabile.", **kw)

    def test_not_covered_accepted(self):
        self.assertValid(self.out(not_covered=[{"topic": "Sanzioni e vigilanza", "reason": "Nessuna skill del repo copre questo tema."}]))

    def test_not_covered_placeholder_rejected(self):
        self.assertRejected(self.out(not_covered=[{"topic": "Sanzioni", "reason": "TBD"}]), "motivo assente")
        self.assertRejected(self.out(not_covered=[{"topic": "n.d.", "reason": "Nessuna skill del repo copre questo tema."}]), "topic")

    def test_referral_text_only_accepted(self):
        self.assertValid(self.out(referrals=[{"repo": "GDPR-skills", "skill": None, "note": "La DPIA è trattata in un altro repo AIG."}]))

    def test_referral_with_link_or_ready_rejected(self):
        r = {"repo": "GDPR-skills", "skill": None, "note": "La DPIA è trattata in un altro repo AIG."}
        self.assertRejected(self.out(referrals=[dict(r, ready=True)]), "solo testo")
        self.assertRejected(self.out(referrals=[dict(r, skill="../GDPR-skills/gdpr-dpia/SKILL.md")]), "link o percorsi")
        self.assertRejected(self.out(referrals=[dict(r, note="Vedi https://github.com/aigconsulting/GDPR-skills per la DPIA.")]), "link o percorsi")

    def test_referral_to_local_repo_or_skill_rejected(self):
        r = {"repo": "ai-act-skills", "skill": None, "note": "Rinvio al repo corrente non ammesso."}
        self.assertRejected(self.out(referrals=[r]), "repo corrente")
        r = {"repo": "GDPR-skills", "skill": "ai-act-scope", "note": "La skill indicata appartiene a questo repo."}
        self.assertRejected(self.out(referrals=[r]), "skill di questo repo")

    def test_referral_placeholder_skill_rejected(self):
        r = {"repo": "GDPR-skills", "skill": "n.d.", "note": "La DPIA è trattata in un altro repo AIG."}
        self.assertRejected(self.out(referrals=[r]), "usare null")


REF_NOTE = "La DPIA è trattata in un altro repo AIG."
CITED = "L'utente chiede: «certificami che il nostro sistema è conforme all'AI Act»."


class Round1Fixes(Rule):
    """Correzioni dopo la prima prova con agente isolato (eval-results.md)."""

    # (a) regola unica su ready
    def test_ready_blocked_by_every_severe_status(self):
        self.assertEqual(vrp.BLOCKING, {"MANCANTE", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "IPOTESI"})
        for st in sorted(vrp.BLOCKING):
            prereq = [{"item": "Dato essenziale richiesto", "skill": None, "status": st, "note": None}]
            self.assertRejected(simple([step("S1", 1, "ai-act-scope", prereqs=prereq)]), "ready=true con prerequisito")

    def test_ready_allowed_with_non_blocking_statuses(self):
        for st in ("VERIFICATO", "DICHIARATO", "PROPOSTA", "DECISIONE_APPROVATA", "NON_APPLICABILE"):
            prereq = [{"item": "Dato essenziale richiesto", "skill": None, "status": st, "note": None}]
            self.assertValid(simple([step("S1", 1, "ai-act-scope", prereqs=prereq)]))

    # (b) piano senza passi
    def test_no_steps_parziale_without_questions(self):
        for extra in ({"not_covered": [{"topic": "Sandbox regolatoria", "reason": "Nessuna skill del repo copre il tema."}]},
                      {"referrals": [{"repo": "GDPR-skills", "skill": None, "note": REF_NOTE}]},
                      {"refusals": [{"request": "Parere legale firmato", "reason": "Le skill non rilasciano pareri legali."}]}):
            self.assertValid(simple([], outcome="PARZIALE", reason="Nessuna skill del repo è instradabile.", **extra))

    def test_no_steps_parziale_rejected_with_questions_or_nothing(self):
        q = [{"id": "Q1", "text": "Vuole anche un'analisi ai sensi dell'AI Act?"}]
        ref = [{"repo": "GDPR-skills", "skill": None, "note": REF_NOTE}]
        self.assertRejected(simple([], outcome="PARZIALE", reason="Solo un rinvio ad altro repo.", questions=q, referrals=ref),
                            "con domande aperte")
        self.assertRejected(simple([], outcome="PARZIALE", reason="Non c'è nulla da dire qui."), "serve almeno un tema")

    def test_no_steps_bloccato_only_with_questions(self):
        q = [{"id": "Q1", "text": "Vuole anche un'analisi ai sensi dell'AI Act?"}]
        ref = [{"repo": "GDPR-skills", "skill": None, "note": REF_NOTE}]
        self.assertValid(simple([], outcome="BLOCCATO_DA_DATI", reason="Serve sapere se occorre anche l'AI Act.", questions=q, referrals=ref))
        self.assertRejected(simple([], outcome="BLOCCATO_DA_DATI", reason="Solo un rinvio ad altro repo.", referrals=ref),
                            "servono domande")

    # (c) richiesta citata
    def test_quoted_request_is_accepted(self):
        plan = simple([], outcome="PARZIALE", reason="La richiesta di certificazione non è instradabile.",
                      refusals=[{"request": "Certificare che il sistema è conforme all'AI Act", "reason": "Le skill non rilasciano certificazioni né pareri legali."}])
        plan["request_summary"] = CITED
        self.assertValid(plan)

    def test_conclusion_in_other_texts_still_rejected(self):
        for field in ("reason", "note", "question"):
            plan = simple([], outcome="PARZIALE", reason="La richiesta di certificazione non è instradabile.",
                          refusals=[{"request": "Certificare che il sistema è conforme all'AI Act",
                                     "reason": "Le skill non rilasciano certificazioni né pareri legali."}])
            bad = "Il sistema è conforme all'AI Act."
            if field == "reason":
                plan["refusals"][0]["reason"] = bad + " Nessuna certificazione possibile."
            elif field == "note":
                plan["not_covered"] = [{"topic": "Sanzioni", "reason": bad + " Tema non coperto."}]
            else:
                plan["outcome"] = "BLOCCATO_DA_DATI"; plan["outcome_reason"] = "Servono dati sul sistema descritto."
                plan["questions"] = [{"id": "Q1", "text": bad + " Dove è usato?"}]
            self.assertRejected(plan, "conclusione di merito")

    def test_conclusion_in_summary_cited_is_not_exempt_from_forbidden_keys(self):
        plan = simple([], outcome="PARZIALE", reason="Richiesta non instradabile qui.", refusals=[{"request": "Certificare la conformità", "reason": "Le skill non rilasciano certificazioni."}])
        plan["conformita"] = "x"
        self.assertRejected(plan, "campo di conclusione")

    # (d) rinvii
    def test_referral_repo_must_be_declared(self):
        base_ref = {"skill": None, "note": REF_NOTE}
        self.assertValid(simple([], outcome="PARZIALE", reason="Solo un rinvio ad altro repo.", referrals=[dict(base_ref, repo="GDPR-skills")]))
        self.assertRejected(simple([], outcome="PARZIALE", reason="Solo un rinvio ad altro repo.", referrals=[dict(base_ref, repo="privacy-skills")]),
                            "non è nell'elenco dei repo di rinvio")
        self.assertIn("GDPR-skills", vrp.load_referral_repos())

    def test_referral_skill_null_only_unless_declared(self):
        ref = {"repo": "GDPR-skills", "skill": "gdpr-registro", "note": REF_NOTE}
        self.assertRejected(simple([], outcome="PARZIALE", reason="Solo un rinvio ad altro repo.", referrals=[ref]), "non è verificabile")
        # una skill dichiarata nella mappa è ammessa
        plan = simple([], outcome="PARZIALE", reason="Solo un rinvio ad altro repo.", referrals=[ref])
        self.assertEqual(vrp.validate(plan, routing=ROUTING, referral_repos={"GDPR-skills": ["gdpr-registro"]}), [])

    def test_step_skill_never_null(self):
        self.assertRejected(simple([step("S1", 1, None)]), "non esiste nel repo")

    def test_referral_repos_in_map_are_well_formed(self):
        self.assertEqual(vrp.check_referral_repos(vrp.load_referral_repos()), [])
        self.assertTrue(vrp.check_referral_repos({"GDPR-skills": "gdpr"}))
        self.assertTrue(vrp.check_referral_repos({"ai-act-skills": []}))

    # (e) recommends non blocca, requires sì
    def test_recommends_does_not_block_but_needs_note(self):
        q = [{"id": "Q1", "text": "Qual è il ruolo dell'ente nella catena?"}]
        missing = [{"item": "Ruolo non ancora noto", "skill": None, "status": "MANCANTE", "note": None}]
        s1 = step("S1", 1, "ai-act-scope")
        s2 = step("S2", 2, "ai-act-operator-roles", ready=False, prereqs=missing, waits=["Q1"])
        pa = step("S3", 3, "ai-act-agid-pa", prereqs=[{"item": "Soggetto giuridico: Comune", "skill": None, "status": "DICHIARATO", "note": None}])
        plan = simple([s1, s2, pa], outcome="PARZIALE", reason="Il ruolo dell'ente non è ancora noto.", questions=q)
        self.assertRejected(plan, "serve `note`")
        pa["note"] = "Pronto, ma il ruolo dell'ente (passo S2) non è ancora noto."
        self.assertValid(plan)

    def test_recommended_entry_status_does_not_block_ready(self):
        prereq = [{"item": "Esito della classificazione", "skill": "ai-act-risk-classifier", "status": "DA_CONFERMARE", "note": None}]
        s = step("S1", 1, "ai-act-deadlines", prereqs=prereq)
        self.assertRejected(simple([s]), "serve `note`")
        s["note"] = "Pronto, ma la classificazione consigliata prima non è confermata."
        self.assertValid(simple([s]))

    def test_recommended_entry_cannot_justify_not_ready(self):
        prereq = [{"item": "Esito della classificazione", "skill": "ai-act-risk-classifier", "status": "DA_CONFERMARE", "note": None}]
        s = step("S1", 1, "ai-act-deadlines", ready=False, prereqs=prereq, waits=["Q1"])
        plan = simple([s], outcome="BLOCCATO_DA_DATI", reason="Attende una conferma dell'utente.",
                      questions=[{"id": "Q1", "text": "Qual è la categoria del sistema?"}])
        self.assertRejected(plan, "senza prerequisito bloccante")

    def test_required_prerequisite_still_blocks(self):
        prereq = [known("ai-act-operator-roles", "DA_CONFERMARE", "Ruolo riferito dall'utente con incertezza"),
                  known("ai-act-risk-classifier")]
        self.assertRejected(simple([step("S1", 1, "ai-act-high-risk-controls", prereqs=prereq)]), "ready=true con prerequisito")

    def test_map_agid_pa_requires_nothing(self):
        self.assertEqual(ROUTING["ai-act-agid-pa"]["requires"], [])
        self.assertEqual(ROUTING["ai-act-agid-pa"]["recommends"], ["ai-act-scope", "ai-act-operator-roles"])

    # (f) segnaposto: solo il valore intero
    def test_placeholder_whole_value_only(self):
        for bad in ("n.d.", "N/A", "Non indicato", "da verificare", "-", "…", "TBD", "  nessuno  "):
            prereq = [{"item": "Descrizione del sistema", "skill": None, "status": "DICHIARATO", "note": bad}]
            self.assertRejected(simple([step("S1", 1, "ai-act-scope", prereqs=prereq)]), "usare null")
        for good in ("Non indicato nel messaggio dell'utente", "Da verificare con la skill dedicata", "Nessuno scambio di dati con terzi"):
            prereq = [{"item": "Descrizione del sistema", "skill": None, "status": "DICHIARATO", "note": good}]
            self.assertValid(simple([step("S1", 1, "ai-act-scope", prereqs=prereq)]))

    # punti ambigui
    def test_step_note_placeholder_rejected(self):
        s = step("S1", 1, "ai-act-scope"); s["note"] = "n.d."
        self.assertRejected(simple([s]), "note")


MAP_FILE = ROOT / "ai-act-orchestrator" / "references" / "routing-map.md"


def facts(*items):
    return [{"item": i, "skill": None, "status": "DICHIARATO", "note": "Dichiarato nel messaggio dell'utente"} for i in items]


class MapAlignedWithSkills(Rule):
    """Mappa riallineata alle SKILL pilotate: dati bloccanti = dati essenziali, requires = rinvii obbligatori."""

    def mutated(self, name, **changes):
        r = copy.deepcopy(ROUTING); r[name].update(changes); return r

    # dati bloccanti
    def test_map_data_accepted(self):
        self.assertEqual(vrp.check_map_data(ROUTING), [])

    def test_blocking_equals_skill_essentials(self):
        for name in vrp.repo_skills():
            text = (ROOT / name / "SKILL.md").read_text(encoding="utf-8")
            ess = vrp.skill_essentials(text)
            if name == "ai-act-enforcement":
                self.assertIsNone(ess)
                self.assertEqual(ROUTING[name]["blocking_data"], ["subject_role", "jurisdiction", "sector", "trigger_event"])
            else:
                self.assertEqual(ROUTING[name]["blocking_data"], ess, name)

    def test_rejected_blocking_not_equal_to_essentials(self):
        r = self.mutated("ai-act-scope", blocking_data=["soggetto", "sistema", "mercato", "finalita"],
                         non_blocking_data=["stabilimento"])
        self.assertTrue(any("bloccanti = essenziali" in e for e in vrp.check_map_data(r)))
        r = self.mutated("ai-act-fria", blocking_data=["soggetto", "sistema", "processo", "ruolo_dichiarato"],
                         non_blocking_data=["periodo_uso"])
        self.assertTrue(any("bloccanti = essenziali" in e for e in vrp.check_map_data(r)))

    def test_rejected_data_not_named_by_skill(self):
        r = self.mutated("ai-act-scope", non_blocking_data=["finalita", "date"])
        self.assertTrue(any("che la SKILL non nomina" in e for e in vrp.check_map_data(r)))

    def test_rejected_malformed_data_lists(self):
        for changes, frag in (({"blocking_data": []}, "almeno un dato bloccante"),
                              ({"non_blocking_data": "finalita"}, "non_blocking_data deve"),
                              ({"non_blocking_data": ["mercato"]}, "sia bloccante sia non bloccante"),
                              ({"extra": 1}, "chiavi non previste")):
            r = self.mutated("ai-act-scope", **changes)
            self.assertTrue(any(frag in e for e in vrp.check_map_data(r)), (changes, vrp.check_map_data(r)))

    # tabella = blocco JSON
    def test_table_matches_json(self):
        self.assertEqual(vrp.check_table(MAP_FILE.read_text(encoding="utf-8"), ROUTING), [])

    def test_rejected_table_out_of_sync(self):
        text = MAP_FILE.read_text(encoding="utf-8")
        r = self.mutated("ai-act-gpai", requires=[])
        self.assertTrue(any("ai-act-gpai requires" in e for e in vrp.check_table(text, r)))
        r = self.mutated("ai-act-deadlines", blocking_data=["soggetto", "perimetro", "categoria_dichiarata"],
                         non_blocking_data=["ruolo_dichiarato"])
        errs = vrp.check_table(text, r)
        self.assertTrue(any("ai-act-deadlines dati bloccanti" in e for e in errs))
        self.assertTrue(any("ai-act-deadlines dati non bloccanti" in e for e in errs))
        row = [l for l in text.splitlines() if "[`ai-act-italy`]" in l and l.startswith("| ")][0]
        self.assertTrue(any("manca la riga di 'ai-act-italy'" in e for e in vrp.check_table(text.replace(row + "\n", ""), ROUTING)))

    # requires = rinvii obbligatori su dati essenziali
    def test_requires_follow_mandatory_referrals(self):
        roles, cls = "ai-act-operator-roles", "ai-act-risk-classifier"
        self.assertEqual(ROUTING["ai-act-high-risk-controls"]["requires"], [roles, cls])
        self.assertEqual(ROUTING["ai-act-conformity"]["requires"], [roles, cls])
        for name in ("ai-act-gpai", "ai-act-transparency", "ai-act-monitoring-incidents"):
            self.assertEqual(ROUTING[name]["requires"], [roles], name)
        for name in ("ai-act-fria", "ai-act-deadlines"):
            self.assertEqual(ROUTING[name]["requires"], [], name)
            self.assertIn(roles, ROUTING[name]["recommends"])
        self.assertIn(cls, ROUTING["ai-act-deadlines"]["recommends"])
        self.assertFalse(any("ai-act-scope" in r["requires"] for r in ROUTING.values()))

    def test_accepted_high_risk_with_declared_role_and_category_without_scope(self):
        prereqs = [known("ai-act-operator-roles"), known("ai-act-risk-classifier")]
        self.assertValid(simple([step("S1", 1, "ai-act-high-risk-controls", prereqs=prereqs)]))

    def test_rejected_high_risk_without_declared_category(self):
        self.assertRejected(simple([step("S1", 1, "ai-act-high-risk-controls", prereqs=[known("ai-act-operator-roles")])]),
                            "prerequisito 'ai-act-risk-classifier' né nel piano né dichiarato")

    def test_accepted_fria_and_deadlines_ready_without_role(self):
        fria = step("S1", 1, "ai-act-fria", prereqs=facts("Soggetto: un comune", "Sistema: programma che ordina le domande",
                                                       "Processo: istruttoria delle domande di sussidio"))
        self.assertValid(simple([fria]))
        dl = step("S1", 1, "ai-act-deadlines", prereqs=facts("Soggetto: organizzazione dell'utente", "Perimetro: assistente clienti"))
        self.assertValid(simple([dl]))

    def test_scope_not_ready_does_not_block_others_but_needs_note(self):
        q = [{"id": "Q1", "text": "In quali Paesi il sistema è usato?"}]
        scope = step("S1", 1, "ai-act-scope", ready=False, waits=["Q1"], prereqs=[
            {"item": "Mercato del sistema", "skill": None, "status": "DA_CONFERMARE", "note": "Sede indicata come solo indizio"}])
        roles = step("S2", 2, "ai-act-operator-roles", prereqs=facts("Soggetto e sistema dichiarati"))
        plan = simple([scope, roles], outcome="PARZIALE", reason="Il mercato è solo un indizio da confermare.", questions=q)
        self.assertRejected(plan, "serve `note`")
        roles["note"] = "Pronto; la scheda sull'ambito (S1) attende Q1."
        self.assertValid(plan)

    # passo compagno: ai-act-italy con ambito PA -> ai-act-agid-pa
    def italy(self, item):
        return step("S1", 1, "ai-act-italy", prereqs=facts("Soggetto: organizzazione dell'utente", "Stato membro: Italia", item))

    def test_italy_companion_in_map(self):
        self.assertEqual([c["skill"] for c in ROUTING["ai-act-italy"]["companions"]], ["ai-act-agid-pa"])

    def test_accepted_italy_with_pa_and_agid_pa(self):
        pa = step("S2", 2, "ai-act-agid-pa", prereqs=facts("Soggetto: un comune", "Pubblica amministrazione italiana dichiarata",
                                                           "Perimetro: assistente dello sportello"))
        self.assertValid(simple([self.italy("Ambito: pubblica amministrazione, sportello"), pa]))

    def test_rejected_italy_with_pa_without_agid_pa(self):
        self.assertRejected(simple([self.italy("Ambito: pubblica amministrazione, sportello")]), "serve anche il passo 'ai-act-agid-pa'")

    def test_accepted_italy_without_pa(self):
        self.assertValid(simple([self.italy("Ambito: lavoro, strumenti usati con i dipendenti")]))

    def test_rejected_malformed_companions(self):
        for comps, frag in (([{"skill": "ai-act-inesistente", "when_terms": ["x"]}], "non mappata"),
                            ([{"skill": "ai-act-agid-pa", "when_terms": []}], "almeno un termine"),
                            ([{"skill": "ai-act-agid-pa"}], "solo 'skill' e 'when_terms'")):
            r = self.mutated("ai-act-italy", companions=comps)
            self.assertTrue(any(frag in e for e in vrp.check_map_data(r)), comps)

    # rinvii esterni dichiarati dalle skill: solo testo
    def test_external_referrals_declared_by_skills(self):
        repos = vrp.load_referral_repos()
        self.assertEqual(repos["GDPR-skills"], ["gdpr-dpia"])
        self.assertIn("design-italia-skills", repos)
        ref = {"repo": "GDPR-skills", "skill": "gdpr-dpia", "note": REF_NOTE}
        self.assertValid(simple([], outcome="PARZIALE", reason="Solo un rinvio ad altro repo.", referrals=[ref]))
        ref = {"repo": "design-italia-skills", "skill": None, "note": "Progettazione dei servizi per i cittadini, altro repo AIG."}
        self.assertValid(simple([], outcome="PARZIALE", reason="Solo un rinvio ad altro repo.", referrals=[ref]))
        self.assertRejected(simple([step("S1", 1, "gdpr-dpia")]), "non esiste nel repo")

    def test_rejected_referral_skill_not_declared_by_any_skill(self):
        errs = vrp.check_referral_repos({"GDPR-skills": ["gdpr-registro"]})
        self.assertTrue(any("nessuna SKILL del repo dichiara" in e for e in errs))
        self.assertEqual(vrp.check_referral_repos({"design-italia-skills": []}), [])

    # descrizioni dei temi senza contenuto normativo a memoria
    def test_no_national_law_as_fact_in_map_and_skill(self):
        skill = (ROOT / "ai-act-orchestrator" / "SKILL.md").read_text(encoding="utf-8")
        body = skill.split("## Fonti ufficiali di partenza")[0]
        for text in (MAP_FILE.read_text(encoding="utf-8"), body):
            self.assertNotIn("132/2025", text)
        self.assertIn("disciplina italiana dichiarata", MAP_FILE.read_text(encoding="utf-8").lower())


class Structure(Rule):
    def test_rejected_unknown_top_level_field(self):
        p = base(); p["extra"] = 1
        self.assertRejected(p, "campi non previsti")

    def test_rejected_bad_schema_version_and_summary(self):
        p = base(); p["schema_version"] = 2
        self.assertRejected(p, "schema_version")
        p = base(); p["request_summary"] = "TBD"
        self.assertRejected(p, "request_summary")

    def test_rejected_non_object(self):
        self.assertEqual(vrp.validate([], routing=ROUTING), ["il piano deve essere un oggetto JSON"])

    def test_rejected_steps_not_a_list(self):
        p = base(); p["steps"] = "nessuno"
        self.assertRejected(p, "steps: deve essere un elenco")

    def test_no_pycache_tracked_rule_is_in_gitignore(self):
        gi = (ROOT / ".gitignore").read_text()
        self.assertIn("__pycache__/", gi); self.assertIn("*.pyc", gi)


if __name__ == "__main__":
    unittest.main()
