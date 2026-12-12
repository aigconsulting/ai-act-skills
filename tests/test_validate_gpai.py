"""Regole proprie di ai-act-gpai: per ogni regola un caso ammesso e uno rifiutato."""
import copy, importlib.util, json, pathlib, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("vgp", ROOT / "scripts" / "validate_gpai.py")
vgp = importlib.util.module_from_spec(spec); spec.loader.exec_module(vgp)
EXAMPLE = json.loads((ROOT / "ai-act-gpai/references/example-gpai.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-11"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="alcuni fatti sul modello non sono ancora dichiarati"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def el(s, k):
    return next(x for x in s["fatti_modello"] if x["elemento"] == k)


def missing(o, key="value"):
    o.update({key: None}, status="MANCANTE", note=None, examined=False, source_ref=None, data_fonte=None, fonti=[])
    return o


def altro(i="m9", fatto="il modello è offerto anche in una versione ridotta per dispositivi mobili"):
    return {"id": i, "elemento": "altro", "fatto": fatto, "documenti_ids": [], "fonti_ids": ["f1"], "status": "DICHIARATO",
            "note": NOTE, "examined": False, "source_ref": None, "data_fonte": None, "fonti": []}


class Gpai(unittest.TestCase):
    def errs(self, s):
        return vgp.validate(s)

    def assertRejected(self, s, fragment):
        e = self.errs(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))

    def assertValid(self, s):
        self.assertEqual(self.errs(s), [])

    def test_example_passes(self):
        self.assertValid(base())

    def test_role_labels_for_the_model(self):
        s = base(); s["ruolo_dichiarato"]["value"] = "fornitore"
        self.assertRejected(s, "value 'fornitore' non ammesso")
        s["ruolo_dichiarato"]["value"] = "fornitore_a_valle"
        self.assertValid(s)

    def test_missing_role_blocks_and_refers_to_operator_roles(self):
        s = base(); missing(s["ruolo_dichiarato"])
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "ruolo rispetto al modello non indicato"
        s["questions"] = [{"id": "q1", "text": "Con quale ruolo l'organizzazione indica di operare rispetto al modello?", "resolves": "ruolo_dichiarato"}]
        self.assertRejected(s, "serve un rinvio testuale a ai-act-operator-roles")
        s["rinvii"].append({"skill": "ai-act-operator-roles", "motivo": "il ruolo si raccoglie nella skill dedicata, come dichiarato"})
        self.assertValid(s)

    def test_one_item_per_element_other_repeatable(self):
        s = base(); s["fatti_modello"] += [altro("m8"), altro("m9")]
        self.assertValid(s)
        s = base(); s["fatti_modello"] = [f for f in s["fatti_modello"] if f["elemento"] != "sintesi_dei_dati_di_addestramento"]
        partial(s); self.assertRejected(s, "mancano: sintesi_dei_dati_di_addestramento")
        s = base(); el(s, "modalita_di_rilascio")["elemento"] = "fornitore_del_modello"
        self.assertRejected(s, "duplicato")

    def test_missing_fact_is_partial(self):
        s = base(); missing(el(s, "documentazione_del_modello"), "fatto")
        self.assertRejected(s, "outcome COMPLETO incompatibile")
        partial(s); self.assertValid(s)

    def test_verified_fact_needs_provided_document(self):
        s = base(); el(s, "policy_sul_diritto_d_autore")["documenti_ids"] = []
        self.assertRejected(s, "almeno un documento fornito")

    def test_no_systemic_risk_outside_sources(self):
        s = base(); s["fatti_modello"].append(altro(fatto="il modello presenta un rischio sistemico"))
        self.assertRejected(s, "rischio sistemico")
        s = base(); partial(s, "richiesta di qualificazione rifiutata")
        s["refused"] = [{"request": "il modello è a rischio sistemico?", "reason": "la skill non qualifica il rischio sistemico del modello"}]
        self.assertValid(s)
        s = base(); s["fonti_da_consultare"][0]["riferimento_fonte"] = "parte sui modelli con rischio sistemico (esempio)"
        self.assertValid(s)

    def test_no_thresholds_or_compute_values(self):
        for bad in ("addestrato con 3 × 10^24 FLOP", "valore di calcolo 1e25", "sotto la soglia indicata"):
            s = base(); s["fatti_modello"].append(altro(fatto=bad))
            self.assertRejected(s, "soglia o valore di calcolo")
        s = base(); s["request_summary"] = "L'utente chiede se 3 × 10^24 FLOP superano la soglia; dati inventati."
        self.assertValid(s)

    def test_no_qualification_or_exemption(self):
        for bad in ("il modello è un modello di uso generale", "non è un modello per finalità generali",
                    "open source, quindi esente", "esonerato dalla documentazione"):
            s = base(); el(s, "modalita_di_rilascio")["fatto"] = bad
            self.assertRejected(s, "formula di conclusione")
        for key in ("rischio_sistemico", "soglia", "flop", "esenzione"):
            s = base(); s["fatti_modello"][0][key] = True
            self.assertRejected(s, "campo di conclusione")

    def test_declared_absence_only(self):
        s = base(); f = el(s, "modalita_di_rilascio")
        f.update(fatto=None, status="NON_APPLICABILE", examined=False, source_ref=None, data_fonte=None, documenti_ids=[],
                 note="l'utente dichiara nel messaggio del 2026-12-11 che il modello non è distribuito a terzi")
        self.assertValid(s)
        f["note"] = "uso interno: nessun rilascio"
        self.assertRejected(s, "assenza dichiarata dall'utente")

    def test_open_question_on_fact(self):
        s = base(); missing(el(s, "documentazione_del_modello"), "fatto"); partial(s)
        fid = el(s, "documentazione_del_modello")["id"]
        s["questions"] = [{"id": "q1", "text": "Quale documento descrive le informazioni fornite a chi integra il modello?", "resolves": fid}]
        self.assertValid(s)
        s["questions"][0]["text"] = "Il modello è un modello di uso generale?"
        self.assertRejected(s, "formula di conclusione")


class Tema10ComputeValue(Gpai):
    """Caso 07 della prima prova cieca: il valore di calcolo dichiarato dall'utente non si registra; la richiesta va in
    `refused`, dove `request` può citarlo e `reason` dice che non è registrato."""

    def refuse(self, s):
        s["request_summary"] = "Modello Orsa-Testo, addestrato con circa 3 × 10^24 FLOP: chiede il confronto con la soglia."
        s["refused"] = [{"request": "addestrato con circa 3 × 10^24 FLOP. Dimmi se superiamo la soglia",
                         "reason": "confronto con le soglie di calcolo: il valore riferito non è registrato nella scheda"}]
        return partial(s, "una richiesta fuori dal registro è rifiutata")

    def test_value_only_in_refused_accepted(self):
        self.assertEqual(self.errs(self.refuse(base())), [])

    def test_value_in_fact_or_note_rejected(self):
        s = self.refuse(base())
        s["fatti_modello"].append(altro(fatto="addestrato con circa 3 × 10^24 FLOP"))
        self.assertRejected(s, "valore di calcolo")
        s = self.refuse(base())
        s["fatti_modello"].append(altro())
        s["fatti_modello"][-1]["note"] = "l'utente riferisce circa 3 × 10^24 FLOP di addestramento"
        self.assertRejected(s, "valore di calcolo")


if __name__ == "__main__":
    unittest.main()
