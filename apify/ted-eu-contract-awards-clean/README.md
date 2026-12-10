## EU contract awards data from TED, ready to analyse

**For bid managers, sales teams, consultancies and journalists who need to know who wins EU public tenders, for how much, and against how many bidders.** This Actor reads contract-award notices from **TED (Tenders Electronic Daily)**, the EU's official public procurement journal, and returns **one clean row per awarded lot**: buyer, **winner**, awarded value, estimated value, **discount %**, **number of bids**, CPV, country and dates. Every row links back to the official TED notice.

Defaults: buyer countries **Italy, Spain, Germany**; sectors **CPV 45 (construction works)** and **CPV 72 (IT services)**. You can change both.

## What questions does it answer?

- **Who wins construction tenders in Italy, and at what average discount?** Filter `countries: ["IT"]`, `cpvPrefixes: ["45"]`, then average `discount_pct` by `winner`.
- **Which competitors beat us in German IT tenders?** `countries: ["DE"]`, `cpvPrefixes: ["72"]`: list `winner`, `buyer` and `awarded_value_eur`.
- **Which contracting authorities get the fewest bids?** Group by `buyer` and look at `tenders_received`. Few bidders = less competition = an opening for you.
- **How big are the contracts a given buyer awards?** Use `minValue` to keep only awards above a threshold.
- **How concentrated is recent construction spend in the Netherlands, and how often is there only one bidder?** Filter `countries: ["NL"]`, `cpvPrefixes: ["45"]`, then sum `awarded_value_eur` and count rows where `tenders_received` is 1.
- **Bid-market research:** consultancies sizing a market, journalists checking competition in public procurement, sales teams building lists of public buyers and the suppliers that win their contracts.

## What "clean" means compared with raw TED data

Raw TED award notices are hard to analyse directly:

- names come as multilingual objects, and values, winners and bid counts come as **parallel per-lot arrays** that often don't line up;
- **framework agreements** report ceilings, not real spend, and distort any average;
- the estimate sits at lot or procedure level, and currencies are separate fields;
- there is no discount field and no competition field.

This Actor gives you:

- **one flat row per awarded lot**, with `discount_pct` = (estimated − awarded) / estimated × 100 (EUR only, not for framework agreements);
- **framework agreements detected** and excluded by default;
- a **`completeness`** flag on every row (`complete` / `partial` / `minimal`);
- **outliers flagged, not dropped** (`discount_abs_gt_60pct`, `bids_gt_50`);
- **placeholder values removed**: some buyers (often in Germany) publish `-1`, `0`, `0.01` or `1` instead of the real value or bid count. These are set to `null` and flagged (`awarded_value_placeholder`, `estimated_value_placeholder`, `tenders_placeholder`), so they never count as complete rows or drag down your averages;
- the same large value (EUR 1 million or more) given to different winners in one run is flagged `same_value_other_winner`, because it is usually a total copied onto each contract;
- values that can't be safely matched to a lot are left `null` (`lot_alignment: "ambiguous"`), not guessed;
- **`url`**, **`retrieved_at`** (UTC), `source` and `licence` on every row, so you can verify each figure.

## Input

| Field | Default | What it does |
|---|---|---|
| `countries` | `IT, ES, DE` | Buyer country, ISO-2 or ISO-3 codes |
| `cpvPrefixes` | `45, 72` | CPV code prefixes, 2–8 digits |
| `lastNDays` | `7` | Publication window ending today (1–366) |
| `dateFrom` / `dateTo` | – | Publication date range (YYYY-MM-DD); `dateFrom` overrides `lastNDays` |
| `minValue` | – | Minimum awarded value in EUR; rows without a EUR value are dropped when set |
| `excludeFrameworkAgreements` | `true` | Framework values are ceilings, not spend |
| `onlyCompleteRows` | `false` | Keep only rows with winner, EUR awarded value and number of bids |
| `maxNotices` | – | Optional cap on notices fetched from TED |

```json
{ "countries": ["IT", "DE"], "cpvPrefixes": ["45"], "lastNDays": 14, "minValue": 500000 }
```

## Worked example: Italy, construction works (CPV 45)

This is a ready-to-run input for **Italy** and **CPV 45 (construction works)**. Paste it and click Run — no other configuration is needed. The window is the last 7 publication days (ending today). Framework agreements are excluded. Only complete rows are kept (winner, awarded value in EUR, and number of bids). `maxNotices` is a safety cap so a first run stays small.

```json
{
  "countries": [
    "IT"
  ],
  "cpvPrefixes": [
    "45"
  ],
  "lastNDays": 7,
  "excludeFrameworkAgreements": true,
  "onlyCompleteRows": true,
  "maxNotices": 50
}
```

Real result from this input, run against the live TED API on 18 November 2026 (retrieved at 2026-11-18T06:37:36+00:00). The run returned **15 complete award rows** from notices published 11–18 November 2026. Five of them are shown below. Values in EUR. Buyer and winner names that were too long for the table are trimmed; the JSON and the dataset have the full strings.

Public example run (15 complete rows, retrieved 18 November 2026): [https://console.apify.com/view/runs/ZYfmbuBcswE5JpLFP](https://console.apify.com/view/runs/ZYfmbuBcswE5JpLFP). The same dataset is also available at [https://api.apify.com/v2/datasets/ICZfMbHeWOzTGVYYN/items](https://api.apify.com/v2/datasets/ICZfMbHeWOzTGVYYN/items).

| Notice | Published | Buyer | Winner | Awarded | Estimated | Discount % | Bids |
|---|---|---|---|---:|---:|---:|---:|
| [803018-2026](https://ted.europa.eu/en/notice/-/detail/803018-2026) | 2026-11-18 | AZIENDA COMPRENSORIALE ACQUEDOTTISTICA S.… | PANGEA CONSORZIO STABILE S.C.A.R.L. | 3,062,025.22 | 5,150,000.00 | 40.5 | 10 |
| [791558-2026](https://ted.europa.eu/en/notice/-/detail/791558-2026) | 2026-11-13 | SAL srl – Società Acqua Lodigiana srl | C.M. COSTRUZIONI SRL | 3,578,541.83 | 4,322,706.10 | 17.2 | 38 |
| [789092-2026](https://ted.europa.eu/en/notice/-/detail/789092-2026) | 2026-11-12 | CITTA' METROPOLITANA DI FIRENZE - Ufficio… | IRES Spa Costruzioni e Restauri | 6,236,040.87 | 8,443,119.77 | 26.1 | 12 |
| [786312-2026](https://ted.europa.eu/en/notice/-/detail/786312-2026) | 2026-11-12 | Comune di Palazzolo sull'Oglio | EDISON NEXT GOVERNMENT S.r.l. | 9,155,266.00 | 10,740,000.00 | 14.8 | 3 |
| [784179-2026](https://ted.europa.eu/en/notice/-/detail/784179-2026) | 2026-11-11 | Comune dell'Aquila | Co.Vit srl | 4,603,461.99 | 4,959,907.85 | 7.2 | 22 |

The same run also returned one outlier, notice [787340-2026](https://ted.europa.eu/en/notice/-/detail/787340-2026) (105 bids, flagged `bids_gt_50` and kept, not dropped). Two further complete rows had no published estimate, so `discount_pct` is empty.

One full row:

```json
{
  "notice_id": "786312-2026",
  "url": "https://ted.europa.eu/en/notice/-/detail/786312-2026",
  "row": 1,
  "rows_in_notice": 1,
  "country": "ITA",
  "cpv_division": [
    "45"
  ],
  "buyer": "Comune di Palazzolo sull'Oglio",
  "winner": "EDISON NEXT GOVERNMENT S.r.l.",
  "awarded_value": 9155266,
  "awarded_currency": "EUR",
  "awarded_value_eur": 9155266,
  "estimated_value": 10740000,
  "estimated_currency": "EUR",
  "estimated_value_eur": 10740000,
  "discount_pct": 14.8,
  "tenders_received": 3,
  "publication_date": "2026-11-12",
  "award_date": "2026-11-09",
  "framework_agreement": false,
  "lot_alignment": "direct",
  "completeness": "complete",
  "is_complete": true,
  "outlier": false,
  "outlier_flags": [],
  "retrieved_at": "2026-11-18T06:37:36+00:00",
  "source": "Source: TED, European Union; modified from the original",
  "licence": "Commission Decision 2011/833/EU"
}
```

You can change `countries` and `cpvPrefixes` to any buyer country and CPV prefix. Use `dateFrom` / `dateTo` if you need a fixed publication window instead of the rolling last 7 days.

## Worked example: Germany, construction works (CPV 45)

Same input as the Italian example, with the country changed and a higher `maxNotices` cap (250), because Germany publishes many more notices. German buyers rarely publish an estimated value, so this example is about **competition** (who wins and against how many bidders), not discount.

```json
{
  "countries": [
    "DE"
  ],
  "cpvPrefixes": [
    "45"
  ],
  "lastNDays": 7,
  "excludeFrameworkAgreements": true,
  "onlyCompleteRows": true,
  "maxNotices": 250
}
```

Real result from this input, run against the live TED API on 20 November 2026 (retrieved at 2026-11-20T07:23:37+00:00). The run returned **29 complete award rows** from 28 notices published 13–18 November 2026, worth EUR 24.5 million in total. The median award was EUR 200,541 and the median number of bids was 8 (range 1 to 18; 2 awards had a single bidder). Only 1 row had a published estimate, so `discount_pct` is empty on the others. The five largest awards:

| Notice | Published | Buyer | Winner | Awarded (EUR) | Bids |
|---|---|---|---|---:|---:|
| [789620-2026](https://ted.europa.eu/en/notice/-/detail/789620-2026) | 2026-11-13 | Gemeinde Bodman-Ludwigshafen, Ortsbauamt | civilTech GmbH | 8,057,730.88 | 4 |
| [796292-2026](https://ted.europa.eu/en/notice/-/detail/796292-2026) | 2026-11-16 | DP World Logistics Chemical Germany GmbH | Bietergemeinschaft Matthäi Trimodalbau G… | 3,893,055.37 | 4 |
| [792158-2026](https://ted.europa.eu/en/notice/-/detail/792158-2026) | 2026-11-13 | Staatliches Bauamt Regensburg | Völkl Mess-Steuer-Regeltechnik GmbH | 2,801,639.19 | 6 |
| [794554-2026](https://ted.europa.eu/en/notice/-/detail/794554-2026) | 2026-11-16 | Infrastruktur Sehnde GmbH | Pieper Bedachungen GmbH | 1,184,372.53 | 5 |
| [792594-2026](https://ted.europa.eu/en/notice/-/detail/792594-2026) | 2026-11-13 | Landeshauptstadt München, Baureferat | Giese Inbau GmbH | 1,179,949.92 | 8 |

Public example run (29 complete rows, retrieved 20 November 2026): [https://console.apify.com/view/runs/vBUqRd8Ymsz46M1L2](https://console.apify.com/view/runs/vBUqRd8Ymsz46M1L2). The same dataset is also available at [https://api.apify.com/v2/datasets/gQ1Lct6L94Z0IEd5b/items](https://api.apify.com/v2/datasets/gQ1Lct6L94Z0IEd5b/items).

## Worked example: Italy, IT services (CPV 72)

Same tool, a different market. Italian buyers almost always publish an estimated value, so this example is about **discount** (how far below the estimate the contract was awarded) next to competition.

```json
{
  "countries": [
    "IT"
  ],
  "cpvPrefixes": [
    "72"
  ],
  "lastNDays": 30,
  "excludeFrameworkAgreements": true,
  "onlyCompleteRows": true,
  "maxNotices": 250
}
```

Real result from this input, run against the live TED API on 23 November 2026 (retrieved at 2026-11-23T12:26:38+00:00). The run returned **25 complete award rows** from 23 notices published 26 October to 20 November 2026, worth EUR 33.7 million in total. The median award was EUR 712,500, the median discount against the published estimate was 35.4% (range 0.0% to 75.1%) and the median number of bids was 2 (range 1 to 11). 7 awards had a single bidder. 2 rows are flagged `outlier` because the discount is above 60%: they are kept, flagged, so you decide. The five largest awards:

| Notice | Published | Buyer | Winner | Awarded (EUR) | Estimate (EUR) | Discount % | Bids |
|---|---|---|---|---:|---:|---:|---:|
| [743708-2026](https://ted.europa.eu/en/notice/-/detail/743708-2026) | 2026-10-27 | BANCA D'ITALIA | WIND TRE S.p.A. | 6,523,982.48 | 7,742,401.75 | 15.7 | 1 |
| [752211-2026](https://ted.europa.eu/en/notice/-/detail/752211-2026) | 2026-10-29 | Trenord S.r.l. | CONDUENT BUSINESS SOLUTIONS ITALIA S.P.A… | 5,958,000.00 | 6,120,000.00 | 2.6 | 2 |
| [743708-2026](https://ted.europa.eu/en/notice/-/detail/743708-2026) | 2026-10-27 | BANCA D'ITALIA | SIRTI DIGITAL SOLUTIONS S.p.A. | 5,293,006.00 | 6,664,023.10 | 20.6 | 3 |
| [746950-2026](https://ted.europa.eu/en/notice/-/detail/746950-2026) | 2026-10-28 | ACI Mobility SpA | CLARITER SRL | 1,943,732.06 | 7,812,935.65 | 75.1 | 5 |
| [755677-2026](https://ted.europa.eu/en/notice/-/detail/755677-2026) | 2026-10-30 | Regione Autonoma della Sardegna | Athena S.r.l. | 1,710,800.00 | 3,252,350.00 | 47.4 | 2 |

Public example run (25 complete rows, retrieved 23 November 2026): [https://console.apify.com/view/runs/kNeIlFeSqM0TS7sCh](https://console.apify.com/view/runs/kNeIlFeSqM0TS7sCh). The same dataset is also available at [https://api.apify.com/v2/datasets/PYHzInAeGMgV1xNh5/items](https://api.apify.com/v2/datasets/PYHzInAeGMgV1xNh5/items).


## Worked example: Spain, construction works (CPV 45)

A contractor or bid consultant checking Catalan public infrastructure works needs to know how many bids those contracts usually attract, and who wins them. Same tool, with the country set to Spain and a 60-day publication window (`maxNotices` 800), because shorter windows return few complete Spanish construction rows. Spanish buyers in this sample published no estimated value, so this example is about **competition** (number of tenders), not discount.

```json
{
  "countries": [
    "ES"
  ],
  "cpvPrefixes": [
    "45"
  ],
  "lastNDays": 60,
  "excludeFrameworkAgreements": true,
  "onlyCompleteRows": true,
  "maxNotices": 800
}
```

Real result from this input, run against the live TED API on 24 November 2026 (retrieved at 2026-11-24T07:51:43+00:00). After two republished notices were removed — 669058-2026, superseded by 709111-2026, and 700046-2026, republished as 764613-2026 — **11 complete award rows** remain, from 9 notices published 2 October to 18 November 2026, worth EUR 130.2 million in total. The median award was EUR 5,703,561 and the median number of bids was 5 (range 1 to 14; 2 awards had a single bidder). No row had a published estimate, so `discount_pct` is empty on all of them. In notice [709111-2026](https://ted.europa.eu/en/notice/-/detail/709111-2026) (Terrassa Cicle de l'aigua EPEL), TED publishes the same value 2,338,600 EUR on all three lots, as in the original notice: that is not an error of this tool. All 11 complete rows have a Catalan public buyer. The five largest awards:

| Notice | Published | Buyer | Winner | Awarded (EUR) | Bids |
|---|---|---|---|---:|---:|
| [802675-2026](https://ted.europa.eu/en/notice/-/detail/802675-2026) | 2026-11-18 | Infraestructures de la Generalitat de Catalunya, SAU | UTE CRC-AMSA-INFESA | 34,099,159.61 | 11 |
| [768671-2026](https://ted.europa.eu/en/notice/-/detail/768671-2026) | 2026-11-05 | Infraestructures de la Generalitat de Catalunya, SAU | Copcisa, SA & Sacyr Construcción, SA (UTE) | 28,843,181.19 | 11 |
| [764613-2026](https://ted.europa.eu/en/notice/-/detail/764613-2026) | 2026-11-04 | Infraestructures de la Generalitat de Catalunya, SAU | Acciona Construcción, SA & Copcisa, SA (UTE) | 25,754,036.30 | 12 |
| [680120-2026](https://ted.europa.eu/en/notice/-/detail/680120-2026) | 2026-10-02 | Infraestructures de la Generalitat de Catalunya, SAU | Copcisa, SA & Istem, SLU (UTE) | 16,153,951.98 | 13 |
| [781792-2026](https://ted.europa.eu/en/notice/-/detail/781792-2026) | 2026-11-10 | Infraestructures de la Generalitat de Catalunya, SAU | CONSTRUCTORA D'ARO, SA | 8,137,901.41 | 5 |

## Worked example: France, IT services (CPV 72)

Same tool, a different market. 6 of the 13 complete awards in this sample have a published estimate, so this example is about **discount** (how far below the estimate the contract was awarded) next to competition.

```json
{
  "countries": [
    "FR"
  ],
  "cpvPrefixes": [
    "72"
  ],
  "lastNDays": 30,
  "excludeFrameworkAgreements": true,
  "onlyCompleteRows": true,
  "maxNotices": 250
}
```

Real result from this input, run against the live TED API on 1 December 2026 (retrieved at 2026-12-01T06:54:30+00:00). The run returned **13 complete award rows** from 12 notices published 2 November to 1 December 2026, worth EUR 4.8 million in total. The median award was EUR 380,000, the median discount against the published estimate was 19.55% (range 0.0% to 35.2%) and the median number of bids was 2 (range 1 to 11). 3 awards had a single bidder. 6 of the 13 rows had a published estimate, so `discount_pct` is empty on the others. No row was flagged as an outlier, and no republished notice had to be removed. The five largest awards:

| Notice | Published | Buyer | Winner | Awarded (EUR) | Estimate (EUR) | Discount % | Bids |
|---|---|---|---|---:|---:|---:|---:|
| [759658-2026](https://ted.europa.eu/en/notice/-/detail/759658-2026) | 2026-11-02 | Caisse des dépôts | Moody's Analytics | 931,124.00 | 1,200,000.00 | 22.4 | 6 |
| [769717-2026](https://ted.europa.eu/en/notice/-/detail/769717-2026) | 2026-11-05 | CAISSE NATIONALE DE L'ASSURANCE MALADIE | Wolters Kluwer Legal Software France | 644,162.00 | 644,162.00 | 0.0 | 1 |
| [792946-2026](https://ted.europa.eu/en/notice/-/detail/792946-2026) | 2026-11-16 | CH AGEN-NERAC | EMBASE | 588,062.50 | 600,000.00 | 2.0 | 8 |
| [810922-2026](https://ted.europa.eu/en/notice/-/detail/810922-2026) | 2026-11-23 | Conseil Départemental de la Charente | COMFAX | 555,309.00 | 667,000.00 | 16.7 | 5 |
| [798702-2026](https://ted.europa.eu/en/notice/-/detail/798702-2026) | 2026-11-17 | AUTORITE DE SURETE NUCLEAIRE ET DE RADI… | CAP’KIS | 400,000.00 |  |  | 2 |

Public example run (13 complete rows, retrieved 1 December 2026): [https://console.apify.com/view/runs/HEQhY1sjlhCjgEhIo](https://console.apify.com/view/runs/HEQhY1sjlhCjgEhIo). The same dataset is also available at [https://api.apify.com/v2/datasets/e7maCZcos9vFzzn38/items](https://api.apify.com/v2/datasets/e7maCZcos9vFzzn38/items).

## Worked example: Netherlands, construction works (CPV 45)

Same tool, a different market. Dutch construction buyers often publish a winner and a EUR value but not always a bid count, so this example is about **competition** (who wins and against how many bidders) and **market size**. 8 of the 20 complete awards have a published estimate, so discount is shown only on those rows.

```json
{
  "countries": [
    "NL"
  ],
  "cpvPrefixes": [
    "45"
  ],
  "lastNDays": 30,
  "excludeFrameworkAgreements": true,
  "onlyCompleteRows": true,
  "maxNotices": 250
}
```

Real result from this input, run against the live TED API on 4 December 2026 (retrieved at 2026-12-04T06:39:13+00:00). The run returned **20 complete award rows** from 14 notices published 4 November to 1 December 2026, worth EUR 312.6 million in total. One award accounts for EUR 204.4 million of that total: notice [801269-2026](https://ted.europa.eu/en/notice/-/detail/801269-2026) (Gemeente Rotterdam / EnerTrans, district heating in Merwehaven). The figure is the awarded value on the TED notice, not a framework ceiling. The median award was EUR 4,287,500, the median discount against the published estimate was 1.4% (range -34.4% to 99.9%) and the median number of bids was 2 (range 1 to 10). 7 awards had a single bidder. 8 of the 20 rows had a published estimate, so `discount_pct` is empty on the others. One row is flagged `outlier` because the discount is above 60%: notice [835147-2026](https://ted.europa.eu/en/notice/-/detail/835147-2026) (EUR 1,000 awarded against a EUR 1,000,000 estimate, 99.9%), kept, flagged, so you decide. No republished notice had to be removed. The five largest awards:

| Notice | Published | Buyer | Winner | Awarded (EUR) | Estimate (EUR) | Discount % | Bids |
|---|---|---|---|---:|---:|---:|---:|
| [801269-2026](https://ted.europa.eu/en/notice/-/detail/801269-2026) | 2026-11-18 | Gemeente Rotterdam | EnerTrans | 204,400,000.00 | 204,400,000.00 | 0.0 | 1 |
| [774786-2026](https://ted.europa.eu/en/notice/-/detail/774786-2026) | 2026-11-06 | Ons Middelbaar Onderwijs | Burgland Bouw B.V. | 18,286,000.00 |  |  | 5 |
| [804632-2026](https://ted.europa.eu/en/notice/-/detail/804632-2026) | 2026-11-19 | Stichting Talland College | KernBouw B.V. | 14,822,000.00 |  |  | 2 |
| [789474-2026](https://ted.europa.eu/en/notice/-/detail/789474-2026) | 2026-11-12 | Gemeente Rotterdam | SealteQ Noord B.V. | 10,748,453.00 | 8,000,000.00 | -34.4 | 1 |
| [773402-2026](https://ted.europa.eu/en/notice/-/detail/773402-2026) | 2026-11-06 | Stichting Openbaar Onderwijs aan de Amstel | De Geus Bouw B.V. | 10,147,200.00 |  |  | 2 |

Public example run (20 complete rows, retrieved 4 December 2026): [https://console.apify.com/view/runs/9Zzh6lKb1W4Yyifdz](https://console.apify.com/view/runs/9Zzh6lKb1W4Yyifdz). The same dataset is also available at [https://api.apify.com/v2/datasets/NgapYLkovBNpvBbMC/items](https://api.apify.com/v2/datasets/NgapYLkovBNpvBbMC/items).

## Example output

Real rows returned by this Actor from TED for notices published 5–12 November 2026 (`onlyCompleteRows: true`, retrieved 12 November 2026). Values in EUR. Buyer and winner names that were too long for the table are trimmed; the JSON below and the dataset have the full strings.

| Notice | Country | CPV | Buyer | Winner | Awarded | Estimated | Discount % | Bids |
|---|---|---|---|---|---:|---:|---:|---:|
| [786312-2026](https://ted.europa.eu/en/notice/-/detail/786312-2026) | ITA | 45 | Comune di Palazzolo sull'Oglio | EDISON NEXT GOVERNMENT S.r.l. | 9,155,266.00 | 10,740,000.00 | 14.8 | 3 |
| [789092-2026](https://ted.europa.eu/en/notice/-/detail/789092-2026) | ITA | 45 | Città Metropolitana di Firenze | IRES Spa Costruzioni e Restauri | 6,236,040.87 | 8,443,119.77 | 26.1 | 12 |
| [781921-2026](https://ted.europa.eu/en/notice/-/detail/781921-2026) | ITA | 45 | Comune di Milano | Fidea | 5,216,317.75 | 6,510,734.05 | 19.9 | 22 |
| [788436-2026](https://ted.europa.eu/en/notice/-/detail/788436-2026) | ITA | 45 | MINISTERO DIFESA 2 REPARTO GENIO AM | ARTIGIANA ROMANA IMPIANTI… | 4,402,346.00 | 5,726,372.55 | 23.1 | 37 |
| [768883-2026](https://ted.europa.eu/en/notice/-/detail/768883-2026) | ITA | 72 | ENTE AUTONOMO VOLTRNO SRL | Neverhack Italy S.p.A. | 1,375,028.00 | 1,460,000.00 | 5.8 | 11 |
| [789144-2026](https://ted.europa.eu/en/notice/-/detail/789144-2026) | ITA | 72 | Gare Amiu Genova | Exprivia S.p.A. | 759,500.00 | 1,260,000.00 | 39.7 | 4 |
| [768671-2026](https://ted.europa.eu/en/notice/-/detail/768671-2026) | ESP | 45 | Infraestructures de la Generalitat de Catalunya | Copcisa, SA & Sacyr Construcción, SA (UTE) | 28,843,181.19 | – | – | 11 |
| [769193-2026](https://ted.europa.eu/en/notice/-/detail/769193-2026) | ESP | 72 | Ajuntament de Tortosa | ECITYCLIC ESPUBLICO S.L. | 750,478.28 | – | – | 1 |
| [786395-2026](https://ted.europa.eu/en/notice/-/detail/786395-2026) | DEU | 45 | Verbandsgemeindeverwaltung Zell (Mosel) | Estrich Schlag GmbH | 507,919.21 | 826,500.00 | 38.5 | 7 |
| [785145-2026](https://ted.europa.eu/en/notice/-/detail/785145-2026) | DEU | 45 | Gemeinde Ostseebad Boltenhagen | Jolitz und Söhne Garten- und Landschaftsbau GmbH | 480,759.00 | 549,998.00 | 12.6 | 4 |

CPV 45 is construction works; CPV 72 is IT services. Italian rows and the two German construction awards include a discount because the buyer published an estimate in EUR. The two Spanish rows have no discount because the buyer published no estimate.

One full row:

```json
{
  "notice_id": "786312-2026",
  "url": "https://ted.europa.eu/en/notice/-/detail/786312-2026",
  "row": 1,
  "rows_in_notice": 1,
  "country": "ITA",
  "cpv_division": [
    "45"
  ],
  "buyer": "Comune di Palazzolo sull'Oglio",
  "winner": "EDISON NEXT GOVERNMENT S.r.l.",
  "awarded_value": 9155266.0,
  "awarded_currency": "EUR",
  "awarded_value_eur": 9155266.0,
  "estimated_value": 10740000.0,
  "estimated_currency": "EUR",
  "estimated_value_eur": 10740000.0,
  "discount_pct": 14.8,
  "tenders_received": 3,
  "publication_date": "2026-11-12",
  "award_date": "2026-11-09",
  "framework_agreement": false,
  "lot_alignment": "direct",
  "completeness": "complete",
  "is_complete": true,
  "outlier": false,
  "outlier_flags": [],
  "retrieved_at": "2026-11-12T06:52:49+00:00",
  "source": "Source: TED, European Union; modified from the original",
  "licence": "Commission Decision 2011/833/EU"
}
```

Export as JSON, CSV or Excel. The dataset has three views: **Overview**, **Competition & discount**, **Provenance**.

## Use cases

### 1. Bid / no-bid and pricing benchmarks for contractors

Before you decide whether to bid, run the Actor for your country and CPV over a recent publication window. Filter to lots of a similar size with `minValue` or `awarded_value_eur`. `discount_pct` shows how far the winning bid came in below the buyer's estimate; `tenders_received` shows how many firms competed. That is a pricing and competition benchmark you can use to judge whether a new tender is worth entering, and roughly where a competitive offer sits. Set `onlyCompleteRows: true` to keep only awards that include a winner, a EUR value and a bid count. Discount analysis is strongest where buyers publish an estimate (most often Italy in the default countries).

### 2. Competitor win tracking

Export the dataset and filter the `winner` column for the suppliers you want to watch. You see which buyers they win with, in which country and CPV, at what awarded value, at what discount, and against how many bids. Each row has a `url` back to the official TED notice, so you can open the procedure before you act on a result.

### 3. Procurement market sizing

Sum `awarded_value_eur` for a publication window, country and CPV to size recent awarded spend in a sector. Framework agreements are excluded by default, because those figures are ceilings, not spend. Group by `buyer` to see which contracting authorities award the most work, or by `winner` to see how concentrated the supplier side is. Use `minValue` if you only want contracts above a threshold.

## Pricing

Pay per result: **$3 per 1,000 rows** ($0.003 per row), plus **$0.00005 per run start**. No platform usage charge on top.

Worked example: **10,000 rows ≈ $30.00** (10,000 × $0.003) + $0.00005 for the run. A daily schedule of 30 runs adds $0.0015 in start fees.

What the five public example runs above would cost at this price (rows × $0.003 + $0.00005 start fee):

| Example run | Rows | Cost |
|---|---:|---:|
| Italy, CPV 45, 18 Nov 2026 | 15 | $0.045 |
| Germany, CPV 45, 20 Nov 2026 | 29 | $0.087 |
| Italy, CPV 72, 23 Nov 2026 | 25 | $0.075 |
| France, CPV 72, 1 Dec 2026 | 13 | $0.039 |
| Netherlands, CPV 45, 4 Dec 2026 | 20 | $0.060 |

All five together: 102 rows, about $0.31. Doing the same by hand means opening each TED notice, finding the winner, the awarded value, the estimate and the number of bids, then computing the discount, row by row.

To control cost, set `onlyCompleteRows: true` (pay only for rows with winner, value and bids), use `minValue`, or set `maxNotices`.

## FAQ

### Which countries and sectors are covered?
Any buyer country and CPV prefix you enter; the defaults are IT, ES, DE and CPV 45 and 72. Only standard contract-award notices published on TED are included. Below-threshold national tenders are not on TED.

### How complete is the data?
It depends on what buyers publish. The estimated value (needed for the discount) is present in roughly 90–95 % of Italian awards, 27–40 % of Spanish and 8–10 % of German ones, so discount analysis is strongest for Italy. Winner and number of bids are sometimes missing too: check `completeness` or use `onlyCompleteRows`.

### How fresh is the data?
Every run queries the TED API live; `retrieved_at` records when. To get a rolling feed, schedule a daily run with `lastNDays: 2`.

### Is it legal to use this data?
Yes. TED is official EU open data published by the Publications Office of the European Union, reused under Commission Decision 2011/833/EU, which allows commercial reuse with attribution. Each row carries the attribution in `source`; keep it if you republish. Results can contain personal names, so handle them under GDPR. This Actor is not affiliated with the EU.

### Why do some rows have a discount above 60 %?
Usually a data-entry error by the buyer (for example an estimate in the wrong unit). These rows are flagged in `outlier_flags`, not corrected or removed.

### Why is the awarded value empty on some German rows?
The buyer published a placeholder (`-1`, `0`, `0.01` or `1`) instead of the value. In a 30-day test on German IT services (CPV 72, 26 November 2026), 7 of 21 rows that looked complete had a placeholder value or bid count; they are now `null`, flagged in `outlier_flags`, and no longer returned when `onlyCompleteRows` is on. Open the `url` to check the notice.

### Are non-EUR values converted?
Yes, by default. A value in another currency (for example PLN) is converted to EUR with the ECB euro reference rate of the award day (the contract conclusion date). If the notice has no award date, the publication date is used and the row is flagged `fx_date_is_publication_date`. If that day has no ECB rate (weekend, TARGET holiday), the last previous day with a rate is used. The original value stays in `awarded_value` / `awarded_currency`. Each converted row also carries `fx_rate` (units of the currency for 1 EUR), `fx_rate_date`, `fx_date_basis` (`award_date` or `publication_date`) and `fx_source`. If no rate can be found, the EUR value stays `null` and the row is flagged `fx_rate_unavailable_awarded` or `fx_rate_unavailable_estimated`. Set `convertToEur: false` in the input to switch the conversion off. Rates come from the ECB Data Portal (data-api.ecb.europa.eu) and are cached per currency.

## Need another country, sector or format?

Everything is set in the input: countries, CPV prefixes, publication window, minimum value, complete rows only. For a feed on a schedule, use Apify Schedules on this Actor, or call it from your own code with the Apify API. The dataset page exports JSON, CSV, Excel, XML and HTML.

## Call it from code or from an AI agent

~~~
POST https://api.apify.com/v2/acts/mirkotornani~ted-eu-contract-awards-clean/run-sync-get-dataset-items
Authorization: Bearer <APIFY_TOKEN>
{"countries": ["IT"], "cpvPrefixes": ["45"], "lastNDays": 14, "onlyCompleteRows": true}
~~~

An AI agent can also run this Actor through the Apify MCP server (https://mcp.apify.com). An agent without an Apify account can pay per run by buying a prepaid token through Apify's Agent General Interface, see https://docs.apify.com/agents/payments (an experimental feature run by Apify). A downloadable sample of complete rows is at https://aboringbot.com/samples/awards_sample.csv.

---
Built by [ABoringBot](https://aboringbot.com).
