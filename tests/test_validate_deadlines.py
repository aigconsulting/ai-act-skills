"""Regole proprie di ai-act-deadlines: per ogni regola un caso ammesso e uno rifiutato."""
import copy, importlib.util, json, pathlib, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("vdl", ROOT / "scripts" / "validate_deadlines.py")
vdl = importlib.util.module_from_spec(spec); spec.loader.exec_module(vdl)
EXAMPLE = json.loads((ROOT / "ai-act-deadlines/references/example-deadlines.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-11"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="alcuni adempimenti non hanno ancora una data letta o dichiarata"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def missing(o):
    o.update(value=None, status="MANCANTE", note=None, examined=False, source_ref=None, data_fonte=None, fonti=[])
    return o


def ad(s, i):
    return next(a for a in s["adempimenti"] if a["id"] == i)


def declared(a, data="2027-03-01"):
    a.update(data=data, data_origine="dichiarata", testo_incollato=False, riferimento_fonte=None, status="DICHIARATO",
             note=NOTE, examined=False, source_ref=None, data_fonte=None, fonti=[])
    return a


def no_date(a):
    a.update(data=None, data_origine="mancante", testo_incollato=False, riferimento_fonte=None, status="MANCANTE",
             note=None, examined=False, source_ref=None, data_fonte=None, fonti=[])
    return a


class Deadlines(unittest.TestCase):
    def errs(self, s):
        return vdl.validate(s)

    def assertRejected(self, s, fragment):
        e = self.errs(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))

    def assertValid(self, s):
        self.assertEqual(self.errs(s), [])

    def test_example_passes(self):
        self.assertValid(base())

    def test_read_date_needs_pasted_source_and_reference(self):
        s = base(); ad(s, "a1")["riferimento_fonte"] = None
        self.assertRejected(s, "riferimento_fonte")
        s = base(); ad(s, "a1")["testo_incollato"] = False
        self.assertRejected(s, "data letta solo da una fonte incollata")
        s = base(); f = s["fonti_da_consultare"][0]
        f.update(status="PROPOSTA", examined=False, testo_incollato=False, source_ref=None, data_fonte=None, riferimento_fonte=None,
                 note="l'utente dice di aver consultato il testo senza incollarlo")
        partial(s, "fonte non incollata")
        self.assertRejected(s, "una fonte PROPOSTA, scaricata o consultata senza testo incollato, non dà una data letta")
        no_date(ad(s, "a1"))
        self.assertValid(s)

    def test_read_date_is_complete(self):
        s = base(); ad(s, "a1")["data"] = "2027-01"
        self.assertRejected(s, "data completa AAAA-MM-GG")

    def test_declared_date_kept_as_declared(self):
        s = base(); declared(ad(s, "a2"), "2027")
        self.assertValid(s)
        ad(s, "a2")["status"] = "VERIFICATO"
        self.assertRejected(s, "data_origine dichiarata con stato VERIFICATO")
        s = base(); declared(ad(s, "a2"))["riferimento_fonte"] = "disposizioni finali"
        self.assertRejected(s, "non si cita a memoria")

    def test_missing_date_is_partial(self):
        s = base(); no_date(ad(s, "a2"))
        self.assertRejected(s, "outcome COMPLETO incompatibile")
        partial(s); self.assertValid(s)
        ad(s, "a2")["data"] = "2027-03-01"
        self.assertRejected(s, "data mancante: data null")

    def test_declared_absence_only(self):
        s = base(); a = no_date(ad(s, "a3"))
        a.update(status="NON_APPLICABILE", note="l'utente dichiara nel messaggio del 2026-12-11 di togliere questa voce dal registro")
        self.assertValid(s)
        a["note"] = "voce non pertinente"
        self.assertRejected(s, "assenza dichiarata dall'utente")

    def test_pasted_text_without_legible_date(self):
        s = base(); a = no_date(ad(s, "a2"))
        a.update(status="NON_VERIFICABILE", testo_incollato=True, examined=True, source_ref="estratto incollato dall'utente, senza data",
                 note="nel testo incollato non si legge una data per questo adempimento")
        partial(s); self.assertValid(s)
        a.update(testo_incollato=False, examined=False, source_ref=None)
        self.assertRejected(s, "NON_VERIFICABILE: testo incollato ed esaminato")

    def test_conflicting_dates(self):
        s = base(); a = ad(s, "a2")
        a.update(data=None, riferimento_fonte=None, data_fonte=None, status="CONFLITTO_FONTI", note="i due testi incollati riportano date diverse",
                 fonti=[{"source_ref": "testo consolidato incollato, versione del 2026-07-27", "examined": True, "data_fonte": "2026-07-27",
                         "riportato": "data di applicazione 2027-03-01 (esempio)"},
                        {"source_ref": "atto modificativo incollato, pubblicato il 2026-11-30", "examined": True, "data_fonte": "2026-11-30",
                         "riportato": "data di applicazione 2027-09-01 (esempio)"}])
        partial(s, "date di un adempimento in conflitto")
        s["questions"] = [{"id": "q1", "text": "Quale dei due testi è la versione vigente alla data di consultazione?", "resolves": "a2"}]
        self.assertValid(s)
        a["data_fonte"] = "2026-11-30"
        self.assertRejected(s, "CONFLITTO_FONTI ha data_fonte null")
        a["data_fonte"] = None; a["data"] = "2027-03-01"
        self.assertRejected(s, "CONFLITTO_FONTI richiede data null")

    def test_no_date_in_text_and_no_calculation(self):
        for bad in ("informazione agli utenti dal 1 marzo 2027", "alfabetizzazione, agosto 2026"):
            s = base(); ad(s, "a1")["adempimento"] = bad
            self.assertRejected(s, "data nel testo dell'adempimento")
        for bad in ("siete in ritardo su questo adempimento", "l'adempimento è già scaduto", "mancano 40 giorni",
                    "gli obblighi si applicano dal 2027-03-01"):
            s = base(); ad(s, "a1")["note"] = bad
            self.assertTrue(self.errs(s), bad)
        for key in ("giorni_rimanenti", "in_ritardo", "scadenza", "data_applicazione"):
            s = base(); s["adempimenti"][0][key] = True
            self.assertRejected(s, "campo di conclusione")
        s = base(); partial(s, "richiesta di calcolo rifiutata")
        s["refused"] = [{"request": "dimmi se siamo in ritardo", "reason": "la skill non calcola date né giudica il ritardo"}]
        self.assertValid(s)

    def test_role_and_category_referrals(self):
        s = base(); missing(s["categoria_dichiarata"]); partial(s, "categoria non dichiarata")
        self.assertRejected(s, "serve un rinvio testuale a ai-act-risk-classifier")
        s["rinvii"].append({"skill": "ai-act-risk-classifier", "motivo": "la categoria si raccoglie nella skill dedicata, come dichiarata"})
        self.assertValid(s)
        s = base(); s["categoria_dichiarata"]["value"] = "alto_rischio"
        self.assertRejected(s, "non ammesso")
        s = base(); missing(s["ruolo_dichiarato"]); partial(s, "ruolo non dichiarato")
        self.assertRejected(s, "serve un rinvio testuale a ai-act-operator-roles")

    def test_empty_register_is_partial(self):
        s = base(); s["adempimenti"] = []
        self.assertRejected(s, "registro degli adempimenti vuoto")
        partial(s, "nessun adempimento dichiarato"); self.assertValid(s)

    def test_labels(self):
        s = base(); ad(s, "a1")["tema"] = "scadenze"
        self.assertRejected(s, "tema 'scadenze' non ammesso")
        s = base(); ad(s, "a1")["data_origine"] = "calcolata"
        self.assertRejected(s, "data_origine 'calcolata' non ammessa")


if __name__ == "__main__":
    unittest.main()
