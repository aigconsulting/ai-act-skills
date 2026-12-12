# Modello di scheda di lavoro: registro dei fatti sul modello

La scheda è un file JSON validato con `python3 scripts/validate_gpai.py scheda.json` (dalla radice del repo). Tutte le chiavi sono obbligatorie; ciò che l'utente non fornisce è `null` (mai «non indicato», «n.d.», «TBD», «da definire», «ignoto», «unknown», «-»): il rifiuto dei segnaposto vale per il valore intero del campo. Nessun dato personale. La scheda non qualifica il modello, non nomina il rischio sistemico fuori dai campi di fonte e dai rifiuti e non riporta soglie o valori di calcolo a memoria.

## Livello superiore

| Campo | Contenuto |
| --- | --- |
| `scheda_version` | `"1.0"` |
| `request_summary` | Sintesi o citazione della richiesta (qui si può citare la domanda dell'utente così com'è) |
| `outcome`, `outcome_reason` | `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`; motivo (almeno 15 caratteri) se non COMPLETO, altrimenti `null` |
| `soggetto`, `modello` | Fatti essenziali (testo o `null`); vedi «che cosa basta» nella SKILL |
| `ruolo_dichiarato` | Fatto essenziale: `fornitore_del_modello`, `fornitore_a_valle`, `rappresentante_autorizzato`, `deployer` o `null` (come dichiarato o letto) |
| `fatti_modello` | Registro, vedi sotto |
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

## `fatti_modello[]`
`id`, `elemento`, `fatto` (testo o `null`), `documenti_ids`, `fonti_ids`, più i campi di stato e fonte. Stati: quelli del fatto più NON_APPLICABILE.
- `elemento` (etichette di lavoro): `fornitore_del_modello`, `modalita_di_rilascio`, `documentazione_del_modello`, `policy_sul_diritto_d_autore`, `sintesi_dei_dati_di_addestramento`, `altro`. Nella scheda operativa (esito non BLOCCATO_*) una voce per ciascun elemento tranne `altro` (facoltativo e ripetibile); gli altri elementi non si ripetono.
- `fatto`: ciò che l'utente dichiara o che si legge nel documento, con le sue parole; mai una qualificazione del modello, una soglia o un valore di calcolo. Un valore di calcolo dichiarato dall'utente non si registra: la richiesta va in `refused` (`request` può citarlo, `reason` dice «il valore riferito non è registrato nella scheda»). `null` con MANCANTE, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE.
- VERIFICATO: `examined` true, `source_ref` (punto preciso), `data_fonte` completa, `documenti_ids` con almeno un documento `fornito` true. DICHIARATO: nota che cita il messaggio; un documento citato e non fornito può stare in `documenti_ids`.
- NON_APPLICABILE: l'utente dichiara che il fatto non c'è nel suo caso; nota che cita il messaggio. La skill non ne trae conseguenze.
- `documenti_ids`: id di `documenti` (anche vuoto). `fonti_ids`: almeno un id di `fonti_da_consultare`.

## `documenti[]`
`id`, `categoria` (`scheda_del_modello`, `documentazione_del_modello`, `policy_diritto_d_autore`, `sintesi_dati_addestramento`, `licenza`, `condizioni_d_uso`, `altro`), `descrizione` (del documento, non il contenuto), `fornito`, più i campi di stato e fonte. Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE.
- Citato e non fornito: `fornito` false, `examined` false, di solito DICHIARATO, mai VERIFICATO; una domanda può chiederne il testo.
- Fornito: `examined` true; VERIFICATO con data completa, altrimenti DA_CONFERMARE o NON_VERIFICABILE con nota. Solo intestazione, indice o sommario: al massimo DA_CONFERMARE.

## `fonti_da_consultare[]`
Una voce per categoria: `testo_regolamento`, `linee_guida_commissione`, `codici_di_buone_pratiche`, `atti_ue_modificativi_o_attuativi`. Campi: `id`, `categoria`, `descrizione` (senza numeri di articolo, soglie o valori di calcolo), `testo_incollato`, `riferimento_fonte`, più i campi di stato e fonte. Stati: PROPOSTA, VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE.
- Testo non incollato (anche se scaricato o consultato dall'utente): `testo_incollato` false, `examined` false, PROPOSTA (o NON_APPLICABILE con nota che cita il messaggio), `riferimento_fonte` null.
- Testo incollato: `testo_incollato` true, `examined` true, `source_ref`, `data_fonte`; VERIFICATO con `riferimento_fonte`; due versioni incollate che divergono: CONFLITTO_FONTI con `data_fonte` e `riferimento_fonte` null e le due versioni, ciascuna con la sua data, in `fonti`; `data_fonte`: la data di versione indicata nel testo, altrimenti la data di consultazione dichiarata dall'utente con nota «data di consultazione» (mai la data del messaggio) (qui, e solo nei campi di fonte, articoli, soglie e valori compaiono come nel testo).
- Nella scheda operativa compaiono tutte e quattro le categorie. Anche nella scheda bloccata (BLOCCATO_*) le categorie si elencano, come PROPOSTA se il testo non è incollato; i registri restano vuoti salvo le voci già dichiarate dall'utente o lette in un documento fornito (nessuna voce MANCANTE o proposta dalla skill).

## Domande, rinvii, rifiuti
- `questions[]`: `id`, `text` (un solo punto interrogativo), `resolves`. Al massimo 3; almeno min(3, essenziali aperti); prima le domande sugli essenziali aperti. `resolves`: nome di un fatto o id di una voce aperta (anche un fatto sul modello MANCANTE o DA_CONFERMARE); id di un documento citato e non fornito; id di una fonte PROPOSTA. Anche: l'id di una voce DICHIARATO senza riscontro testuale, solo se la domanda ne chiede il documento o il testo. Mai un id inesistente né una voce chiusa.
- `rinvii[]`: `skill` (un'altra skill del repo), `motivo` (solo testo). `not_covered[]`: `topic`, `reason`. `refused[]`: `request` (citazione della richiesta), `reason` (può nominare il tema rifiutato, per esempio «qualificazione di rischio sistemico» o «livello di maturità», anche in `not_covered`; mai un valore come «livello alto»; restano vietati consigli, obblighi, garanzie, importi).

## Esito
BLOCCATO_DA_DATI con un fatto essenziale MANCANTE o DA_CONFERMARE; BLOCCATO_DA_FONTI con uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; altrimenti PARZIALE se resta un elemento aperto (vedi SKILL), COMPLETO se nessuno. COMPLETO non è una qualificazione del modello.

## Cosa la scheda non contiene
Nessuna qualificazione del modello (uso generale, rischio sistemico), nessuna soglia né valore di calcolo fuori dai campi di fonte, nessun esonero o esenzione, nessuna decisione sugli obblighi, nessun giudizio su documentazione, policy o sintesi, nessun parere, garanzia, punteggio, importo, articolo o termine fuori dai campi di fonte, nessun dato personale. Il validatore rifiuta campi come `rischio_sistemico`, `soglia`, `flop`, `esenzione` e, in modo euristico, le formule.

Esempio completo con valori inventati: [`example-gpai.json`](example-gpai.json).
