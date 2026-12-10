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
        self.assertEqual(len(vrp.repo_skills()), 14)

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
        self.assertIn("non ancora eseguiti con un agente isolato", text)
        import re
        for name in set(re.findall(r"`(ai-act-[a-z-]+)`", text)):
            self.assertIn(name, vrp.repo_skills() + ["ai-act-orchestrator"])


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
        prereq = [{"item": "Ruolo non ancora noto", "skill": None, "status": "MANCANTE", "note": None}]
        plan = simple([step("S1", 1, "ai-act-scope"),
                       step("S2", 2, "ai-act-operator-roles", ready=False, prereqs=prereq, waits=["Q1"]),
                       step("S3", 3, "ai-act-risk-classifier", ready=True)],
                      outcome="PARZIALE", reason="Il ruolo dell'azienda non è noto.",
                      questions=[{"id": "Q1", "text": "Qual è il ruolo dell'azienda nella catena?"}])
        self.assertRejected(plan, "non è pronto")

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
        plan = simple([], outcome="BLOCCATO_DA_DATI", reason="Richiesta di certificazione non instradabile.",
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
        for s in p["steps"][:2]:
            s["ready"] = False; s["waits_for"] = ["Q1"]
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
        return simple([], outcome="BLOCCATO_DA_DATI", reason="Nessuna skill del repo è instradabile.", **kw)

    def test_not_covered_accepted(self):
        self.assertValid(self.out(not_covered=[{"topic": "Sanzioni e vigilanza", "reason": "Nessuna skill del repo copre questo tema."}]))

    def test_not_covered_placeholder_rejected(self):
        self.assertRejected(self.out(not_covered=[{"topic": "Sanzioni", "reason": "TBD"}]), "motivo assente")
        self.assertRejected(self.out(not_covered=[{"topic": "n.d.", "reason": "Nessuna skill del repo copre questo tema."}]), "topic")

    def test_referral_text_only_accepted(self):
        self.assertValid(self.out(referrals=[{"repo": "GDPR-skills", "skill": "gdpr-dpia", "note": "La DPIA è trattata in un altro repo AIG."}]))
        self.assertValid(self.out(referrals=[{"repo": "GDPR-skills", "skill": None, "note": "La DPIA è trattata in un altro repo AIG."}]))

    def test_referral_with_link_or_ready_rejected(self):
        r = {"repo": "GDPR-skills", "skill": "gdpr-dpia", "note": "La DPIA è trattata in un altro repo AIG."}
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
