# 💌 The Loft Line (Re: Landline Episode)
https://loftlandline.streamlit.app/ 

A funny, unofficial fan-made Streamlit advice column powered by Claude. Describe an
awkward situation and get five answers inspired by Jess, Schmidt, Nick, Cece, and
Winston. Sorry Coach!

The prompt requests newly written advice based on broad personality descriptions and
prohibits copied dialogue, catchphrases, and episode scenes. This project is not
affiliated with or endorsed by *New Girl* or its rights holders.

This project is also an experiment in Python, prompt design, structured API output,
and differentiating several personalities within a single Claude response.

## Run it in VS Code

Open the project folder in VS Code, open **Terminal → New Terminal**, and run:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
cp .env.example .env
```

Open `.env` and replace `your-key-here` with an Anthropic API key. Then start the app:

```bash
streamlit run app.py
```

Streamlit will show a local address, usually `http://localhost:8501`. Without an API
key, the app still opens and displays built-in demo responses.

## Streamlit Community Cloud

Add `ANTHROPIC_API_KEY` in the app's **Settings → Secrets**. Streamlit exposes secrets
differently from local environment variables, so the simplest deployment setup is to
add this small block near the top of `app.py` if needed:

```python
if "ANTHROPIC_API_KEY" in st.secrets:
    os.environ["ANTHROPIC_API_KEY"] = st.secrets["ANTHROPIC_API_KEY"]
```

Never commit `.env` or `.streamlit/secrets.toml`.
