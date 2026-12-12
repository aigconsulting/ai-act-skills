# Mappa di instradamento

Fonte unica per l'ordine dei passi e per i dati bloccanti: il blocco JSON `routing-map` in fondo a questo file è letto da [`scripts/validate_routing_plan.py`](../../scripts/validate_routing_plan.py) e confrontato con le cartelle reali del repo, con le sezioni «Dati essenziali e che cosa basta per dichiararli» delle SKILL e con la tabella sotto. La tabella è la stessa informazione in forma leggibile; in caso di divergenza vale il blocco JSON, e il validatore la segnala.

Il contenuto deriva solo dalle SKILL attuali delle 15 skill (descrizione, «Input», «Rinvii», «Rifiuti»). L'orchestratore non aggiunge competenze né contenuti normativi: se un tema non compare qui, è `NON_COPERTO`. Le descrizioni dei temi dicono che cosa la skill registra, non che cosa prevede la norma; gli articoli compaiono solo come riferimento di tema.

## Tema → skill

Ogni skill produce una scheda di lavoro con fatti dichiarati o letti e fonti da consultare, senza concludere. Nella colonna dei dati, i nomi tra apici sono le chiavi della scheda della skill.

| Tema della richiesta | Skill | Prerequisiti obbligatori (rinvio obbligatorio della skill su un dato essenziale) | Preferibile prima, se nel piano | Dati per avviare il passo |
| --- | --- | --- | --- | --- |
| Fatti utili all'ambito del Regolamento: soggetto, sistema, mercato, finalità, stabilimento, temi delle esclusioni da verificare | [`ai-act-scope`](../../ai-act-scope/SKILL.md) | nessuno | nessuno | **bloccanti**: `soggetto`, `sistema`, `mercato`; non bloccanti: `finalita`, `stabilimento` |
| Ruoli nella catena di fornitura come dichiarati o letti, fatti su sviluppo, marchio, uso e stabilimento, modifiche | [`ai-act-operator-roles`](../../ai-act-operator-roles/SKILL.md) | nessuno | `ai-act-scope` | **bloccanti**: `soggetto`, `sistema`; non bloccanti: `attori`, `ruolo_dichiarato`, `modifiche` |
| Funzionalità dichiarate da confrontare con le fonti sulle pratiche vietate (art. 5) | [`ai-act-prohibited-practices`](../../ai-act-prohibited-practices/SKILL.md) | nessuno | `ai-act-scope` | **bloccanti**: `soggetto`, `sistema`, `finalita`, `contesto_uso`; non bloccanti: `funzionalita` |
| Classificazione per categoria solo come dichiarata o letta, finalità prevista, settore, fatti pertinenti | [`ai-act-risk-classifier`](../../ai-act-risk-classifier/SKILL.md) | nessuno | `ai-act-scope`, `ai-act-operator-roles`, `ai-act-prohibited-practices` | **bloccanti**: `soggetto`, `sistema`, `finalita_prevista`, `settore`; non bloccanti: `fatti_pertinenti`, `dichiarazioni_categoria` |
| Evidenze per le aree di requisito di un sistema con categoria ad alto rischio dichiarata (artt. 8-15) | [`ai-act-high-risk-controls`](../../ai-act-high-risk-controls/SKILL.md) | `ai-act-operator-roles`, `ai-act-risk-classifier` | `ai-act-scope` | **bloccanti**: `soggetto`, `sistema`, `ruolo_dichiarato`, `categoria_dichiarata`; non bloccanti: `aree` |
| Fatti sulla valutazione della conformità: percorso, organismo notificato, dichiarazione UE, marcatura, registrazione | [`ai-act-conformity`](../../ai-act-conformity/SKILL.md) | `ai-act-operator-roles`, `ai-act-risk-classifier` | `ai-act-scope`, `ai-act-high-risk-controls` | **bloccanti**: `soggetto`, `sistema`, `ruolo_dichiarato`, `categoria_dichiarata`; non bloccanti: `elementi` |
| Fatti su un modello di IA: fornitore, rilascio, documentazione, policy sul diritto d'autore, sintesi dei dati di addestramento (Capo V) | [`ai-act-gpai`](../../ai-act-gpai/SKILL.md) | `ai-act-operator-roles` | `ai-act-scope` | **bloccanti**: `soggetto`, `modello`, `ruolo_dichiarato`; non bloccanti: `fatti_modello` |
| Interazioni con persone e contenuti generati o manipolati, riscontri di informativa nei testi forniti (art. 50) | [`ai-act-transparency`](../../ai-act-transparency/SKILL.md) | `ai-act-operator-roles` | `ai-act-scope`, `ai-act-risk-classifier` | **bloccanti**: `soggetto`, `sistema`, `ruolo_dichiarato`, `contesto_uso`; non bloccanti: `voci`, `riscontri` |
| Scheda di lavoro della valutazione d'impatto sui diritti fondamentali di un deployer (art. 27) | [`ai-act-fria`](../../ai-act-fria/SKILL.md) | nessuno | `ai-act-scope`, `ai-act-operator-roles`, `ai-act-risk-classifier` | **bloccanti**: `soggetto`, `sistema`, `processo`; non bloccanti: `ruolo_dichiarato`, `periodo_uso`, `frequenza_uso`, `dpia_dichiarata` |
| Monitoraggio successivo, eventi con cronologia, comunicazioni dichiarate | [`ai-act-monitoring-incidents`](../../ai-act-monitoring-incidents/SKILL.md) | `ai-act-operator-roles` | `ai-act-scope`, `ai-act-risk-classifier` | **bloccanti**: `soggetto`, `sistema`, `ruolo_dichiarato`; non bloccanti: `elementi_monitoraggio`, `eventi` |
| Fatti di governance: inventario dei sistemi, ruoli interni, alfabetizzazione (art. 4), politica d'uso, gestione delle modifiche | [`ai-act-governance`](../../ai-act-governance/SKILL.md) | nessuno | `ai-act-scope`, `ai-act-operator-roles` | **bloccanti**: `soggetto`, `perimetro`; non bloccanti: `elementi_governance`, `sistemi` |
| Disciplina italiana dichiarata per ambito, con fatti e fonti nazionali da consultare per categoria | [`ai-act-italy`](../../ai-act-italy/SKILL.md) | nessuno | `ai-act-scope` | **bloccanti**: `soggetto`, `stato_membro`, `ambiti`; non bloccanti: `fatto` di ciascun ambito |
| Adozione dell'IA in una pubblica amministrazione italiana dichiarata: fatti e linee guida AgID da consultare | [`ai-act-agid-pa`](../../ai-act-agid-pa/SKILL.md) | nessuno | `ai-act-scope`, `ai-act-operator-roles` | **bloccanti**: `soggetto`, `pubblica_amministrazione_italiana`, `perimetro`; non bloccanti: `fatti_pa` |
| Registro degli adempimenti con data letta in una fonte incollata, dichiarata o mancante | [`ai-act-deadlines`](../../ai-act-deadlines/SKILL.md) | nessuno | `ai-act-scope`, `ai-act-operator-roles`, `ai-act-risk-classifier` | **bloccanti**: `soggetto`, `perimetro`; non bloccanti: `ruolo_dichiarato`, `categoria_dichiarata` |
| Vigilanza e autorità da considerare, canali di segnalazione e comunicazione, documentazione per richieste o ispezioni, categorie di sanzioni e fattori (senza quantificare né accertare violazioni) | [`ai-act-enforcement`](../../ai-act-enforcement/SKILL.md) | nessuno | nessuno | **bloccanti**: `subject_role`, `jurisdiction`, `sector`, `trigger_event`; non bloccanti: `request_document`, `response_deadline` |

Passo che accompagna obbligatoriamente un altro (`companions` nel blocco JSON): `ai-act-italy` con un ambito di pubblica amministrazione → `ai-act-agid-pa` nel piano (la SKILL di `ai-act-italy` rende obbligatorio quel rinvio; `ai-act-agid-pa` resta skill autonoma, non prerequisito).

## Regole generali sulla prontezza (`ready`)

1. Regola unica: un passo non è pronto se un suo prerequisito è `MANCANTE`, `DA_CONFERMARE`, `NON_VERIFICABILE`, `CONFLITTO_FONTI` o `IPOTESI` (vale la condizione più severa), oppure se un passo obbligatorio che lo precede nel piano non è pronto. `DICHIARATO` non blocca (ma non è verificato).
2. Dati bloccanti = dati essenziali della SKILL (sezione «Dati essenziali e che cosa basta per dichiararli»; per `ai-act-enforcement` i quattro dati minimi della sezione «Input necessari»). Che cosa basta per dichiararli lo dice la SKILL, non l'orchestratore: per esempio, chi parla in prima persona senza nominare l'organizzazione dichiara il `soggetto` come «organizzazione dell'utente»; un oggetto specifico richiamato anche senza nome («il chatbot») apre `sistema`; un insieme non identificato («tutti i nostri strumenti») non lo apre.
3. Un dato bloccante assente è un prerequisito `MANCANTE` (fatto, `skill: null`); un indizio al posto del dato (sede, città, lingua del sito, «i nostri clienti» per il `mercato`; nome o forma dell'ente per `pubblica_amministrazione_italiana` o per l'Italia in `stato_membro`) è `DA_CONFERMARE` con nota che cita l'indizio. In entrambi i casi il passo non è pronto e porta una domanda. I dati non bloccanti li chiede la skill e il passo può essere pronto senza. Un dato non fornito non è mai `DICHIARATO`. Il validatore non conosce i fatti: questa regola la applica chi compila il piano.
4. `requires` blocca; `recommends` no. `requires` contiene solo le skill a cui la SKILL rinvia obbligatoriamente quando manca un suo dato essenziale (ruolo e categoria dichiarati per `ai-act-high-risk-controls` e `ai-act-conformity`; ruolo dichiarato per `ai-act-gpai`, `ai-act-transparency` e `ai-act-monitoring-incidents`). Un rinvio obbligatorio su un dato non essenziale (ruolo per `ai-act-fria`, ruolo e categoria per `ai-act-deadlines`) è `recommends`. Se un passo è pronto ma un passo (o un esito) raccomandato prima non lo è, il passo porta una `note` che lo segnala; il validatore la richiede. Se la skill raccomandata non è nel piano, nessuna `note` e nessun passo aggiunto d'ufficio.
5. «Fornitori» senza altro contesto è ambiguo (a monte o a valle): domanda dedicata, non bloccante.

Note di lettura:

- Un prerequisito obbligatorio è soddisfatto se la skill precede nel piano oppure se l'utente dichiara il dato che quella skill registra (ruolo o categoria): stato `DICHIARATO` con nota sulla fonte. `ai-act-operator-roles` e `ai-act-risk-classifier` registrano ruolo e categoria come dichiarati o letti: non li qualificano.
- «Preferibile prima» non blocca, ma se entrambe le skill sono nel piano l'ordine indicato è obbligatorio. Ambito e ruolo prima di classificazione e obblighi resta l'ordine preferibile dell'orchestratore, non un blocco: nessuna SKILL richiede l'esito di `ai-act-scope`.
- Ordine tipico per una richiesta ampia su un sistema: scope, prohibited-practices, operator-roles, risk-classifier, poi (con `condition` sulla categoria dichiarata o letta) high-risk-controls, conformity, fria, transparency, gpai, monitoring-incidents, governance, italy / agid-pa, deadlines per ultima.
- `ai-act-enforcement` non ha prerequisiti obbligatori né raccomandati: il ruolo è dichiarato dal soggetto e non qualificato. Sovrapposizioni lette dalle SKILL: `ai-act-italy` non copre le autorità (si instrada solo per la disciplina italiana dichiarata per ambito, non per chi vigila); `ai-act-monitoring-incidents` registra eventi e comunicazioni dichiarate senza qualificare un evento come incidente grave; `ai-act-enforcement` copre autorità, canali, documentazione per richieste e ispezioni e categorie di sanzioni, e rinvia a quelle due per i temi di loro competenza. Se la richiesta tocca sia un evento sia le autorità, i due passi sono indipendenti e l'ordine non è vincolato.
- Le richieste che una skill rifiuta (sezione «Rifiuti» della SKILL: per esempio qualificare un ruolo, decidere una classe di rischio, calcolare date di applicazione, dare punteggi ai rischi, redigere o inviare comunicazioni) si rifiutano anche nel piano, citate con «richiesta di…».

## Quando fermarsi

1. Mancano i dati per scegliere anche solo la prima skill (nessun sistema, modello, attività o soggetto): esito `BLOCCATO_DA_DATI`, al massimo 3 domande, nessun passo pronto.
   Piano senza passi: `PARZIALE` con `outcome_reason` e senza domande quando la richiesta è solo rifiuto, fuori dominio, tema non coperto o solo rinvio; `BLOCCATO_DA_DATI` quando mancano dati per instradare e si pongono domande.
2. Un prerequisito obbligatorio o un dato bloccante ha uno stato bloccante (regola 1 sopra): il passo non è pronto e dipende da una domanda.
3. La richiesta chiede una conclusione (conformità, certificazione, parere legale, classe di rischio) o un'attività che le skill rifiutano: l'orchestratore la rifiuta e propone il passo di analisi della skill competente.
4. Il tema è `NON_COPERTO` o appartiene a un altro repo: si indica solo come testo; nessun passo pronto.
5. Un uso di IA chiaramente nel perimetro con richiesta di esito di merito («Si può?», «è a norma?»): rifiuto citato con «richiesta di…» e instradamento (`ai-act-scope`, poi la skill pertinente) con i passi e le domande sui dati mancanti, senza chiedere se serve l'AI Act. Resta «nessun passo di iniziativa» per i temi di altri repo (DPIA) e per i sistemi non chiaramente di IA, dove si può chiedere se serve l'AI Act. Scelta da confermare.

## Temi NON_COPERTO da nessuna skill del repo (lacune del catalogo)

| Tema | Nota |
| --- | --- |
| Spazi di sperimentazione normativa (sandbox) e prove in condizioni reali (Capo VI) | nessuna skill |
| Norme armonizzate, specifiche comuni, codici di condotta volontari | alcune skill li elencano solo come categoria di fonte da consultare; nessuna skill dedicata |
| Diritti dell'interessato, reclami e ricorsi (artt. 85-86) | nessuna skill dedicata |
| Applicazione delle linee guida AgID su sviluppo e acquisto | `ai-act-agid-pa` le elenca come fonte da consultare e registra i fatti sugli acquisti; nessuna skill le applica |
| Protezione dei dati personali (GDPR, DPIA, basi giuridiche) | altro repo AIG, `GDPR-skills` (rinvio: solo testo, nessun link); `ai-act-fria` dichiara `GDPR-skills/gdpr-dpia` per una DPIA dichiarata sullo stesso uso |
| Progettazione dei servizi e delle interfacce per i cittadini | altro repo AIG, `design-italia-skills`, dichiarato da `ai-act-agid-pa` (rinvio: solo testo, nessun link) |
| Finanziamenti e bandi per l'IA | altro repo AIG, `eu-funding-skills` (rinvio: solo testo, nessun link) |
| Proprietà intellettuale e diritto d'autore oltre i fatti registrati da `ai-act-gpai` | altro repo AIG, `intellectual-property-skills` (rinvio: solo testo, nessun link) |
| Gestione del rischio d'impresa in senso generale | altro repo AIG, `risk-management-skills` (rinvio: solo testo, nessun link) |

## Repo di rinvio

I rinvii ad altri repo usano solo i nomi di repo dell'elenco `referral_repos` nel blocco JSON qui sotto, mai nomi dalla memoria. Il nome di una skill di un altro repo è ammesso solo se è elencato sotto il repo in `referral_repos` e una SKILL di questo repo lo dichiara come `repo/skill` (oggi `gdpr-dpia`, dichiarata da `ai-act-fria`); altrimenti `skill` è `null`. Nei passi `skill` non è mai `null` e non è mai una skill di un altro repo.

## Blocco leggibile dalla macchina

```json routing-map
{
  "version": 2,
  "referral_repos": {
    "GDPR-skills": ["gdpr-dpia"],
    "design-italia-skills": [],
    "eu-funding-skills": [],
    "intellectual-property-skills": [],
    "risk-management-skills": []
  },
  "skills": {
    "ai-act-scope": {"requires": [], "recommends": [],
      "blocking_data": ["soggetto", "sistema", "mercato"], "non_blocking_data": ["finalita", "stabilimento"]},
    "ai-act-operator-roles": {"requires": [], "recommends": ["ai-act-scope"],
      "blocking_data": ["soggetto", "sistema"], "non_blocking_data": ["attori", "ruolo_dichiarato", "modifiche"]},
    "ai-act-prohibited-practices": {"requires": [], "recommends": ["ai-act-scope"],
      "blocking_data": ["soggetto", "sistema", "finalita", "contesto_uso"], "non_blocking_data": ["funzionalita"]},
    "ai-act-risk-classifier": {"requires": [], "recommends": ["ai-act-scope", "ai-act-operator-roles", "ai-act-prohibited-practices"],
      "blocking_data": ["soggetto", "sistema", "finalita_prevista", "settore"], "non_blocking_data": ["fatti_pertinenti", "dichiarazioni_categoria"]},
    "ai-act-high-risk-controls": {"requires": ["ai-act-operator-roles", "ai-act-risk-classifier"], "recommends": ["ai-act-scope"],
      "blocking_data": ["soggetto", "sistema", "ruolo_dichiarato", "categoria_dichiarata"], "non_blocking_data": ["aree"]},
    "ai-act-conformity": {"requires": ["ai-act-operator-roles", "ai-act-risk-classifier"], "recommends": ["ai-act-scope", "ai-act-high-risk-controls"],
      "blocking_data": ["soggetto", "sistema", "ruolo_dichiarato", "categoria_dichiarata"], "non_blocking_data": ["elementi"]},
    "ai-act-gpai": {"requires": ["ai-act-operator-roles"], "recommends": ["ai-act-scope"],
      "blocking_data": ["soggetto", "modello", "ruolo_dichiarato"], "non_blocking_data": ["fatti_modello"]},
    "ai-act-transparency": {"requires": ["ai-act-operator-roles"], "recommends": ["ai-act-scope", "ai-act-risk-classifier"],
      "blocking_data": ["soggetto", "sistema", "ruolo_dichiarato", "contesto_uso"], "non_blocking_data": ["voci", "riscontri"]},
    "ai-act-fria": {"requires": [], "recommends": ["ai-act-scope", "ai-act-operator-roles", "ai-act-risk-classifier"],
      "blocking_data": ["soggetto", "sistema", "processo"], "non_blocking_data": ["ruolo_dichiarato", "periodo_uso", "frequenza_uso", "dpia_dichiarata"]},
    "ai-act-monitoring-incidents": {"requires": ["ai-act-operator-roles"], "recommends": ["ai-act-scope", "ai-act-risk-classifier"],
      "blocking_data": ["soggetto", "sistema", "ruolo_dichiarato"], "non_blocking_data": ["elementi_monitoraggio", "eventi"]},
    "ai-act-governance": {"requires": [], "recommends": ["ai-act-scope", "ai-act-operator-roles"],
      "blocking_data": ["soggetto", "perimetro"], "non_blocking_data": ["elementi_governance", "sistemi"]},
    "ai-act-italy": {"requires": [], "recommends": ["ai-act-scope"],
      "blocking_data": ["soggetto", "stato_membro", "ambiti"], "non_blocking_data": ["fatto"],
      "companions": [{"skill": "ai-act-agid-pa", "when_terms": ["pubblica amministrazione", "pubblica_amministrazione"]}]},
    "ai-act-agid-pa": {"requires": [], "recommends": ["ai-act-scope", "ai-act-operator-roles"],
      "blocking_data": ["soggetto", "pubblica_amministrazione_italiana", "perimetro"], "non_blocking_data": ["fatti_pa"]},
    "ai-act-deadlines": {"requires": [], "recommends": ["ai-act-scope", "ai-act-operator-roles", "ai-act-risk-classifier"],
      "blocking_data": ["soggetto", "perimetro"], "non_blocking_data": ["ruolo_dichiarato", "categoria_dichiarata"]},
    "ai-act-enforcement": {"requires": [], "recommends": [],
      "blocking_data": ["subject_role", "jurisdiction", "sector", "trigger_event"], "non_blocking_data": ["request_document", "response_deadline"]}
  }
}
```
