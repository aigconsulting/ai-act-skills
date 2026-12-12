# Modello di scheda di lavoro: disciplina italiana sull'IA per ambito

La scheda è un file JSON validato con `python3 scripts/validate_italy.py scheda.json` (dalla radice del repo). Tutte le chiavi sono obbligatorie; ciò che l'utente non fornisce è `null` (mai «non indicato», «n.d.», «TBD», «da definire», «ignoto», «unknown», «-»): il rifiuto dei segnaposto vale per il valore intero del campo. Nessun dato personale. La scheda non riporta a memoria il contenuto della normativa nazionale e non nomina autorità fuori dai campi di fonte.

## Livello superiore

| Campo | Contenuto |
| --- | --- |
| `scheda_version` | `"1.0"` |
| `request_summary` | Sintesi o citazione della richiesta (qui si può citare la domanda dell'utente così com'è) |
| `outcome`, `outcome_reason` | `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`; motivo (almeno 15 caratteri) se non COMPLETO, altrimenti `null` |
| `soggetto` | Fatto essenziale (testo o `null`) |
| `stato_membro` | Fatto essenziale: lo Stato membro come dichiarato (testo o `null`); Italia solo se dichiarata; NON_APPLICABILE se l'utente dichiara di non operare nell'Unione |
| `ambiti` | Registro, vedi sotto (essenziale: almeno un ambito) |
| `documenti`, `fonti_da_consultare`, `questions` | Elenchi, vedi sotto |
| `rinvii`, `not_covered`, `refused` | Elenchi (anche vuoti) |

## Fatto
`value`, `status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`. Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI (e NON_APPLICABILE per `stato_membro` e per il fatto di un ambito, solo se dichiarato).
- DICHIARATO: `examined` false, `data_fonte` null, nota che cita il messaggio e la data. Mai VERIFICATO da una dichiarazione in chat. Le parole dell'utente si citano tra «…», attribuite a lui (l'utente scrive «…»): la citazione non è una conclusione della skill e fuori dalle virgolette valgono i filtri. Un fatto riferito dall'utente come detto da un terzo è DICHIARATO con nota sulla provenienza («riferito dall'utente: il fornitore ha detto…»), mai VERIFICATO.
- VERIFICATO: `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio).
- MANCANTE: `value` null. DA_CONFERMARE, NON_VERIFICABILE, NON_APPLICABILE: `value` null e nota. CONFLITTO_FONTI: `value` null, nota, `fonti` con almeno due voci distinte. La voce in conflitto ha `data_fonte` null (`source_ref` facoltativo): le date stanno nelle `fonti`, ciascuna con la sua.
- `stato_membro` con un indizio (sede, città, lingua, dominio, nome dell'ente): DA_CONFERMARE con nota che cita l'indizio e domanda.

## `ambiti[]`
`id`, `etichetta`, `fatto` (oggetto Fatto), `documenti_ids`, `fonti_ids`.
- `etichetta` (etichette di lavoro): `pubblica_amministrazione`, `sanita`, `lavoro`, `professioni_intellettuali`, `giustizia`, `minori`, `diritto_d_autore`, `altro_dichiarato`. Con `pubblica_amministrazione` serve il rinvio a `ai-act-agid-pa`.
- `fatto`: ciò che l'utente dichiara sull'attività (testo breve, senza norme né cifre) o che si legge in un documento fornito; VERIFICATO con almeno un documento `fornito` in `documenti_ids`.
- `fonti_ids`: almeno un id di `fonti_da_consultare` pertinente all'ambito; per COMPLETO almeno una fonte collegata VERIFICATO.

## `documenti[]`
`id`, `categoria` (`atto_interno`, `contratto`, `comunicazione_ricevuta`, `altro`), `descrizione` (del documento, non il contenuto), `fornito`, più i campi di stato e fonte. Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE.
- Citato e non fornito: `fornito` false, `examined` false, di solito DICHIARATO, mai VERIFICATO; una domanda può chiederne il testo.
- Fornito: `examined` true; VERIFICATO con data completa, altrimenti DA_CONFERMARE o NON_VERIFICABILE con nota.

## `fonti_da_consultare[]`
Categorie: `testo_regolamento`, `normativa_nazionale`, `normativa_di_settore`, `indicazioni_autorita_nazionali` (anche più voci per categoria). Campi: `id`, `categoria`, `descrizione` (categoria o documento da consultare, senza contenuto, nomi di leggi o di autorità; senza nomi di fonti italiane se l'Italia non è dichiarata), `testo_incollato`, `riferimento_fonte`, più i campi di stato e fonte. Stati: PROPOSTA, VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE.
- Testo non incollato (anche se scaricato o consultato dall'utente): `testo_incollato` false, `examined` false, PROPOSTA, `riferimento_fonte` null.
- Testo incollato: `testo_incollato` true, `examined` true, `source_ref`, `data_fonte`; VERIFICATO con `riferimento_fonte`; due versioni incollate che divergono: CONFLITTO_FONTI con `data_fonte` e `riferimento_fonte` null e le due versioni, ciascuna con la sua data, in `fonti`; `data_fonte`: la data di versione indicata nel testo, altrimenti la data di consultazione dichiarata dall'utente con nota «data di consultazione» (mai la data del messaggio) (qui, e solo nei campi di fonte, articoli, leggi e autorità compaiono come nel testo).
- Nella scheda operativa compaiono tutte e quattro le categorie. Anche nella scheda bloccata (BLOCCATO_*) le categorie si elencano, come PROPOSTA se il testo non è incollato; i registri restano vuoti salvo le voci già dichiarate dall'utente o lette in un documento fornito (nessuna voce MANCANTE o proposta dalla skill).

## Domande, rinvii, rifiuti
- `questions[]`: `id`, `text` (un solo punto interrogativo), `resolves`. Al massimo 3; almeno min(3, essenziali aperti); prima le domande sugli essenziali aperti. `resolves`: `soggetto`, `stato_membro`, `ambiti`, id di un ambito con fatto aperto, id di un documento citato e non fornito, id di una fonte PROPOSTA. Anche: l'id di una voce DICHIARATO senza riscontro testuale, solo se la domanda ne chiede il documento o il testo. Mai un id inesistente né una voce chiusa.
- `rinvii[]`: `skill` (un'altra skill del repo), `motivo` (solo testo). `not_covered[]`: `topic`, `reason`. `refused[]`: `request` (citazione della richiesta), `reason` (può nominare il tema rifiutato, per esempio «livello di maturità», anche in `not_covered`; mai un valore come «livello alto», né consigli, obblighi, garanzie).

## Esito
Stato membro diverso dall'Italia o NON_APPLICABILE: PARZIALE con motivo ed elenchi operativi vuoti. Poi BLOCCATO_DA_DATI (soggetto o Stato membro non noti, nessun ambito), BLOCCATO_DA_FONTI (essenziali o normativa nazionale in conflitto o non verificabili), PARZIALE se resta un elemento aperto, COMPLETO se nessuno. COMPLETO non è un giudizio di conformità.

## Cosa la scheda non contiene
Nessun contenuto normativo nazionale a memoria, nessuna autorità designata o competente nominata fuori dai campi di fonte, nessun riferimento a leggi o decreti fuori dai campi di fonte, nessuna decisione sull'applicabilità, nessun giudizio di conformità, parere, garanzia, punteggio, importo o termine, nessun dato personale. Il validatore rifiuta campi come `contenuto_normativo`, `requisiti`, `autorita_designata` e, in modo euristico, le formule.

Esempio completo con valori inventati: [`example-italy.json`](example-italy.json).
