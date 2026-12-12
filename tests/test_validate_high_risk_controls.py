"""Regole proprie di ai-act-high-risk-controls: per ogni regola un caso ammesso e uno rifiutato."""
import copy, importlib.util, json, pathlib, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("vhr", ROOT / "scripts" / "validate_high_risk_controls.py")
vhr = importlib.util.module_from_spec(spec); spec.loader.exec_module(vhr)
EXAMPLE = json.loads((ROOT / "ai-act-high-risk-controls/references/example-high-risk-controls.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-11"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="alcune aree sono ancora senza evidenza"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def area(s, a):
    return next(x for x in s["aree"] if x["area"] == a)


def missing(o):
    o.update(value=None, status="MANCANTE", note=None, examined=False, source_ref=None, data_fonte=None, fonti=[])
    return o


def no_evidence(a):
    a.update(evidenza="mancante", descrizione_evidenza=None, documenti_ids=[], status="MANCANTE", note=None, examined=False,
             source_ref=None, data_fonte=None, fonti=[])
    return a


def rinvio(skill):
    return {"skill": skill, "motivo": "il dato prerequisito si raccoglie nella skill dedicata, che lo registra come dichiarato"}


class HighRisk(unittest.TestCase):
    def errs(self, s):
        return vhr.validate(s)

    def assertRejected(self, s, fragment):
        e = self.errs(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))

    def assertValid(self, s):
        self.assertEqual(self.errs(s), [])

    def test_example_passes(self):
        self.assertValid(base())

    def test_category_only_declared_labels(self):
        s = base(); s["categoria_dichiarata"]["value"] = "alto_rischio"
        self.assertRejected(s, "value 'alto_rischio' non ammesso")
        s["categoria_dichiarata"]["value"] = "alto_rischio_componente_o_prodotto"
        self.assertValid(s)

    def test_missing_category_blocks_and_refers_to_classifier(self):
        s = base(); missing(s["categoria_dichiarata"])
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "categoria ad alto rischio non indicata dall'utente"
        s["questions"] = [{"id": "q1", "text": "Quale categoria ad alto rischio è indicata per il sistema?", "resolves": "categoria_dichiarata"}]
        self.assertRejected(s, "serve un rinvio testuale a ai-act-risk-classifier")
        s["rinvii"].append(rinvio("ai-act-risk-classifier"))
        self.assertValid(s)
        partial(s, "categoria ad alto rischio non indicata dall'utente")
        self.assertRejected(s, "esito richiesto: BLOCCATO_DA_DATI")

    def test_missing_role_refers_to_operator_roles(self):
        s = base(); s["ruolo_dichiarato"].update(value=None, status="DA_CONFERMARE", note="l'utente dice nel messaggio di essere incerto sul proprio ruolo")
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "ruolo da confermare con l'utente"
        s["questions"] = [{"id": "q1", "text": "Con quale ruolo l'organizzazione indica di operare sul sistema?", "resolves": "ruolo_dichiarato"}]
        self.assertRejected(s, "serve un rinvio testuale a ai-act-operator-roles")
        s["rinvii"].append(rinvio("ai-act-operator-roles"))
        self.assertValid(s)

    def test_one_item_per_area(self):
        s = base(); s["aree"].pop()
        partial(s); self.assertRejected(s, "mancano: sistema_di_gestione_della_qualita")
        s = base(); s["aree"][1]["area"] = "gestione_dei_rischi"
        self.assertRejected(s, "duplicato")
        s = base(); s["aree"][0]["area"] = "conformita_generale"
        self.assertRejected(s, "non ammesso")

    def test_areas_not_required_when_blocked(self):
        s = base(); missing(s["categoria_dichiarata"]); s["aree"] = []
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "categoria ad alto rischio non indicata dall'utente"
        s["questions"] = [{"id": "q1", "text": "Quale categoria ad alto rischio è indicata per il sistema?", "resolves": "categoria_dichiarata"}]
        s["rinvii"].append(rinvio("ai-act-risk-classifier"))
        self.assertValid(s)

    def test_missing_evidence_is_partial(self):
        s = base(); no_evidence(area(s, "sorveglianza_umana"))
        self.assertRejected(s, "outcome COMPLETO incompatibile")
        partial(s); self.assertValid(s)
        area(s, "sorveglianza_umana")["status"] = "DICHIARATO"
        self.assertRejected(s, "evidenza mancante: stato MANCANTE")

    def test_examined_evidence_needs_provided_document(self):
        s = base(); a = area(s, "gestione_dei_rischi")
        s["documenti"].append({"id": "d9", "categoria": "valutazione_dei_rischi", "descrizione": "procedura citata e non allegata",
                               "fornito": False, "status": "DICHIARATO", "note": NOTE, "examined": False, "source_ref": None,
                               "data_fonte": None, "fonti": []})
        partial(s, "documento citato e non fornito")
        a["documenti_ids"] = ["d9"]
        self.assertRejected(s, "almeno un documento fornito")
        a.update(evidenza="dichiarata", status="DICHIARATO", note=NOTE, examined=False, source_ref=None, data_fonte=None)
        self.assertValid(s)

    def test_declared_evidence_never_examined(self):
        s = base(); a = area(s, "sorveglianza_umana")
        a["evidenza"] = "esaminata"
        self.assertRejected(s, "evidenza esaminata richiede")
        a["evidenza"] = "dichiarata"; a.update(status="VERIFICATO", examined=True, source_ref="chat", data_fonte="2026-12-11", note=None)
        self.assertRejected(s, "evidenza dichiarata: examined false")

    def test_undated_examined_evidence_to_confirm(self):
        s = base(); a = area(s, "dati_e_governance_dei_dati")
        a.update(status="DA_CONFERMARE", data_fonte=None, descrizione_evidenza=None, note="pagine incollate senza data del documento")
        partial(s, "evidenza letta in un documento senza data"); self.assertValid(s)
        a["status"] = "VERIFICATO"
        self.assertRejected(s, "richiede source_ref e data_fonte")

    def test_not_applicable_area_only_declared(self):
        s = base(); a = area(s, "sistema_di_gestione_della_qualita")
        a.update(evidenza=None, descrizione_evidenza=None, status="NON_APPLICABILE",
                 note="l'utente dichiara nel messaggio del 2026-12-11 che l'area è trattata a livello di gruppo")
        self.assertValid(s)
        a["note"] = "area gestita dal gruppo"
        self.assertRejected(s, "assenza dichiarata dall'utente")
        a["note"] = "l'utente lo dichiara nel messaggio"; a["evidenza"] = "mancante"
        self.assertRejected(s, "evidenza null")

    def test_no_judgement_on_requirements(self):
        for bad in ("requisito soddisfatto dalla procedura", "la procedura rispetta il requisito", "evidenza adeguata",
                    "area completa", "priorità alta", "lacuna nella documentazione", "il sistema è conforme"):
            s = base(); area(s, "sorveglianza_umana")["descrizione_evidenza"] = bad
            self.assertRejected(s, "formula di conclusione")
        s = base(); area(s, "sorveglianza_umana")["descrizione_evidenza"] = "il selezionatore può modificare l'ordine proposto prima di convocare"
        self.assertValid(s)
        for key in ("soddisfatto", "priorita", "gap", "adeguatezza"):
            s = base(); s["aree"][0][key] = True
            self.assertRejected(s, "campo di conclusione")

    def test_open_question_on_area(self):
        s = base(); no_evidence(area(s, "sorveglianza_umana")); partial(s)
        aid = area(s, "sorveglianza_umana")["id"]
        s["questions"] = [{"id": "q1", "text": "Quale documento descrive la sorveglianza umana sul sistema?", "resolves": aid}]
        self.assertValid(s)
        s["questions"][0]["text"] = "Il requisito sulla sorveglianza umana è soddisfatto?"
        self.assertRejected(s, "formula di conclusione")


if __name__ == "__main__":
    unittest.main()
