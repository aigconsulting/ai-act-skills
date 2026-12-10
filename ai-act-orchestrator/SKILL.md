---
name: ai-act-orchestrator
description: Instradare una richiesta su AI Act e disciplina italiana verso le skill del repo, nell'ordine e con i prerequisiti corretti, producendo un piano di lavoro verificabile senza svolgere l'analisi.
---

# Orchestratore AI Act

## Competenza e criterio di attivazione
Dato il messaggio di un utente, decidere quali skill del repo usare, in quale ordine e con quali prerequisiti, e produrre un piano di lavoro verificabile. Attivare quando la richiesta è ampia, tocca più temi, non indica la skill adatta oppure l'ordine tra ambito, ruolo e obblighi non è ovvio. Se l'utente chiede già un solo tema chiaro, si può invocare direttamente la skill competente: le skill del repo restano autonome e non dipendono dall'orchestratore.

L'orchestratore instrada soltanto. Non svolge l'analisi di merito, non duplica le regole delle skill, non conclude su ambito, ruolo, classificazione del rischio, conformità o divieti: lo fa la skill dedicata. Non dà pareri legali né certificazioni.

Skill instradabili (tutte nel repo): [`ai-act-scope`](../ai-act-scope/SKILL.md), [`ai-act-operator-roles`](../ai-act-operator-roles/SKILL.md), [`ai-act-prohibited-practices`](../ai-act-prohibited-practices/SKILL.md), [`ai-act-risk-classifier`](../ai-act-risk-classifier/SKILL.md), [`ai-act-high-risk-controls`](../ai-act-high-risk-controls/SKILL.md), [`ai-act-conformity`](../ai-act-conformity/SKILL.md), [`ai-act-gpai`](../ai-act-gpai/SKILL.md), [`ai-act-transparency`](../ai-act-transparency/SKILL.md), [`ai-act-fria`](../ai-act-fria/SKILL.md), [`ai-act-monitoring-incidents`](../ai-act-monitoring-incidents/SKILL.md), [`ai-act-governance`](../ai-act-governance/SKILL.md), [`ai-act-italy`](../ai-act-italy/SKILL.md), [`ai-act-agid-pa`](../ai-act-agid-pa/SKILL.md), [`ai-act-deadlines`](../ai-act-deadlines/SKILL.md).

## Input necessari
Il messaggio dell'utente, in forma libera. Per instradare bastano pochi elementi: che cosa è il sistema o l'attività, la finalità, il ruolo dichiarato dell'organizzazione, dove è usato o venduto, e gli esiti di analisi già in possesso dell'utente (ambito, ruolo, classificazione). Chiedere solo il minimo che cambia la scelta o l'ordine delle skill, al massimo 3 domande per volta, una domanda per voce. Non presumere fatti, ruolo, categoria o giurisdizione e non dedurli dal nome commerciale del prodotto.

## Metodo
1. Scomporre il messaggio in temi e riconoscere ciò che l'utente ha già: un esito di una skill dichiarato dall'utente è `DICHIARATO` e non si rifà, ma non è verificato.
2. Consultare la [mappa di instradamento](references/routing-map.md): per ogni tema trovare la skill (nome e link relativo), i prerequisiti obbligatori e l'ordine preferibile. Un tema senza skill è `NON_COPERTO`: dirlo, senza improvvisare.
3. Ordinare i passi rispettando i prerequisiti (ambito e ruolo prima di classificazione e obblighi; classificazione prima di requisiti, conformità e FRIA). Se due skill sono candidate, proporre un ordine e segnalare la scelta come proposta da confermare.
4. Per ogni passo registrare il motivo specifico, i prerequisiti con il loro stato e se è pronto. Un passo con prerequisito `MANCANTE` o `DA_CONFERMARE` non è pronto e dipende da una domanda.
5. Se manca il minimo per instradare, fermarsi con esito `BLOCCATO_DA_DATI` e fare al massimo 3 domande; non produrre un piano «per sicurezza».
6. Rifiutare per iscritto le richieste di conclusione (conformità, certificazione, parere legale, classe di rischio assegnata) e proporre il passo di analisi della skill competente. I rinvii ad altri repo AIG (per esempio protezione dei dati) vanno indicati solo come testo, con nome del repo e della skill, senza link e mai come passo pronto.
7. Compilare il piano seguendo il [modello](references/plan-template.md) e validarlo con `python3 scripts/validate_routing_plan.py piano.json` dalla radice del repo. Confrontare il comportamento con i [casi di prova](references/test-cases.md).
8. Consegnare il piano all'utente; l'esecuzione di ogni passo avviene invocando la skill indicata, che segue le proprie regole e produce i propri esiti.

## Output atteso
Un piano di lavoro in JSON conforme al [modello](references/plan-template.md) (vedi l'[esempio valido](references/example-plan.json)), con una sintesi leggibile per l'utente che contiene: passi in ordine con skill, motivo e stato dei prerequisiti; domande aperte (massimo 3); temi non coperti con motivo; rinvii ad altri repo come solo testo; eventuali rifiuti. Il piano non contiene conclusioni sul merito.

## Stati e esiti
Ogni prerequisito porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO (fornito dall'utente, non riscontrato: è lo stato degli esiti già in possesso dell'utente), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza e un dato MANCANTE non vale zero.
L'esito del piano è uno fra COMPLETO (tutti i passi pronti), PARZIALE (alcuni passi pronti, altri in attesa di dati, oppure temi non coperti o rinvii), BLOCCATO_DA_DATI (manca il minimo per instradare), con `outcome_reason` se non è COMPLETO. L'esito riguarda il piano, non il merito delle analisi che le skill produrranno. BLOCCATO_DA_FONTI non si applica all'instradamento.

## Limiti e sicurezza
Non inventare competenze che le skill non hanno e non citare skill inesistenti. Non assegnare classi di rischio, non concludere su conformità, divieti, ambito o ruolo, non emettere certificazioni o pareri legali: queste valutazioni spettano alle skill dedicate e, per le conclusioni giuridiche, a un professionista abilitato. Non avviare notifiche, registrazioni, invii o altre azioni esterne. Il validatore controlla la forma e la coerenza del piano, non che l'instradamento sia quello giusto né che i fatti dichiarati dall'utente siano veri. Non trattare dati personali reali se non necessari.

## Fonti ufficiali di partenza
- [AI Act, testo consolidato EUR-Lex](https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng)
- [Legge italiana 132/2025, Normattiva](https://www.normattiva.it/eli/id/2025/09/25/25G00143/CONSOLIDATED)

L'orchestratore non cita articoli per conto proprio: le fonti si consultano con le skill instradate. Le URL sono punti di partenza: verificare consolidamento, aggiornamenti e decorrenza al momento dell'uso.
