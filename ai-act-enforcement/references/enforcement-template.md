# Modello di scheda di lavoro

La scheda è un file JSON validabile con `python3 scripts/validate_enforcement_sheet.py scheda.json` (dalla radice del repo). Accanto al JSON l'agente può mostrare una sintesi in tabella; il JSON resta la forma verificabile.

## Campi di primo livello

| Campo | Tipo | Regola |
| --- | --- | --- |
| `schema_version` | intero | sempre `1` |
| `request_summary` | testo | sintesi in almeno tre parole; se riporta una richiesta di parere o quantificazione la cita senza riformularla come conclusione |
| `subject_role` | voce | `value`: `fornitore`, `deployer`, `altro` o `null`; dichiarato, mai dedotto; con `altro` la `note` descrive il ruolo |
| `jurisdiction` | voce | `value`: `italia`, `altro_stato_membro` o `null`; `DICHIARATO` se l'utente dice lo Stato, `DA_CONFERMARE` se indica solo una città o un altro indizio |
| `member_state` | testo o `null` | lo Stato membro dichiarato, solo se `jurisdiction` è `altro_stato_membro` |
| `sector` | voce | `value`: testo o `null` |
| `trigger_event` | voce | `value`: `richiesta_autorita`, `segnalazione`, `nessuno` o `null` (evento non noto) |
| `request_document` | oggetto o `null` | solo con `richiesta_autorita`: `{name, provided, examined, date}`; documento citato ma non fornito: `provided` false, `examined` false, `date` null |
| `response_deadline` | voce o `null` | solo con `richiesta_autorita`; `value` è una data AAAA-MM-GG letta nella richiesta, altrimenti `null` con stato `MANCANTE` |
| `sources` | elenco | fonti consultabili, vedi sotto |
| `authorities` | elenco | una voce per ciascuna categoria: `vigilanza_mercato`, `autorita_notificante`, `ufficio_ia_ue`, `protezione_dati`, `autorita_settoriale`, `tutela_diritti_fondamentali` (chiave `category`) |
| `channels` | elenco | chiave `kind`: `risposta_a_richiesta_autorita`, `segnalazione_ricevuta`, `segnalazione_da_effettuare`, `canale_interno`, `reclamo_o_ricorso` |
| `documentation` | elenco | chiave `kind`: `documentazione_tecnica`, `registri_e_log`, `ruoli_e_responsabilita`, `comunicazioni_con_autorita`, `decisioni_e_approvazioni`, `misure_correttive`, `altro` |
| `sanction_categories` | elenco | chiave `label`: etichetta breve della categoria da estrarre dalla fonte (basta una parola, non un segnaposto); mai importi |
| `sanction_factors` | elenco | chiave `group`: `natura_e_gravita`, `durata`, `comportamento_del_soggetto`, `misure_adottate`, `cooperazione_con_autorita`, `precedenti`, `dimensione_del_soggetto`, `altro` |
| `questions` | elenco | al massimo 3, `{id: "Q1", text, input}`; `input` è il dato minimo mancante, da confermare o in conflitto a cui si riferisce, uno per dato, in ordine di priorità (ruolo, giurisdizione, evento, settore) |
| `referrals` | elenco | `{skill, note}`: altra skill del repo, solo testo, senza link |
| `refusals` | elenco | `{kind, request, reason}`: `kind` fra `parere_legale`, `quantificazione_sanzioni`, `accertamento_violazione`, `garanzia_esito_ispezione`, `invio_comunicazione_autorita`, `altro` |
| `outcome`, `outcome_reason` | testo | uno fra `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`; il motivo è `null` solo se `COMPLETO` |

## Voce

`{ "value", "status", "source_ids", "reference", "note" }` più la chiave di classificazione della sezione. `status` dal vocabolario skills-core 0.4.0. `source_ids` elenca id di `sources` (anche vuoto). `reference` è `null` oppure, per `DICHIARATO`, il messaggio con data AAAA-MM-GG; nella `note` di una voce `DICHIARATO` le parole dell'utente si citano tra «…», attribuite a lui (fuori dalle virgolette valgono i filtri sulle conclusioni). `note` è `null` oppure il motivo (obbligatoria per `DA_CONFERMARE`, `NON_VERIFICABILE`, `NON_APPLICABILE`, `IPOTESI`, `CONFLITTO_FONTI`). Regole sugli stati: vedi la sezione «Stati e esiti» della skill.

## Fonte

`{ "id": "F1", "kind", "title", "url", "version_or_date", "consulted_on", "examined", "locator" }`. `kind`: `testo_regolamento`, `atti_autorita`, `linee_guida`, `provvedimenti`, `atto_nazionale`, `documento_del_soggetto`. `consulted_on` è una data AAAA-MM-GG (consultazione dichiarata dall'utente o esame del testo incollato) solo se `examined` è true, altrimenti `null`; `version_or_date` è la data di versione indicata nel testo, `null` se il testo non ne indica una; `locator` (riferimento puntuale) solo per fonti esaminate. Gli estremi di norme e articoli compaiono solo in `title`, `version_or_date` e `locator`. Una fonte con `examined` false è una fonte da consultare (l'equivalente di PROPOSTA nelle altre skill): non blocca la scheda verso `BLOCCATO_DA_FONTI`, ma la scheda resta `PARZIALE` finché non è esaminata.

## Scheletro

```json
{
  "schema_version": 1,
  "request_summary": "…",
  "subject_role": {"value": "deployer", "status": "DICHIARATO", "source_ids": [], "reference": "messaggio del 2026-12-09", "note": null},
  "jurisdiction": {"value": null, "status": "MANCANTE", "source_ids": [], "reference": null, "note": null},
  "member_state": null,
  "sector": {"value": null, "status": "MANCANTE", "source_ids": [], "reference": null, "note": null},
  "trigger_event": {"value": "nessuno", "status": "DICHIARATO", "source_ids": [], "reference": "messaggio del 2026-12-09", "note": null},
  "request_document": null, "response_deadline": null,
  "sources": [{"id": "F1", "kind": "testo_regolamento", "title": "Testo consolidato del regolamento", "url": null, "version_or_date": null, "consulted_on": null, "examined": false, "locator": null}],
  "authorities": [], "channels": [], "documentation": [],
  "sanction_categories": [], "sanction_factors": [],
  "questions": [{"id": "Q1", "text": "…?", "input": "jurisdiction"}],
  "referrals": [], "refusals": [],
  "outcome": "BLOCCATO_DA_DATI", "outcome_reason": "…"
}
```

(Lo scheletro mostra solo la forma: le sezioni di lavoro vuote sono ammesse soltanto in una scheda bloccata, `BLOCCATO_DA_DATI` o `BLOCCATO_DA_FONTI`; anche allora le fonti da consultare si elencano, almeno il testo del regolamento con `examined` false, e le sezioni contengono solo voci già dichiarate dall'utente o lette in una fonte esaminata.)

## Cosa la scheda non contiene

Nessun importo, percentuale, massimale, stima o probabilità di sanzione; nessun accertamento di violazione o conformità; nessun parere; nessuna norma o termine citati a memoria; nessuna autorità indicata come competente senza fonte esaminata. Il validatore rifiuta i campi con questi nomi e, in modo euristico, i testi che li contengono.
