# Prova GLEIF e VIES sui vincitori TED (10/12/2026) — solo proposta

Non è nell'Actor. Strumenti: `tools/make_sample.py`, `tools/probe_winner_ids.py`. Campione: 123 righe complete (Italia 22, Germania 101), avvisi pubblicati 24/11–9/12/2026, letti dall'API TED il 10/12.

## Numeri reali
- TED espone già l'identificativo del vincitore (`winner-identifier`) e il paese (`winner-country`). L'Actor oggi non li legge. Nei 114 avvisi del campione, tutti hanno almeno un identificativo; 106 identificativi distinti.
- Italia: 21 su 21 identificativi sono di 11 cifre. Cercati in GLEIF per ID di registro esatto + paese: **13 su 21 hanno un LEI** (62%). Di questi 13, **6 hanno un record di capogruppo ultima** in GLEIF. **Nessun gruppo con 2 o più vincitori nel campione.**
- Germania: gli identificativi sono perlopiù partite IVA («DE» + 9 cifre), qualche numero di registro («HRB 19884») e alcuni UUID. 39 cercati per ID di registro: **0 LEI**. GLEIF non cerca per partita IVA: per la Germania servirebbe un altro ponte (nome + indirizzo, che è un match **non confermato**).
- VIES: 10 partite IVA italiane controllate: **8 valide, 2 non valide**, tutte con ragione sociale restituita. 4 tedesche: **4 valide, senza nome** (VIES risponde «---» per la Germania). Una prima chiamata senza intestazioni è caduta per connessione chiusa, le altre sono riuscite.

## Cosa significa
L'idea «il gruppo Y ha vinto N gare in 5 paesi con 7 società» **non è confermata da questo campione**: i LEI esistono per una parte delle società italiane, ma di gruppi con più vincitori non ne è uscito nessuno. Un campione più ampio (mesi, non due settimane) potrebbe dirlo. Per la vendita contano di più il campione scaricabile, il prezzo visibile e il percorso da Google ad Apify, che questa PR sistema.

## Regole se si implementa
Ogni dato arricchito porta fonte, data di lettura e grado: `exact_registry_id` (ID e paese uguali), `vat_valid` (VIES), `name_only` (non confermato, mai mostrato come fatto). Non cercare codici fiscali di persone fisiche (16 caratteri). Cache su file e pausa di 0,5 s tra le chiamate GLEIF, 2 s tra quelle VIES.
