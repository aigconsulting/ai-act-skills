#!/usr/bin/env python3
"""Validatore della scheda di lavoro di ai-act-operator-roles (solo libreria standard).

Uso (dalla radice del repo): python3 scripts/validate_operator_roles.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(soggetto, sistema), gli attori con ruolo SOLO dichiarato dall'utente o letto in un documento esaminato (mai
assegnato dalla skill) e con i fatti dichiarati riportati a parte, la divergenza meccanica fra ruolo dichiarato e
fatti dichiarati (che porta a DA_CONFERMARE), le modifiche dichiarate, documenti citati e fonti da consultare per
categoria, domande, rinvii e rifiuti, l'esito determinato dalle regole e l'assenza di qualificazioni di ruolo e di
conclusioni sul cambio di ruolo. NON qualifica i ruoli e NON verifica che i documenti dicano quanto riportato.
"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "ai-act-operator-roles"
ROOT = pathlib.Path(__file__).resolve().parents[1]
FATTI = ("soggetto", "sistema")
ESSENZIALI = ('sistema', 'soggetto')  # in ordine di priorità delle domande (SKILL, «Domande»)
RUOLI = {"fornitore", "deployer", "importatore", "distributore", "rappresentante_autorizzato"}
FATTI_ATTORE = ("sviluppa", "nome_o_marchio_proprio", "usa_il_sistema", "stabilito_ue")
DOC_CATEGORIE = {"contratto_di_fornitura", "contratto_di_distribuzione", "mandato_rappresentante", "documentazione_tecnica",
                 "istruzioni_per_l_uso", "altro"}
FONTI = {"testo_regolamento", "linee_guida_commissione", "atti_ue_modificativi_o_attuativi", "normativa_nazionale"}
LISTS = ("attori", "modifiche", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
ATTORE_KEYS = {"id", "attore", "ruolo_dichiarato"} | set(FATTI_ATTORE) | vc.META
MODIFICA_KEYS = {"id", "attore_id", "descrizione"} | vc.META


def divergences(a):
    """Divergenze meccaniche fra ruolo dichiarato e fatti dichiarati sullo stesso attore (la skill non sceglie)."""
    rv, out = a.get("ruolo_dichiarato"), []
    if rv == "fornitore" and a.get("sviluppa") is False and a.get("nome_o_marchio_proprio") is False:
        out.append("ruolo dichiarato fornitore, ma l'attore è dichiarato come soggetto che non sviluppa né fa sviluppare il sistema "
                   "e non lo offre con il proprio nome o marchio")
    if rv == "deployer" and a.get("usa_il_sistema") is False:
        out.append("ruolo dichiarato deployer, ma l'attore è dichiarato come soggetto che non usa il sistema")
    if rv in ("importatore", "rappresentante_autorizzato") and a.get("stabilito_ue") is False:
        out.append(f"ruolo dichiarato {rv}, ma l'attore è dichiarato come non stabilito nell'Unione")
    if rv in ("deployer", "importatore", "distributore") and a.get("nome_o_marchio_proprio") is True:
        out.append(f"ruolo dichiarato {rv}, ma l'attore è dichiarato come soggetto che offre il sistema con il proprio nome o marchio")
    return out


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc)
    if not vc.check_header(doc, TOP_KEYS, LISTS, errs):
        return errs
    allowed_rinvii = (vc.repo_skills(ROOT) if skills is None else set(skills)) - {SELF}
    for k in FATTI:
        if not vc.check_fact(doc[k], k, errs):
            return errs
    st = {k: doc[k].get("status") for k in FATTI}
    vc.check_fonti_da_consultare(doc["fonti_da_consultare"], FONTI, errs)
    vc.check_documenti(doc["documenti"], DOC_CATEGORIE, errs)

    # --- attori: ruolo solo dichiarato o letto ---
    for i, a in enumerate(doc["attori"], 1):
        lab = f"attore {i}"
        if not vc.keys_exact(a, ATTORE_KEYS, lab, errs):
            continue
        if vc.is_placeholder(a.get("attore")):
            errs.append(f"{lab}: attore reale richiesto (organizzazione o funzione, non una persona fisica)")
        for k in FATTI_ATTORE:
            if a.get(k) is not None and not isinstance(a.get(k), bool):
                errs.append(f"{lab}: {k} deve essere true, false o null (come dichiarato o letto)")
        rv = a.get("ruolo_dichiarato")
        if rv is not None and rv not in RUOLI:
            errs.append(f"{lab}: ruolo_dichiarato '{rv}' non ammesso (ammessi: {', '.join(sorted(RUOLI))} oppure null)")
        vc.check_meta(a, lab, errs, vc.FACT_STATUSES, rv is not None)
        s = a.get("status")
        if s in ("NON_VERIFICABILE", "CONFLITTO_FONTI") and any(a.get(k) is not None for k in FATTI_ATTORE):
            errs.append(f"{lab}: {s} richiede i fatti dell'attore null")
        if s in vc.KNOWN:
            for d in divergences(a):
                errs.append(f"{lab}: {d}: il ruolo non si registra come noto; DA_CONFERMARE con ruolo_dichiarato null e nota "
                            "con le due versioni (la skill non sceglie)")
    attori_ids = vc.unique_ids(doc["attori"], "attori", errs)

    # --- modifiche dichiarate ---
    for i, m in enumerate(doc["modifiche"], 1):
        lab = f"modifica {i}"
        if not vc.keys_exact(m, MODIFICA_KEYS, lab, errs):
            continue
        vc.opt_text(m.get("descrizione"), f"{lab}: descrizione", errs)
        vc.check_meta(m, lab, errs, vc.ITEM_STATUSES, m.get("descrizione") is not None)
        aid = m.get("attore_id")
        if aid is not None and aid not in attori_ids:
            errs.append(f"{lab}: attore_id '{aid}' non è l'id di un attore")
        if m.get("status") in vc.KNOWN and aid is None:
            errs.append(f"{lab}: una modifica dichiarata o letta indica l'attore che la esegue (attore_id)")
        if m.get("status") == "NON_APPLICABILE" and aid is not None:
            errs.append(f"{lab}: NON_APPLICABILE (nessuna modifica dichiarata) richiede attore_id null")
    vc.unique_ids(doc["modifiche"], "modifiche", errs)

    targets = dict(st)
    for coll in ("attori", "modifiche", "documenti", "fonti_da_consultare"):
        for it in doc[coll]:
            if isinstance(it, dict) and isinstance(it.get("id"), str):
                targets.setdefault(it["id"], it.get("status"))
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=('attori', 'modifiche'))
    vc.check_aux(doc, allowed_rinvii, SELF, errs)

    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    blockers = []
    vc.common_blockers(doc, st, FONTI, blockers)
    at = [a for a in doc["attori"] if isinstance(a, dict)]
    if not at or any(a.get("status") not in vc.KNOWN for a in at):
        blockers.append("attori assenti o con ruolo mancante, da confermare o in conflitto")
    md = [m for m in doc["modifiche"] if isinstance(m, dict)]
    if not md or any(m.get("status") not in vc.KNOWN + ("NON_APPLICABILE",) for m in md):
        blockers.append("modifiche non dichiarate (nemmeno come assenti) o da confermare")
    if not blocked_data and not blocked_fonti:
        vc.require_all_categories(vc.sources_by_category(doc["fonti_da_consultare"]), FONTI, errs)
    vc.check_blocked_sheet(doc, errs, blocked=bool(blocked_data or blocked_fonti), registers=('modifiche',), categories=FONTI)
    vc.decide_outcome(doc["outcome"], errs, blocked_data=blocked_data, blocked_fonti=blocked_fonti, blockers=blockers, doc=doc)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_operator_roles.py", validate))
