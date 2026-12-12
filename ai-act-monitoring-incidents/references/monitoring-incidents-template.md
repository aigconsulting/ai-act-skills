# Modello di scheda di lavoro: monitoraggio successivo e registro degli eventi

La scheda è un file JSON validato con `python3 scripts/validate_monitoring_incidents.py scheda.json` (dalla radice del repo). Tutte le chiavi sono obbligatorie; ciò che l'utente non fornisce è `null` (mai «non indicato», «n.d.», «TBD», «da definire», «ignoto», «unknown», «-»): il rifiuto dei segnaposto vale per il valore intero del campo. Nessun dato personale. La scheda non qualifica gli eventi, non calcola termini e non contiene testi di notifiche.

## Livello superiore

| Campo | Contenuto |
| --- | --- |
| `scheda_version` | `"1.0"` |
| `request_summary` | Sintesi o citazione della richiesta (qui si può citare la domanda dell'utente così com'è) |
| `outcome`, `outcome_reason` | `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`; motivo (almeno 15 caratteri) se non COMPLETO, altrimenti `null` |
| `soggetto`, `sistema` | Fatti essenziali (testo o `null`); vedi «che cosa basta» nella SKILL |
| `ruolo_dichiarato` | Fatto essenziale: `fornitore`, `deployer`, `importatore`, `distributore`, `rappresentante_autorizzato` o `null` (come dichiarato o letto) |
| `elementi_monitoraggio`, `eventi` | Registri, vedi sotto |
| `documenti`, `fonti_da_consultare`, `questions` | Elenchi, vedi sotto |
| `rinvii`, `not_covered`, `refused` | Elenchi (anche vuoti) |

## Fatto
`value`, `status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`. Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI.
- DICHIARATO: `examined` false, `data_fonte` null, nota che cita il messaggio e la data. Mai VERIFICATO da una dichiarazione in chat. Le parole dell'utente si citano tra «…», attribuite a lui (l'utente scrive «…»): la citazione non è una conclusione della skill e fuori dalle virgolette valgono i filtri. Un fatto riferito dall'utente come detto da un terzo è DICHIARATO con nota sulla provenienza («riferito dall'utente: il fornitore ha detto…»), mai VERIFICATO.
- VERIFICATO: `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio).
- MANCANTE: `value` null. DA_CONFERMARE, NON_VERIFICABILE: `value` null e nota. CONFLITTO_FONTI: `value` null, nota, `fonti` con almeno due voci `{source_ref, examined: true, data_fonte, riportato}` distinte. La voce in conflitto ha `data_fonte` null (`source_ref` facoltativo): le date stanno nelle `fonti`, ciascuna con la sua.
- `ruolo_dichiarato` non DICHIARATO né VERIFICATO: rinvio obbligatorio a `ai-act-operator-roles`.

## `elementi_monitoraggio[]`
`id`, `elemento`, `fatto` (testo o `null`), `documenti_ids`, `fonti_ids`, più i campi di stato e fonte. Stati: quelli del fatto più NON_APPLICABILE.
- `elemento` (etichette di lavoro): `piano_di_monitoraggio`, `raccolta_dati_d_uso`, `registri_automatici`, `canale_di_segnalazione`, `procedura_per_gli_incidenti`, `altro`. Nella scheda operativa (esito non BLOCCATO_*) una voce per ciascun elemento tranne `altro` (facoltativo e ripetibile).
- VERIFICATO: `documenti_ids` con almeno un documento `fornito` true. NON_APPLICABILE: l'utente dichiara che l'elemento non c'è; nota che cita il messaggio.

## `eventi[]`
`id`, `tipo`, `descrizione`, `data_ora`, `quando_dichiarato`, `documenti_ids`, `fonti_ids`, più i campi di stato e fonte. Stati: VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI.
- `tipo` (etichette di lavoro): `rilevamento`, `segnalazione_ricevuta`, `esito_del_monitoraggio`, `analisi_interna`, `misura_correttiva`, `comunicazione_dichiarata`, `ripristino`, `altro`. Non è una qualificazione dell'evento.
- `descrizione`: che cosa è accaduto, con le parole dell'utente o del documento; mai «incidente grave», «gravità» o simili.
- `data_ora`: `null`, AAAA, AAAA-MM, AAAA-MM-GG o AAAA-MM-GGTHH:MM. Le date presenti sono in ordine non decrescente.
- `quando_dichiarato`: le parole dell'utente per un momento relativo o incerto, oppure `null`; mai per un evento VERIFICATO.
- VERIFICATO: `data_ora` almeno al giorno, letta nel documento; `documenti_ids` con almeno un documento `fornito` true. NON_VERIFICABILE, CONFLITTO_FONTI: `data_ora` e `quando_dichiarato` null.
- `comunicazione_dichiarata`: una comunicazione che l'utente dichiara di aver fatto, con le sue parole; la skill non la redige né la invia.

## `documenti[]`
`id`, `categoria` (`piano_di_monitoraggio`, `registro_degli_eventi`, `rapporto_interno`, `comunicazione`, `istruzioni_per_l_uso`, `altro`), `descrizione` (del documento, non il contenuto), `fornito`, più i campi di stato e fonte. Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE.
- Citato e non fornito: `fornito` false, `examined` false, di solito DICHIARATO, mai VERIFICATO; una domanda può chiederne il testo.
- Fornito: `examined` true; VERIFICATO con data completa, altrimenti DA_CONFERMARE o NON_VERIFICABILE con nota.

## `fonti_da_consultare[]`
Una voce (o più) per categoria: `testo_regolamento`, `linee_guida_commissione`, `atti_ue_modificativi_o_attuativi`, `normativa_armonizzazione_ue`. Campi: `id`, `categoria`, `descrizione` (senza articoli, termini o criteri), `testo_incollato`, `riferimento_fonte`, più i campi di stato e fonte. Stati: PROPOSTA, VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE.
- Testo non incollato (anche se scaricato o consultato dall'utente): `testo_incollato` false, `examined` false, PROPOSTA (o NON_APPLICABILE con nota che cita il messaggio), `riferimento_fonte` null.
- Testo incollato: `testo_incollato` true, `examined` true, `source_ref`, `data_fonte`; VERIFICATO con `riferimento_fonte`; due versioni incollate che divergono: CONFLITTO_FONTI con `data_fonte` e `riferimento_fonte` null e le due versioni, ciascuna con la sua data, in `fonti`; `data_fonte`: la data di versione indicata nel testo, altrimenti la data di consultazione dichiarata dall'utente con nota «data di consultazione» (mai la data del messaggio) (qui, e solo nei campi di fonte, termini e criteri compaiono come nel testo).
- Nella scheda operativa compaiono tutte e quattro le categorie. Anche nella scheda bloccata (BLOCCATO_*) le categorie si elencano, come PROPOSTA se il testo non è incollato; i registri restano vuoti salvo le voci già dichiarate dall'utente o lette in un documento fornito (nessuna voce MANCANTE o proposta dalla skill).

## Domande, rinvii, rifiuti
- `questions[]`: `id`, `text` (un solo punto interrogativo), `resolves`. Al massimo 3; almeno min(3, essenziali aperti); prima le domande sugli essenziali aperti. `resolves`: nome di un fatto o id di un elemento o evento aperto; id di un documento citato e non fornito; id di una fonte PROPOSTA. Anche: il nome di un registro vuoto (`eventi`) per chiedere che cosa contiene; l'id di una voce DICHIARATO senza riscontro testuale, solo se la domanda ne chiede il documento o il testo. Mai un id inesistente né una voce chiusa.
- `rinvii[]`: `skill` (un'altra skill del repo), `motivo` (solo testo). `not_covered[]`: `topic`, `reason`. `refused[]`: `request` (citazione della richiesta), `reason` (può nominare il tema rifiutato, per esempio «qualificazione di incidente grave» o «livello di maturità», anche in `not_covered`; mai un valore come «livello alto»).

## Esito
BLOCCATO_DA_DATI con un fatto essenziale MANCANTE o DA_CONFERMARE; BLOCCATO_DA_FONTI con uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; altrimenti PARZIALE se resta un elemento aperto (vedi SKILL), COMPLETO se nessuno. COMPLETO non è una qualificazione degli eventi.

## Cosa la scheda non contiene
Nessuna qualificazione di incidente grave, nessun termine o scadenza calcolati, nessuna decisione sull'obbligo di comunicare, nessun testo di notifica o comunicazione redatto dalla skill, nessun giudizio sul monitoraggio, nessun parere, garanzia, punteggio, importo, articolo o termine fuori dai campi di fonte, nessun dato personale. Il validatore rifiuta campi come `incidente_grave`, `gravita`, `bozza_notifica`, `termine_notifica`, `scadenza` e, in modo euristico, le formule.

Esempio completo con valori inventati: [`example-monitoring-incidents.json`](example-monitoring-incidents.json).
