"""Regole proprie di ai-act-agid-pa: per ogni regola un caso ammesso e uno rifiutato."""
import copy, importlib.util, json, pathlib, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("vpa", ROOT / "scripts" / "validate_agid_pa.py")
vpa = importlib.util.module_from_spec(spec); spec.loader.exec_module(vpa)
EXAMPLE = json.loads((ROOT / "ai-act-agid-pa/references/example-agid-pa.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-11"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="alcuni fatti della pubblica amministrazione sono ancora aperti"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def missing(o, key="value"):
    o.update({key: None}, status="MANCANTE", note=None, examined=False, source_ref=None, data_fonte=None, fonti=[])
    return o


def el(s, k):
    return next(x for x in s["fatti_pa"] if x["elemento"] == k)


class AgidPa(unittest.TestCase):
    def errs(self, s):
        return vpa.validate(s)

    def assertRejected(self, s, fragment):
        e = self.errs(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))

    def assertValid(self, s):
        self.assertEqual(self.errs(s), [])

    def test_example_passes(self):
        self.assertValid(base())

    def test_public_body_only_if_declared(self):
        s = base(); s["pubblica_amministrazione_italiana"].update(value=None, status="DA_CONFERMARE",
                                                                   note="il nome «Comune di…» è un indizio, l'utente non dichiara la natura dell'ente")
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "natura di pubblica amministrazione non dichiarata"
        self.assertRejected(s, "servono almeno 1 domande")
        s["questions"] = [{"id": "q1", "text": "L'ente per cui va preparata la scheda è una pubblica amministrazione italiana?",
                           "resolves": "pubblica_amministrazione_italiana"}]
        self.assertValid(s)

    def test_not_a_public_body_not_applicable(self):
        s = base(); s["pubblica_amministrazione_italiana"].update(value=False, note=NOTE)
        s["fatti_pa"], s["fonti_da_consultare"], s["questions"] = [], [], []
        partial(s, "il soggetto dichiara di non essere una pubblica amministrazione")
        self.assertValid(s)
        s["fatti_pa"] = copy.deepcopy(EXAMPLE["fatti_pa"])
        self.assertRejected(s, "fatti_pa deve essere vuoto")

    def test_one_item_per_element(self):
        s = base(); s["fatti_pa"] = [x for x in s["fatti_pa"] if x["elemento"] != "acquisti"]; partial(s)
        self.assertRejected(s, "mancano: acquisti")
        s = base(); missing(el(s, "ruoli_e_referenti"), "fatto")
        self.assertRejected(s, "outcome COMPLETO incompatibile")
        partial(s); self.assertValid(s)

    def test_no_guideline_content_from_memory(self):
        for bad in ("le linee guida AgID prevedono la nomina di un referente", "la nomina del referente è obbligatoria",
                    "la strategia è facoltativa per i comuni piccoli", "questa prescrizione è un obbligo",
                    "l'ente è tenuto ad adottare la strategia", "vedi § 4.2 delle linee guida", "linee guida definitive del 9 novembre"):
            s = base(); el(s, "strategia_e_pianificazione")["note"] = bad
            self.assertTrue(self.errs(s), bad)
        s = base(); s["fonti_da_consultare"][0]["riferimento_fonte"] = "§ 2.1 e § 4, pagina 12 (esempio)"
        self.assertValid(s)
        for key in ("prescrizioni", "modalita_prescrittiva", "requisiti"):
            s = base(); s["fatti_pa"][0][key] = "x"
            self.assertRejected(s, "campo di conclusione")

    def test_refusal_names_the_request(self):
        s = base(); partial(s, "richiesta di classificare le prescrizioni rifiutata")
        s["refused"] = [{"request": "dimmi quali prescrizioni sono obblighi per il comune",
                         "reason": "la skill non classifica le prescrizioni delle linee guida e non conclude sugli obblighi dell'ente"}]
        self.assertValid(s)

    def test_external_referral_by_name(self):
        s = base(); s["rinvii"][0]["skill"] = "design-italia"
        self.assertRejected(s, "non è una skill del repo")
        s = base(); s["rinvii"][0]["motivo"] = "vedi https://designers.italia.it per l'interfaccia"
        self.assertRejected(s, "solo testo")

    def test_verified_fact_needs_provided_document(self):
        s = base(); el(s, "procedure_di_adozione")["documenti_ids"] = []
        self.assertRejected(s, "almeno un documento fornito")


if __name__ == "__main__":
    unittest.main()
