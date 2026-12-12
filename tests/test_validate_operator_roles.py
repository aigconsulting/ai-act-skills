"""Regole proprie di ai-act-operator-roles: per ogni regola un caso ammesso e uno rifiutato."""
import copy, importlib.util, json, pathlib, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("vor", ROOT / "scripts" / "validate_operator_roles.py")
vor = importlib.util.module_from_spec(spec); spec.loader.exec_module(vor)
EXAMPLE = json.loads((ROOT / "ai-act-operator-roles/references/example-operator-roles.json").read_text(encoding="utf-8"))
NOTE = "ruolo e fatti dichiarati nel messaggio dell'utente del 2026-12-11; la skill non li qualifica"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="alcuni ruoli o fatti sono ancora da raccogliere"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def actor(s, i):
    return next(a for a in s["attori"] if a["id"] == i)


def to_confirm(a, note="ruolo dichiarato deployer, ma l'utente dichiara anche che non usa il sistema: due versioni da confermare"):
    a.update(ruolo_dichiarato=None, status="DA_CONFERMARE", note=note)
    return a


class Roles(unittest.TestCase):
    def errs(self, s):
        return vor.validate(s)

    def assertRejected(self, s, fragment):
        e = self.errs(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))

    def assertValid(self, s):
        self.assertEqual(self.errs(s), [])

    def test_example_passes(self):
        self.assertValid(base())

    def test_role_closed_list(self):
        s = base(); actor(s, "a1")["ruolo_dichiarato"] = "utilizzatore"
        self.assertRejected(s, "ruolo_dichiarato 'utilizzatore' non ammesso")

    def test_role_never_hypothesis(self):
        s = base(); actor(s, "a1").update(status="IPOTESI", note="ruolo dedotto dal tipo di uso descritto")
        self.assertRejected(s, "stato IPOTESI non ammesso")

    def test_role_not_from_chat_as_verified(self):
        s = base(); actor(s, "a1")["status"] = "VERIFICATO"
        self.assertRejected(s, "VERIFICATO richiede una fonte esaminata")

    def test_missing_role_keeps_declared_facts(self):
        s = base(); actor(s, "a1").update(ruolo_dichiarato=None, status="MANCANTE", note=None)
        partial(s, "ruolo della società non dichiarato")
        self.assertValid(s)
        actor(s, "a1")["ruolo_dichiarato"] = "deployer"
        self.assertRejected(s, "MANCANTE richiede dato null")

    def test_conflict_requires_null_facts(self):
        s = base()
        actor(s, "a2").update(ruolo_dichiarato=None, sviluppa=None, nome_o_marchio_proprio=None, usa_il_sistema=None,
                             stabilito_ue=None, status="CONFLITTO_FONTI", note="contratto e accordo indicano ruoli diversi",
                             examined=False, source_ref=None, data_fonte=None,
                             fonti=[{"source_ref": "contratto firmato il 2026-06-30", "examined": True, "data_fonte": "2026-06-30",
                                     "riportato": "il rivenditore agisce in qualità di distributore"},
                                    {"source_ref": "accordo del 2026-07-02", "examined": True, "data_fonte": "2026-07-02",
                                     "riportato": "il rivenditore è l'importatore"}])
        partial(s, "ruolo di un attore in conflitto fra due documenti")
        self.assertValid(s)
        actor(s, "a2")["sviluppa"] = True
        self.assertRejected(s, "richiede i fatti dell'attore null")

    def test_divergence_deployer_not_using(self):
        s = base(); actor(s, "a1")["usa_il_sistema"] = False
        self.assertRejected(s, "non usa il sistema")
        to_confirm(actor(s, "a1")); partial(s)
        self.assertValid(s)

    def test_divergence_provider_neither_develops_nor_brands(self):
        s = base(); actor(s, "a2").update(sviluppa=False, nome_o_marchio_proprio=False)
        self.assertRejected(s, "ruolo dichiarato fornitore")
        s = base(); actor(s, "a2").update(sviluppa=False, nome_o_marchio_proprio=True)
        self.assertValid(s)

    def test_divergence_importer_not_in_union(self):
        s = base(); actor(s, "a2").update(ruolo_dichiarato="importatore", sviluppa=False, nome_o_marchio_proprio=False, stabilito_ue=False)
        self.assertRejected(s, "non stabilito nell'Unione")
        actor(s, "a2")["stabilito_ue"] = True
        self.assertValid(s)

    def test_divergence_non_provider_with_own_brand(self):
        s = base(); actor(s, "a1")["nome_o_marchio_proprio"] = True
        self.assertRejected(s, "con il proprio nome o marchio")
        to_confirm(actor(s, "a1"), "ruolo dichiarato deployer, ma l'utente dichiara di offrire il sistema con il proprio marchio")
        partial(s); self.assertValid(s)

    def test_question_on_actor_to_confirm(self):
        s = base(); actor(s, "a1")["usa_il_sistema"] = False; to_confirm(actor(s, "a1")); partial(s)
        s["questions"] = [{"id": "q1", "text": "Quale ruolo ha la società rispetto all'assistente?", "resolves": "a1"}]
        self.assertValid(s)
        s["questions"][0]["resolves"] = "a2"
        self.assertRejected(s, "ha stato VERIFICATO")

    def test_no_role_qualification_in_text(self):
        s = base(); actor(s, "a1")["note"] = "la società è il deployer del sistema"
        self.assertRejected(s, "formula di conclusione")
        s = base(); s["modifiche"][0]["note"] = "il distributore diventa fornitore dopo la modifica"
        self.assertRejected(s, "formula di conclusione")
        s = base(); actor(s, "a1")["ruolo_effettivo"] = "deployer"
        self.assertRejected(s, "campo")
        s = base(); s["questions"] = [{"id": "q1", "text": "Siete il fornitore del sistema?", "resolves": "soggetto"}]
        self.assertRejected(s, "formula di conclusione")

    def test_modifications(self):
        s = base()
        s["modifiche"] = [{"id": "m1", "attore_id": "a1", "descrizione": "riaddestramento sul nostro archivio dei reclami",
                           "status": "DICHIARATO", "note": NOTE, "examined": False, "source_ref": None, "data_fonte": None, "fonti": []}]
        self.assertValid(s)
        s["modifiche"][0]["attore_id"] = None
        self.assertRejected(s, "indica l'attore")
        s["modifiche"][0]["attore_id"] = "a9"
        self.assertRejected(s, "non è l'id di un attore")
        s = base(); s["modifiche"][0]["attore_id"] = "a1"
        self.assertRejected(s, "richiede attore_id null")

    def test_modifications_required_for_complete(self):
        s = base(); s["modifiche"] = []
        self.assertRejected(s, "modifiche non dichiarate")
        partial(s, "modifiche non dichiarate dall'utente"); self.assertValid(s)

    def test_actors_required_for_complete(self):
        s = base(); s["attori"] = []
        self.assertRejected(s, "attori assenti")
        partial(s, "attori non indicati dall'utente"); self.assertValid(s)

    def test_actor_is_not_a_person(self):
        s = base(); actor(s, "a1")["attore"] = "n.d."
        self.assertRejected(s, "attore reale richiesto")
        s = base(); actor(s, "a1")["attore"] = "referente mario.rossi@example.com"
        self.assertRejected(s, "dato personale")


if __name__ == "__main__":
    unittest.main()
