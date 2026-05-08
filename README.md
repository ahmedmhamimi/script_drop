# ScriptDrop

**YouTube Script Writer for Creators — One-time payment, no account needed.**

Domain: https://scriptdrop.vamimi.com  
Stack: FastAPI · Groq (Llama-3.3-70b) · Jinja2 · Tailwind CSS · Vanilla JS · Gumroad · Vercel

## Quick Start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in your keys
python run.py
```

## Environment Variables

| Variable | Description |
|---|---|
| GROQ_API_KEY | From https://console.groq.com |
| GROQ_MODEL | Default: llama-3.3-70b-versatile |
| GUMROAD_ACCESS_TOKEN | Gumroad Settings → Advanced |
| GUMROAD_PRODUCT_ID | Your product permalink |
| GUMROAD_PRODUCT_URL | Full Gumroad checkout URL |
| DEBUG | Must be False in production |
| ALLOWED_HOSTS | Comma-separated hostnames |

## Security Audit

```bash
pip install pip-audit && pip-audit
```

## Deploy

```bash
npm i -g vercel && vercel --prod
```

Add all env vars in Vercel dashboard → Settings → Environment Variables.

Built by Ahmed Mohamed Hamimi · a.mhamimi@outlook.com
