# IPSO Avocats — AI Chatbot Demo

A branded AI chatbot demo for [ipso.pro](https://ipso.pro), built with Streamlit and the Claude API.

## Features

- IPSO brand colors & typography (navy `#1A2340`, gold `#C5A46B`)
- GDPR consent screen
- FAQ knowledge base (trademarks, copyright, new technologies)
- Qualifying questions flow
- Lead capture form with GDPR checkbox
- Escalation to the firm (phone + email)
- Admin sidebar showing captured leads
- Quick-reply suggestion chips
- Powered by Claude AI

## Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Configure your API key
cp .env.example .env
# then edit .env and add your real ANTHROPIC_API_KEY

# Run locally
streamlit run app.py
```

Alternatively, set the key directly as an environment variable:

```bash
export ANTHROPIC_API_KEY=your_key_here
streamlit run app.py
```

## Deploy to Streamlit Cloud (free)

1. Push this folder to a GitHub repo.
2. Go to [share.streamlit.io](https://share.streamlit.io).
3. Connect your GitHub repo.
4. Add `ANTHROPIC_API_KEY` in the app's Secrets section.
5. Deploy — get a public URL in a couple of minutes.

## Notes

- The chatbot responds in French only.
- It never gives formal legal advice — only orientation, then escalates to the firm.
- Lead data is stored in Streamlit session state (in-memory demo only) — nothing is persisted to a database. For production use, connect the lead capture form to a real database or CRM.
- The "Leads capturés" admin sidebar is **not password-protected** — it's visible to anyone who opens the app. This is acceptable for an in-memory demo but should be gated behind authentication before any real production or client-facing use.

## License

MIT — see [LICENSE](LICENSE).
