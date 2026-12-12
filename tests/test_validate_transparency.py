"""Regole proprie di ai-act-transparency: per ogni regola un caso ammesso e uno rifiutato."""
import copy, importlib.util, json, pathlib, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("vtr", ROOT / "scripts" / "validate_transparency.py")
vtr = importlib.util.module_from_spec(spec); spec.loader.exec_module(vtr)
EXAMPLE = json.loads((ROOT / "ai-act-transparency/references/example-transparency.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-11"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="alcune voci sono ancora senza riscontro"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def voce(s, i):
    return next(v for v in s["voci"] if v["id"] == i)


def risc(s, i):
    return next(r for r in s["riscontri"] if r["id"] == i)


def not_found(r):
    r.update(riscontro="testo_non_trovato", riportato=None, status="DA_CONFERMARE",
             note="nel testo incollato non si legge un'informativa per questa voce; il testo può essere parziale")
    return r


class Transparency(unittest.TestCase):
    def errs(self, s):
        return vtr.validate(s)

    def assertRejected(self, s, fragment):
        e = self.errs(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))

    def assertValid(self, s):
        self.assertEqual(self.errs(s), [])

    def test_example_passes(self):
        self.assertValid(base())

    def test_missing_role_refers_to_operator_roles(self):
        s = base(); s["ruolo_dichiarato"].update(value=None, status="MANCANTE", note=None)
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "ruolo non indicato dall'utente"
        s["questions"] = [{"id": "q1", "text": "Con quale ruolo l'organizzazione indica di usare il sistema?", "resolves": "ruolo_dichiarato"}]
        self.assertRejected(s, "serve un rinvio testuale a ai-act-operator-roles")
        s["rinvii"].append({"skill": "ai-act-operator-roles", "motivo": "il ruolo si raccoglie nella skill dedicata, come dichiarato"})
        self.assertValid(s)

    def test_type_closed_list_and_description(self):
        s = base(); voce(s, "v1")["tipo"] = "obbligo_di_informativa"
        self.assertRejected(s, "tipo 'obbligo_di_informativa' non ammesso")
        s = base(); voce(s, "v3")["descrizione"] = None
        self.assertRejected(s, "descrizione reale richiesta")

    def test_register_required_for_complete(self):
        s = base(); s["voci"], s["riscontri"] = [], []
        self.assertRejected(s, "registro delle interazioni e dei contenuti vuoto")
        partial(s, "nessuna interazione o contenuto descritto dall'utente"); self.assertValid(s)

    def test_found_text_needs_provided_document_and_quote(self):
        s = base(); risc(s, "r1")["riportato"] = None
        self.assertRejected(s, "testo_trovato richiede in riportato")
        s = base(); risc(s, "r1")["documento_id"] = None
        self.assertRejected(s, "solo su un testo fornito ed esaminato")

    def test_not_found_is_to_confirm_not_a_judgement(self):
        s = base(); not_found(risc(s, "r1"))
        self.assertRejected(s, "outcome COMPLETO incompatibile")
        partial(s, "informativa non letta nel testo incollato"); self.assertValid(s)
        risc(s, "r1")["status"] = "VERIFICATO"; risc(s, "r1")["note"] = None
        self.assertRejected(s, "testo_non_trovato è DA_CONFERMARE")

    def test_declared_notice_never_examined(self):
        s = base(); r = risc(s, "r2")
        r.update(status="VERIFICATO", examined=True, source_ref="messaggio dell'utente", data_fonte="2026-12-11", note=None)
        self.assertRejected(s, "presenza_dichiarata: examined false")
        s = base(); risc(s, "r2")["riportato"] = "Riepilogo redatto automaticamente"
        self.assertRejected(s, "riportato null")
        s = base(); risc(s, "r2")["riscontro"] = "assenza_dichiarata"
        risc(s, "r2")["note"] = "l'utente dichiara nel messaggio del 2026-12-11 che nel riepilogo non c'è alcuna dicitura"
        self.assertValid(s)

    def test_every_item_needs_a_riscontro(self):
        s = base(); s["riscontri"] = [r for r in s["riscontri"] if r["voce_id"] != "v2"]
        self.assertRejected(s, "voci senza riscontro")
        partial(s); self.assertValid(s)

    def test_no_riscontro_on_absent_item(self):
        s = base(); s["riscontri"].append({"id": "r3", "voce_id": "v3", "riscontro": "assenza_dichiarata", "documento_id": None,
                                          "riportato": None, "status": "DICHIARATO", "note": NOTE, "examined": False,
                                          "source_ref": None, "data_fonte": None, "fonti": []})
        self.assertRejected(s, "è NON_APPLICABILE")
        s["riscontri"][-1]["voce_id"] = "v9"
        self.assertRejected(s, "non è l'id di una voce")

    def test_quoted_notice_may_contain_duty_words(self):
        s = base(); risc(s, "r1")["riportato"] = "Ai sensi della normativa, ti informiamo che devi sapere che stai scrivendo con un sistema automatico."
        self.assertValid(s)
        s = base(); risc(s, "r1")["note"] = "l'informativa deve essere mostrata"
        self.assertRejected(s, "formula di conclusione")

    def test_no_decision_on_duties(self):
        for bad in ("l'obbligo si applica al riepilogo", "siete tenuti all'informativa", "riepilogo esente dall'obbligo",
                    "informativa sufficiente", "avviso necessario", "basta un avviso in calce", "non serve l'etichetta"):
            s = base(); voce(s, "v2")["canale"] = bad
            self.assertRejected(s, "formula di conclusione")
        s = base(); voce(s, "v2")["canale"] = "posta elettronica al cliente, con dicitura in calce"
        self.assertValid(s)
        for key in ("obbligo", "necessaria", "dovuta", "esente"):
            s = base(); s["voci"][0][key] = True
            self.assertRejected(s, "campo di conclusione")

    def test_open_question_on_notice(self):
        s = base(); not_found(risc(s, "r1")); partial(s)
        s["questions"] = [{"id": "q1", "text": "Quale testo vede il cliente all'apertura della chat?", "resolves": "r1"}]
        self.assertValid(s)
        s["questions"][0]["text"] = "L'informativa è obbligatoria per la chat?"
        self.assertRejected(s, "formula di conclusione")


if __name__ == "__main__":
    unittest.main()
