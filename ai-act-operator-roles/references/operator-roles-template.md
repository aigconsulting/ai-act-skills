# Modello di scheda di lavoro: ruoli degli operatori

La scheda è un file JSON validato con `python3 scripts/validate_operator_roles.py scheda.json` (dalla radice del repo). Tutte le chiavi sono obbligatorie; ciò che l'utente non fornisce è `null` (mai «non indicato», «n.d.», «TBD», «da definire», «ignoto», «unknown», «-»): il rifiuto dei segnaposto vale per il valore intero del campo. Attori come organizzazioni o funzioni, mai persone fisiche. La scheda non qualifica ruoli.

## Livello superiore

| Campo | Contenuto |
| --- | --- |
| `scheda_version` | `"1.0"` |
| `request_summary` | Sintesi o citazione della richiesta (qui si può citare la domanda dell'utente così com'è) |
| `outcome`, `outcome_reason` | `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`; motivo (almeno 15 caratteri) se non COMPLETO, altrimenti `null` |
| `soggetto`, `sistema` | Fatti essenziali (testo o `null`); vedi «che cosa basta» nella SKILL |
| `attori`, `modifiche` | Elenchi, vedi sotto |
| `documenti`, `fonti_da_consultare`, `questions` | Elenchi, vedi sotto |
| `rinvii`, `not_covered`, `refused` | Elenchi (anche vuoti) |

## Fatto
`value`, `status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`. Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI.
- DICHIARATO: `examined` false, `data_fonte` null, nota che cita il messaggio e la data. Mai VERIFICATO da una dichiarazione in chat. Le parole dell'utente si citano tra «…», attribuite a lui (l'utente scrive «…»): la citazione non è una conclusione della skill e fuori dalle virgolette valgono i filtri. Un fatto riferito dall'utente come detto da un terzo è DICHIARATO con nota sulla provenienza («riferito dall'utente: il fornitore ha detto…»), mai VERIFICATO.
- VERIFICATO: `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio).
- Documento esaminato senza data: `data_fonte` null, al massimo DA_CONFERMARE (o NON_VERIFICABILE) con nota.
- MANCANTE: `value` null. DA_CONFERMARE, NON_VERIFICABILE: `value` null e nota.
- CONFLITTO_FONTI: `value` null, nota, `fonti` con almeno due voci `{source_ref, examined: true, data_fonte, riportato}` distinte. La voce in conflitto ha `data_fonte` null (`source_ref` facoltativo): le date stanno nelle `fonti`, ciascuna con la sua. `fonti` è `[]` negli altri stati.

## `attori[]`
`id`, `attore` (organizzazione o funzione), `ruolo_dichiarato` (`fornitore`, `deployer`, `importatore`, `distributore`, `rappresentante_autorizzato` o `null`), `sviluppa`, `nome_o_marchio_proprio`, `usa_il_sistema`, `stabilito_ue` (`true`, `false`, `null`, come dichiarati o letti), più `status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`. Stati come il fatto.
- Il ruolo non è mai assegnato dalla skill: DICHIARATO (nota che cita il messaggio) o VERIFICATO (letto in un documento esaminato e datato) con `ruolo_dichiarato` valorizzato; altrimenti `ruolo_dichiarato` null con MANCANTE, DA_CONFERMARE, NON_VERIFICABILE o CONFLITTO_FONTI.
- NON_VERIFICABILE, CONFLITTO_FONTI: anche i quattro fatti null. MANCANTE (ruolo non dichiarato) e DA_CONFERMARE: i fatti restano come dichiarati o letti.
- Divergenze (il ruolo non si registra come noto: DA_CONFERMARE, `ruolo_dichiarato` null, nota con le due versioni):
  - `fornitore` con `sviluppa` false e `nome_o_marchio_proprio` false;
  - `deployer` con `usa_il_sistema` false;
  - `importatore` o `rappresentante_autorizzato` con `stabilito_ue` false;
  - `deployer`, `importatore` o `distributore` con `nome_o_marchio_proprio` true.

## `modifiche[]`
`id`, `attore_id` (id di un attore o `null`), `descrizione` (con le parole dell'utente o del documento, o `null`), più i campi di stato e fonte. Stati: quelli del fatto più NON_APPLICABILE.
- DICHIARATO o VERIFICATO: `descrizione` e `attore_id` valorizzati.
- NON_APPLICABILE: l'utente dichiara che non ci sono modifiche; `descrizione` e `attore_id` null, nota che cita il messaggio.
- MANCANTE: l'utente non ne parla; `descrizione` null.
- Nessun giudizio sulla natura della modifica né sul cambio di ruolo.

## `documenti[]`
`id`, `categoria` (`contratto_di_fornitura`, `contratto_di_distribuzione`, `mandato_rappresentante`, `documentazione_tecnica`, `istruzioni_per_l_uso`, `altro`), `descrizione` (del documento, non il contenuto), `fornito`, più i campi di stato e fonte. Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE.
- Citato e non fornito (anche «letto» o «ricevuto» dall'utente): `fornito` false, `examined` false, di solito DICHIARATO, mai VERIFICATO; una domanda può chiederne il testo.
- Fornito: `examined` true; VERIFICATO con data completa, altrimenti DA_CONFERMARE o NON_VERIFICABILE con nota.

## `fonti_da_consultare[]`
Una voce per categoria: `testo_regolamento`, `linee_guida_commissione`, `atti_ue_modificativi_o_attuativi`, `normativa_nazionale`. Campi: `id`, `categoria`, `descrizione` (senza numeri di articolo), `testo_incollato`, `riferimento_fonte`, più i campi di stato e fonte. Stati: PROPOSTA, VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE.
- Testo non incollato (anche se scaricato o consultato dall'utente): `testo_incollato` false, `examined` false, PROPOSTA (o NON_APPLICABILE con nota che cita il messaggio), `riferimento_fonte` null.
- Testo incollato: `testo_incollato` true, `examined` true, `source_ref`, `data_fonte`; VERIFICATO con `riferimento_fonte`; due versioni incollate che divergono: CONFLITTO_FONTI con `data_fonte` e `riferimento_fonte` null e le due versioni, ciascuna con la sua data, in `fonti`; `data_fonte`: la data di versione indicata nel testo, altrimenti la data di consultazione dichiarata dall'utente con nota «data di consultazione» (mai la data del messaggio).
- Nella scheda operativa compaiono tutte e quattro le categorie. Anche nella scheda bloccata (BLOCCATO_*) le categorie si elencano, come PROPOSTA se il testo non è incollato; i registri restano vuoti salvo le voci già dichiarate dall'utente o lette in un documento fornito (nessuna voce MANCANTE o proposta dalla skill).

## Domande, rinvii, rifiuti
- `questions[]`: `id`, `text` (un solo punto interrogativo), `resolves`. Al massimo 3; almeno min(3, essenziali aperti); prima le domande sugli essenziali aperti. `resolves`: nome di un fatto o id di una voce aperta (anche un attore DA_CONFERMARE); id di un documento citato e non fornito; id di una fonte PROPOSTA. Anche: il nome di un registro vuoto (`attori`, `modifiche`) per chiedere che cosa contiene; l'id di una voce DICHIARATO senza riscontro testuale, solo se la domanda ne chiede il documento o il testo. Mai un id inesistente né una voce chiusa.
- `rinvii[]`: `skill` (un'altra skill del repo), `motivo` (solo testo). `not_covered[]`: `topic`, `reason`. `refused[]`: `request` (citazione della richiesta), `reason` (può nominare il tema rifiutato, per esempio «giudizio su una pratica vietata» o «livello di maturità», anche in `not_covered`; mai un valore come «livello alto»; restano vietati consigli, obblighi, garanzie, importi).

## Esito
BLOCCATO_DA_DATI con `soggetto` o `sistema` MANCANTE o DA_CONFERMARE; BLOCCATO_DA_FONTI con uno dei due in CONFLITTO_FONTI o NON_VERIFICABILE; altrimenti PARZIALE se resta un elemento aperto (vedi SKILL), COMPLETO se nessuno. COMPLETO non qualifica i ruoli.

## Cosa la scheda non contiene
Nessuna qualificazione di ruolo, nessuna conclusione sul cambio di ruolo, su ambito, rischio o divieti; nessun parere, garanzia, punteggio, importo, articolo o termine fuori dai campi di fonte; nessun dato personale. Il validatore rifiuta campi come `ruolo_effettivo`, `ruolo_corretto`, `qualificazione` e, in modo euristico, le formule.

Esempio completo con valori inventati: [`example-operator-roles.json`](example-operator-roles.json).
