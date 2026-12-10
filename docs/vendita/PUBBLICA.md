# Pubblicare la PR #1 (passi per Mirko)

Niente di questo è stato fatto da Jarvis: nessun merge, nessun deploy, nessun push su Apify.
Clone locale assunto in D:/AI/ABoringBot. Nelle note che ho trovato (AI_MAP.md) non c'è un percorso locale per ABoringBot, quindi **non è verificato**: se il tuo clone è altrove, cambia il percorso.

Comandi per PowerShell 5.1: una riga ciascuno, senza numerazione, con ; e slash in avanti.

## Prima di cominciare: due cose da sapere

- Il repo GitHub non ha un branch main. Il branch di default è claude/init-cf-worker-d1-qsjJg, ed è la base della PR #1. Il merge va fatto lì.
- Il sito aboringbot.com non risulta essere un progetto Cloudflare Pages. La configurazione trovata sul box (/workspace/aboringbot/deploy/wrangler.jsonc) descrive un **Worker** di nome aboringbot con asset statici (assets.directory = ./public) e domini aboringbot.com e www.aboringbot.com. Il comando giusto è quindi npx wrangler deploy, non npx wrangler pages deploy. Il nome è aboringbot. Questa cartella di deploy non è nel repo GitHub.
- Il codice dell'Actor TED è in apify/ted-eu-contract-awards-clean dentro il repo (prima era solo in cartelle locali del box).

## 1. Merge della PR

Apri https://github.com/mtornani/ABoringBot/pull/1 e controlla che il check pytest sia verde. Poi premi Merge.

In locale, dopo il merge:

cd D:/AI/ABoringBot; git checkout claude/init-cf-worker-d1-qsjJg; git pull

Test in locale (facoltativo):

cd D:/AI/ABoringBot; python -m pytest -q tests

## 2. Sito aboringbot.com (Worker aboringbot)

Il sito proposto è in site-proposta/public del repo. Va copiato nella cartella di deploy che hai sul PC, cioè quella che contiene wrangler.jsonc (sul box è /workspace/aboringbot/deploy; sul PC non l'ho verificata). L'esempio sotto usa D:/AI/aboringbot-deploy: sostituiscila con la tua.

cd D:/AI/ABoringBot; git fetch origin; git checkout jarvis/aboringbot-vendita-self-serve; git pull

Copy-Item -Recurse -Force D:/AI/ABoringBot/site-proposta/public/* D:/AI/aboringbot-deploy/public/

cd D:/AI/aboringbot-deploy; npx wrangler deploy

Poi apri https://aboringbot.com e controlla: pulsanti verso Apify, campione CSV, prezzi, blocco Evidence con i numeri del 10/12. In Search Console invia di nuovo https://aboringbot.com/sitemap.xml.

La cartella di deploy sul box contiene anche e906aa996adfb58d91cca3e9aaaa75ef.txt e index_v1.html / index_v2.html. La copia sopra non li tocca (sovrascrive solo i file con lo stesso nome).

## 3. Actor su Apify (README e codice)

Nella cartella dell'Actor dentro il repo ci sono il README proposto e il codice con la conversione in EUR e i ritentativi sugli errori di rete.

cd D:/AI/ABoringBot/apify/ted-eu-contract-awards-clean; apify push --version=1.0 --build-tag=latest

In alternativa, in Apify Console: Development, My Actors, ted-eu-contract-awards-clean, Source: incolla il README e premi Build. La nuova build sarà la 1.0.14 (non cambiare version in actor.json, resta 1.0).

Non cambiare il prezzo.

Se pubblichi il codice, il nuovo input convertToEur (default true) compare nello schema. Le righe convertite avranno i campi fx_rate, fx_rate_date, fx_date_basis, fx_source.

## 4. Rigenerare il campione quando serve

Scarica da TED e dalla BCE, non pubblica niente:

cd D:/AI/ABoringBot; python tools/make_sample.py site-proposta/public/samples 2026-11-24 2026-12-09
