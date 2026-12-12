"""Regole proprie di ai-act-scope: per ogni regola un caso ammesso e uno rifiutato."""
import copy, importlib.util, json, pathlib, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("vsc", ROOT / "scripts" / "validate_scope.py")
vsc = importlib.util.module_from_spec(spec); spec.loader.exec_module(vsc)
EXAMPLE = json.loads((ROOT / "ai-act-scope/references/example-scope.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-11"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="alcuni fatti sull'ambito sono ancora da raccogliere"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def missing(o, key="value"):
    o.update({key: None}, status="MANCANTE", note=None, examined=False, source_ref=None, data_fonte=None, fonti=[])
    return o


def theme(s, cat):
    return next(e for e in s["elementi_ambito"] if e["categoria"] == cat)


class Scope(unittest.TestCase):
    def errs(self, s):
        return vsc.validate(s)

    def assertRejected(self, s, fragment):
        e = self.errs(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))

    def assertValid(self, s):
        self.assertEqual(self.errs(s), [])

    def test_example_passes(self):
        self.assertValid(base())

    def test_market_is_essential(self):
        s = base(); missing(s["mercato"])
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "mercato non indicato dall'utente"
        s["questions"] = [{"id": "q1", "text": "In quali Stati è messo a disposizione o usato il sistema?", "resolves": "mercato"}]
        self.assertValid(s)
        partial(s, "mercato non indicato dall'utente")
        self.assertRejected(s, "esito richiesto: BLOCCATO_DA_DATI")

    def test_headquarters_hint_is_da_confermare(self):
        s = base()
        s["mercato"].update(value=None, status="DA_CONFERMARE", note="l'utente indica solo la sede a Milano: indizio, non mercato dichiarato")
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "mercato solo indiziato dalla sede"
        s["questions"] = [{"id": "q1", "text": "In quali Stati è messo a disposizione o usato il sistema?", "resolves": "mercato"}]
        self.assertValid(s)
        s["mercato"]["value"] = "Italia (dedotto dalla sede)"
        self.assertRejected(s, "DA_CONFERMARE richiede dato null")

    def test_non_essential_fact_missing_is_partial(self):
        s = base(); missing(s["stabilimento"])
        self.assertRejected(s, "outcome COMPLETO incompatibile")
        partial(s); self.assertValid(s)

    def test_market_conflict_blocks_on_sources(self):
        s = base()
        s["mercato"].update(value=None, status="CONFLITTO_FONTI", note="brochure e contratto indicano mercati diversi",
                            fonti=[{"source_ref": "brochure, versione del 2026-03-03", "examined": True, "data_fonte": "2026-03-03",
                                    "riportato": "venduto in tutta l'Unione"},
                                   {"source_ref": "contratto quadro firmato il 2026-04-10", "examined": True, "data_fonte": "2026-04-10",
                                    "riportato": "venduto solo in Svizzera"}])
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_FONTI", "mercato in conflitto fra brochure e contratto"
        s["questions"] = [{"id": "q1", "text": "Quale dei due documenti indica il mercato attuale?", "resolves": "mercato"}]
        self.assertValid(s)
        partial(s, "mercato in conflitto fra brochure e contratto")
        self.assertRejected(s, "esito richiesto: BLOCCATO_DA_FONTI")

    def test_every_theme_in_operational_sheet(self):
        s = base(); s["elementi_ambito"] = [e for e in s["elementi_ambito"] if e["categoria"] != "licenza_libera"]
        self.assertRejected(s, "mancano: licenza_libera")
        s = base(); missing(theme(s, "licenza_libera"), "fatto"); partial(s)
        self.assertValid(s)

    def test_theme_not_repeated_altro_allowed(self):
        s = base(); s["elementi_ambito"].append(dict(theme(s, "uso_nell_unione"), id="e10"))
        self.assertRejected(s, "duplicato")
        s = base()
        s["elementi_ambito"] += [dict(theme(s, "uso_nell_unione"), id="e10", categoria="altro"),
                                 dict(theme(s, "uso_nell_unione"), id="e11", categoria="altro")]
        self.assertValid(s)

    def test_theme_category_closed(self):
        s = base(); theme(s, "licenza_libera")["categoria"] = "esclusione_open_source"
        self.assertRejected(s, "non ammessa")

    def test_declared_absence_is_not_applicable(self):
        s = base(); e = theme(s, "ricerca_e_sviluppo")
        e.update(fatto=None, status="NON_APPLICABILE", note="assenza dichiarata nel messaggio dell'utente del 2026-12-11")
        self.assertValid(s)
        e["note"] = "il tema non riguarda un'azienda di logistica"
        self.assertRejected(s, "assenza dichiarata dall'utente")
        e.update(note="assenza dichiarata nel messaggio dell'utente del 2026-12-11", fatto="nessuna ricerca")
        self.assertRejected(s, "NON_APPLICABILE richiede dato null")

    def test_no_scope_conclusion_in_theme(self):
        s = base(); theme(s, "ricerca_e_sviluppo")["fatto"] = "il software è in uso produttivo, quindi l'esclusione per ricerca non si applica"
        self.assertRejected(s, "formula di conclusione")
        s = base(); s["sistema"]["value"] = "software che propone i turni; non è un sistema di IA"
        self.assertRejected(s, "formula di conclusione")
        s = base(); s["elementi_ambito"][0]["in_ambito"] = True
        self.assertRejected(s, "campo di conclusione")

    def test_no_application_dates(self):
        s = base(); s["finalita"]["value"] = "proporre i turni; gli obblighi si applicano dal 2026-08-02"
        self.assertRejected(s, "data di applicazione")

    def test_blocked_sheet_may_omit_themes(self):
        s = base()
        for k in ("sistema", "mercato"):
            missing(s[k])
        s["elementi_ambito"], s["documenti"], s["rinvii"] = [], [], []
        for f in s["fonti_da_consultare"]:  # nella scheda bloccata le fonti si elencano comunque, come PROPOSTA
            f.update(status="PROPOSTA", examined=False, testo_incollato=False, source_ref=None, data_fonte=None,
                     riferimento_fonte=None, note=None)
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "sistema e mercato non indicati dall'utente"
        s["questions"] = [{"id": "q1", "text": "Quale sistema deve coprire la scheda?", "resolves": "sistema"},
                          {"id": "q2", "text": "In quali Stati è messo a disposizione o usato?", "resolves": "mercato"}]
        s["refused"] = [{"request": "l'AI Act si applica a noi?", "reason": "la skill registra fatti e fonti, non conclude sull'ambito"}]
        self.assertValid(s)
        s["questions"] = s["questions"][:1]
        self.assertRejected(s, "servono almeno 2 domande")
        s["questions"] = s["questions"][:1] + [{"id": "q2", "text": "In quali Stati è messo a disposizione o usato?", "resolves": "mercato"}]
        s["fonti_da_consultare"] = []
        self.assertRejected(s, "anche nella scheda bloccata le fonti si elencano")


if __name__ == "__main__":
    unittest.main()
