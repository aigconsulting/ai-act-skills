"""Regole proprie di ai-act-fria: per ogni regola un caso ammesso e uno rifiutato."""
import copy, importlib.util, json, pathlib, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("vfr", ROOT / "scripts" / "validate_fria.py")
vfr = importlib.util.module_from_spec(spec); spec.loader.exec_module(vfr)
EXAMPLE = json.loads((ROOT / "ai-act-fria/references/example-fria.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-11"
DPIA_RINVIO = {"skill": "GDPR-skills/gdpr-dpia", "motivo": "la sovrapposizione con la valutazione sulla protezione dei dati dichiarata si tratta in quel repo"}


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="alcuni elementi della scheda sono ancora aperti"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def missing(o, key="value"):
    o.update({key: None}, status="MANCANTE", note=None, examined=False, source_ref=None, data_fonte=None, fonti=[])
    return o


def misura(s, tipo):
    return next(m for m in s["misure"] if m["tipo"] == tipo)


def proposed(i="r9", descr="possibile effetto sull'accesso al contributo per chi non dispone di documenti aggiornati, da esaminare"):
    return {"id": i, "descrizione": descr, "categorie_ids": ["c1"], "documenti_ids": [], "fonti_ids": ["f1"], "status": "PROPOSTA",
            "note": "proposto dalla skill come tema da esaminare: da confermare o scartare dall'utente", "examined": False,
            "source_ref": None, "data_fonte": None, "fonti": []}


class Fria(unittest.TestCase):
    def errs(self, s):
        return vfr.validate(s)

    def assertRejected(self, s, fragment):
        e = self.errs(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))

    def assertValid(self, s):
        self.assertEqual(self.errs(s), [])

    def test_example_passes(self):
        self.assertValid(base())

    def test_process_is_essential(self):
        s = base(); missing(s["processo"])
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "processo in cui il sistema è usato non descritto"
        self.assertRejected(s, "servono almeno 1 domande")
        s["questions"] = [{"id": "q1", "text": "In quale processo dell'ente è usato il sistema?", "resolves": "processo"}]
        self.assertValid(s)

    def test_role_labels_and_referral(self):
        s = base(); s["ruolo_dichiarato"]["value"] = "utilizzatore"
        self.assertRejected(s, "value 'utilizzatore' non ammesso")
        s = base(); missing(s["ruolo_dichiarato"]); partial(s, "ruolo non indicato dall'utente")
        self.assertRejected(s, "serve un rinvio testuale a ai-act-operator-roles")
        s["rinvii"].append({"skill": "ai-act-operator-roles", "motivo": "il ruolo si raccoglie nella skill dedicata, come dichiarato"})
        self.assertValid(s)

    def test_dpia_referral_only_if_declared(self):
        s = base(); s["dpia_dichiarata"].update(value=True, note=NOTE)
        self.assertRejected(s, "serve un rinvio testuale a GDPR-skills/gdpr-dpia")
        s["rinvii"].append(DPIA_RINVIO)
        self.assertValid(s)
        s = base(); s["rinvii"].append(DPIA_RINVIO)
        self.assertRejected(s, "rinvio a GDPR-skills/gdpr-dpia solo se")

    def test_proposed_risk_is_open(self):
        s = base(); s["rischi"].append(proposed())
        self.assertRejected(s, "outcome COMPLETO incompatibile")
        partial(s, "un rischio proposto dalla skill attende conferma"); self.assertValid(s)
        s["rischi"][-1]["note"] = None
        self.assertRejected(s, "rischio PROPOSTA dalla skill")

    def test_risk_without_values(self):
        for bad in ("rischio di esclusione con probabilità 3 su 5", "esclusione dal contributo, gravità alta",
                    "effetto trascurabile sui richiedenti", "rischio accettabile dopo le misure"):
            s = base(); s["rischi"][0]["descrizione"] = bad
            self.assertTrue(self.errs(s), bad)
        for key in ("gravita", "accettabilita", "valore", "probabilita"):
            s = base(); s["rischi"][0][key] = "alta"
            self.assertRejected(s, "campo di conclusione")
        s = base(); partial(s, "richiesta di giudizio rifiutata")
        s["refused"] = [{"request": "dimmi se il rischio è accettabile", "reason": "la skill non giudica gravità o accettabilità dei rischi"}]
        self.assertValid(s)

    def test_no_judgement_on_obligation_or_dpia(self):
        for bad in ("la FRIA è obbligatoria per l'ente", "la valutazione d'impatto non serve per questo uso",
                    "la DPIA già svolta sostituisce la valutazione", "l'ente è esente dalla valutazione d'impatto"):
            s = base(); s["processo"]["note"] = bad
            self.assertRejected(s, "formula di conclusione")
        s = base(); s["fonti_da_consultare"][0]["descrizione"] = "parte del regolamento sulla valutazione d'impatto dei deployer"
        self.assertValid(s)

    def test_measures_labels(self):
        s = base(); s["misure"].append(dict(copy.deepcopy(misura(s, "misura_di_mitigazione")), id="m9"))
        self.assertValid(s)
        s = base(); s["misure"] = [m for m in s["misure"] if m["tipo"] != "meccanismo_di_reclamo"]; partial(s)
        self.assertRejected(s, "mancano: meccanismo_di_reclamo")
        s = base(); misura(s, "governance_interna")["tipo"] = "sorveglianza_umana"
        self.assertRejected(s, "duplicato")

    def test_missing_measure_is_partial_and_absence_only_declared(self):
        s = base(); m = missing(misura(s, "meccanismo_di_reclamo"), "descrizione")
        self.assertRejected(s, "outcome COMPLETO incompatibile")
        partial(s); self.assertValid(s)
        m.update(status="NON_APPLICABILE", note="l'utente dichiara nel messaggio del 2026-12-11 che non è previsto un riesame")
        s["outcome"], s["outcome_reason"] = "COMPLETO", None  # l'assenza dichiarata chiude la voce
        self.assertValid(s)
        m["note"] = "nessun riesame"
        self.assertRejected(s, "assenza dichiarata dall'utente")

    def test_links_by_existing_id(self):
        s = base(); s["rischi"][0]["categorie_ids"] = ["c9"]
        self.assertRejected(s, "categorie_ids 'c9' non è un id valido")
        s = base(); s["misure"][0]["rischi_ids"] = ["r9"]
        self.assertRejected(s, "rischi_ids 'r9' non è un id valido")

    def test_risk_needs_a_category_for_complete(self):
        s = base(); s["rischi"][0]["categorie_ids"] = []
        self.assertRejected(s, "rischi non collegati")
        partial(s, "un rischio non è collegato a una categoria di persone"); self.assertValid(s)

    def test_categories_are_categories(self):
        s = base(); s["categorie_persone"][0]["descrizione"] = "richiedente con email mario.rossi@example.com"
        self.assertRejected(s, "dato personale")


if __name__ == "__main__":
    unittest.main()
