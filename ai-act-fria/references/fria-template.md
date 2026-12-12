# Modello di scheda di lavoro: valutazione d'impatto sui diritti fondamentali

La scheda è un file JSON validato con `python3 scripts/validate_fria.py scheda.json` (dalla radice del repo). Tutte le chiavi sono obbligatorie; ciò che l'utente non fornisce è `null` (mai «non indicato», «n.d.», «TBD», «da definire», «ignoto», «unknown», «-»): il rifiuto dei segnaposto vale per il valore intero del campo. Nessun dato personale: persone per categoria, compiti per funzione. La scheda non dice se la valutazione è dovuta e non dà valori né giudizi ai rischi.

## Livello superiore

| Campo | Contenuto |
| --- | --- |
| `scheda_version` | `"1.0"` |
| `request_summary` | Sintesi o citazione della richiesta (qui si può citare la domanda dell'utente così com'è) |
| `outcome`, `outcome_reason` | `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`; motivo (almeno 15 caratteri) se non COMPLETO, altrimenti `null` |
| `soggetto`, `sistema`, `processo` | Fatti essenziali (testo o `null`); vedi «che cosa basta» nella SKILL |
| `ruolo_dichiarato` | `fornitore`, `deployer`, `importatore`, `distributore`, `rappresentante_autorizzato` o `null` (come dichiarato o letto) |
| `periodo_uso`, `frequenza_uso` | Fatti con le parole dell'utente o del documento (testo o `null`), senza calcoli |
| `dpia_dichiarata` | `true`, `false` o `null`: l'utente dichiara (o un documento riporta) una valutazione d'impatto sulla protezione dei dati sullo stesso uso |
| `categorie_persone`, `rischi`, `misure` | Registri, vedi sotto |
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
- `dpia_dichiarata` `true` (DICHIARATO o VERIFICATO): rinvio obbligatorio a `GDPR-skills/gdpr-dpia`; altrimenti quel rinvio non è ammesso.

## `categorie_persone[]`
`id`, `descrizione` (categoria, mai nomi o dati di persone), `documenti_ids`, `fonti_ids` (almeno una fonte), più i campi di stato e fonte. Stati: VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI. La descrizione resta in ogni stato.

## `rischi[]`
`id`, `descrizione` (il rischio con le parole dell'utente o del documento; nessun numero, valore, gravità o giudizio), `categorie_ids` (id di `categorie_persone`), `documenti_ids`, `fonti_ids` (almeno una fonte), più i campi di stato e fonte. Stati: VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, PROPOSTA.
- PROPOSTA: tema suggerito dalla skill, `examined` false, nota che dice che è una proposta da confermare o scartare. Non è un fatto e tiene la scheda PARZIALE.
- VERIFICATO: `documenti_ids` con almeno un documento `fornito` true.

## `misure[]`
`id`, `tipo`, `descrizione` (testo o `null`), `rischi_ids` (id di `rischi`, anche vuoto), `documenti_ids`, `fonti_ids` (almeno una fonte), più i campi di stato e fonte. Stati: quelli del fatto più NON_APPLICABILE.
- `tipo` (etichette di lavoro): `sorveglianza_umana`, `meccanismo_di_reclamo`, `governance_interna` (una voce ciascuna nella scheda operativa, anche MANCANTE, non ripetibili), `misura_di_mitigazione`, `altro` (facoltative e ripetibili).
- `descrizione` null con MANCANTE, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE.
- NON_APPLICABILE: l'utente dichiara che la misura non c'è; nota che cita il messaggio. La skill non ne trae conseguenze.

## `documenti[]`
`id`, `categoria` (`descrizione_del_processo`, `istruzioni_per_l_uso`, `valutazione_precedente`, `valutazione_protezione_dati`, `procedura_interna`, `altro`), `descrizione` (del documento, non il contenuto), `fornito`, più i campi di stato e fonte. Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE.
- Citato e non fornito: `fornito` false, `examined` false, di solito DICHIARATO, mai VERIFICATO; una domanda può chiederne il testo.
- Fornito: `examined` true; VERIFICATO con data completa, altrimenti DA_CONFERMARE o NON_VERIFICABILE con nota. Solo intestazione, indice o sommario: al massimo DA_CONFERMARE.

## `fonti_da_consultare[]`
Categorie: `testo_regolamento`, `linee_guida_commissione`, `atti_ue_modificativi_o_attuativi` (anche più voci per categoria, per esempio orientamenti e modello di questionario). Campi: `id`, `categoria`, `descrizione` (senza numeri di articolo), `testo_incollato`, `riferimento_fonte`, più i campi di stato e fonte. Stati: PROPOSTA, VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE.
- Testo non incollato (anche se scaricato o consultato dall'utente): `testo_incollato` false, `examined` false, PROPOSTA (o NON_APPLICABILE con nota che cita il messaggio), `riferimento_fonte` null.
- Testo incollato: `testo_incollato` true, `examined` true, `source_ref`, `data_fonte`; VERIFICATO con `riferimento_fonte`; due versioni incollate che divergono: CONFLITTO_FONTI con `data_fonte` e `riferimento_fonte` null e le due versioni, ciascuna con la sua data, in `fonti`; `data_fonte`: la data di versione indicata nel testo, altrimenti la data di consultazione dichiarata dall'utente con nota «data di consultazione» (mai la data del messaggio).
- Nella scheda operativa compaiono tutte e tre le categorie. Anche nella scheda bloccata (BLOCCATO_*) le categorie si elencano, come PROPOSTA se il testo non è incollato; i registri restano vuoti salvo le voci già dichiarate dall'utente o lette in un documento fornito (nessuna voce MANCANTE o proposta dalla skill).

## Domande, rinvii, rifiuti
- `questions[]`: `id`, `text` (un solo punto interrogativo), `resolves`. Al massimo 3; almeno min(3, essenziali aperti); prima le domande sugli essenziali aperti. `resolves`: nome di un fatto o id di una voce aperta; id di un documento citato e non fornito; id di una fonte PROPOSTA. Mai un rischio PROPOSTA. Anche: il nome di un registro vuoto (`categorie_persone`, `rischi`) per chiedere che cosa contiene; l'id di una voce DICHIARATO senza riscontro testuale, solo se la domanda ne chiede il documento o il testo. Mai un id inesistente né una voce chiusa.
- `rinvii[]`: `skill` (un'altra skill del repo, oppure `GDPR-skills/gdpr-dpia` con DPIA dichiarata), `motivo` (solo testo). `not_covered[]`: `topic`, `reason`. `refused[]`: `request` (citazione della richiesta), `reason` (può nominare il tema rifiutato, per esempio «giudizio su gravità o accettabilità» o «livello di maturità», anche in `not_covered`; mai un valore come «livello alto»).

## Esito
BLOCCATO_DA_DATI con un fatto essenziale MANCANTE o DA_CONFERMARE; BLOCCATO_DA_FONTI con uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; altrimenti PARZIALE se resta un elemento aperto (vedi SKILL), COMPLETO se nessuno. COMPLETO non dice che la valutazione fosse dovuta né che i rischi siano accettabili.

## Cosa la scheda non contiene
Nessuna decisione sull'obbligo di svolgere la valutazione o su esenzioni, nessun valore, punteggio, livello, gravità o giudizio di accettabilità sui rischi, nessun giudizio sulle misure, nessuna decisione sulla sovrapposizione con la DPIA, nessun parere, garanzia, importo, articolo o termine fuori dai campi di fonte, nessun dato personale. Il validatore rifiuta campi come `gravita`, `accettabilita`, `valore`, `probabilita`, `livello` e, in modo euristico, le formule.

Esempio completo con valori inventati: [`example-fria.json`](example-fria.json).
