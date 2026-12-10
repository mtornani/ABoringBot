# Proposte da approvare (nulla è pubblicato)

Tutto ciò che è pubblico è in questa PR come file. Pubblica solo Mirko.

## 1. Sito aboringbot.com (cartella `site-proposta/public`)
Cosa cambia rispetto al sito live (stessa grafica):
- Il form email morto sparisce. Al suo posto due pulsanti: «Run it on Apify» e «Download the sample (CSV)».
- La pagina Prezzi dice il prezzo vero: $3,00 ogni 1.000 righe + $0,00005 per avvio, fatturato da Apify, senza abbonamento, con `onlyCompleteRows` per pagare solo le righe complete.
- Riga di copertura con numeri veri del 10/12: 155 righe complete (Germania 101, Polonia 32, Italia 22), 24/11–9/12, EUR 276,0 M, di cui 32 convertite da PLN.
- Sezione agenti: API Apify, server MCP, pagamento senza account via Agent General Interface (sperimentale).
- Dati strutturati schema.org `Dataset` con i due file scaricabili; sitemap con 4 URL; llms.txt riscritto con prodotto, prezzo, esempio di chiamata, campi e regole di evidenza.
- Campioni: `samples/awards_sample.csv` e `.json`, 155 righe complete senza anomalie, con le righe convertite in EUR, ciascuna con link TED, data di lettura, fonte e licenza.
- Nel copy non compaiono «gratis» né «senza impegno». I blocchi «Evidence», la tabella di esempio e il record in evidenza sono aggiornati con dati reali del 10/12 (vedi PUBBLICA.md).

Per pubblicare (lo fa Mirko): copiare `site-proposta/public` sopra `deploy/public` e lanciare il solito deploy Cloudflare del progetto `aboringbot`. Poi in Search Console inviare la nuova sitemap.

## 2. README dell'Actor su Apify (`apify/ted-eu-contract-awards-clean/README.md`)
- Tolta la sezione «Need custom data?» con l'email personale e la promessa di risposta; al suo posto istruzioni self-serve (input, Schedules, chiamata API, MCP, pagamento degli agenti, link al campione).
- Va incollato nel README dell'Actor in Console e rifatta la build (sarà la 1.0.14). Nessuna modifica a codice, prezzo o input.
- `src/ted.py` ha una correzione (ritentativi su errori di rete): se si pubblica anche il codice, la build lo include.

## 3. Prezzo
Nessuna modifica proposta ora: $3 per 1.000 righe + $0,00005 per avvio resta. Motivo: il problema è il traffico (2 utenti totali), non il prezzo. Da rivalutare quando ci sono 30 giorni di dati.

## 4. Decisioni per Mirko
1. Approvare sito, llms.txt e campioni (punto 1) e README Apify (punto 2).
2. Domanda fiscale per il commercialista: come si dichiarano i payout Apify da residente a San Marino con CF italiano e senza partita IVA. Serve prima del primo incasso.
3. Se tenere l'email personale visibile in altre pagine (non toccate: il sito live non la mostra).
4. Valute: convertire PLN e altre valute in EUR con il tasso BCE del giorno di aggiudicazione? Oggi i valori non in EUR restano senza campo EUR (Polonia CPV 45: 0 righe complete).
5. Se estendere dopo la vendita con GLEIF/VIES: vedi `PROBE_GLEIF_VIES.md` (campione piccolo, nessun gruppo multi-società emerso).

## 5. Traffico (proposte, non fatte)
- Pagine statiche per paese e CPV generate dai dati veri (es. «chi vince gli appalti di costruzione in Italia»), così Google ha query a cui rispondere. Un file HTML per paese/CPV, generato da `tools/make_sample.py`.
- X: oggi nessun account (STUDIO.md). Nessuna azione senza OK.
