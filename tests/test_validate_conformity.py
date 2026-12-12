"""Regole proprie di ai-act-conformity: per ogni regola un caso ammesso e uno rifiutato."""
import copy, importlib.util, json, pathlib, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("vcf", ROOT / "scripts" / "validate_conformity.py")
vcf = importlib.util.module_from_spec(spec); spec.loader.exec_module(vcf)
EXAMPLE = json.loads((ROOT / "ai-act-conformity/references/example-conformity.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-11"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="alcuni elementi non sono ancora dichiarati"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def el(s, k):
    return next(x for x in s["elementi"] if x["elemento"] == k)


def missing(o, key="value"):
    o.update({key: None}, status="MANCANTE", note=None, examined=False, source_ref=None, data_fonte=None, fonti=[])
    return o


def rinvio(skill):
    return {"skill": skill, "motivo": "il dato prerequisito si raccoglie nella skill dedicata, che lo registra come dichiarato"}


class Conformity(unittest.TestCase):
    def errs(self, s):
        return vcf.validate(s)

    def assertRejected(self, s, fragment):
        e = self.errs(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))

    def assertValid(self, s):
        self.assertEqual(self.errs(s), [])

    def test_example_passes(self):
        self.assertValid(base())

    def test_role_only_declared_labels(self):
        s = base(); s["ruolo_dichiarato"]["value"] = "fabbricante"
        self.assertRejected(s, "value 'fabbricante' non ammesso")
        s["ruolo_dichiarato"]["value"] = "importatore"
        self.assertValid(s)

    def test_missing_category_blocks_and_refers_to_classifier(self):
        s = base(); missing(s["categoria_dichiarata"])
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "categoria ad alto rischio non indicata dall'utente"
        s["questions"] = [{"id": "q1", "text": "Quale categoria ad alto rischio è indicata per il sistema?", "resolves": "categoria_dichiarata"}]
        self.assertRejected(s, "serve un rinvio testuale a ai-act-risk-classifier")
        s["rinvii"].append(rinvio("ai-act-risk-classifier"))
        self.assertValid(s)

    def test_missing_role_refers_to_operator_roles(self):
        s = base(); missing(s["ruolo_dichiarato"])
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "ruolo non indicato dall'utente"
        s["questions"] = [{"id": "q1", "text": "Con quale ruolo l'organizzazione indica di operare sul sistema?", "resolves": "ruolo_dichiarato"}]
        self.assertRejected(s, "serve un rinvio testuale a ai-act-operator-roles")
        s["rinvii"].append(rinvio("ai-act-operator-roles"))
        self.assertValid(s)

    def test_one_item_per_element(self):
        s = base(); s["elementi"] = [e for e in s["elementi"] if e["elemento"] != "registrazione"]
        partial(s); self.assertRejected(s, "mancano: registrazione")
        s = base(); el(s, "marcatura")["elemento"] = "dichiarazione_ue"
        self.assertRejected(s, "duplicato")

    def test_missing_element_is_partial(self):
        s = base(); missing(el(s, "registrazione"), "fatto")
        self.assertRejected(s, "outcome COMPLETO incompatibile")
        partial(s); self.assertValid(s)

    def test_verified_element_needs_provided_document(self):
        s = base(); e = el(s, "dichiarazione_ue")
        s["documenti"][1].update(fornito=False, status="DICHIARATO", note=NOTE, examined=False, source_ref=None, data_fonte=None)
        partial(s, "dichiarazione citata e non fornita")
        self.assertRejected(s, "almeno un documento fornito")
        e.update(status="DICHIARATO", note=NOTE, examined=False, source_ref=None, data_fonte=None)
        self.assertValid(s)

    def test_absent_element_only_declared(self):
        s = base(); e = el(s, "organismo_notificato")
        e["note"] = "un controllo interno non prevede organismi"
        self.assertRejected(s, "assenza dichiarata dall'utente")
        e["note"] = "l'utente dichiara nel messaggio che nessun organismo notificato è coinvolto"
        self.assertValid(s)

    def test_procedure_names_allowed(self):
        s = base(); el(s, "percorso_di_valutazione")["fatto"] = "valutazione della conformità con controllo interno, come indicato nella procedura"
        self.assertValid(s)
        el(s, "percorso_di_valutazione")["fatto"] = "il sistema è conforme dopo il controllo interno"
        self.assertRejected(s, "formula di conclusione")

    def test_no_choice_of_path_or_notified_body(self):
        for bad in ("serve un organismo notificato", "organismo notificato non necessario", "percorso corretto: controllo interno",
                    "la marcatura può essere apposta", "il sistema va registrato", "dichiarazione valida", "dovete usare il controllo interno"):
            s = base(); el(s, "marcatura")["fatto"] = bad
            self.assertRejected(s, "formula di conclusione")
        s = base(); el(s, "organismo_notificato").update(fatto="ente indicato nel contratto come organismo notificato", status="DICHIARATO", note=NOTE)
        self.assertValid(s)
        for key in ("percorso_corretto", "organismo_necessario", "certificazione"):
            s = base(); s["elementi"][0][key] = True
            self.assertRejected(s, "campo di conclusione")

    def test_refusal_may_name_the_notified_body_question(self):
        s = base(); partial(s, "richiesta di scelta rifiutata")
        s["refused"] = [{"request": "ci serve un organismo notificato?", "reason": "la skill non dice se serve un organismo notificato né sceglie il percorso"}]
        self.assertValid(s)
        s["refused"][0]["reason"] = "vi consigliamo il controllo interno"
        self.assertRejected(s, "formula di conclusione")

    def test_open_question_on_element(self):
        s = base(); missing(el(s, "registrazione"), "fatto"); partial(s)
        eid = el(s, "registrazione")["id"]
        s["questions"] = [{"id": "q1", "text": "Quale documento attesta la registrazione indicata?", "resolves": eid}]
        self.assertValid(s)
        s["questions"][0]["text"] = "Il sistema deve essere registrato?"
        self.assertRejected(s, "formula di conclusione")


if __name__ == "__main__":
    unittest.main()
