"""Regole proprie di ai-act-monitoring-incidents: per ogni regola un caso ammesso e uno rifiutato."""
import copy, importlib.util, json, pathlib, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("vmi", ROOT / "scripts" / "validate_monitoring_incidents.py")
vmi = importlib.util.module_from_spec(spec); spec.loader.exec_module(vmi)
EXAMPLE = json.loads((ROOT / "ai-act-monitoring-incidents/references/example-monitoring-incidents.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-11"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="alcuni elementi del registro sono ancora aperti"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def missing(o, key="value"):
    o.update({key: None}, status="MANCANTE", note=None, examined=False, source_ref=None, data_fonte=None, fonti=[])
    return o


def ev(s, i):
    return next(e for e in s["eventi"] if e["id"] == i)


def el(s, k):
    return next(e for e in s["elementi_monitoraggio"] if e["elemento"] == k)


class Monitoring(unittest.TestCase):
    def errs(self, s):
        return vmi.validate(s)

    def assertRejected(self, s, fragment):
        e = self.errs(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))

    def assertValid(self, s):
        self.assertEqual(self.errs(s), [])

    def test_example_passes(self):
        self.assertValid(base())

    def test_role_is_essential_and_refers(self):
        s = base(); missing(s["ruolo_dichiarato"])
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "ruolo del soggetto non indicato"
        s["questions"] = [{"id": "q1", "text": "Con quale ruolo l'organizzazione indica di operare rispetto al sistema?", "resolves": "ruolo_dichiarato"}]
        self.assertRejected(s, "serve un rinvio testuale a ai-act-operator-roles")
        s["rinvii"].append({"skill": "ai-act-operator-roles", "motivo": "il ruolo si raccoglie nella skill dedicata, come dichiarato"})
        self.assertValid(s)

    def test_chronology_in_order(self):
        s = base(); ev(s, "e2")["data_ora"] = "2026-11-01"
        self.assertRejected(s, "cronologia è in ordine di data")
        s = base(); ev(s, "e4")["data_ora"] = "2026-11"
        self.assertValid(s)

    def test_event_dates(self):
        s = base(); ev(s, "e1")["data_ora"] = "3 novembre"
        self.assertRejected(s, "data_ora: null oppure")
        s = base(); ev(s, "e1")["data_ora"] = "2026-11"
        self.assertRejected(s, "almeno AAAA-MM-GG")
        s = base(); ev(s, "e1")["quando_dichiarato"] = "ieri mattina"
        self.assertRejected(s, "quando_dichiarato solo per eventi riferiti dall'utente")

    def test_event_without_time_is_partial(self):
        s = base(); ev(s, "e3")["quando_dichiarato"] = None
        self.assertRejected(s, "outcome COMPLETO incompatibile")
        partial(s, "momento della misura correttiva non indicato"); self.assertValid(s)

    def test_verified_event_needs_provided_document(self):
        s = base(); ev(s, "e1")["documenti_ids"] = []
        self.assertRejected(s, "almeno un documento fornito")

    def test_conflicting_event(self):
        s = base(); e = ev(s, "e2")
        e.update(data_ora=None, status="CONFLITTO_FONTI", note="registro e rapporto riportano date diverse per l'analisi",
                 examined=False, source_ref=None, data_fonte=None,
                 fonti=[{"source_ref": "registro degli eventi, aggiornato il 2026-11-20", "examined": True, "data_fonte": "2026-11-20",
                         "riportato": "analisi il 2026-11-05"},
                        {"source_ref": "rapporto interno, redatto il 2026-11-25", "examined": True, "data_fonte": "2026-11-25",
                         "riportato": "analisi il 2026-11-07"}])
        partial(s, "date dell'analisi in conflitto")
        s["questions"] = [{"id": "q1", "text": "Quale documento riporta la data dell'analisi in uso?", "resolves": "e2"}]
        self.assertValid(s)
        e["data_ora"] = "2026-11-05"
        self.assertRejected(s, "CONFLITTO_FONTI richiede data_ora e quando_dichiarato null")

    def test_no_serious_incident_qualification(self):
        for bad in ("si tratta di un incidente grave", "l'evento non è grave", "gravità dell'evento: alta"):
            s = base(); ev(s, "e1")["note"] = bad
            self.assertRejected(s, "qualificazione dell'evento")
        s = base(); partial(s, "richiesta di qualificazione rifiutata")
        s["refused"] = [{"request": "è un incidente grave?", "reason": "la skill non qualifica gli eventi come incidenti gravi"}]
        self.assertValid(s)
        s = base(); s["fonti_da_consultare"][0]["riferimento_fonte"] = "parte sulla segnalazione degli incidenti gravi (esempio)"
        self.assertValid(s)

    def test_no_terms_duties_or_notifications(self):
        for bad in ("la notifica è dovuta all'autorità", "va segnalato all'autorità di vigilanza", "termine per la notifica: 15 giorni",
                    "comunicare entro il 20 novembre", "abbiamo notificato l'autorità"):
            s = base(); ev(s, "e4")["descrizione"] = bad
            self.assertTrue(self.errs(s), bad)
        for key in ("bozza_notifica", "termine_notifica", "incidente_grave", "gravita"):
            s = base(); s["eventi"][0][key] = "x"
            self.assertRejected(s, "campo di conclusione")
        s = base(); ev(s, "e4")["descrizione"] = "messaggio ai clienti sull'aggiornamento, come riferito dall'utente"
        self.assertValid(s)

    def test_monitoring_elements(self):
        s = base(); s["elementi_monitoraggio"] = [x for x in s["elementi_monitoraggio"] if x["elemento"] != "canale_di_segnalazione"]
        partial(s); self.assertRejected(s, "mancano: canale_di_segnalazione")
        s = base(); missing(el(s, "registri_automatici"), "fatto")
        self.assertRejected(s, "outcome COMPLETO incompatibile")
        partial(s); self.assertValid(s)


if __name__ == "__main__":
    unittest.main()
