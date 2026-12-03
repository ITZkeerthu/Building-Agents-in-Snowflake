# Building Agents in Snowflake

A Streamlit front end and architecture blueprint for a **multi-agent campaign-intelligence assistant** designed to run on **Snowflake Cortex Agents**.

You describe a product launch in chat. A team of agents (Web, Business Analyst, Visual-Aide, then Creative) researches the market, builds a strategy, picks the right interactive visualizations, and produces creative assets you can refine and download.

> **Project status: UI prototype + design docs.**
> `app.py` is a fully clickable Streamlit prototype. The agent workflow, chart data and creative assets in it are **simulated** (hard-coded/demo data with timed steps), and the app makes **no Snowflake connection**. The Snowflake side (Cortex Agents, Cortex Search, Cortex Analyst semantic views, schemas and stages) is designed in [`backend/`](backend/) but not yet implemented. The UI runs locally with no credentials.

---

## Screenshots

| Login | Multi-agent workflow |
|---|---|
| ![Login](docs/screenshots/login.png) | ![Agent workflow](docs/screenshots/agent-workflow.png) |

**Campaign insights:** strategy flashcard, competitor radar and price distribution (Plotly, each with a table view)
![Campaign insights](docs/screenshots/campaign-insights.png)

| Q4 Holiday Promo conversation | Creative workspace |
|---|---|
| ![Holiday promo](docs/screenshots/holiday-promo.png) | ![Creative workspace](docs/screenshots/creative-workspace.png) |

**Theme switching** (Cyberpunk shown; themes are editable live from the sidebar)
![Cyberpunk theme](docs/screenshots/theme-cyberpunk.png)

---

## What the app does

**1. Login.** A styled login card. It is a placeholder: any input logs you in.

**2. Campaign Intelligence (chat screen)**
- Chat input with an **📎 Attach** popover for uploading inventory CSVs/assets.
- On a new prompt, a **Multi-Agent Workflow** status panel steps through the pipeline:
  - 🌐 Web Agent extracts keywords and scrapes DuckDuckGo for trends
  - 💾 context is embedded and stored for retrieval (RAG)
  - 💼 Business Analyst Agent reads the context and synthesizes a strategy, deciding whether visuals are needed
  - 🎨 Visual-Aide Agent builds Plotly charts
- The response is rendered as structured UI components rather than plain text:
  - **Strategic flashcard**: key shift, market gap, primary action
  - **Brand Competition Leveler**: Plotly radar chart with a 📋 table tab
  - **Market Price Distribution**: Plotly area chart with a range slider and a table tab
  - **Budget slider** with an expected-reach metric
  - **Metadata bar**: time to answer, prompt/completion tokens, agents used
- Two seeded conversations in **History**: *Gen-Z Footwear* (full analysis) and *Holiday Promo* (channel-mix flashcard).

**3. Creative Workspace.** Opened with **✨ Generate Creative Assets**. Contains cards for the hero video ad, visual identity/colour palette, key visuals/posters, audio, and storyboard. Each card has its own refine-chat box and download button, plus **Download All (.zip)**. The assets are placeholders for now.

**Sidebar**
- Theme picker: *Midnight Dark*, *Clean Light*, *Cyberpunk*, *WPP Dark*.
- Model settings (chat model / creative model, built-in vs custom API key). These are UI only and not wired to a model yet.
- Projects, chat history, and **New Campaign**.
- **🛠️ Live Theme Editor**: edit every colour of the active theme with colour pickers. Changes are saved atomically to `themes.json` and applied immediately.

---

## Target architecture (Snowflake)

The design in `backend/` makes **Snowflake the governed data, knowledge and agent layer**. Streamlit stays the presentation layer, with a thin orchestration service in between.

```text
Streamlit UI  (chat · cards · Plotly charts · sliders · creative workspace)
      │
      ▼
Conversational Orchestrator  (intent, conversation state, routing)
      │
      ├── Web Agent ───────────────┐   search / scrape / source tracking
      ├── Data & Business Analyst  │   market, competitors, sentiment, trends
      └── Visual-Aide Agent        │   chooses & builds Plotly charts, tables, cards
                                   ▼
            Campaign Knowledge Layer  (Cortex Search RAG, per-campaign isolation)
                                   │
                                   ▼
            Campaign Strategist → Creative Director → Video / Image / Audio agents
                                   │
                                   ▼
                     Creative Workspace + asset refinement chat
```

Snowflake building blocks used in the design:

| Need | Snowflake feature |
|---|---|
| Agent runtime (model + tools + instructions) | **Cortex Agents** |
| RAG over scraped/ingested documents | **Cortex Search** |
| Text-to-SQL over structured marketing data | **Cortex Analyst** + semantic views |
| Building and deploying agents/schemas | **Cortex Code (CoCo) CLI** (the dev interface, not the runtime) |
| Lottie files, research files, generated assets, exports | Internal **stages** |
| Themes, icons, plot templates | `CONFIG` schema tables |

Proposed database layout: `CAMPAIGN_DB` with schemas `RAW`, `KNOWLEDGE`, `ANALYTICS`, `SEMANTIC`, `CAMPAIGNS`, `CREATIVE`, `CONFIG` and `AGENTS`.

Further reading in this repo:
- [`backend/documentation.md`](backend/documentation.md): full architecture, the structured UI-response schema, the response primitives (cards, plots, tables, sliders), the Snowflake layout, and the Gen-Z footwear end-to-end test case.
- [`backend/stages.md`](backend/stages.md): a phased build plan in Cortex Code: infrastructure discovery, database design, semantic layer, RAG, agent definitions, the Visual-Aide agent, agent creation, and infrastructure-as-code.

---

## Run locally

Requires Python 3.9+. No Snowflake account is needed for the UI.

```bash
git clone https://github.com/ITZkeerthu/building-agents-in-snowflake.git
cd building-agents-in-snowflake
pip install -r requirements.txt
streamlit run app.py
```

Open http://localhost:8501, click **Log In**, then either pick a chat under **History** or type a prompt.

> The Lottie animations are rendered with the `dotlottie-player` web component loaded from `unpkg.com`, so they need internet access in the browser.

### Tests

```bash
pip install pytest
python -m pytest -q tests
```

`tests/test_themes.py` checks that every theme in `theme_config.py` and `themes.json` has the same colour keys, that every value is a hex colour or `transparent`, and that body text keeps at least a 4.5:1 (WCAG AA) contrast ratio against its background. CI (`.github/workflows/ci.yml`) runs these tests and a compile check on every push and pull request.

---

## Project layout

```text
app.py                 Streamlit app: login, sidebar, chat screen, creative workspace, dynamic CSS theming
theme_config.py        Built-in default themes (fallback if themes.json is missing or invalid)
themes.json            Editable themes loaded at start-up and written by the Live Theme Editor
animations-lottie/     .lottie / .json animations (empty-state, loading)
backend/               Architecture and Snowflake build-plan docs
docs/screenshots/      README screenshots
tests/                 Theme consistency tests
.streamlit/config.toml Base Streamlit theme
.github/workflows/     CI
```

## Theme format

Each theme is a flat map of colour keys, all of which are required:

`app_background`, `sidebar_background`, `card_background`, `chat_input_bg`, `text_primary`, `text_secondary`, `sidebar_text`, `chat_input_text`, `accent_primary`, `accent_secondary`, `button_primary_bg`, `button_primary_text`, `button_secondary_bg`, `button_secondary_text`, `sidebar_border`, `card_border`, `chat_input_border`, `button_secondary_border`

To add a theme, copy an existing block in `themes.json` and change the colours. It appears in the sidebar picker on the next reload.

---

## Roadmap

- [ ] Replace the simulated workflow with calls to deployed Cortex Agents (via the Snowflake Python connector / Snowpark)
- [ ] Cortex Search service over ingested web research (per-campaign RAG)
- [ ] Marketing semantic view for Cortex Analyst
- [ ] Visual-Aide agent returning a structured chart spec that the UI renders with Plotly
- [ ] Real authentication in place of the placeholder login
- [ ] Wire the model settings and creative-asset generation to real models
- [ ] Load themes, icons and Lottie assets from Snowflake (`CONFIG` schema + stages)
