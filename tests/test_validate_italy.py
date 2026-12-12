"""Regole proprie di ai-act-italy: per ogni regola un caso ammesso e uno rifiutato."""
import copy, importlib.util, json, pathlib, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("vit", ROOT / "scripts" / "validate_italy.py")
vit = importlib.util.module_from_spec(spec); spec.loader.exec_module(vit)
EXAMPLE = json.loads((ROOT / "ai-act-italy/references/example-italy.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-11"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="alcuni ambiti sono ancora aperti"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def not_italy(s, value="Francia"):
    s["stato_membro"].update(value=value, status="DICHIARATO", note=NOTE)
    s["ambiti"], s["fonti_da_consultare"], s["questions"] = [], [], []
    return partial(s, "Stato membro dichiarato diverso dall'Italia: la skill non si applica")


class Italy(unittest.TestCase):
    def errs(self, s):
        return vit.validate(s)

    def assertRejected(self, s, fragment):
        e = self.errs(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))

    def assertValid(self, s):
        self.assertEqual(self.errs(s), [])

    def test_example_passes(self):
        self.assertValid(base())

    def test_italy_only_if_declared(self):
        s = base(); s["stato_membro"].update(value=None, status="DA_CONFERMARE",
                                              note="l'utente indica una sede a Milano ma non dichiara lo Stato membro")
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "Stato membro non dichiarato"
        self.assertRejected(s, "servono almeno 1 domande")
        s["questions"] = [{"id": "q1", "text": "In quale Stato membro opera lo studio?", "resolves": "stato_membro"}]
        self.assertValid(s)
        s["fonti_da_consultare"][1]["descrizione"] = "legge nazionale sull'intelligenza artificiale su Normattiva"
        self.assertRejected(s, "nome di una fonte italiana con Stato membro non dichiarato")

    def test_other_member_state_not_applicable(self):
        s = not_italy(base())
        self.assertValid(s)
        s["outcome"], s["outcome_reason"] = "COMPLETO", None
        self.assertRejected(s, "l'esito è PARZIALE con motivo")
        s = not_italy(base()); s["ambiti"] = copy.deepcopy(EXAMPLE["ambiti"])
        self.assertRejected(s, "ambiti deve essere vuoto")
        s = not_italy(base()); s["stato_membro"].update(value=None, status="NON_APPLICABILE",
                                                         note="l'utente dichiara nel messaggio di non operare nell'Unione")
        self.assertValid(s)

    def test_no_scope_is_blocked(self):
        s = base(); s["ambiti"] = []
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "nessun ambito indicato dall'utente"
        s["questions"] = [{"id": "q1", "text": "Per quale settore o attività servono le specificità italiane?", "resolves": "ambiti"}]
        self.assertValid(s)
        s["outcome"], s["outcome_reason"] = "PARZIALE", "nessun ambito indicato dall'utente"
        self.assertRejected(s, "esito richiesto: BLOCCATO_DA_DATI")

    def test_working_labels_and_links(self):
        s = base(); s["ambiti"][0]["etichetta"] = "professioni"
        self.assertRejected(s, "etichetta 'professioni' non ammessa")
        s = base(); s["ambiti"][0]["fonti_ids"] = ["f9"]
        self.assertRejected(s, "non è l'id di una voce di fonti_da_consultare")

    def test_scope_without_verified_source_is_partial(self):
        s = base(); s["ambiti"][0]["fonti_ids"] = ["f1"]
        s["fonti_da_consultare"][0].update(status="PROPOSTA", examined=False, testo_incollato=False, source_ref=None, data_fonte=None,
                                           riferimento_fonte=None, note="non incollata")
        self.assertRejected(s, "outcome COMPLETO incompatibile")
        partial(s); self.assertValid(s)

    def test_verified_fact_needs_provided_document(self):
        s = base(); s["ambiti"][1]["documenti_ids"] = []
        self.assertRejected(s, "almeno un documento fornito")

    def test_public_administration_refers_to_agid_pa(self):
        s = base(); s["ambiti"][0]["etichetta"] = "pubblica_amministrazione"
        self.assertRejected(s, "serve un rinvio testuale a ai-act-agid-pa")
        s["rinvii"].append({"skill": "ai-act-agid-pa", "motivo": "il percorso della pubblica amministrazione è nella skill dedicata"})
        self.assertValid(s)

    def test_no_national_content_from_memory(self):
        for bad in ("la legge italiana prevede il consenso dei genitori", "in Italia è obbligatorio informare i lavoratori",
                    "sotto i 14 anni serve il consenso", "l'autorità designata è l'AgID", "vedi legge 132/2025",
                    "l'obbligo di informazione si applica allo studio"):
            s = base(); s["ambiti"][0]["fatto"]["note"] = bad
            self.assertTrue(self.errs(s), bad)
        s = base(); s["fonti_da_consultare"][3]["riferimento_fonte"] = "indicazioni dell'AgID e dell'ACN, punto 2 (esempio)"
        self.assertValid(s)
        s = base(); partial(s, "richiesta di contenuto normativo rifiutata")
        s["refused"] = [{"request": "chi è l'autorità competente in Italia, l'AgID?", "reason": "la skill non indica autorità designate a memoria"}]
        self.assertValid(s)
        for key in ("contenuto_normativo", "autorita_designata", "requisiti"):
            s = base(); s["ambiti"][0][key] = "x"
            self.assertRejected(s, "campo")


if __name__ == "__main__":
    unittest.main()
