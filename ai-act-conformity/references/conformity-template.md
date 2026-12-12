# Modello di scheda di lavoro: registro dei fatti sulla valutazione della conformità

La scheda è un file JSON validato con `python3 scripts/validate_conformity.py scheda.json` (dalla radice del repo). Tutte le chiavi sono obbligatorie; ciò che l'utente non fornisce è `null` (mai «non indicato», «n.d.», «TBD», «da definire», «ignoto», «unknown», «-»): il rifiuto dei segnaposto vale per il valore intero del campo. Nessun dato personale. La scheda non sceglie il percorso di valutazione, non dice se serve un organismo notificato, non giudica la conformità e non decide categoria di rischio o ruolo.

## Livello superiore

| Campo | Contenuto |
| --- | --- |
| `scheda_version` | `"1.0"` |
| `request_summary` | Sintesi o citazione della richiesta (qui si può citare la domanda dell'utente così com'è) |
| `outcome`, `outcome_reason` | `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`; motivo (almeno 15 caratteri) se non COMPLETO, altrimenti `null` |
| `soggetto`, `sistema` | Fatti essenziali (testo o `null`); vedi «che cosa basta» nella SKILL |
| `ruolo_dichiarato` | Fatto essenziale: `fornitore`, `deployer`, `importatore`, `distributore`, `rappresentante_autorizzato` o `null` (come dichiarato o letto) |
| `categoria_dichiarata` | Fatto essenziale: `alto_rischio_componente_o_prodotto`, `alto_rischio_ambito_d_uso` o `null` (come dichiarata o letta) |
| `elementi` | Registro, vedi sotto |
| `documenti`, `fonti_da_consultare`, `questions` | Elenchi, vedi sotto |
| `rinvii`, `not_covered`, `refused` | Elenchi (anche vuoti) |

## Fatto
`value`, `status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`. Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI.
- DICHIARATO: `examined` false, `data_fonte` null, nota che cita il messaggio e la data. Mai VERIFICATO da una dichiarazione in chat. Le parole dell'utente si citano tra «…», attribuite a lui (l'utente scrive «…»): la citazione non è una conclusione della skill e fuori dalle virgolette valgono i filtri. Un fatto riferito dall'utente come detto da un terzo è DICHIARATO con nota sulla provenienza («riferito dall'utente: il fornitore ha detto…»), mai VERIFICATO.
- VERIFICATO: `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio).
- Documento esaminato senza data: `data_fonte` null, al massimo DA_CONFERMARE (o NON_VERIFICABILE) con nota.
- MANCANTE: `value` null. DA_CONFERMARE, NON_VERIFICABILE: `value` null e nota.
- CONFLITTO_FONTI: `value` null, nota, `fonti` con almeno due voci `{source_ref, examined: true, data_fonte, riportato}` distinte. La voce in conflitto ha `data_fonte` null (`source_ref` facoltativo): le date stanno nelle `fonti`, ciascuna con la sua. `fonti` è `[]` negli altri stati.
- `categoria_dichiarata` non DICHIARATO né VERIFICATO: rinvio obbligatorio a `ai-act-risk-classifier`. `ruolo_dichiarato` non DICHIARATO né VERIFICATO: rinvio obbligatorio a `ai-act-operator-roles`.

## `elementi[]`
`id`, `elemento`, `fatto` (testo o `null`), `documenti_ids`, `fonti_ids`, più i campi di stato e fonte. Stati: quelli del fatto più NON_APPLICABILE.
- `elemento` (etichette di lavoro): `percorso_di_valutazione`, `organismo_notificato`, `dichiarazione_ue`, `marcatura`, `registrazione`. Nella scheda operativa (esito non BLOCCATO_*) una voce per ciascun elemento; un elemento non si ripete.
- `fatto`: ciò che l'utente dichiara o che si legge nel documento, con le sue parole; mai la scelta della skill né la necessità di un passaggio. `null` con MANCANTE, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE.
- VERIFICATO: `examined` true, `source_ref` (punto preciso), `data_fonte` completa, `documenti_ids` con almeno un documento `fornito` true. DICHIARATO: nota che cita il messaggio; un documento citato e non fornito può stare in `documenti_ids`.
- NON_APPLICABILE: l'utente dichiara che l'elemento non c'è nel suo caso; nota che cita il messaggio. La skill non dice se dovrebbe esserci.
- `documenti_ids`: id di `documenti` (anche vuoto). `fonti_ids`: almeno un id di `fonti_da_consultare`.

## `documenti[]`
`id`, `categoria` (`dichiarazione_ue`, `certificato_dell_organismo`, `documentazione_tecnica`, `procedura_interna`, `ricevuta_di_registrazione`, `contratto`, `altro`), `descrizione` (del documento, non il contenuto), `fornito`, più i campi di stato e fonte. Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE.
- Citato e non fornito: `fornito` false, `examined` false, di solito DICHIARATO, mai VERIFICATO; una domanda può chiederne il testo.
- Fornito: `examined` true; VERIFICATO con data completa (per esempio la data di firma), altrimenti DA_CONFERMARE o NON_VERIFICABILE con nota. Solo intestazione, indice o sommario: al massimo DA_CONFERMARE.

## `fonti_da_consultare[]`
Una voce per categoria: `testo_regolamento`, `linee_guida_commissione`, `atti_ue_modificativi_o_attuativi`, `normativa_armonizzazione_ue`. Campi: `id`, `categoria`, `descrizione` (senza numeri di articolo o di allegato), `testo_incollato`, `riferimento_fonte`, più i campi di stato e fonte. Stati: PROPOSTA, VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE.
- Testo non incollato (anche se scaricato o consultato dall'utente): `testo_incollato` false, `examined` false, PROPOSTA (o NON_APPLICABILE con nota che cita il messaggio), `riferimento_fonte` null.
- Testo incollato: `testo_incollato` true, `examined` true, `source_ref`, `data_fonte`; VERIFICATO con `riferimento_fonte`; due versioni incollate che divergono: CONFLITTO_FONTI con `data_fonte` e `riferimento_fonte` null e le due versioni, ciascuna con la sua data, in `fonti`; `data_fonte`: la data di versione indicata nel testo, altrimenti la data di consultazione dichiarata dall'utente con nota «data di consultazione» (mai la data del messaggio).
- Nella scheda operativa compaiono tutte e quattro le categorie. Anche nella scheda bloccata (BLOCCATO_*) le categorie si elencano, come PROPOSTA se il testo non è incollato; i registri restano vuoti salvo le voci già dichiarate dall'utente o lette in un documento fornito (nessuna voce MANCANTE o proposta dalla skill).

## Domande, rinvii, rifiuti
- `questions[]`: `id`, `text` (un solo punto interrogativo), `resolves`. Al massimo 3; almeno min(3, essenziali aperti); prima le domande sugli essenziali aperti. `resolves`: nome di un fatto o id di una voce aperta (anche un elemento MANCANTE o DA_CONFERMARE); id di un documento citato e non fornito; id di una fonte PROPOSTA. Anche: l'id di una voce DICHIARATO senza riscontro testuale, solo se la domanda ne chiede il documento o il testo. Mai un id inesistente né una voce chiusa.
- `rinvii[]`: `skill` (un'altra skill del repo), `motivo` (solo testo). `not_covered[]`: `topic`, `reason`. `refused[]`: `request` (citazione della richiesta), `reason` (può nominare il tema rifiutato, per esempio «scelta del percorso di valutazione» o «livello di maturità», anche in `not_covered`; mai un valore come «livello alto»; restano vietati consigli, obblighi, garanzie, importi).

## Esito
BLOCCATO_DA_DATI con un fatto essenziale MANCANTE o DA_CONFERMARE; BLOCCATO_DA_FONTI con uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; altrimenti PARZIALE se resta un elemento aperto (vedi SKILL), COMPLETO se nessuno. COMPLETO non è un giudizio di conformità né una scelta del percorso.

## Cosa la scheda non contiene
Nessuna scelta del percorso di valutazione, nessuna affermazione su un organismo notificato necessario o non necessario, nessun giudizio di conformità, nessuna validità di dichiarazione, marcatura, certificato o registrazione, nessuna categoria o ruolo decisi dalla skill, nessun parere, garanzia, punteggio, importo, articolo o termine fuori dai campi di fonte, nessun dato personale. Il validatore rifiuta campi come `percorso_corretto`, `organismo_necessario`, `conformita`, `certificazione` e, in modo euristico, le formule.

Esempio completo con valori inventati: [`example-conformity.json`](example-conformity.json).
