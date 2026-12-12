"""Regole proprie di ai-act-risk-classifier: per ogni regola un caso ammesso e uno rifiutato."""
import copy, importlib.util, json, pathlib, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("vrc", ROOT / "scripts" / "validate_risk_classifier.py")
vrc = importlib.util.module_from_spec(spec); spec.loader.exec_module(vrc)
EXAMPLE = json.loads((ROOT / "ai-act-risk-classifier/references/example-risk-classifier.json").read_text(encoding="utf-8"))


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="alcune classificazioni sono ancora da dichiarare"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def cat(s, c):
    return next(d for d in s["dichiarazioni_categoria"] if d["categoria"] == c)


def missing_cat(d):
    d.update(dichiarazione=None, deroga_dichiarata=None, status="MANCANTE", note=None, examined=False, source_ref=None,
             data_fonte=None, fonti=[])
    return d


class Risk(unittest.TestCase):
    def errs(self, s):
        return vrc.validate(s)

    def assertRejected(self, s, fragment):
        e = self.errs(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))

    def assertValid(self, s):
        self.assertEqual(self.errs(s), [])

    def test_example_passes(self):
        self.assertValid(base())

    def test_four_essentials(self):
        s = base()
        s["settore"].update(value=None, status="MANCANTE", note=None)
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "settore d'uso non indicato dall'utente"
        s["questions"] = [{"id": "q1", "text": "In quale settore o contesto è usato il sistema?", "resolves": "settore"}]
        self.assertValid(s)
        partial(s, "settore d'uso non indicato dall'utente")
        self.assertRejected(s, "esito richiesto: BLOCCATO_DA_DATI")

    def test_declaration_closed_values(self):
        s = base(); cat(s, "trasparenza")["dichiarazione"] = "rischio limitato"
        self.assertRejected(s, "dichiarazione 'rischio limitato' non ammessa")

    def test_declaration_only_declared_or_read(self):
        s = base(); missing_cat(cat(s, "trasparenza")); partial(s)
        self.assertValid(s)
        cat(s, "trasparenza")["dichiarazione"] = "dichiarata_non_applicabile"
        self.assertRejected(s, "MANCANTE richiede dato null")
        s = base(); cat(s, "trasparenza")["status"] = "VERIFICATO"
        self.assertRejected(s, "VERIFICATO richiede una fonte esaminata")

    def test_category_never_not_applicable(self):
        s = base(); c = missing_cat(cat(s, "modello_uso_generale"))
        c.update(status="NON_APPLICABILE", note="assenza dichiarata nel messaggio dell'utente del 2026-12-11")
        partial(s)
        self.assertRejected(s, "stato NON_APPLICABILE non ammesso")

    def test_every_category_in_operational_sheet(self):
        s = base(); s["dichiarazioni_categoria"] = [d for d in s["dichiarazioni_categoria"] if d["categoria"] != "trasparenza"]
        self.assertRejected(s, "mancano: trasparenza")
        s = base(); s["dichiarazioni_categoria"].append(dict(cat(s, "trasparenza"), id="c9"))
        self.assertRejected(s, "duplicata")
        s = base(); s["dichiarazioni_categoria"].append(dict(cat(s, "trasparenza"), id="c9", categoria="altra"))
        self.assertValid(s)

    def test_sources_to_consult_per_category(self):
        s = base(); cat(s, "trasparenza")["fonti_ids"] = []
        self.assertRejected(s, "almeno una fonte da consultare")
        cat(s, "trasparenza")["fonti_ids"] = ["f9"]
        self.assertRejected(s, "non è l'id di una voce di fonti_da_consultare")

    def test_pertinent_facts_references(self):
        s = base(); cat(s, "trasparenza")["fatti_ids"] = ["p9"]
        self.assertRejected(s, "non è l'id di un fatto pertinente")
        cat(s, "trasparenza")["fatti_ids"] = []
        self.assertValid(s)

    def test_derogation_only_declared(self):
        s = base(); c = missing_cat(cat(s, "trasparenza")); partial(s)
        c["deroga_dichiarata"] = True
        self.assertRejected(s, "la skill non applica eccezioni né deroghe")
        s = base(); cat(s, "trasparenza")["deroga_dichiarata"] = True
        self.assertValid(s)

    def test_pertinent_fact_declared_absence(self):
        s = base(); f = s["fatti_pertinenti"][3]
        self.assertEqual(f["status"], "NON_APPLICABILE")
        f["note"] = "il sistema non interagisce con le persone"
        self.assertRejected(s, "assenza dichiarata dall'utente")

    def test_no_classification_decided_by_skill(self):
        s = base(); s["fatti_pertinenti"][0]["fatto"] = "usato dai selezionatori, quindi il sistema è ad alto rischio"
        self.assertRejected(s, "formula di conclusione")
        s = base(); cat(s, "alto_rischio_ambito_d_uso")["note"] = "l'eccezione si applica perché la decisione resta umana"
        self.assertRejected(s, "formula di conclusione")
        s = base(); s["dichiarazioni_categoria"][0]["livello_rischio"] = "alto"
        self.assertRejected(s, "campo di conclusione")
        s = base(); s["sistema"]["note"] = "vedi allegato III"
        self.assertRejected(s, "fuori da un campo di fonte")

    def test_no_annex_list_from_memory(self):
        s = base(); s["settore"]["value"] = "biometria, istruzione, occupazione e servizi essenziali"
        self.assertRejected(s, "elenco di ambiti scritto a memoria")
        s = base(); s["settore"]["value"] = "selezione del personale per la rete di negozi"
        self.assertValid(s)
        s = base(); s["fonti_da_consultare"][0]["riferimento_fonte"] = "allegato III: biometria, istruzione, occupazione"
        self.assertValid(s)

    def test_closed_question_on_class_rejected(self):
        s = base(); missing_cat(cat(s, "trasparenza")); partial(s)
        s["questions"] = [{"id": "q1", "text": "Quale classificazione indica la vostra valutazione per la trasparenza?", "resolves": "c3"}]
        self.assertValid(s)
        s["questions"][0]["text"] = "Il sistema è ad alto rischio?"
        self.assertRejected(s, "formula di conclusione")


if __name__ == "__main__":
    unittest.main()
