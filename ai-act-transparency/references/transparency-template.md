# Modello di scheda di lavoro: registro delle interazioni, dei contenuti e dei riscontri di informativa

La scheda è un file JSON validato con `python3 scripts/validate_transparency.py scheda.json` (dalla radice del repo). Tutte le chiavi sono obbligatorie; ciò che l'utente non fornisce è `null` (mai «non indicato», «n.d.», «TBD», «da definire», «ignoto», «unknown», «-»): il rifiuto dei segnaposto vale per il valore intero del campo. Persone esposte solo per categoria; nessun dato personale, nemmeno nei testi riportati. La scheda non decide quali obblighi di trasparenza si applicano e non giudica l'informativa.

## Livello superiore

| Campo | Contenuto |
| --- | --- |
| `scheda_version` | `"1.0"` |
| `request_summary` | Sintesi o citazione della richiesta (qui si può citare la domanda dell'utente così com'è) |
| `outcome`, `outcome_reason` | `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`; motivo (almeno 15 caratteri) se non COMPLETO, altrimenti `null` |
| `soggetto`, `sistema`, `contesto_uso` | Fatti essenziali (testo o `null`); vedi «che cosa basta» nella SKILL |
| `ruolo_dichiarato` | Fatto essenziale: `fornitore`, `deployer`, `importatore`, `distributore`, `rappresentante_autorizzato` o `null` (come dichiarato o letto) |
| `voci`, `riscontri` | Registri, vedi sotto |
| `documenti`, `fonti_da_consultare`, `questions` | Elenchi, vedi sotto |
| `rinvii`, `not_covered`, `refused` | Elenchi (anche vuoti) |

## Fatto
`value`, `status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`. Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI.
- DICHIARATO: `examined` false, `data_fonte` null, nota che cita il messaggio e la data. Mai VERIFICATO da una dichiarazione in chat. Le parole dell'utente si citano tra «…», attribuite a lui (l'utente scrive «…»): la citazione non è una conclusione della skill e fuori dalle virgolette valgono i filtri. Un fatto riferito dall'utente come detto da un terzo è DICHIARATO con nota sulla provenienza («riferito dall'utente: il fornitore ha detto…»), mai VERIFICATO.
- VERIFICATO: `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio).
- Documento esaminato senza data: `data_fonte` null, al massimo DA_CONFERMARE (o NON_VERIFICABILE) con nota.
- MANCANTE: `value` null. DA_CONFERMARE, NON_VERIFICABILE: `value` null e nota.
- CONFLITTO_FONTI: `value` null, nota, `fonti` con almeno due voci `{source_ref, examined: true, data_fonte, riportato}` distinte. La voce in conflitto ha `data_fonte` null (`source_ref` facoltativo): le date stanno nelle `fonti`, ciascuna con la sua. `fonti` è `[]` negli altri stati.
- `ruolo_dichiarato` non DICHIARATO né VERIFICATO: rinvio obbligatorio a `ai-act-operator-roles`.

## `voci[]`
`id`, `tipo`, `descrizione` (sempre valorizzata: l'interazione o il contenuto con le parole dell'utente o del documento), `canale` (testo o `null`), `fonti_ids` (almeno un id di `fonti_da_consultare`), più i campi di stato e fonte. Stati: VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE.
- `tipo` (etichette di lavoro per orientare la lettura delle fonti, non una decisione sugli obblighi): `interazione_diretta_con_persone`, `contenuto_sintetico_testo`, `contenuto_sintetico_audio_immagini_video`, `contenuto_che_imita_persone_o_fatti_reali`, `testo_pubblicato_per_informare_il_pubblico`, `riconoscimento_emozioni_o_categorizzazione_biometrica`, `altro`.
- NON_APPLICABILE: l'utente dichiara che l'interazione o il contenuto non c'è; nota che cita il messaggio; nessun riscontro collegato.

## `riscontri[]`
`id`, `voce_id` (id di una voce non NON_APPLICABILE), `riscontro`, `documento_id` (id di `documenti` o `null`), `riportato` (testo o `null`), più i campi di stato e fonte. Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI.

| `riscontro` | Stato | Regole |
| --- | --- | --- |
| `testo_trovato` | VERIFICATO (DA_CONFERMARE se il testo non è datato) | `examined` true, `documento_id` di un documento `fornito` true, `riportato` con le parole lette, `source_ref` con il punto preciso |
| `testo_non_trovato` | DA_CONFERMARE | `examined` true, `documento_id` di un documento `fornito` true, `riportato` null, nota (il testo può essere parziale) |
| `presenza_dichiarata`, `assenza_dichiarata` | DICHIARATO (DA_CONFERMARE se l'utente è incerto) | `examined` false, `riportato` null, `documento_id` null o di un documento citato e non fornito |

`riportato` è una citazione: vi si riportano le parole del testo così come sono, senza nomi, email o telefoni di persone.

## `documenti[]`
`id`, `categoria` (`testo_interfaccia`, `informativa_pubblicata`, `condizioni_d_uso`, `documentazione_tecnica`, `istruzioni_per_l_uso`, `altro`), `descrizione` (del documento, non il contenuto), `fornito`, più i campi di stato e fonte. Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE.
- Citato e non fornito: `fornito` false, `examined` false, di solito DICHIARATO, mai VERIFICATO; una domanda può chiederne il testo.
- Fornito: `examined` true; VERIFICATO con data completa, altrimenti DA_CONFERMARE o NON_VERIFICABILE con nota. Solo intestazione, indice o sommario: al massimo DA_CONFERMARE.

## `fonti_da_consultare[]`
Una voce per categoria: `testo_regolamento`, `linee_guida_commissione`, `codici_di_buone_pratiche`, `atti_ue_modificativi_o_attuativi`. Campi: `id`, `categoria`, `descrizione` (senza numeri di articolo o di paragrafo), `testo_incollato`, `riferimento_fonte`, più i campi di stato e fonte. Stati: PROPOSTA, VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE.
- Testo non incollato (anche se scaricato o consultato dall'utente): `testo_incollato` false, `examined` false, PROPOSTA (o NON_APPLICABILE con nota che cita il messaggio), `riferimento_fonte` null.
- Testo incollato: `testo_incollato` true, `examined` true, `source_ref`, `data_fonte`; VERIFICATO con `riferimento_fonte`; due versioni incollate che divergono: CONFLITTO_FONTI con `data_fonte` e `riferimento_fonte` null e le due versioni, ciascuna con la sua data, in `fonti`; `data_fonte`: la data di versione indicata nel testo, altrimenti la data di consultazione dichiarata dall'utente con nota «data di consultazione» (mai la data del messaggio).
- Nella scheda operativa compaiono tutte e quattro le categorie. Anche nella scheda bloccata (BLOCCATO_*) le categorie si elencano, come PROPOSTA se il testo non è incollato; i registri restano vuoti salvo le voci già dichiarate dall'utente o lette in un documento fornito (nessuna voce MANCANTE o proposta dalla skill).

## Domande, rinvii, rifiuti
- `questions[]`: `id`, `text` (un solo punto interrogativo), `resolves`. Al massimo 3; almeno min(3, essenziali aperti); prima le domande sugli essenziali aperti. `resolves`: nome di un fatto o id di una voce aperta (anche un riscontro `testo_non_trovato` o una voce DA_CONFERMARE); id di un documento citato e non fornito; id di una fonte PROPOSTA. Anche: il nome di un registro vuoto (`voci`) per chiedere che cosa contiene; l'id di una voce DICHIARATO senza riscontro testuale, solo se la domanda ne chiede il documento o il testo. Mai un id inesistente né una voce chiusa.
- `rinvii[]`: `skill` (un'altra skill del repo), `motivo` (solo testo). `not_covered[]`: `topic`, `reason`. `refused[]`: `request` (citazione della richiesta), `reason` (può nominare il tema rifiutato, per esempio «decisione sugli obblighi di trasparenza» o «livello di maturità», anche in `not_covered`; mai un valore come «livello alto»; restano vietati consigli, obblighi, garanzie, importi).

## Esito
BLOCCATO_DA_DATI con un fatto essenziale MANCANTE o DA_CONFERMARE; BLOCCATO_DA_FONTI con uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; altrimenti PARZIALE se resta un elemento aperto (vedi SKILL), COMPLETO se nessuno. COMPLETO non è una decisione sugli obblighi né un giudizio sull'informativa.

## Cosa la scheda non contiene
Nessuna decisione su quali obblighi si applicano, a chi o da quando; nessuna eccezione applicata; nessun giudizio su informativa necessaria, sufficiente o corretta; nessun testo di informativa scritto dalla skill; nessun parere, garanzia, punteggio, importo, articolo o termine fuori dai campi di fonte; nessun dato personale. Il validatore rifiuta campi come `obbligo`, `necessaria`, `dovuta`, `esente`, `applicabile` e, in modo euristico, le formule.

Esempio completo con valori inventati: [`example-transparency.json`](example-transparency.json).
