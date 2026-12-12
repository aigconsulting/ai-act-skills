"""Correzioni dopo la prima prova cieca (2026-12-12): per ogni tema un caso ammesso e uno rifiutato, su ciascuna skill
dei lotti 1-3 a partire dal suo esempio (ai-act-enforcement ha i suoi casi in test_validate_enforcement_sheet.py)."""
import unittest

from test_validator_common import Base, NOTE, missing, obj, partial, propose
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


if __name__ == "__main__":
    unittest.main()
