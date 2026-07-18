# Daily News Telegram Bot

Ogni giorno il programma legge feed RSS, filtra e deduplica le notizie recenti, fa creare a un
LLM OpenAI un breve riepilogo in italiano e lo invia tramite un bot Telegram. GitHub Actions lo
esegue sempre alle **08:00 locali**: il workflow usa il fuso `Europe/Rome`, quindi segue
automaticamente anche il cambio dell'ora.

## 1. Crea il bot Telegram

1. Apri una chat con `@BotFather`, esegui `/newbot` e conserva il token.
2. Scrivi almeno un messaggio al nuovo bot (per esempio `/start`). Un bot non può iniziare da solo
   una conversazione privata.
3. Visita `https://api.telegram.org/bot<TOKEN>/getUpdates` e copia il valore numerico `chat.id`.

Per un canale, aggiungi il bot come amministratore e puoi usare `@nomecanale` come chat ID.

## 2. Configura GitHub

Carica questi file in un repository GitHub. In **Settings → Secrets and variables → Actions**, crea
tre *Repository secrets*:

- `OPENAI_API_KEY`
- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_CHAT_ID`

Non inserire mai questi valori nel codice o in `.env.example`.

Apri poi **Actions → Daily news digest → Run workflow** per il primo test. Dopo il test, il workflow
partirà automaticamente ogni giorno alle 08:00, fuso `Europe/Rome`. Puoi cambiare l'ora nel file
`.github/workflows/daily-news.yml`.

## Esecuzione locale (facoltativa)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Esporta le variabili di `.env` nella shell e avvia:

```bash
set -a; source .env; set +a
python news_bot.py
```

## Personalizzazione

Le variabili facoltative sono documentate in `.env.example`. In particolare, `RSS_FEEDS` accetta
URL separati da virgole e `NEWS_LIMIT` stabilisce quante notizie inviare al modello. In GitHub
Actions puoi aggiungerle alla sezione `env` del workflow.

Il modello predefinito è `gpt-5.6-luna`, scelto per contenere il costo di un semplice riepilogo.
Ogni esecuzione effettua una singola chiamata OpenAI.
