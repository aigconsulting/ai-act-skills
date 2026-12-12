# Modello di scheda di lavoro: ambito

La scheda è un file JSON validato con `python3 scripts/validate_scope.py scheda.json` (dalla radice del repo). Tutte le chiavi sono obbligatorie; ciò che l'utente non fornisce è `null` (mai «non indicato», «n.d.», «TBD», «da definire», «ignoto», «unknown», «-», né uno 0 inventato): il rifiuto dei segnaposto vale per il valore intero del campo. Nessun dato personale di persone fisiche. La scheda non conclude sull'ambito, sulla definizione di sistema di IA né sulle esclusioni.

## Livello superiore

| Campo | Contenuto |
| --- | --- |
| `scheda_version` | `"1.0"` |
| `request_summary` | Sintesi o citazione della richiesta (qui si può citare la domanda dell'utente così com'è) |
| `outcome`, `outcome_reason` | `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`; motivo (almeno 15 caratteri) se non COMPLETO, altrimenti `null` |
| `soggetto`, `sistema`, `mercato` | Fatti essenziali (testo o `null`); vedi «che cosa basta» nella SKILL |
| `finalita`, `stabilimento` | Fatti non essenziali (testo o `null`) |
| `elementi_ambito` | Una voce per tema, vedi sotto |
| `documenti`, `fonti_da_consultare`, `questions` | Elenchi, vedi sotto |
| `rinvii`, `not_covered`, `refused` | Elenchi (anche vuoti) |

## Fatto
`value`, `status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`. Stati ammessi: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI.
- DICHIARATO: `value` con le parole dell'utente, `examined` false, `data_fonte` null, nota che cita il messaggio e la data. Le parole dell'utente si citano tra «…», attribuite a lui (l'utente scrive «…»): la citazione non è una conclusione della skill e fuori dalle virgolette valgono i filtri. Un fatto riferito dall'utente come detto da un terzo è DICHIARATO con nota sulla provenienza («riferito dall'utente: il fornitore ha detto…»), mai VERIFICATO.
- VERIFICATO: `examined` true, `source_ref` e `data_fonte` completa (data del documento, non del messaggio). Mai su una dichiarazione in chat.
- Documento esaminato senza data: `examined` true, `source_ref`, `data_fonte` null, stato DA_CONFERMARE (o NON_VERIFICABILE) con nota che lo dice.
- MANCANTE: `value` null. DA_CONFERMARE, NON_VERIFICABILE: `value` null e nota con il motivo.
- CONFLITTO_FONTI: `value` null, nota, `fonti` con almeno due voci `{source_ref, examined: true, data_fonte, riportato}` distinte; la scheda non sceglie. La voce in conflitto ha `data_fonte` null (`source_ref` facoltativo): le date stanno nelle `fonti`, ciascuna con la sua.
- `fonti` è `[]` per ogni stato diverso da CONFLITTO_FONTI.

## `elementi_ambito[]`
`id`, `categoria`, `fatto` (testo o `null`), più i campi del fatto (`status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`). Stati ammessi: quelli del fatto più NON_APPLICABILE.
- `categoria` (etichette di lavoro, non l'elenco normativo): `funzionamento_dichiarato`, `immissione_o_messa_in_servizio`, `uso_nell_unione`, `output_usato_nell_unione`, `difesa_o_sicurezza_nazionale`, `ricerca_e_sviluppo`, `uso_personale_non_professionale`, `licenza_libera`, `autorita_paesi_terzi_o_organizzazioni_internazionali`, `altro`.
- Nella scheda operativa (esito non BLOCCATO_*) c'è una voce per ciascun tema tranne `altro` (facoltativo, anche più voci); un tema non si ripete.
- NON_APPLICABILE: assenza dichiarata esplicitamente dall'utente, `fatto` null, nota che cita il messaggio. Mai dedotta.

## `documenti[]`
`id`, `categoria` (`descrizione_tecnica`, `documentazione_commerciale`, `contratto`, `istruzioni_per_l_uso`, `altro`), `descrizione` (del documento, non il contenuto), `fornito` (true/false), più i campi di fonte (`status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`). Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE.
- Citato e non fornito (anche se «letto» o «ricevuto» dall'utente): `fornito` false, `examined` false, di solito DICHIARATO (DA_CONFERMARE se l'utente non è sicuro che esista), mai VERIFICATO. Una domanda può chiederne il testo (`resolves` = id del documento, se DICHIARATO o MANCANTE).
- Fornito: `examined` true; VERIFICATO con `data_fonte` completa, oppure DA_CONFERMARE o NON_VERIFICABILE con nota (per esempio documento senza data).

## `fonti_da_consultare[]`
Una voce per categoria: `testo_regolamento`, `linee_guida_commissione`, `atti_ue_modificativi_o_attuativi`, `normativa_nazionale`. Campi: `id`, `categoria`, `descrizione` (senza numeri di articolo), `testo_incollato` (true/false), `riferimento_fonte`, più `status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`. Stati: PROPOSTA, VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE.
- Testo non incollato (anche se scaricato, consultato o letto dall'utente): `testo_incollato` false, `examined` false, PROPOSTA (o NON_APPLICABILE con nota che cita il messaggio), `riferimento_fonte` null.
- Testo incollato: `testo_incollato` true, `examined` true, `source_ref`, `data_fonte`; VERIFICATO con `riferimento_fonte`; due versioni incollate che divergono: CONFLITTO_FONTI con `data_fonte` e `riferimento_fonte` null e le due versioni, ciascuna con la sua data, in `fonti`; `data_fonte`: la data di versione indicata nel testo, altrimenti la data di consultazione dichiarata dall'utente con nota «data di consultazione» (mai la data del messaggio) (qui, e solo nei campi di fonte, i riferimenti compaiono come nel testo).
- Nella scheda operativa compaiono tutte e quattro le categorie. Anche nella scheda bloccata (BLOCCATO_*) le categorie si elencano, come PROPOSTA se il testo non è incollato; i registri restano vuoti salvo le voci già dichiarate dall'utente o lette in un documento fornito (nessuna voce MANCANTE o proposta dalla skill).

## Domande, rinvii, rifiuti
- `questions[]`: `id`, `text` (un solo punto interrogativo), `resolves`. Al massimo 3; almeno min(3, essenziali aperti); prima le domande sui dati essenziali aperti. `resolves`: nome di un fatto o id di una voce MANCANTE, DA_CONFERMARE, NON_VERIFICABILE o CONFLITTO_FONTI; id di un documento citato e non fornito; id di una fonte PROPOSTA. Mai una voce nota. Anche: l'id di una voce DICHIARATO senza riscontro testuale, solo se la domanda ne chiede il documento o il testo. Mai un id inesistente né una voce chiusa.
- `rinvii[]`: `skill` (un'altra skill del repo), `motivo` (solo testo, niente link o percorsi).
- `not_covered[]`: `topic`, `reason`. `refused[]`: `request` (citazione della richiesta), `reason` (può nominare il tema rifiutato, per esempio «giudizio su una pratica vietata» o «livello di maturità», anche in `not_covered`; mai un valore come «livello alto»; restano vietati consigli, obblighi, garanzie, importi).

## Esito
Regole della sezione «Stati e esiti» della SKILL: BLOCCATO_DA_DATI con `soggetto`, `sistema` o `mercato` MANCANTE o DA_CONFERMARE; BLOCCATO_DA_FONTI con uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; altrimenti PARZIALE se resta un elemento aperto, COMPLETO se nessuno. COMPLETO non è una conclusione sull'ambito.

## Cosa la scheda non contiene
Nessuna conclusione su ambito, definizione o esclusioni; nessun parere, garanzia, punteggio, importo; nessun articolo, allegato, termine o data di applicazione fuori dai campi di fonte; nessun dato personale. Il validatore rifiuta i campi con nomi di conclusione (per esempio `in_ambito`, `esclusione_applicabile`, `qualificazione`) e, in modo euristico, le formule.

Esempio completo con valori inventati: [`example-scope.json`](example-scope.json).
