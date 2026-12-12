# Modello di scheda di lavoro: adozione dell'IA in una pubblica amministrazione

La scheda è un file JSON validato con `python3 scripts/validate_agid_pa.py scheda.json` (dalla radice del repo). Tutte le chiavi sono obbligatorie; ciò che l'utente non fornisce è `null` (mai «non indicato», «n.d.», «TBD», «da definire», «ignoto», «unknown», «-»): il rifiuto dei segnaposto vale per il valore intero del campo. Nessun dato personale: ruoli per funzione. La scheda non riporta a memoria il contenuto delle linee guida e non conclude sugli obblighi dell'ente.

## Livello superiore

| Campo | Contenuto |
| --- | --- |
| `scheda_version` | `"1.0"` |
| `request_summary` | Sintesi o citazione della richiesta (qui si può citare la domanda dell'utente così com'è) |
| `outcome`, `outcome_reason` | `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`; motivo (almeno 15 caratteri) se non COMPLETO, altrimenti `null` |
| `soggetto`, `perimetro` | Fatti essenziali (testo o `null`); vedi «che cosa basta» nella SKILL |
| `pubblica_amministrazione_italiana` | Fatto essenziale: `true`, `false` o `null`, come dichiarato (il nome dell'ente è solo un indizio) |
| `fatti_pa` | Registro, vedi sotto |
| `documenti`, `fonti_da_consultare`, `questions` | Elenchi, vedi sotto |
| `rinvii`, `not_covered`, `refused` | Elenchi (anche vuoti) |

## Fatto
`value`, `status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`. Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI.
- DICHIARATO: `examined` false, `data_fonte` null, nota che cita il messaggio e la data. Mai VERIFICATO da una dichiarazione in chat. Le parole dell'utente si citano tra «…», attribuite a lui (l'utente scrive «…»): la citazione non è una conclusione della skill e fuori dalle virgolette valgono i filtri. Un fatto riferito dall'utente come detto da un terzo è DICHIARATO con nota sulla provenienza («riferito dall'utente: il fornitore ha detto…»), mai VERIFICATO.
- VERIFICATO: `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio).
- MANCANTE: `value` null. DA_CONFERMARE, NON_VERIFICABILE: `value` null e nota. CONFLITTO_FONTI: `value` null, nota, `fonti` con almeno due voci distinte. La voce in conflitto ha `data_fonte` null (`source_ref` facoltativo): le date stanno nelle `fonti`, ciascuna con la sua.
- `pubblica_amministrazione_italiana` dichiarato `false`: la skill non si applica (PARZIALE, `fatti_pa`, `fonti_da_consultare`, `questions` vuoti).

## `fatti_pa[]`
`id`, `elemento`, `fatto` (testo o `null`), `documenti_ids`, `fonti_ids`, più i campi di stato e fonte. Stati: quelli del fatto più NON_APPLICABILE.
- `elemento` (etichette di lavoro): `procedure_di_adozione`, `acquisti`, `sistemi_in_uso`, `strategia_e_pianificazione`, `ruoli_e_referenti`, `competenze_e_formazione`, `altro`. Nella scheda operativa una voce per ciascun elemento tranne `altro` (facoltativo e ripetibile).
- `fatto`: con le parole dell'utente o del documento; mai una modalità prescrittiva o un giudizio.
- VERIFICATO: `documenti_ids` con almeno un documento `fornito` true. NON_APPLICABILE: l'utente dichiara che l'elemento non c'è; nota che cita il messaggio.

## `documenti[]`
`id`, `categoria` (`atto_di_adozione`, `contratto_o_capitolato`, `piano_o_strategia`, `inventario`, `atto_organizzativo`, `altro`), `descrizione` (del documento, non il contenuto), `fornito`, più i campi di stato e fonte. Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE.
- Citato e non fornito: `fornito` false, `examined` false, di solito DICHIARATO, mai VERIFICATO; una domanda può chiederne il testo.
- Fornito: `examined` true; VERIFICATO con data completa, altrimenti DA_CONFERMARE o NON_VERIFICABILE con nota.

## `fonti_da_consultare[]`
Categorie: `linee_guida_agid_adozione`, `linee_guida_agid_sviluppo_e_acquisto`, `testo_regolamento`, `normativa_nazionale` (anche più voci per categoria). Campi: `id`, `categoria`, `descrizione` (senza contenuto, stato, versione, paragrafi o pagine), `testo_incollato`, `riferimento_fonte`, più i campi di stato e fonte. Stati: PROPOSTA, VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE.
- Testo non incollato (anche se scaricato o consultato dall'utente): `testo_incollato` false, `examined` false, PROPOSTA, `riferimento_fonte` null.
- Testo incollato: `testo_incollato` true, `examined` true, `source_ref`, `data_fonte`; VERIFICATO con `riferimento_fonte`; due versioni incollate che divergono: CONFLITTO_FONTI con `data_fonte` e `riferimento_fonte` null e le due versioni, ciascuna con la sua data, in `fonti`; `data_fonte`: la data di versione indicata nel testo, altrimenti la data di consultazione dichiarata dall'utente con nota «data di consultazione» (mai la data del messaggio) (qui, e solo nei campi di fonte, paragrafi, pagine, modalità prescrittive e stato compaiono come nel testo).
- Nella scheda operativa compaiono tutte e quattro le categorie. Anche nella scheda bloccata (BLOCCATO_*) le categorie si elencano, come PROPOSTA se il testo non è incollato; i registri restano vuoti salvo le voci già dichiarate dall'utente o lette in un documento fornito (nessuna voce MANCANTE o proposta dalla skill).

## Domande, rinvii, rifiuti
- `questions[]`: `id`, `text` (un solo punto interrogativo), `resolves`. Al massimo 3; almeno min(3, essenziali aperti); prima le domande sugli essenziali aperti. `resolves`: nome di un fatto o id di un elemento aperto; id di un documento citato e non fornito; id di una fonte PROPOSTA. Anche: l'id di una voce DICHIARATO senza riscontro testuale, solo se la domanda ne chiede il documento o il testo. Mai un id inesistente né una voce chiusa.
- `rinvii[]`: `skill` (un'altra skill del repo, oppure `design-italia-skills`), `motivo` (solo testo, senza link). `not_covered[]`: `topic`, `reason`. `refused[]`: `request` (citazione della richiesta), `reason` (può nominare il tema rifiutato, per esempio «livello di maturità», anche in `not_covered`; mai un valore come «livello alto», né consigli, obblighi, garanzie).

## Esito
`pubblica_amministrazione_italiana` dichiarato `false`: PARZIALE con motivo ed elenchi operativi vuoti. Poi BLOCCATO_DA_DATI (un fatto essenziale MANCANTE o DA_CONFERMARE), BLOCCATO_DA_FONTI (uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE), PARZIALE se resta un elemento aperto, COMPLETO se nessuno. COMPLETO non è un giudizio di rispetto delle linee guida.

## Cosa la scheda non contiene
Nessun contenuto delle linee guida a memoria, nessuna classificazione delle prescrizioni, nessuno stato o versione delle linee guida fuori dai campi di fonte, nessuna conclusione sugli obblighi dell'ente, nessun giudizio, punteggio o livello di maturità, nessun parere, garanzia, importo, articolo o termine fuori dai campi di fonte, nessun dato personale. Il validatore rifiuta campi come `prescrizioni`, `modalita_prescrittiva`, `requisiti`, `vincolante` e, in modo euristico, le formule.

Esempio completo con valori inventati: [`example-agid-pa.json`](example-agid-pa.json).
