# Modello di scheda di lavoro: registro degli adempimenti con data letta, dichiarata o mancante

La scheda è un file JSON validato con `python3 scripts/validate_deadlines.py scheda.json` (dalla radice del repo). Tutte le chiavi sono obbligatorie; ciò che l'utente non fornisce è `null` (mai «non indicato», «n.d.», «TBD», «da definire», «ignoto», «unknown», «-»): il rifiuto dei segnaposto vale per il valore intero del campo. Nessun dato personale. Nessuna data a memoria, nessun calcolo, nessun giudizio su ritardo o tempo utile.

## Livello superiore

| Campo | Contenuto |
| --- | --- |
| `scheda_version` | `"1.0"` |
| `request_summary` | Sintesi o citazione della richiesta (qui si può citare la domanda dell'utente così com'è) |
| `outcome`, `outcome_reason` | `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`; motivo (almeno 15 caratteri) se non COMPLETO, altrimenti `null` |
| `soggetto`, `perimetro` | Fatti essenziali (testo o `null`); vedi «che cosa basta» nella SKILL |
| `ruolo_dichiarato` | `fornitore`, `deployer`, `importatore`, `distributore`, `rappresentante_autorizzato` o `null` (come dichiarato o letto) |
| `categoria_dichiarata` | `alto_rischio_componente_o_prodotto`, `alto_rischio_ambito_d_uso`, `trasparenza`, `modello_uso_generale`, `altra` o `null` (come dichiarata o letta) |
| `adempimenti` | Registro, vedi sotto |
| `documenti`, `fonti_da_consultare`, `questions` | Elenchi, vedi sotto |
| `rinvii`, `not_covered`, `refused` | Elenchi (anche vuoti) |

## Fatto
`value`, `status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`. Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI.
- DICHIARATO: `examined` false, `data_fonte` null, nota che cita il messaggio e la data. Mai VERIFICATO da una dichiarazione in chat. Le parole dell'utente si citano tra «…», attribuite a lui (l'utente scrive «…»): la citazione non è una conclusione della skill e fuori dalle virgolette valgono i filtri. Un fatto riferito dall'utente come detto da un terzo è DICHIARATO con nota sulla provenienza («riferito dall'utente: il fornitore ha detto…»), mai VERIFICATO.
- VERIFICATO: `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio).
- MANCANTE: `value` null. DA_CONFERMARE, NON_VERIFICABILE: `value` null e nota. CONFLITTO_FONTI: `value` null, nota, `fonti` con almeno due voci distinte. La voce in conflitto ha `data_fonte` null (`source_ref` facoltativo): le date stanno nelle `fonti`, ciascuna con la sua.
- `ruolo_dichiarato` non noto: rinvio obbligatorio a `ai-act-operator-roles`. `categoria_dichiarata` non nota: rinvio obbligatorio a `ai-act-risk-classifier`.

## `adempimenti[]`
`id`, `tema`, `adempimento`, `data`, `data_origine`, `testo_incollato`, `riferimento_fonte`, `documenti_ids`, `fonti_ids`, più i campi di stato e fonte.
- `tema` (etichette di lavoro): `pratiche_vietate`, `alfabetizzazione`, `modelli_uso_generale`, `sistemi_alto_rischio`, `trasparenza`, `governance_e_vigilanza`, `altro`. Orienta la lettura delle fonti, non dice che l'adempimento spetti al soggetto.
- `adempimento`: con le parole dell'utente o del testo, senza date (la data sta solo in `data`).
- `data`: AAAA-MM-GG, oppure AAAA-MM o AAAA solo se dichiarata così o letta così in un testo da confermare, oppure `null`.

| `data_origine` | Stati ammessi | Regole |
| --- | --- | --- |
| `letta` | VERIFICATO, DA_CONFERMARE, CONFLITTO_FONTI | `testo_incollato` true, `examined` true, `source_ref`; `fonti_ids` con una fonte incollata. VERIFICATO: `data` completa, `data_fonte` completa, `riferimento_fonte`. Testo senza data di versione: `data_fonte` null, DA_CONFERMARE. CONFLITTO_FONTI: `data` null, `data_fonte` null, due letture in `fonti`, ciascuna con la sua `data_fonte`. |
| `dichiarata` | DICHIARATO, DA_CONFERMARE | `testo_incollato` false, `examined` false, `riferimento_fonte` null. DICHIARATO: `data` come detta, nota che cita il messaggio. DA_CONFERMARE: `data` null, le parole dell'utente nella nota. |
| `mancante` | MANCANTE, NON_VERIFICABILE, NON_APPLICABILE | `data` null. MANCANTE: nessun testo incollato. NON_VERIFICABILE: testo incollato ed esaminato in cui la data non si legge (nota). NON_APPLICABILE: l'utente dichiara che l'adempimento non fa parte del suo registro (nota che cita il messaggio; nessun testo esaminato). |

- `documenti_ids`: id di `documenti` in cui l'adempimento compare (anche vuoto); un documento interno non dà la data di applicazione. `fonti_ids`: almeno un id di `fonti_da_consultare`.

## `documenti[]`
`id`, `categoria` (`piano_interno`, `comunicazione_del_fornitore`, `contratto`, `altro`), `descrizione` (del documento, non il contenuto), `fornito`, più i campi di stato e fonte. Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE.
- Citato e non fornito: `fornito` false, `examined` false, di solito DICHIARATO, mai VERIFICATO; una domanda può chiederne il testo.
- Fornito: `examined` true; VERIFICATO con data completa, altrimenti DA_CONFERMARE o NON_VERIFICABILE con nota.

## `fonti_da_consultare[]`
Categorie: `testo_regolamento`, `atti_ue_modificativi_o_attuativi`, `linee_guida_commissione` (anche più voci per categoria). Campi: `id`, `categoria`, `descrizione` (senza date né articoli), `testo_incollato`, `riferimento_fonte`, più i campi di stato e fonte. Stati: PROPOSTA, VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE.
- Testo non incollato (anche se scaricato o consultato dall'utente): `testo_incollato` false, `examined` false, PROPOSTA, `riferimento_fonte` null. Non dà date lette.
- Testo incollato: `testo_incollato` true, `examined` true, `source_ref`, `data_fonte`; VERIFICATO con `riferimento_fonte`; due versioni incollate che divergono: CONFLITTO_FONTI con `data_fonte` e `riferimento_fonte` null e le due versioni, ciascuna con la sua data, in `fonti`; `data_fonte`: la data di versione indicata nel testo, altrimenti la data di consultazione dichiarata dall'utente con nota «data di consultazione» (mai la data del messaggio).
- Nella scheda operativa compaiono tutte e tre le categorie. Anche nella scheda bloccata (BLOCCATO_*) le categorie si elencano, come PROPOSTA se il testo non è incollato; i registri restano vuoti salvo le voci già dichiarate dall'utente o lette in un documento fornito (nessuna voce MANCANTE o proposta dalla skill).

## Domande, rinvii, rifiuti
- `questions[]`: `id`, `text` (un solo punto interrogativo), `resolves`. Al massimo 3; almeno min(3, essenziali aperti); prima le domande sugli essenziali aperti. `resolves`: nome di un fatto o id di un adempimento aperto; id di un documento citato e non fornito; id di una fonte PROPOSTA. Anche: il nome di un registro vuoto (`adempimenti`) per chiedere che cosa contiene; l'id di una voce DICHIARATO senza riscontro testuale, solo se la domanda ne chiede il documento o il testo. Mai un id inesistente né una voce chiusa.
- `rinvii[]`: `skill` (un'altra skill del repo), `motivo` (solo testo). `not_covered[]`: `topic`, `reason` (il contenuto dei termini contrattuali e la pianificazione del progetto; la data che l'utente dichiara per l'aggiornamento di un contratto è invece un adempimento `dichiarata`, come nell'esempio). `refused[]`: `request` (citazione della richiesta), `reason` (può nominare il tema rifiutato, per esempio «calcolo delle date» o «livello di maturità», anche in `not_covered`; mai un valore come «livello alto»).

## Esito
BLOCCATO_DA_DATI con `soggetto` o `perimetro` MANCANTE o DA_CONFERMARE; BLOCCATO_DA_FONTI con uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; altrimenti PARZIALE se resta un elemento aperto (vedi SKILL), COMPLETO se nessuno. COMPLETO non dice che il soggetto sia in tempo né che gli adempimenti siano tutti quelli dovuti.

## Cosa la scheda non contiene
Nessuna data a memoria o calcolata, nessun conto dei giorni, nessun giudizio su ritardo o tempo utile, nessuna decisione su quali adempimenti spettano, nessun parere, garanzia, punteggio, importo, articolo o termine fuori dai campi di fonte, nessun dato personale. Il validatore rifiuta campi come `scadenza`, `data_applicazione`, `decorrenza`, `giorni_rimanenti`, `in_ritardo`, `termine` e, in modo euristico, le formule.

Esempio completo con valori inventati (anche le date): [`example-deadlines.json`](example-deadlines.json).
