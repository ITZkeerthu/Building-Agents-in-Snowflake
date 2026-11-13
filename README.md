# Campaign Studio Pro (Streamlit UI)

Streamlit front end for a campaign-intelligence assistant: login screen, campaign chat,
interactive charts (Plotly) and a creative workspace, with switchable colour themes.

## Run

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Layout

- `app.py` – the Streamlit app (login, sidebar, chat screen, creative workspace, dynamic CSS).
- `theme_config.py` – built-in default themes (fallback).
- `themes.json` – editable themes loaded at start-up; written atomically by the app.
- `animations-lottie/` – Lottie/loading animations.
- `backend/` – design notes on the planned agent architecture.
- `tests/` – theme consistency tests (`python -m pytest tests`).

## Themes

Each theme must define the same set of colour keys (hex colours or `transparent`);
`tests/test_themes.py` enforces this for both `theme_config.py` and `themes.json`.
