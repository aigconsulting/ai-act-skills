"""Correzioni dopo la prima prova cieca (2026-12-12): per ogni tema un caso ammesso e uno rifiutato, su ciascuna skill
dei lotti 1-3 a partire dal suo esempio (ai-act-enforcement ha i suoi casi in test_validate_enforcement_sheet.py)."""
import unittest

from test_validator_common import Base, NOTE, blocked_registers, missing, obj, partial, propose
import validator_common as vc

CONFLICT = [{"source_ref": "scheda A, versione del 2026-03-01", "examined": True, "data_fonte": "2026-03-01",
             "riportato": "descrive un sistema"},
            {"source_ref": "scheda B, versione del 2026-04-01", "examined": True, "data_fonte": "2026-04-01",
             "riportato": "descrive un altro sistema"}]


class Tema1ConflictDate(Base):
    """Su una voce in CONFLITTO_FONTI `data_fonte` è null: le date stanno nelle fonti in conflitto, ciascuna con la sua."""

    def conflict(self, skill, s, **kw):
        f = s[obj(skill)]
        f.update(value=None, status="CONFLITTO_FONTI", note="i due documenti descrivono l'oggetto in modo diverso",
                 fonti=[dict(x) for x in CONFLICT], **kw)
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_FONTI", "oggetto della scheda in conflitto fra due documenti"
        s["questions"] = [{"id": "q1", "text": "Quale dei due documenti descrive la versione in uso?", "resolves": obj(skill)}]
        return f

    def test_conflict_without_own_date_accepted(self):
        for skill, v, s in self.each():
            self.conflict(skill, s, examined=True, source_ref=None, data_fonte=None)
            self.assertEqual(v.validate(s), [])
            s[obj(skill)]["source_ref"] = "scheda A e scheda B incollate dall'utente"
            self.assertEqual(v.validate(s), [])

    def test_conflict_with_own_date_rejected(self):
        for skill, v, s in self.each():
            self.conflict(skill, s, examined=True, source_ref="scheda A e scheda B incollate dall'utente", data_fonte="2026-04-01")
            self.assertTrue(self.hit(v.validate(s), "CONFLITTO_FONTI ha data_fonte null"))


class Tema2QuotedUserWords(Base):
    """Nella nota di un dato DICHIARATO la citazione «…» del messaggio, attribuita all'utente, non è una conclusione della
    skill; fuori dalle virgolette il filtro resta attivo."""

    def errs(self, status, note):
        return vc.check_forbidden({"soggetto": {"status": status, "note": note}})

    def test_quote_in_declared_note_accepted(self):
        for q in ("Siamo distributori", "il sistema è ad alto rischio", "di cui siamo fornitori"):
            self.assertEqual(self.errs("DICHIARATO", f"l'utente scrive «{q}» nel messaggio del 2026-12-12"), [], q)

    def test_without_quotes_or_attribution_rejected(self):
        for note in ("l'utente scrive: Siamo distributori, nel messaggio del 2026-12-12",  # senza virgolette
                     "«Siamo distributori»",                                              # non attribuita all'utente
                     "l'utente scrive «Siamo distributori»; il sistema è ad alto rischio"):  # conclusione fuori dalle virgolette
            self.assertTrue(self.errs("DICHIARATO", note), note)
        # Solo nella nota di un dato DICHIARATO; dentro le virgolette restano rifiutati termini e norme.
        self.assertTrue(self.errs("DA_CONFERMARE", "l'utente scrive «Siamo distributori» nel messaggio del 2026-12-12"))
        self.assertTrue(self.errs("DICHIARATO", "l'utente scrive «rispondiamo entro 15 giorni» nel messaggio del 2026-12-12"))
        self.assertTrue(self.errs("DICHIARATO", "l'utente scrive «vale l'art. 6» nel messaggio del 2026-12-12"))

    def test_quote_in_each_validator(self):
        for skill, v, s in self.each():
            f = s["soggetto"]
            f.update(status="DICHIARATO", examined=False, source_ref=None, data_fonte=None, fonti=[],
                     note="l'utente scrive «di cui siamo fornitori, è ad alto rischio» nel messaggio del 2026-12-12")
            f["value"] = f["value"] or "organizzazione dell'utente"
            self.assertEqual(v.validate(s), [])
            f["note"] = "l'utente scrive di cui siamo fornitori, è ad alto rischio, nel messaggio del 2026-12-12"
            self.assertTrue(self.hit(v.validate(s), "formula di conclusione"))


class Tema3RefusedTopicName(Base):
    """Nei motivi e nei temi di `refused` e `not_covered` il nome del tema rifiutato è ammesso, mai un valore o una conclusione."""

    def test_topic_name_accepted(self):
        for skill, v, s in self.each():
            partial(s, "richieste di valutazione rifiutate")
            s["refused"] = [{"request": "dacci un punteggio e il livello di maturità",
                             "reason": "punteggio e livello di maturità: la skill registra solo fatti dichiarati o letti"}]
            s["not_covered"] = [{"topic": "livello di rischio dell'organizzazione", "reason": "scala di maturità fuori dal compito della scheda"}]
            self.assertEqual(v.validate(s), [])

    def test_value_or_conclusion_rejected(self):
        for skill, v, s in self.each():
            partial(s, "richieste di valutazione rifiutate")
            for bad in ("livello di rischio alto", "livello di maturità 3/5", "vi garantiamo l'esito"):
                s["refused"] = [{"request": "dacci un punteggio", "reason": bad}]
                self.assertTrue(self.hit(v.validate(s), "formula di conclusione"), (skill, bad))


class Tema4ConsultationDate(Base):
    """Testo incollato senza data di versione propria: data_fonte = data di consultazione dichiarata, con nota che lo dice."""

    def pasted(self, s, note):
        f = next(x for x in s["fonti_da_consultare"] if x.get("examined") and x.get("data_fonte") == "2026-12-10")
        f.update(source_ref="testo incollato dall'utente, versione consultata il 2026-12-10", note=note)
        return f

    def test_consultation_date_with_note_accepted(self):
        for skill, v, s in self.each():
            self.pasted(s, "nessuna data di versione nel testo: data di consultazione dichiarata dall'utente")
            self.assertEqual(v.validate(s), [])

    def test_consultation_date_without_note_rejected(self):
        for skill, v, s in self.each():
            self.pasted(s, "testo incollato dall'utente: esaminato dalla skill")
            self.assertTrue(self.hit(v.validate(s), "data_fonte è la data di consultazione"))

    def test_version_date_in_text_accepted(self):
        for skill, v, s in self.each():
            f = self.pasted(s, "testo incollato dall'utente: esaminato dalla skill")
            f.update(source_ref="testo incollato dall'utente, versione del 2026-07-27, consultata il 2026-12-10", data_fonte="2026-07-27")
            self.assertEqual(v.validate(s), [])


class Tema5ThirdPartyStatements(Base):
    """Ciò che l'utente riferisce di un terzo è DICHIARATO con nota sulla provenienza, mai VERIFICATO."""

    def test_declared_with_provenance_accepted(self):
        for skill, v, s in self.each():
            f = s[obj(skill)]
            f.update(status="DICHIARATO", examined=False, source_ref=None, data_fonte=None, fonti=[],
                     note="riferito dall'utente: il fornitore ci ha detto al telefono come funziona (messaggio del 2026-12-12)")
            if f["value"] is None:
                f["value"] = "oggetto descritto dall'utente"
            self.assertEqual(v.validate(s), [])

    def test_verified_from_third_party_rejected(self):
        for skill, v, s in self.each():
            d = next(x for x in s["documenti"] if x.get("status") == "VERIFICATO")
            d["note"] = "il fornitore ci ha detto a voce che il documento è aggiornato"
            self.assertTrue(self.hit(v.validate(s), "dichiarazione di un terzo"))


class Tema6BlockedSheet(Base):
    """Scheda BLOCCATO_*: fonti da consultare elencate comunque (PROPOSTA), registri vuoti salvo quanto già dichiarato."""

    def blocked(self, skill, s):
        missing(s[obj(skill)])
        for f in s["fonti_da_consultare"]:
            propose(f, s=s)
        blocked_registers(s)
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "l'oggetto della scheda non è indicato dall'utente"
        s["questions"] = [{"id": "q1", "text": "Quale oggetto deve coprire la scheda?", "resolves": obj(skill)}]
        return s

    def test_blocked_sheet_with_proposed_sources_accepted(self):
        for skill, v, s in self.each():
            self.blocked(skill, s)
            self.assertEqual(v.validate(s), [])

    def test_blocked_sheet_without_sources_rejected(self):
        for skill, v, s in self.each():
            self.blocked(skill, s)
            s["fonti_da_consultare"] = s["fonti_da_consultare"][1:]
            self.assertTrue(self.hit(v.validate(s), "anche nella scheda bloccata le fonti si elencano"))

    def test_invented_item_rejected(self):
        doc = {"fonti_da_consultare": [], "aree": [{"id": "a1", "status": "DICHIARATO"}, {"id": "a2", "status": "MANCANTE"}]}
        errs = []
        vc.check_blocked_sheet(doc, errs, blocked=True, registers=("aree",), categories=())
        self.assertEqual(len(errs), 1); self.assertIn("aree 2: voce MANCANTE in una scheda bloccata", errs[0])
        errs = []
        vc.check_blocked_sheet(doc, errs, blocked=False, registers=("aree",), categories=())
        self.assertEqual(errs, [])


SECTIONS = {"ai-act-fria": "rischi", "ai-act-deadlines": "adempimenti", "ai-act-monitoring-incidents": "eventi",
            "ai-act-prohibited-practices": "funzionalita", "ai-act-transparency": "voci", "ai-act-governance": "sistemi",
            "ai-act-operator-roles": "modifiche", "ai-act-risk-classifier": "fatti_pertinenti"}
NOT_ITEMS = {"documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused"}


def declared_item(s):
    for k, v in s.items():
        if isinstance(v, list) and k not in NOT_ITEMS:
            for it in v:
                if isinstance(it, dict) and it.get("status") == "DICHIARATO":
                    return it
    return None


class Tema7QuestionTargets(Base):
    """`resolves` anche su una sezione o un registro vuoto e, chiedendone il documento, su una voce DICHIARATO senza riscontro
    testuale; rifiutati id inesistenti e voci chiuse."""

    def test_empty_section(self):
        for skill, v, s in self.each():
            sec = SECTIONS.get(skill)
            if sec is None:
                continue
            partial(s, "registro ancora vuoto")
            s[sec] = []
            for other in s.values():  # riferimenti alle voci tolte (misure -> rischi, riscontri -> voci)
                if isinstance(other, list):
                    for it in other:
                        if isinstance(it, dict):
                            for ref in ("rischi_ids",):
                                if ref in it:
                                    it[ref] = []
            if skill == "ai-act-transparency":
                s["riscontri"] = []
            s["questions"] = [{"id": "q1", "text": "Quali voci deve contenere questo registro?", "resolves": sec}]
            self.assertFalse(self.hit(v.validate(s), "resolves"), skill)
            s["questions"][0]["resolves"] = "registro_inesistente"
            self.assertTrue(self.hit(v.validate(s), "resolves deve essere il nome"), skill)

    def test_section_not_empty_rejected(self):
        for skill, v, s in self.each():
            sec = SECTIONS.get(skill)
            if sec is None or not s[sec]:
                continue
            partial(s)
            s["questions"] = [{"id": "q1", "text": "Quali voci deve contenere questo registro?", "resolves": sec}]
            self.assertTrue(self.hit(v.validate(s), "resolves deve essere il nome"), skill)

    def test_declared_item_document_request(self):
        for skill, v, s in self.each():
            it = declared_item(s)
            if it is None or (skill == "ai-act-transparency" and any(
                    r.get("voce_id") == it.get("id") and r.get("status") == "VERIFICATO" for r in s["riscontri"])):
                continue
            partial(s, "voce dichiarata senza riscontro testuale")
            s["questions"] = [{"id": "q1", "text": "Puoi incollare il testo del documento che lo descrive?", "resolves": it["id"]}]
            self.assertEqual(v.validate(s), [], skill)
            s["questions"][0]["text"] = "Chi ne è responsabile all'interno dell'organizzazione?"
            self.assertTrue(self.hit(v.validate(s), "ha stato DICHIARATO"), skill)

    def test_closed_transparency_item_rejected(self):
        for skill, v, s in self.each():
            if skill != "ai-act-transparency":
                continue
            r = next(x for x in s["riscontri"] if x.get("status") == "VERIFICATO")
            voce = next(x for x in s["voci"] if x["id"] == r["voce_id"])
            partial(s, "domanda su una voce già riscontrata")
            s["questions"] = [{"id": "q1", "text": "Puoi incollare il testo dell'informativa?", "resolves": voce["id"]}]
            self.assertTrue(self.hit(v.validate(s), "resolves"), voce)


class Tema8EssentialsPriority(Base):
    """Più essenziali aperti che domande: domande sui primi tre in ordine di priorità (ESSENZIALI del validatore, come nella
    SKILL), i restanti nominati in outcome_reason."""

    def test_priority_and_reason(self):
        for skill, v, s in self.each():
            ess = list(v.ESSENZIALI)
            if len(ess) <= 3 or skill == "ai-act-italy":
                continue
            for k in ess:
                missing(s[k])
            for f in s["fonti_da_consultare"]:
                propose(f, s=s)
            blocked_registers(s)
            s["rinvii"] = [r for r in s["rinvii"]]
            for k, other in (("ruolo_dichiarato", "ai-act-operator-roles"), ("categoria_dichiarata", "ai-act-risk-classifier")):
                if k in ess and other != skill and not any(r["skill"] == other for r in s["rinvii"]):
                    s["rinvii"].append({"skill": other, "motivo": "dato non dichiarato: se ne occupa la skill dedicata"})
            s["outcome"] = "BLOCCATO_DA_DATI"
            s["outcome_reason"] = f"dati essenziali non indicati dall'utente; {ess[3]} da chiedere dopo"
            s["questions"] = [{"id": f"q{i}", "text": "Quale dato indica l'utente per questo punto?", "resolves": k}
                              for i, k in enumerate(ess[:3], 1)]
            self.assertEqual(v.validate(s), [], skill)
            s["outcome_reason"] = "dati essenziali non indicati dall'utente"
            self.assertTrue(self.hit(v.validate(s), "si nominano nel motivo"), skill)
            s["outcome_reason"] = f"dati essenziali non indicati dall'utente; {ess[0]} da chiedere dopo"
            s["questions"] = [{"id": f"q{i}", "text": "Quale dato indica l'utente per questo punto?", "resolves": k}
                              for i, k in enumerate(ess[1:], 1)]
            self.assertTrue(self.hit(v.validate(s), "primi in ordine di priorità"), skill)


if __name__ == "__main__":
    unittest.main()
