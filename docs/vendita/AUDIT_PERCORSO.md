# Audit del percorso di vendita di uno sconosciuto (10/12/2026)

Metodo: ho seguito i passi di un acquirente che non conosce Mirko. Ogni rottura ha la prova (URL o file). Letture fatte il 10/12/2026, ora di San Marino.

## Esito in una riga
Il prodotto esiste e funziona (l'Actor su Apify, pagamento a riga), ma il percorso sul sito è rotto in tre punti: non lo si trova, dal sito non si arriva all'Actor, e la pagina Prezzi dice «Free weekly sample. Paid plans coming.» con un form email che non salva nulla.

## Passo per passo

| # | Passo | Dove si rompe | Prova |
|---|---|---|---|
| 1 | Trovarlo | Cercando «aboringbot» e «aboringbot.com» (motore di ricerca del bot, 10/12) non esce aboringbot.com. Esce invece la pagina Apify cercando il nome dell'Actor. Il sito ha una sola pagina e 2 URL nella sitemap, quindi nessuna query tipo «chi vince gli appalti di costruzione in Italia» può portare lì. Non ho accesso a Search Console: indicizzazione reale **non verificata**. | https://aboringbot.com/sitemap.xml (2 URL). Ricerche eseguite il 10/12. |
| 1b | X | Nessun account e nessun thread: lo studio dice «Niente pubblicato, nessun account creato». Quindi X oggi non porta nessuno. | studio interno del 1/12/2026 (x-ted-studio/STUDIO.md, non nel repo) |
| 1c | Apify Store | Trovabile, ma quasi senza traffico: 44 run totali, 2 utenti totali, 1 negli ultimi 30 giorni, 0 recensioni, 0 segnalibri. Baseline del 19/11: 32 run, 28 pubblici nei 30 giorni probabilmente di un solo utente. | https://apify.com/mirkotornani/ted-eu-contract-awards-clean (statistiche nella pagina); baseline interna del 19/11 (non nel repo) |
| 2 | Capire in 10 secondi | Il titolo spiega cosa fa. Ma la riga sotto il pulsante dice «About 1 award row in 19 is complete»: dichiara da sola che il 95% è incompleto. I numeri sono fermi al 20/10 (51 giorni fa) e descrivono un dataset da 22.508 righe che nessuno può comprare. | https://aboringbot.com/ ; deploy/public/index.html |
| 3 | Provare un campione | Nessun file scaricabile. Solo 6 righe in una tabella. Dalla home **non c'è nessun link ad Apify** (0 occorrenze di «apify» nel testo e negli href). | https://aboringbot.com/ (verificato scaricando la pagina) |
| 4 | Pagare | La pagina Prezzi live dice «Free weekly sample. Paid plans coming.». Nessun prezzo, nessun pulsante. Il prezzo ($3 ogni 1.000 righe) esiste solo su Apify. Il form email ha `onsubmit="return false"`: nessuna email viene mai raccolta. | https://aboringbot.com/ , tag `<form onsubmit="return false">` |
| 4b | Promessa non mantenuta | llms.txt promette «Weekly email report: free sample, sign up on the homepage». Il report settimanale non esiste. | https://aboringbot.com/llms.txt |
| 5 | Ricevere i dati | Su Apify funziona da solo (run pubblici: 29 riusciti su 29 negli ultimi 30 giorni). Ma il README dell'Actor chiude con «write to Mirko Tornani at mirkotornani@gmail.com… he will get back to you»: un passaggio manuale, con l'email personale pubblica. Le condizioni per chi pubblica su Apify vietano di indirizzare gli utenti a metodi di pagamento diversi dal gateway (§10.4.1): il rischio va valutato. | https://apify.com/mirkotornani/ted-eu-contract-awards-clean ; https://docs.apify.com/legal/store-publishing-terms-and-conditions |
| 6 | Agenti AI | llms.txt non dà né prezzo, né endpoint, né il nome dell'Actor. Eppure Apify permette a un agente di pagare senza account (token prepagato via x402, MPP, carta US o Skyfire, minimo $1, scade in 14 giorni) e c'è il server MCP. Nulla di questo è scritto sul sito o nel README. | https://docs.apify.com/agents/payments ; https://docs.apify.com/platform/integrations/mcp |

## Altre falle trovate
- Il repo GitHub `ABoringBot` contiene la pipeline calcio (README: Collector/Reconciler Serie D). **Il codice dell'Actor TED non era nel repo**: stava solo in cartelle locali (`apify-ted-publish-1.0.x`, 12 copie). Il sito (`aboringbot/deploy`) neppure. Prova: `git ls-tree -r HEAD` sul branch `claude/init-cf-worker-d1-qsjJg`.
- Il branch di default si chiama `claude/init-cf-worker-d1-qsjJg`, non esiste `main`.
- Nessun test sul codice TED e nessun workflow CI (`.github` assente). `test_local.py` chiama l'API vera con date fisse.
- `fetch()` ritentava solo su 429/5xx: un timeout o una connessione chiusa interrompeva l'intera esecuzione. **Corretto in questa PR** (`_post`, 4 test).
- Valute: le righe non in EUR restano senza valore EUR; es. Polonia CPV 45 ha dato 0 righe complete (note interne della build 1.0.13). **Non corretto**: serve una scelta sul tasso di cambio.
- Spagna: nella finestra 24/11–9/12 l'esecuzione reale non ha dato nessuna riga completa senza anomalie (Italia 22, Germania 101). La Spagna è nel nome del prodotto e nel sito.
- Soglia di payout Apify: minimo $20 con PayPal o Wise. Il payout è l'80% del ricavo meno i costi di piattaforma, quindi servono almeno $25 di ricavo (20 / 0,8), cioè circa 8.334 righe vendute in un mese a $3 ogni 1.000 righe (25 / 0,003), prima dei costi di piattaforma. Sotto soglia il saldo si riporta al mese dopo.

## Cosa non ho potuto verificare
- Search Console (impressioni, indicizzazione): nessun accesso.
- Chi sono i 2 utenti Apify e se ci sono incassi: l'API non espone i ricavi (baseline 19/11).
