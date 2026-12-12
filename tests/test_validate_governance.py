"""Regole proprie di ai-act-governance: per ogni regola un caso ammesso e uno rifiutato."""
import copy, importlib.util, json, pathlib, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("vgo", ROOT / "scripts" / "validate_governance.py")
vgo = importlib.util.module_from_spec(spec); spec.loader.exec_module(vgo)
EXAMPLE = json.loads((ROOT / "ai-act-governance/references/example-governance.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-11"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="alcuni elementi di governance non sono ancora dichiarati"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def missing(o, key="value"):
    o.update({key: None}, status="MANCANTE", note=None, examined=False, source_ref=None, data_fonte=None, fonti=[])
    return o


def el(s, k):
    return next(x for x in s["elementi_governance"] if x["elemento"] == k)


class Governance(unittest.TestCase):
    def errs(self, s):
        return vgo.validate(s)

    def assertRejected(self, s, fragment):
        e = self.errs(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))

    def assertValid(self, s):
        self.assertEqual(self.errs(s), [])

    def test_example_passes(self):
        self.assertValid(base())

    def test_perimeter_is_essential(self):
        s = base(); missing(s["perimetro"])
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "perimetro organizzativo non indicato"
        self.assertRejected(s, "servono almeno 1 domande")
        s["questions"] = [{"id": "q1", "text": "Quale parte dell'organizzazione deve coprire la scheda?", "resolves": "perimetro"}]
        self.assertValid(s)

    def test_one_item_per_element(self):
        s = base(); s["elementi_governance"] = [x for x in s["elementi_governance"] if x["elemento"] != "alfabetizzazione"]; partial(s)
        self.assertRejected(s, "mancano: alfabetizzazione")
        s = base(); el(s, "ruoli_interni")["elemento"] = "politica_d_uso"
        self.assertRejected(s, "duplicato")

    def test_missing_element_is_partial_and_absence_only_declared(self):
        s = base(); missing(el(s, "gestione_delle_modifiche"), "fatto")
        self.assertRejected(s, "outcome COMPLETO incompatibile")
        partial(s); self.assertValid(s)
        s = base(); e = el(s, "politica_d_uso")
        e.update(fatto=None, status="NON_APPLICABILE", note="l'utente dichiara nel messaggio del 2026-12-11 che non c'è una politica scritta")
        self.assertValid(s)
        e["note"] = "politica assente"
        self.assertRejected(s, "assenza dichiarata dall'utente")

    def test_no_adequacy_maturity_or_priority(self):
        for bad in ("formazione del personale insufficiente", "alfabetizzazione adeguata", "livello di maturità intermedio",
                    "governance da migliorare", "politica in linea con le buone pratiche", "punteggio 3/5", "priorità alta"):
            s = base(); el(s, "alfabetizzazione")["note"] = bad
            self.assertTrue(self.errs(s), bad)
        for key in ("maturita", "livello", "punteggio", "gap", "priorita", "adeguatezza"):
            s = base(); s["elementi_governance"][0][key] = 1
            self.assertRejected(s, "campo di conclusione")
        s = base(); partial(s, "richiesta di giudizio rifiutata")
        s["refused"] = [{"request": "siamo a posto con l'alfabetizzazione?", "reason": "la skill non giudica adeguatezza né maturità"}]
        self.assertValid(s)

    def test_inventory_systems(self):
        s = base(); s["sistemi"][1]["ruolo_dichiarato"] = None
        self.assertValid(s)
        s["sistemi"][1]["ruolo_dichiarato"] = "utente"
        self.assertRejected(s, "ruolo_dichiarato 'utente' non ammesso")
        s = base(); s["sistemi"][0]["documenti_ids"] = []
        self.assertRejected(s, "almeno un documento fornito")
        s = base(); s["sistemi"][1].update(status="DA_CONFERMARE", note="l'utente non è sicuro che il modello sia ancora in uso")
        self.assertRejected(s, "outcome COMPLETO incompatibile")
        partial(s); self.assertValid(s)

    def test_no_duty_conclusion(self):
        s = base(); el(s, "alfabetizzazione")["note"] = "l'obbligo di alfabetizzazione si applica a tutto il personale"
        self.assertRejected(s, "formula di conclusione")
        s = base(); el(s, "alfabetizzazione")["note"] = "corso descritto nel piano incollato"
        self.assertValid(s)


if __name__ == "__main__":
    unittest.main()
