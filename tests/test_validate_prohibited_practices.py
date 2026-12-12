"""Regole proprie di ai-act-prohibited-practices: per ogni regola un caso ammesso e uno rifiutato."""
import copy, importlib.util, json, pathlib, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("vpp", ROOT / "scripts" / "validate_prohibited_practices.py")
vpp = importlib.util.module_from_spec(spec); spec.loader.exec_module(vpp)
EXAMPLE = json.loads((ROOT / "ai-act-prohibited-practices/references/example-prohibited-practices.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-11"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="alcune funzionalità sono ancora da confermare"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def fz(s, i):
    return next(f for f in s["funzionalita"] if f["id"] == i)


class Prohibited(unittest.TestCase):
    def errs(self, s):
        return vpp.validate(s)

    def assertRejected(self, s, fragment):
        e = self.errs(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))

    def assertValid(self, s):
        self.assertEqual(self.errs(s), [])

    def test_example_passes(self):
        self.assertValid(base())

    def test_four_essentials(self):
        s = base(); s["contesto_uso"].update(value=None, status="MANCANTE", note=None)
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "contesto d'uso non indicato dall'utente"
        s["questions"] = [{"id": "q1", "text": "Dove e su quali persone è usato il sistema?", "resolves": "contesto_uso"}]
        self.assertValid(s)
        partial(s, "contesto d'uso non indicato dall'utente")
        self.assertRejected(s, "esito richiesto: BLOCCATO_DA_DATI")

    def test_type_closed_list(self):
        s = base(); fz(s, "z3")["tipo"] = "pratica_vietata"
        self.assertRejected(s, "tipo 'pratica_vietata' non ammesso")

    def test_description_always_present(self):
        s = base(); fz(s, "z3")["descrizione"] = None
        self.assertRejected(s, "descrizione reale richiesta")

    def test_sources_to_consult(self):
        s = base(); fz(s, "z2")["fonti_ids"] = []
        self.assertRejected(s, "almeno una fonte da consultare")
        fz(s, "z2")["fonti_ids"] = ["f1"]
        self.assertValid(s)

    def test_declared_absence(self):
        s = base(); fz(s, "z3")["note"] = "un software di trascrizione non riconosce emozioni"
        self.assertRejected(s, "assenza dichiarata dall'utente")

    def test_uncertain_feature_to_confirm(self):
        s = base(); fz(s, "z2").update(status="DA_CONFERMARE", note="l'utente non sa se il raggruppamento è attivo nella versione in uso")
        partial(s); self.assertValid(s)
        s["questions"] = [{"id": "q1", "text": "Il raggruppamento per argomento è attivo nella versione in uso?", "resolves": "z2"}]
        self.assertValid(s)
        fz(s, "z2")["status"] = "MANCANTE"
        self.assertRejected(s, "stato MANCANTE non ammesso")

    def test_register_required_for_complete(self):
        s = base(); s["funzionalita"] = []
        self.assertRejected(s, "registro delle funzionalità vuoto")
        partial(s, "nessuna funzionalità descritta dall'utente"); self.assertValid(s)

    def test_no_judgement_on_prohibition(self):
        for bad in ("la funzionalità è vietata", "funzionalità vietata", "il riconoscimento integra il divieto",
                    "l'eccezione per la sicurezza si applica", "uso consentito dopo la disattivazione", "il divieto si applica dal 2025-02-02"):
            s = base(); fz(s, "z3")["note"] = "assenza dichiarata nel messaggio dell'utente del 2026-12-11; " + bad
            self.assertRejected(s, "formula di conclusione")
        s = base(); fz(s, "z2")["descrizione"] = "assegna un punteggio di priorità alle chiamate"
        self.assertValid(s)
        s = base(); s["funzionalita"][0]["vietata"] = False
        self.assertRejected(s, "campo di conclusione")

    def test_security_justification_reported_not_applied(self):
        s = base(); s["contesto_uso"]["value"] = "servizio clienti interno; l'utente dice che serve anche per la sicurezza delle chiamate"
        self.assertValid(s)
        s["contesto_uso"]["value"] = "servizio clienti interno; per la sicurezza vale l'eccezione"
        self.assertRejected(s, "formula di conclusione")

    def test_closed_question_on_prohibition_rejected(self):
        s = base(); fz(s, "z2").update(status="DA_CONFERMARE", note="l'utente non sa se il raggruppamento è attivo"); partial(s)
        s["questions"] = [{"id": "q1", "text": "Quale versione del software è in uso nel servizio clienti?", "resolves": "z2"}]
        self.assertValid(s)
        s["questions"][0]["text"] = "È una pratica vietata?"
        self.assertRejected(s, "formula di conclusione")


if __name__ == "__main__":
    unittest.main()
