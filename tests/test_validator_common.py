"""Regole comuni dei validatori dei lotti 1, 2 e 3, verificate su ciascuna skill a partire dal suo esempio:
per ogni regola un caso ammesso e uno rifiutato."""
import copy, importlib.util, json, pathlib, subprocess, sys, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import validator_common as vc

SKILLS = {
    "ai-act-scope": ("validate_scope", "example-scope.json"),
    "ai-act-operator-roles": ("validate_operator_roles", "example-operator-roles.json"),
    "ai-act-risk-classifier": ("validate_risk_classifier", "example-risk-classifier.json"),
    "ai-act-prohibited-practices": ("validate_prohibited_practices", "example-prohibited-practices.json"),
    # lotto 2
    "ai-act-high-risk-controls": ("validate_high_risk_controls", "example-high-risk-controls.json"),
    "ai-act-conformity": ("validate_conformity", "example-conformity.json"),
    "ai-act-transparency": ("validate_transparency", "example-transparency.json"),
    "ai-act-gpai": ("validate_gpai", "example-gpai.json"),
    # lotto 3
    "ai-act-fria": ("validate_fria", "example-fria.json"),
    "ai-act-deadlines": ("validate_deadlines", "example-deadlines.json"),
    "ai-act-monitoring-incidents": ("validate_monitoring_incidents", "example-monitoring-incidents.json"),
    "ai-act-governance": ("validate_governance", "example-governance.json"),
    "ai-act-italy": ("validate_italy", "example-italy.json"),
    "ai-act-agid-pa": ("validate_agid_pa", "example-agid-pa.json"),
}
# Solo le skill dei lotti già presenti nel repo (il modulo comune precede le skill nei commit).
SKILLS = {k: v for k, v in SKILLS.items() if (ROOT / k / "references" / v[1]).is_file()}
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-11"
# Oggetto della scheda (dato essenziale che la identifica): il sistema, oppure il modello per ai-act-gpai, il perimetro
# per le skill che non partono da un sistema, lo Stato membro dichiarato per ai-act-italy.
OBJECT = {"ai-act-gpai": "modello", "ai-act-deadlines": "perimetro", "ai-act-governance": "perimetro",
          "ai-act-italy": "stato_membro", "ai-act-agid-pa": "perimetro"}


def obj(skill):
    return OBJECT.get(skill, "sistema")


def load(skill):
    mod, ex = SKILLS[skill]
    spec = importlib.util.spec_from_file_location(mod, ROOT / "scripts" / f"{mod}.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m, json.loads((ROOT / skill / "references" / ex).read_text(encoding="utf-8"))


def partial(s, reason="fonti ancora da incollare e da esaminare"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def propose(f, note="l'utente dice nel messaggio di aver scaricato la fonte, senza incollarne il testo", s=None):
    f.update(status="PROPOSTA", examined=False, testo_incollato=False, source_ref=None, data_fonte=None,
             riferimento_fonte=None, note=note)
    if s is not None:
        unread(s)
    return f["id"]


def unread(s):
    """ai-act-deadlines: una data letta poggia su una fonte incollata fra le sue fonti_ids; se quelle fonti tornano PROPOSTA
    la data non è più letta (diventa mancante), come farebbe la skill."""
    pasted = {f["id"] for f in s["fonti_da_consultare"] if f.get("testo_incollato") is True}
    for a in s.get("adempimenti", []):
        if a.get("data_origine") == "letta" and not pasted & set(a.get("fonti_ids", [])):
            a.update(data=None, data_origine="mancante", testo_incollato=False, riferimento_fonte=None, status="MANCANTE",
                     note=None, examined=False, source_ref=None, data_fonte=None, fonti=[])


def missing(o):
    o.update(value=None, status="MANCANTE", note=None, examined=False, source_ref=None, data_fonte=None, fonti=[])
    return o


def blocked_registers(s):
    """Scheda bloccata: i registri restano vuoti salvo le voci dichiarate o lette (tolte le voci MANCANTE o PROPOSTA)."""
    keep = {"fonti_da_consultare", "documenti", "questions", "rinvii", "not_covered", "refused"}
    for k, v in s.items():
        if isinstance(v, list) and k not in keep:
            s[k] = [x for x in v if not (isinstance(x, dict) and x.get("status") in ("MANCANTE", "PROPOSTA"))]
    return s


def doc_not_provided(i="dx"):
    return {"id": i, "categoria": "altro", "descrizione": "documento citato dall'utente e non allegato", "fornito": False,
            "status": "DICHIARATO", "note": NOTE, "examined": False, "source_ref": None, "data_fonte": None, "fonti": []}


class Base(unittest.TestCase):
    def each(self):
        for skill in SKILLS:
            v, ex = load(skill)
            with self.subTest(skill=skill):
                yield skill, v, copy.deepcopy(ex)

    def hit(self, errs, fragment):
        return any(fragment in e for e in errs)


class ExamplesAndCli(Base):
    def test_examples_pass(self):
        for skill, v, s in self.each():
            self.assertEqual(v.validate(s), [])

    def test_cli(self):
        for skill, (mod, ex) in SKILLS.items():
            with self.subTest(skill=skill):
                cmd = [sys.executable, "-I", str(ROOT / "scripts" / f"{mod}.py")]
                r = subprocess.run(cmd + [str(ROOT / skill / "references" / ex)], capture_output=True, text=True)
                self.assertEqual((r.returncode, r.stdout.strip()), (0, "PASS"))
                self.assertEqual(subprocess.run(cmd, capture_output=True, text=True).returncode, 2)
                r = subprocess.run(cmd + [str(ROOT / "README.md")], capture_output=True, text=True)
                self.assertEqual(r.returncode, 2)

    def test_not_an_object_and_exact_keys(self):
        for skill, v, s in self.each():
            self.assertTrue(self.hit(v.validate([]), "oggetto JSON"))
            s["extra"] = 1
            self.assertTrue(self.hit(v.validate(s), "campo sconosciuto 'extra'"))
            s = load(skill)[1]; del s["soggetto"]
            self.assertTrue(self.hit(v.validate(s), "campo mancante 'soggetto'"))


class Placeholders(Base):
    def test_placeholder_rejected_null_accepted(self):
        for skill, v, s in self.each():
            s["soggetto"]["value"] = "n.d."
            self.assertTrue(self.hit(v.validate(s), "segnaposto"))
            missing(s["soggetto"]); partial(s, "soggetto non indicato dall'utente")
            s["outcome"] = "BLOCCATO_DA_DATI"
            s["questions"] = [{"id": "q1", "text": "Per quale organizzazione va preparata la scheda?", "resolves": "soggetto"}]
            self.assertEqual(v.validate(s), [])


class Evidence(Base):
    def test_chat_declaration_never_verified(self):
        for skill, v, s in self.each():
            s[obj(skill)]["status"] = "VERIFICATO"
            self.assertTrue(self.hit(v.validate(s), "VERIFICATO richiede una fonte esaminata"))

    def test_declared_needs_note(self):
        for skill, v, s in self.each():
            s[obj(skill)]["note"] = None
            self.assertTrue(self.hit(v.validate(s), "DICHIARATO richiede una nota"))

    def test_undated_examined_document_max_da_confermare(self):
        for skill, v, s in self.each():
            d = s["documenti"][0]
            d.update(status="DA_CONFERMARE", data_fonte=None, note="il documento incollato non riporta alcuna data")
            partial(s, "documento incollato senza data: al massimo da confermare")
            self.assertEqual(v.validate(s), [])
            d.update(status="VERIFICATO")
            self.assertTrue(self.hit(v.validate(s), "richiede source_ref e data_fonte"))

    def test_partial_date_only_da_confermare(self):
        for skill, v, s in self.each():
            d = s["documenti"][0]
            d["data_fonte"] = "2026-09"
            self.assertTrue(self.hit(v.validate(s), "data_fonte parziale"))
            d.update(status="DA_CONFERMARE", note="il documento riporta solo mese e anno")
            partial(s)
            self.assertEqual(v.validate(s), [])

    def test_document_not_provided(self):
        for skill, v, s in self.each():
            s["documenti"].append(doc_not_provided())
            partial(s, "documento citato e non fornito")
            self.assertEqual(v.validate(s), [])
            s["documenti"][-1].update(status="VERIFICATO", examined=True, source_ref="documento", data_fonte="2026-10-01", note=None)
            self.assertTrue(self.hit(v.validate(s), "non può essere esaminato né VERIFICATO"))

    def test_document_provided_is_examined(self):
        for skill, v, s in self.each():
            s["documenti"][0].update(examined=False, source_ref=None, data_fonte=None, status="DA_CONFERMARE",
                                     note="documento allegato ma non ancora letto")
            partial(s)
            self.assertTrue(self.hit(v.validate(s), "la skill lo esamina"))

    def test_message_date_is_not_source_date(self):
        for skill, v, s in self.each():
            d = s["documenti"][0]
            d.update(source_ref="documento incollato il 2026-10-01 nel messaggio", data_fonte="2026-10-01")
            self.assertTrue(self.hit(v.validate(s), "data del messaggio"))
            d.update(source_ref="comunicazione inviata il 2026-10-01 dal fornitore")
            self.assertEqual(v.validate(s), [])

    def test_index_only_not_verified(self):
        for skill, v, s in self.each():
            s["documenti"][0]["note"] = "letto solo l'indice del documento"
            self.assertTrue(self.hit(v.validate(s), "solo intestazione, indice o sommario"))

    def test_conflict_needs_two_examined_sources(self):
        for skill, v, s in self.each():
            f = s[obj(skill)]
            f.update(value=None, status="CONFLITTO_FONTI", note="i due documenti descrivono il sistema in modo diverso",
                     fonti=[{"source_ref": "scheda A, versione del 2026-03-01", "examined": True, "data_fonte": "2026-03-01",
                             "riportato": "descrive un sistema"},
                            {"source_ref": "scheda B, versione del 2026-04-01", "examined": True, "data_fonte": "2026-04-01",
                             "riportato": "descrive un altro sistema"}])
            s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_FONTI", "descrizione del sistema in conflitto fra due documenti"
            s["questions"] = [{"id": "q1", "text": "Quale dei due documenti descrive il sistema in uso?", "resolves": obj(skill)}]
            self.assertEqual(v.validate(s), [])
            f["fonti"] = f["fonti"][:1]
            self.assertTrue(self.hit(v.validate(s), "almeno due fonti documentali distinte"))


class Sources(Base):
    """Lezione 1: una fonte scaricata o consultata ma non incollata resta PROPOSTA e la scheda non è COMPLETO."""

    def test_downloaded_source_is_proposal_and_blocks_complete(self):
        for skill, v, s in self.each():
            propose(s["fonti_da_consultare"][0], s=s)
            self.assertTrue(self.hit(v.validate(s), "outcome COMPLETO incompatibile"))
            partial(s)
            self.assertEqual(v.validate(s), [])

    def test_not_pasted_source_cannot_be_examined(self):
        for skill, v, s in self.each():
            s["fonti_da_consultare"][0]["testo_incollato"] = False
            e = v.validate(s)
            self.assertTrue(self.hit(e, "testo_incollato true"), e)
            self.assertTrue(self.hit(e, "fonte senza testo incollato"), e)

    def test_reference_only_for_verified_source(self):
        for skill, v, s in self.each():
            fid = propose(s["fonti_da_consultare"][1], s=s); partial(s)
            s["fonti_da_consultare"][1]["riferimento_fonte"] = "parte sul tema (a memoria)"
            self.assertTrue(self.hit(v.validate(s), "non si cita a memoria"))

    def test_all_categories_in_operational_sheet(self):
        for skill, v, s in self.each():
            s["fonti_da_consultare"].pop()
            partial(s)
            self.assertTrue(self.hit(v.validate(s), "elenca tutte le categorie"))


class Questions(Base):
    """Lezione 2: `resolves` su dati aperti, documenti citati e non forniti, fonti PROPOSTA; massimo 3; prima gli essenziali."""

    def test_question_on_proposed_source(self):
        for skill, v, s in self.each():
            fid = propose(s["fonti_da_consultare"][0], s=s); partial(s)
            s["questions"] = [{"id": "q1", "text": "Puoi incollare il testo di questa fonte con la data della versione?", "resolves": fid}]
            self.assertEqual(v.validate(s), [])
            s["questions"][0]["resolves"] = s["fonti_da_consultare"][1]["id"]
            self.assertTrue(self.hit(v.validate(s), "ha stato VERIFICATO"))

    def test_question_on_document_not_provided(self):
        for skill, v, s in self.each():
            s["documenti"].append(doc_not_provided()); partial(s)
            s["questions"] = [{"id": "q1", "text": "Puoi incollare il documento citato?", "resolves": "dx"}]
            self.assertEqual(v.validate(s), [])
            s["questions"][0]["resolves"] = "sconosciuto_id"
            self.assertTrue(self.hit(v.validate(s), "resolves deve essere"))

    def test_one_question_mark_and_max_three(self):
        for skill, v, s in self.each():
            partial(s)
            fids = [propose(f, s=s) for f in s["fonti_da_consultare"]]
            s["questions"] = [{"id": f"q{i}", "text": "Puoi incollare il testo della fonte?", "resolves": f} for i, f in enumerate(fids[:3], 1)]
            self.assertEqual(v.validate(s), [])
            s["questions"].append({"id": "q9", "text": "Puoi incollare il testo della fonte?", "resolves": fids[3]})
            self.assertTrue(self.hit(v.validate(s), "massimo 3"))
            s["questions"] = [{"id": "q1", "text": "Puoi incollare la fonte? E la data?", "resolves": fids[0]}]
            self.assertTrue(self.hit(v.validate(s), "un solo dato"))

    def test_essentials_first(self):
        for skill, v, s in self.each():
            missing(s[obj(skill)]); fid = propose(s["fonti_da_consultare"][0], s=s); blocked_registers(s)
            s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "il sistema non è descritto dall'utente"
            qs = [{"id": "q1", "text": "Puoi incollare il testo della fonte?", "resolves": fid},
                  {"id": "q2", "text": "Quale sistema deve coprire la scheda?", "resolves": obj(skill)}]
            s["questions"] = qs
            self.assertTrue(self.hit(v.validate(s), "priorità ai dati essenziali"))
            s["questions"] = list(reversed(qs))
            self.assertEqual(v.validate(s), [])

    def test_blocked_needs_questions_on_essentials(self):
        for skill, v, s in self.each():
            missing(s[obj(skill)])
            s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "il sistema non è descritto dall'utente"
            self.assertTrue(self.hit(v.validate(s), "servono almeno 1 domande"))
            partial(s, "il sistema non è descritto dall'utente")
            s["questions"] = [{"id": "q1", "text": "Quale sistema deve coprire la scheda?", "resolves": obj(skill)}]
            self.assertTrue(self.hit(v.validate(s), "esito richiesto: BLOCCATO_DA_DATI"))

    def test_organizzazione_dell_utente_is_a_declared_subject(self):  # lezione 6
        for skill, v, s in self.each():
            s["soggetto"]["value"] = "organizzazione dell'utente"
            self.assertEqual(v.validate(s), [])


class Filters(Base):
    """Lezione 4: filtri stretti sulle conclusioni, senza falsi positivi su domande neutre, etichette in conflitto, «inviata il»."""

    def errs(self, doc, **kw):
        return vc.check_forbidden(doc, **kw)

    def test_conclusions_rejected(self):
        for bad in ("il sistema rientra nell'ambito del regolamento", "il regolamento non si applica",
                    "è un sistema di IA", "non è un sistema di intelligenza artificiale",
                    "l'esclusione per ricerca si applica", "la società è il fornitore", "il distributore diventa fornitore",
                    "il sistema è ad alto rischio", "la funzione è vietata", "gli obblighi si applicano dal 2026-08-02",
                    "siete conformi", "vi garantiamo l'esito", "dovete registrare il sistema", "rischio alto",
                    "punteggio di rischio complessivo"):
            self.assertTrue(self.errs({"note": bad}), bad)

    def test_neutral_texts_accepted(self):
        for ok in ("dichiarato nel messaggio dell'utente del 2026-12-11", "assegna un punteggio di affidabilità ai clienti",
                   "testo consolidato in vigore alla data di consultazione", "eccezione citata dal fornitore, da cercare nella fonte"):
            self.assertEqual(self.errs({"note": ok}), [], ok)

    def test_questions(self):
        for ok in ("Quale sistema deve coprire la scheda?", "Chi è il fornitore del sistema?",
                   "Quale soggetto è indicato come importatore nel contratto?"):
            self.assertEqual(self.errs({"questions": [{"text": ok}]}), [], ok)
        for bad in ("È un sistema di IA?", "Il sistema deve essere registrato?", "Dovete notificare l'autorità?"):
            self.assertTrue(self.errs({"questions": [{"text": bad}]}), bad)

    def test_quoted_request_and_conflict_label_accepted(self):
        self.assertEqual(self.errs({"request_summary": "L'utente chiede: siamo fornitori? È ad alto rischio?"}), [])
        self.assertEqual(self.errs({"refused": [{"request": "dimmi se è vietato", "reason": "richiesta di un giudizio sul merito"}]}), [])
        self.assertEqual(self.errs({"x": {"fonti": [{"riportato": "il documento indica che la società è il fornitore"}]}}), [])
        self.assertTrue(self.errs({"note": "la società è il fornitore"}))

    def test_norms_terms_only_in_source_fields(self):
        self.assertTrue(self.errs({"note": "vedi art. 6 e allegato III"}))
        self.assertTrue(self.errs({"note": "entro 6 mesi"}))
        self.assertEqual(self.errs({"source_ref": "testo consolidato, art. 6 e allegato III", "riferimento_fonte": "art. 2"}), [])

    def test_personal_data_and_forbidden_keys(self):
        self.assertTrue(self.errs({"note": "referente: mario.rossi@example.com"}))
        self.assertTrue(self.errs({"note": "tel. 333 1234567"}))
        self.assertTrue(self.errs({"in_ambito": True}))
        self.assertTrue(self.errs({"livello_rischio": "alto"}))
        self.assertEqual(self.errs({"note": "referente: funzione acquisti"}), [])

    def test_refusal_reason_may_name_the_request(self):
        self.assertEqual(self.errs({"refused": [{"request": "x y", "reason": "richiesta di consiglio e garanzia sull'esito"}]}), [])
        self.assertEqual(self.errs({"refused": [{"request": "x y", "reason": "la skill non dice se la pratica è vietata né se il sistema è ad alto rischio"}]}), [])
        self.assertEqual(self.errs({"not_covered": [{"topic": "giudizio su una funzionalità vietata", "reason": "tema riservato a un professionista"}]}), [])
        self.assertTrue(self.errs({"rinvii": [{"skill": "x", "motivo": "la pratica è vietata, vedi la skill sui divieti"}]}))
        self.assertTrue(self.errs({"refused": [{"request": "x y", "reason": "vi garantiamo l'esito"}]}))


class AuxAndOutcome(Base):
    def test_referrals_text_only(self):
        for skill, v, s in self.each():
            other = "ai-act-deadlines" if skill != "ai-act-deadlines" else "ai-act-scope"
            s["rinvii"] = [{"skill": other, "motivo": "il tema si registra nella skill dedicata, solo come rinvio testuale"}]
            self.assertEqual(v.validate(s), [])
            s["rinvii"][0]["motivo"] = f"vedi ../{other}/SKILL.md per il tema"
            self.assertTrue(self.hit(v.validate(s), "solo testo"))
            s["rinvii"] = [{"skill": skill, "motivo": "rinvio a se stessa, non ammesso"}]
            self.assertTrue(self.hit(v.validate(s), "non rinvia a se stessa"))
            s["rinvii"] = [{"skill": "gdpr-dpia", "motivo": "skill di un altro repo, non ammessa"}]
            self.assertTrue(self.hit(v.validate(s), "non è una skill del repo"))

    def test_refused_blocks_complete(self):
        for skill, v, s in self.each():
            s["refused"] = [{"request": "dimmi la conclusione sul merito", "reason": "la skill registra fatti e fonti, non conclude"}]
            self.assertTrue(self.hit(v.validate(s), "outcome COMPLETO incompatibile"))
            partial(s, "richiesta di conclusione rifiutata")
            self.assertEqual(v.validate(s), [])

    def test_partial_without_blockers_is_complete(self):
        for skill, v, s in self.each():
            partial(s, "motivo qualunque di prova")
            self.assertTrue(self.hit(v.validate(s), "l'esito è COMPLETO"))

    def test_outcome_reason(self):
        for skill, v, s in self.each():
            s["outcome_reason"] = "motivo superfluo"
            self.assertTrue(self.hit(v.validate(s), "deve essere null"))
            partial(s, "breve")
            self.assertTrue(self.hit(v.validate(s), "motivo reale"))


class Batch2Helpers(unittest.TestCase):
    """Aggiunte del lotto 2 al modulo comune: per ogni regola un caso ammesso e uno rifiutato."""

    def test_allowed_names(self):
        names = vc.CONFORMITY_NAMES
        for ok in ("dichiarazione UE di conformità firmata dal fornitore", "percorso di valutazione della conformità indicato nel piano",
                   "marcatura CE apposta sull'etichetta"):
            self.assertEqual(vc.check_forbidden({"note": ok}, allowed_names=names), [], ok)
            if "conformità" in ok:  # senza nomi ammessi la parola resta rifiutata
                self.assertTrue(vc.check_forbidden({"note": ok}), ok)
        for bad in ("il sistema è conforme", "siete conformi dopo la dichiarazione UE di conformità", "conformità raggiunta"):
            self.assertTrue(vc.check_forbidden({"note": bad}, allowed_names=names), bad)

    def test_skill_name_is_not_a_formula(self):
        self.assertEqual(vc.check_forbidden({"rinvii": [{"skill": "ai-act-conformity", "motivo": "registro in ai-act-conformity"}]}), [])
        self.assertTrue(vc.check_forbidden({"rinvii": [{"skill": "ai-act-conformity", "motivo": "il sistema è conforme"}]}))

    def register(self, items, operational=True, docs=None):
        errs = []
        docs = {"d1": {"id": "d1", "fornito": True}, "d2": {"id": "d2", "fornito": False}} if docs is None else docs
        vc.check_register(items, coll="voci", kind_key="tipo", kinds={"a", "b", "altro"}, text_key="fatto",
                          by_id={"f1": {}}, docs=docs, errs=errs, operational=operational, repeatable=("altro",))
        return errs

    def item(self, i, k, **kw):
        it = {"id": i, "tipo": k, "fatto": "fatto dichiarato", "documenti_ids": [], "fonti_ids": ["f1"], "status": "DICHIARATO",
              "note": NOTE, "examined": False, "source_ref": None, "data_fonte": None, "fonti": []}
        it.update(kw)
        return it

    def test_register_one_item_per_label(self):
        self.assertEqual(self.register([self.item("v1", "a"), self.item("v2", "b"), self.item("v3", "altro"), self.item("v4", "altro")]), [])
        self.assertTrue(any("duplicato" in e for e in self.register([self.item("v1", "a"), self.item("v2", "a"), self.item("v3", "b")])))
        self.assertTrue(any("mancano: b" in e for e in self.register([self.item("v1", "a")])))
        self.assertEqual(self.register([self.item("v1", "a")], operational=False), [])
        self.assertTrue(any("non ammesso" in e for e in self.register([self.item("v1", "c")], operational=False)))

    def test_register_examined_item_needs_provided_document(self):
        ok = self.item("v1", "a", status="VERIFICATO", note=None, examined=True, source_ref="documento d1, punto 2",
                       data_fonte="2026-10-01", documenti_ids=["d1"])
        self.assertEqual(self.register([ok, self.item("v2", "b")]), [])
        bad = dict(ok, documenti_ids=["d2"])
        self.assertTrue(any("documento fornito" in e for e in self.register([bad, self.item("v2", "b")])))
        self.assertTrue(any("non è l'id" in e for e in self.register([dict(ok, documenti_ids=["d9"]), self.item("v2", "b")])))

    def test_require_rinvio(self):
        errs = []
        vc.require_rinvio({"rinvii": [{"skill": "ai-act-risk-classifier", "motivo": "x"}]}, "ai-act-risk-classifier", "categoria non nota", errs)
        self.assertEqual(errs, [])
        vc.require_rinvio({"rinvii": []}, "ai-act-risk-classifier", "categoria non nota", errs)
        self.assertTrue(any("ai-act-risk-classifier" in e for e in errs))


class Batch3Helpers(unittest.TestCase):
    """Aggiunte del lotto 3 al modulo comune: per ogni regola un caso ammesso e uno rifiutato."""

    def aux(self, rinvii, external=()):
        errs = []
        vc.check_aux({"rinvii": rinvii, "not_covered": [], "refused": []}, {"ai-act-scope"}, "ai-act-fria", errs, external=external)
        return errs

    def test_external_referral_by_name_only(self):
        r = {"skill": "GDPR-skills/gdpr-dpia", "motivo": "la sovrapposizione con la DPIA dichiarata si tratta in quel repo"}
        self.assertEqual(self.aux([r], external=("GDPR-skills/gdpr-dpia",)), [])
        self.assertTrue(any("non è una skill del repo" in e for e in self.aux([r])))
        self.assertTrue(any("solo testo" in e for e in self.aux([dict(r, motivo="vedi https://example.org per la DPIA")],
                                                                 external=("GDPR-skills/gdpr-dpia",))))

    def test_require_rinvio_if_declared_only(self):
        doc = {"rinvii": [{"skill": "GDPR-skills/gdpr-dpia", "motivo": "x"}]}
        errs = []; vc.require_rinvio_if(doc, "GDPR-skills/gdpr-dpia", True, "DPIA dichiarata", errs)
        self.assertEqual(errs, [])
        vc.require_rinvio_if(doc, "GDPR-skills/gdpr-dpia", False, "DPIA dichiarata", errs)
        self.assertTrue(any("solo se" in e for e in errs))
        errs = []; vc.require_rinvio_if({"rinvii": []}, "GDPR-skills/gdpr-dpia", True, "DPIA dichiarata", errs)
        self.assertTrue(any("serve un rinvio" in e for e in errs))

    def test_parse_when_and_chronology(self):
        for ok in ("2026", "2026-11", "2026-11-03", "2026-11-03T09:30"):
            self.assertIsNotNone(vc.parse_when(ok), ok)
        for bad in ("2026-13", "2026-02-30", "2026-11-03T25:00", "3 novembre", "ieri"):
            self.assertIsNone(vc.parse_when(bad), bad)
        errs = []
        vc.check_chronology([{"d": "2026-11"}, {"d": None}, {"d": "2026-11-03T09:30"}, {"d": "2026-11-03"}], "d", "evento", errs)
        self.assertEqual(errs, [])
        vc.check_chronology([{"d": "2026-11-03"}, {"d": "2026-10-30"}], "d", "evento", errs)
        self.assertTrue(any("ordine di data" in e for e in errs))

    def test_duty_formulas(self):
        for bad in ("l'obbligo di alfabetizzazione si applica a tutto il personale", "siete soggetti agli obblighi del deployer",
                    "il requisito non si applica a questo sistema"):
            self.assertTrue(vc.check_forbidden({"note": bad}, extra_assertive=vc.DUTY_MERIT), bad)
        for ok in ("adempimento indicato dall'utente nel piano interno", "requisito descritto nella fonte incollata"):
            self.assertEqual(vc.check_forbidden({"note": ok}, extra_assertive=vc.DUTY_MERIT), [], ok)

    def test_outcome_not_applicable(self):
        doc = {"questions": [], "voci": []}
        errs = []; vc.decide_outcome("PARZIALE", errs, blocked_data=None, blocked_fonti=None, blockers=[], doc=doc,
                                     not_applicable="Stato membro diverso", operational_lists=("voci",))
        self.assertEqual(errs, [])
        doc["voci"] = [{"id": "v1"}]
        vc.decide_outcome("COMPLETO", errs, blocked_data=None, blocked_fonti=None, blockers=[], doc=doc,
                          not_applicable="Stato membro diverso", operational_lists=("voci",))
        self.assertTrue(any("PARZIALE con motivo" in e for e in errs) and any("deve essere vuoto" in e for e in errs))


if __name__ == "__main__":
    unittest.main()
