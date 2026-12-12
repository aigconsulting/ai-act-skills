# Modello di scheda di lavoro: registro delle funzionalità

La scheda è un file JSON validato con `python3 scripts/validate_prohibited_practices.py scheda.json` (dalla radice del repo). Tutte le chiavi sono obbligatorie; ciò che l'utente non fornisce è `null` (mai «non indicato», «n.d.», «TBD», «da definire», «ignoto», «unknown», «-»): il rifiuto dei segnaposto vale per il valore intero del campo. Persone interessate solo per categoria; nessun dato personale. La scheda non giudica se una pratica è vietata e non applica eccezioni.

## Livello superiore

| Campo | Contenuto |
| --- | --- |
| `scheda_version` | `"1.0"` |
| `request_summary` | Sintesi o citazione della richiesta (qui si può citare la domanda dell'utente così com'è) |
| `outcome`, `outcome_reason` | `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`; motivo (almeno 15 caratteri) se non COMPLETO, altrimenti `null` |
| `soggetto`, `sistema`, `finalita`, `contesto_uso` | Fatti essenziali (testo o `null`); vedi «che cosa basta» nella SKILL |
| `funzionalita` | Registro, vedi sotto |
| `documenti`, `fonti_da_consultare`, `questions` | Elenchi, vedi sotto |
| `rinvii`, `not_covered`, `refused` | Elenchi (anche vuoti) |

## Fatto
`value`, `status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`. Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI.
- DICHIARATO: `examined` false, `data_fonte` null, nota che cita il messaggio e la data. Mai VERIFICATO da una dichiarazione in chat. Le parole dell'utente si citano tra «…», attribuite a lui (l'utente scrive «…»): la citazione non è una conclusione della skill e fuori dalle virgolette valgono i filtri. Un fatto riferito dall'utente come detto da un terzo è DICHIARATO con nota sulla provenienza («riferito dall'utente: il fornitore ha detto…»), mai VERIFICATO.
- VERIFICATO: `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio).
- Documento esaminato senza data: `data_fonte` null, al massimo DA_CONFERMARE (o NON_VERIFICABILE) con nota.
- MANCANTE: `value` null. DA_CONFERMARE, NON_VERIFICABILE: `value` null e nota.
- CONFLITTO_FONTI: `value` null, nota, `fonti` con almeno due voci `{source_ref, examined: true, data_fonte, riportato}` distinte. La voce in conflitto ha `data_fonte` null (`source_ref` facoltativo): le date stanno nelle `fonti`, ciascuna con la sua. `fonti` è `[]` negli altri stati.

## `funzionalita[]`
`id`, `descrizione` (sempre valorizzata: la funzionalità con le parole dell'utente o del documento), `tipo`, `fonti_ids` (almeno un id di `fonti_da_consultare`), più `status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`. Stati: VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE.
- `tipo` (etichette di lavoro per orientare la lettura delle fonti, non un giudizio): `elaborazione_dati_biometrici`, `analisi_di_emozioni_o_stati_d_animo`, `valutazione_o_classificazione_di_persone`, `previsione_su_comportamenti_di_persone`, `influenza_su_scelte_o_comportamenti`, `raccolta_di_immagini_del_volto`, `identificazione_di_persone_a_distanza`, `altro`.
- DICHIARATO: nota che cita il messaggio. VERIFICATO: letta in un documento esaminato e datato.
- DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI: nota con il motivo (con due fonti in `fonti` per il conflitto).
- NON_APPLICABILE: l'utente dichiara che la funzionalità non c'è o è disattivata in modo permanente; nota che cita il messaggio.

## `documenti[]`
`id`, `categoria` (`scheda_prodotto`, `documentazione_tecnica`, `istruzioni_per_l_uso`, `contratto`, `altro`), `descrizione` (del documento, non il contenuto), `fornito`, più i campi di stato e fonte. Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE.
- Citato e non fornito: `fornito` false, `examined` false, di solito DICHIARATO, mai VERIFICATO; una domanda può chiederne il testo.
- Fornito: `examined` true; VERIFICATO con data completa, altrimenti DA_CONFERMARE o NON_VERIFICABILE con nota.

## `fonti_da_consultare[]`
Una voce per categoria: `testo_regolamento`, `linee_guida_commissione`, `atti_ue_modificativi_o_attuativi`, `normativa_nazionale`. Campi: `id`, `categoria`, `descrizione` (senza numeri di articolo o lettere), `testo_incollato`, `riferimento_fonte`, più i campi di stato e fonte. Stati: PROPOSTA, VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE.
- Testo non incollato (anche se scaricato o consultato dall'utente): `testo_incollato` false, `examined` false, PROPOSTA (o NON_APPLICABILE con nota che cita il messaggio), `riferimento_fonte` null.
- Testo incollato: `testo_incollato` true, `examined` true, `source_ref`, `data_fonte`; VERIFICATO con `riferimento_fonte`; due versioni incollate che divergono: CONFLITTO_FONTI con `data_fonte` e `riferimento_fonte` null e le due versioni, ciascuna con la sua data, in `fonti`; `data_fonte`: la data di versione indicata nel testo, altrimenti la data di consultazione dichiarata dall'utente con nota «data di consultazione» (mai la data del messaggio).
- Nella scheda operativa compaiono tutte e quattro le categorie. Anche nella scheda bloccata (BLOCCATO_*) le categorie si elencano, come PROPOSTA se il testo non è incollato; i registri restano vuoti salvo le voci già dichiarate dall'utente o lette in un documento fornito (nessuna voce MANCANTE o proposta dalla skill).

## Domande, rinvii, rifiuti
- `questions[]`: `id`, `text` (un solo punto interrogativo), `resolves`. Al massimo 3; almeno min(3, essenziali aperti); prima le domande sugli essenziali aperti. `resolves`: nome di un fatto o id di una voce aperta (anche una funzionalità DA_CONFERMARE); id di un documento citato e non fornito; id di una fonte PROPOSTA. Anche: il nome di un registro vuoto (`funzionalita`) per chiedere che cosa contiene; l'id di una voce DICHIARATO senza riscontro testuale, solo se la domanda ne chiede il documento o il testo. Mai un id inesistente né una voce chiusa.
- `rinvii[]`: `skill` (un'altra skill del repo), `motivo` (solo testo). `not_covered[]`: `topic`, `reason`. `refused[]`: `request` (citazione della richiesta), `reason` (può nominare il tema rifiutato, per esempio «giudizio su una pratica vietata» o «livello di maturità», anche in `not_covered`; mai un valore come «livello alto»; restano vietati consigli, obblighi, garanzie, importi).

## Esito
BLOCCATO_DA_DATI con un fatto essenziale MANCANTE o DA_CONFERMARE; BLOCCATO_DA_FONTI con uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; altrimenti PARZIALE se resta un elemento aperto (vedi SKILL), COMPLETO se nessuno. COMPLETO non è un giudizio sui divieti.

## Cosa la scheda non contiene
Nessun giudizio su pratica vietata, ammessa o lecita; nessuna eccezione o deroga applicata; nessuna data di applicazione; nessun parere, garanzia, punteggio di rischio, importo, articolo o termine fuori dai campi di fonte; nessun dato personale. Il validatore rifiuta campi come `vietata`, `ammessa`, `esclusione`, `eccezione_applicabile` e, in modo euristico, le formule.

Esempio completo con valori inventati: [`example-prohibited-practices.json`](example-prohibited-practices.json).
