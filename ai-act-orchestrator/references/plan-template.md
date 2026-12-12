# Modello di piano di lavoro

Il piano è un file JSON validabile con `python3 scripts/validate_routing_plan.py piano.json` (dalla radice del repo). Accanto al JSON l'agente può mostrare all'utente una sintesi in tabella; il JSON resta la forma verificabile.

## Campi

| Campo | Tipo | Regola |
| --- | --- | --- |
| `schema_version` | intero | sempre `1` |
| `request_summary` | testo | sintesi della richiesta in almeno tre parole; non un segnaposto; se riporta una richiesta di conclusione, la cita (tra virgolette o «richiesta di…») senza riformularla come conclusione |
| `outcome` | testo | `COMPLETO`, `PARZIALE` o `BLOCCATO_DA_DATI` (vocabolario skills-core 0.4.0) |
| `outcome_reason` | testo o `null` | `null` se `COMPLETO`; altrimenti motivo concreto |
| `steps` | elenco | passi in ordine di esecuzione, vedi sotto; può essere vuoto solo se non c'è nulla da instradare |
| `questions` | elenco | al massimo 3 domande per volta, ciascuna `{id: "Q1", text}` con una sola domanda |
| `not_covered` | elenco | `{topic, reason}` per i temi che nessuna skill del repo copre (`NON_COPERTO`) |
| `referrals` | elenco | `{repo, skill, note}`: rinvio ad altro repo AIG, solo testo; `repo` dall'elenco `referral_repos` della mappa, `skill` `null` salvo un nome elencato lì sotto quel repo (oggi `gdpr-dpia`, dichiarata da `ai-act-fria`); mai link, mai passo |
| `refusals` | elenco, facoltativo | `{request, reason}` per le conclusioni richieste e rifiutate (certificazione, parere legale, classe di rischio assegnata) e per le attività che la skill instradata rifiuta (sezione «Rifiuti» della sua SKILL); `request` cita la richiesta (tra virgolette o «richiesta di…»), `reason` non contiene conclusioni |

## Passo

| Campo | Regola |
| --- | --- |
| `id`, `order` | `S1`, `S2`...; `order` è 1..n nell'ordine dell'elenco |
| `skill` | nome di una cartella del repo (mai l'orchestratore, mai una skill di un altro repo); `ai-act-italy` con un ambito di pubblica amministrazione richiede anche un passo `ai-act-agid-pa` |
| `reason` | perché questa skill serve a questa richiesta; concreto, non il solo nome della skill |
| `ready` | `true` solo se nessun prerequisito (dato bloccante o esito obbligatorio) è `MANCANTE`, `DA_CONFERMARE`, `NON_VERIFICABILE`, `CONFLITTO_FONTI` o `IPOTESI` e i passi obbligatori che lo precedono sono pronti; un passo o esito solo raccomandato (`recommends`) non blocca. I dati bloccanti sono i dati essenziali della skill, elencati nella [mappa](routing-map.md) |
| `prerequisites` | `{item, skill, status, note}`: `skill` è il nome della skill che produce il prerequisito (per un ruolo o una categoria dichiarati, `ai-act-operator-roles` o `ai-act-risk-classifier`), oppure `null` se è un fatto; `status` dal vocabolario; `note` obbligatoria (non segnaposto) se il prerequisito è un esito di skill non presente nel piano e già noto, altrimenti facoltativa. Un fatto con stato bloccante (`skill` null) rende il passo non pronto: i dati non bloccanti non vi si elencano come `MANCANTE`; un indizio al posto di un dato bloccante è `DA_CONFERMARE` con nota |
| `waits_for` | elenco di id domanda; vuoto se `ready`, non vuoto se non pronto |
| `note` | facoltativo, ma obbligatoria se il passo è pronto e un passo o esito raccomandato prima non lo è: lo segnala (es. «Pronto; il ruolo dell'ente (S2) non è ancora noto») |
| `condition` | facoltativo: quando il passo si esegue solo secondo l'esito di un passo precedente (es. solo se la skill di classificazione indica un sistema ad alto rischio); la valutazione resta alla skill |

Gli esiti già in possesso dell'utente sono `DICHIARATO` (l'orchestratore non li verifica). Un fatto non fornito è `MANCANTE`; un fatto ambiguo è `DA_CONFERMARE`.

## Scheletro

```json
{
  "schema_version": 1,
  "request_summary": "…",
  "outcome": "PARZIALE",
  "outcome_reason": "…",
  "steps": [
    {
      "id": "S1", "order": 1, "skill": "ai-act-scope",
      "reason": "…", "ready": true,
      "prerequisites": [{"item": "…", "skill": null, "status": "DICHIARATO", "note": null}],
      "waits_for": []
    }
  ],
  "questions": [{"id": "Q1", "text": "…?"}],
  "not_covered": [],
  "referrals": [],
  "refusals": []
}
```

## Coerenza dell'esito

- `COMPLETO`: almeno un passo, tutti pronti, nessuna domanda, nessun tema non coperto o rinvio.
- `PARZIALE`: almeno un passo pronto e (almeno un passo non pronto, oppure temi non coperti o rinvii). Senza passi: ammesso se c'è almeno un tema non coperto, un rinvio o un rifiuto e non ci sono domande.
- `BLOCCATO_DA_DATI`: nessun passo pronto e almeno una domanda (massimo 3); con domande e senza passi vale anche per un piano di soli rinvii o rifiuti.

## Cosa il piano non contiene

Nessun campo di conclusione: né conformità, né certificazione, né parere legale, né classe di rischio, né esito sull'ambito. Quelle valutazioni spettano alle skill dedicate e, per le conclusioni giuridiche, a un professionista abilitato.
