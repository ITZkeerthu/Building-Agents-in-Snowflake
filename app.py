import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import time
import json
import os

from theme_config import load_themes as _load_themes, save_themes as _save_themes, invalid_color_keys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
THEMES_PATH = os.path.join(BASE_DIR, 'themes.json')


def load_themes():
    return _load_themes(THEMES_PATH)


def save_themes(themes):
    _save_themes(themes, THEMES_PATH)


THEMES = load_themes()

# ==========================================
# PAGE CONFIG & STATE
# ==========================================
st.set_page_config(page_title="Campaign Studio Pro", layout="wide", initial_sidebar_state="expanded")

if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'current_screen' not in st.session_state:
    st.session_state.current_screen = 'screen1'
if 'generating' not in st.session_state:
    st.session_state.generating = False
if st.session_state.get('theme') not in THEMES:
    st.session_state.theme = 'Midnight Dark' if 'Midnight Dark' in THEMES else next(iter(THEMES))

# ==========================================
# DYNAMIC CSS ENGINE
# ==========================================
t = THEMES[st.session_state.theme]

st.markdown(f"""
<style>
    /* =========================================
       STREAMLIT ROOT VARIABLES
       ========================================= */
    :root {{
        --primary-color: {t['accent_primary']} !important;
        --background-color: {t['app_background']} !important;
        --secondary-background-color: {t['sidebar_background']} !important;
        --text-color: {t['text_primary']} !important;
    }}

    /* =========================================
       GLOBAL APP & TYPOGRAPHY
       ========================================= */
    .block-container {{
        padding-top: 1rem !important;
        padding-bottom: 1rem !important;
    }}
    .stApp, .stApp > header {{ 
        background-color: {t['app_background']} !important; 
        color: {t['text_primary']} !important; 
    }}
    .custom-title {{ color: {t['text_primary']}; font-size: 16px; font-weight: 600; margin-bottom: 8px; display: flex; align-items: center; gap: 8px; }}
    .custom-subtext {{ color: {t['text_secondary']}; font-size: 13px; margin-bottom: 12px; }}
    .metadata-bar {{ font-size: 12px; color: {t['text_secondary']}; margin-top: -10px; margin-bottom: 20px; border-top: 1px dashed {t['card_border']}; padding-top: 8px; display:flex; gap:16px; }}
    
    /* =========================================
       SIDEBAR
       ========================================= */
    [data-testid="stSidebar"] {{ 
        background-color: {t['sidebar_background']} !important; 
        border-right: 1px solid {t['sidebar_border']} !important; 
    }}
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3, 
    [data-testid="stSidebar"] label, [data-testid="stSidebar"] .stMarkdown p {{ 
        color: {t['sidebar_text']} !important; 
    }}
    [data-testid="stSidebar"] .stButton > button {{
        border-color: {t['sidebar_background']} !important;
        background-color: transparent !important;
        justify-content: flex-start !important;
        padding-left: 0px !important;
        box-shadow: none !important;
    }}
    [data-testid="stSidebar"] .stButton > button:hover {{
        background-color: rgba(255, 255, 255, 0.05) !important;
    }}
    [data-testid="stSidebar"] .stButton > button * {{
        justify-content: flex-start !important;
        text-align: left !important;
    }}
    [data-testid="stSidebar"] .stButton > button[kind="primary"] {{
        background-color: {t['accent_primary']}20 !important; /* Slight highlight for active chat */
        color: {t['accent_primary']} !important;
        border-color: transparent !important;
        padding-left: 10px !important;
        border-left: 3px solid {t['accent_primary']} !important;
    }}
    
    /* =========================================
       CARDS & BORDERS (BULLETPROOF)
       ========================================= */
    /* Target any Streamlit element that applies an inline border */
    div[style*="border: 1px solid"], 
    div[data-testid="stVerticalBlockBorderWrapper"] > div {{
        border: 2px solid {t['card_border']} !important;
        background-color: {t['card_background']} !important;
        border-radius: 8px !important;
    }}
    
    /* =========================================
       CHAT INPUT & POPOVERS
       ========================================= */
    div[data-testid="stChatInput"] {{ background-color: transparent !important; }}
    div[data-testid="stChatInput"] > div {{
        background-color: {t['chat_input_bg']} !important;
        border: 2px solid {t['chat_input_border']} !important;
    }}
    div[data-testid="stChatInput"] textarea {{
        background-color: transparent !important;
        color: {t['chat_input_text']} !important;
        -webkit-text-fill-color: {t['chat_input_text']} !important;
    }}
    div[data-testid="stChatInput"] button {{ color: {t['accent_primary']} !important; }}
    div[data-testid="stChatInput"] svg {{ fill: {t['accent_primary']} !important; color: {t['accent_primary']} !important; }}
    
    div[data-testid="stPopoverBody"] {{
        background-color: {t['card_background']} !important;
        border: 2px solid {t['card_border']} !important;
    }}
    div[data-testid="stPopoverBody"] * {{ color: {t['text_primary']} !important; }}
    
    /* =========================================
       BUTTONS
       ========================================= */
    button[kind="primary"] {{ 
        background-color: {t['button_primary_bg']} !important; 
        color: {t['button_primary_text']} !important; 
        border: none !important; 
    }}
    button[kind="primary"] * {{ color: {t['button_primary_text']} !important; }}
    
    button[kind="secondary"] {{ 
        background-color: {t['button_secondary_bg']} !important; 
        color: {t['button_secondary_text']} !important; 
        border: 1px solid {t['button_secondary_border']} !important; 
    }}
    button[kind="secondary"]:hover {{ border-color: {t['accent_primary']} !important; }}
    
    /* =========================================
       SLIDERS & TABS
       ========================================= */
    /* Root variables usually fix this, but these add absolute override assurance */
    div.stSlider > div[data-baseweb="slider"] > div > div > div {{ background-color: {t['accent_primary']} !important; }}
    div.stSlider > div[data-baseweb="slider"] div[role="slider"] {{ background-color: {t['accent_primary']} !important; border-color: {t['accent_primary']} !important; }}
    
    button[data-baseweb="tab"][aria-selected="true"] * {{ color: {t['accent_primary']} !important; font-weight: bold; }}
    div[data-baseweb="tab-highlight"] {{ background-color: {t['accent_primary']} !important; }}
    
    /* =========================================
       CHAT MESSAGES FIX
       ========================================= */
    div[data-testid="stChatMessageContent"] * {{ color: {t['text_primary']} !important; }}
    div[data-testid="stChatMessageContent"] {{ background-color: transparent !important; }}
</style>
""", unsafe_allow_html=True)

# ==========================================
# LOGIN PAGE
# ==========================================
if not st.session_state.logged_in:
    _, center_col, _ = st.columns([1, 1, 1])
    with center_col:
        st.markdown("<br><br><br><br>", unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown(f"<h2 style='text-align:center; color:{t['text_primary']};'>🔐 Login to Studio</h2>", unsafe_allow_html=True)
            st.text_input("Email", placeholder="user@enterprise.com")
            st.text_input("Password", type="password", placeholder="••••••••")
            if st.button("Log In", use_container_width=True, type="primary"):
                st.session_state.logged_in = True
                st.rerun()
    st.stop()

# ==========================================
# SIDEBAR
# ==========================================
with st.sidebar:
    st.markdown(f"<h2 style='color:{t['sidebar_text']};'>💬 Studio</h2>", unsafe_allow_html=True)
    
    st.selectbox("🎨 Theme", list(THEMES.keys()), key='theme')
    
    st.markdown("### ⚙️ Model Settings")
    st.selectbox("Chat Model", ["GPT-4o", "Claude 3.5 Sonnet", "Gemini 1.5 Pro"])
    st.selectbox("Creative Model", ["DALL-E 3", "Midjourney V6", "Stable Diffusion 3"])
    
    auth_mode = st.radio("API Auth Mode", ["Built-in (Enterprise)", "Custom API Key"])
    if auth_mode == "Custom API Key":
        st.text_input("OpenAI/Anthropic Key", type="password", placeholder="sk-...")
        
    st.markdown("---")
    if 'active_chat' not in st.session_state:
        st.session_state.active_chat = None

    st.markdown("### 📁 Projects")
    if st.button("➕ New Campaign", use_container_width=True):
        st.session_state.chat_messages = []
        st.session_state.is_thinking = False
        st.session_state.active_chat = None
        st.session_state.current_screen = 'screen1'
        st.rerun()
    st.button("📂 Q3 Launches", use_container_width=True)
    st.button("📂 Rebrand Initiative", use_container_width=True)
    
    st.markdown("### 🕒 History")
    if st.button("💬 Gen-Z Footwear", use_container_width=True, type="primary" if st.session_state.active_chat == "gen_z" else "secondary"):
        st.session_state.chat_messages = [{"role": "user", "content": "Let's design a footwear campaign for a Gen-Z comfort + durability launch. I need audience insights, competitor analysis, and a budget recommendation."}]
        st.session_state.is_thinking = False
        st.session_state.active_chat = "gen_z"
        st.session_state.current_screen = 'screen1'
        st.rerun()
        
    if st.button("💬 Holiday Promo", use_container_width=True, type="primary" if st.session_state.active_chat == "holiday" else "secondary"):
        st.session_state.chat_messages = [{"role": "user", "content": "What is the optimal channel mix and budget allocation for our upcoming Q4 Holiday Promo?"}]
        st.session_state.is_thinking = False
        st.session_state.active_chat = "holiday"
        st.session_state.current_screen = 'screen1'
        st.rerun()
    
    st.markdown("---")
    with st.expander("🛠️ Live Theme Editor"):
        st.markdown(f"Editing: **{st.session_state.theme}**")
        with st.form("theme_editor_form"):
            new_theme_data = {}
            for key, val in THEMES[st.session_state.theme].items():
                if val == "transparent" or not str(val).startswith("#") or len(str(val)) not in [4, 7]:
                    new_theme_data[key] = st.text_input(key.replace("_", " ").title(), value=val)
                else:
                    new_theme_data[key] = st.color_picker(key.replace("_", " ").title(), value=val)
            
            if st.form_submit_button("💾 Save & Apply to " + st.session_state.theme, use_container_width=True):
                bad = invalid_color_keys(new_theme_data)
                if bad:
                    st.error("Use a hex color (e.g. #1F2937) or 'transparent' for: "
                             + ", ".join(k.replace("_", " ").title() for k in bad))
                else:
                    previous = THEMES[st.session_state.theme]
                    THEMES[st.session_state.theme] = new_theme_data
                    try:
                        save_themes(THEMES)
                    except OSError as exc:
                        # e.g. read-only filesystem on a hosted deployment
                        THEMES[st.session_state.theme] = previous
                        st.error(f"Could not save themes.json: {exc.strerror or exc}")
                    else:
                        st.rerun()

    st.markdown("---")
    if st.button("🚪 Logout", use_container_width=True):
        st.session_state.logged_in = False
        st.rerun()

import base64
import streamlit.components.v1 as components

# Helper to render .lottie files without external python dependencies
def render_dotlottie(filepath, height=400):
    path = filepath if os.path.isabs(filepath) else os.path.join(BASE_DIR, filepath)
    try:
        with open(path, "rb") as f:
            data = f.read()
    except OSError:
        st.warning(f"Animation not found: {filepath}")
        return
    b64 = base64.b64encode(data).decode("utf-8")
    ext = filepath.split('.')[-1]
    mime = "application/zip" if ext == "lottie" else "application/json"
    html = f"""
    <script src="https://unpkg.com/@dotlottie/player-component@2.7.12/dist/dotlottie-player.mjs" type="module"></script>
    <dotlottie-player src="data:{mime};base64,{b64}" background="transparent" speed="1" style="width: 100%; height: {height}px;" loop autoplay></dotlottie-player>
    """
    components.html(html, height=height + 20)

# ==========================================
# SCREEN 1: CAMPAIGN CHAT
# ==========================================
if st.session_state.current_screen == 'screen1':
    
    # Initialize states
    if 'chat_messages' not in st.session_state:
        st.session_state.chat_messages = []
    if 'is_thinking' not in st.session_state:
        st.session_state.is_thinking = False
    
    # Header
    st.markdown(f"<div style='display:flex; justify-content:center; align-items:center; margin-top:16px;'><h1 style='margin:0; color:{t['text_primary']};'>Campaign Intelligence</h1></div>", unsafe_allow_html=True)
    st.markdown(f"<div style='text-align:center; color:{t['text_secondary']}; font-size:16px; margin-bottom:0px;'>Interact with the Plotter Agent & Market Simulator</div>", unsafe_allow_html=True)
    
    # Empty State Background Lottie
    if not st.session_state.chat_messages and not st.session_state.is_thinking:
        _, center_col, _ = st.columns([1, 3, 1])
        with center_col:
            render_dotlottie("animations-lottie/Dashboard Developer.lottie", height=420)
            st.markdown(f"<p style='text-align:center; color:{t['text_secondary']}; font-size:18px; margin-top:-20px;'>Ready to build your next campaign. What are we launching?</p>", unsafe_allow_html=True)

    # Display Chat History
    for msg in st.session_state.chat_messages:
        with st.chat_message(msg["role"], avatar="👤" if msg["role"] == "user" else "🤖"):
            st.write(msg["content"])
            
    # Thinking Process Simulation (Multi-Agent Flow)
    if st.session_state.is_thinking:
        with st.chat_message("assistant", avatar="🤖"):
            with st.status("🧠 Multi-Agent Workflow Activated...", expanded=True) as status:
                st.write("🌐 **Web Agent:** Extracting keywords from prompt...")
                time.sleep(1)
                st.write("🌐 **Web Agent:** Scraping DuckDuckGo for live market trends...")
                time.sleep(1.5)
                st.write("💾 **System:** Embedding context and saving to Vector DB...")
                time.sleep(1.2)
                st.write("💼 **Business Analyst Agent:** Reading Vector DB context...")
                time.sleep(1.5)
                st.write("💼 **Business Analyst Agent:** Synthesizing strategy. *Visualizations deemed necessary.*")
                time.sleep(1)
                st.write("🎨 **Visual-Aide Agent:** Constructing Plotly charts for data relationships...")
                time.sleep(1.5)
                status.update(label="Response Synthesized", state="complete", expanded=False)
            
            # Show a smaller loading animation while it finalizes
            render_dotlottie("animations-lottie/loading.json", height=120)
            time.sleep(1)
            
            # Stop thinking and rerender final state
            st.session_state.is_thinking = False
            st.rerun()

    # Final Assistant Render (Only if chat is active and done thinking)
    if st.session_state.chat_messages and not st.session_state.is_thinking:
        with st.chat_message("assistant", avatar="🤖"):
            
            if st.session_state.active_chat == "holiday":
                st.write("I have analyzed the Q4 historical datasets. The Business Analyst agent suggests shifting the majority of the budget towards Instagram Reels for the Holiday Promo, as video content yielded a 35% higher conversion rate last year.")
                st.markdown("<br>", unsafe_allow_html=True)
                
                c_card, c_space = st.columns([1, 2])
                with c_card:
                    st.markdown(f"""
                    <div style='background-color: {t['card_background']}; border: 2px solid {t['card_border']}; border-radius: 16px; padding: 24px; height: 350px; display: flex; flex-direction: column; justify-content: space-between; box-shadow: 0 4px 6px rgba(0,0,0,0.05);'>
                        <div>
                            <div style='font-size: 32px; margin-bottom: 16px;'>🎄</div>
                            <h3 style='color: {t['text_primary']}; margin-top: 0; font-size: 20px; font-weight: 700; margin-bottom: 28px;'>Q4 Holiday Flashcard</h3>
                            <div style='margin-bottom: 24px;'>
                                <div style='color: {t['accent_primary']}; font-weight: 700; font-size: 13px; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 6px;'>🔥 Top Performer</div>
                                <div style='color: {t['text_primary']}; font-size: 16px; font-weight: 500; line-height: 1.4;'>Short-form video outpaces static ads by 35%.</div>
                            </div>
                            <div style='margin-bottom: 24px;'>
                                <div style='color: {t['accent_secondary']}; font-weight: 700; font-size: 13px; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 6px;'>💡 Primary Action</div>
                                <div style='color: {t['text_primary']}; font-size: 16px; font-weight: 500; line-height: 1.4;'>Allocate <span style='color: {t['accent_primary']}; font-weight: 800;'>60%</span> of spend to IG Reels.</div>
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                # Contextual response from the LLM layer before the cards
                st.write("I have analyzed the current web landscape using DuckDuckGo and cross-referenced it with our Vector DB. The Business Analyst agent has synthesized a strategic flashcard highlighting the core market shift. Since specific data relationships were identified, I have also triggered the Visual-Aide agent to plot the competitive radar and optimal pricing distribution below.")
                st.markdown("<br>", unsafe_allow_html=True)
                
                c_card, c_plot1, c_plot2 = st.columns([1, 1.3, 1.3])
                
                # 1. Business Assistant Suggestion Card (Flashcard Style)
                with c_card:
                    st.markdown(f"""
                    <div style='background-color: {t['card_background']}; border: 2px solid {t['card_border']}; border-radius: 16px; padding: 24px; height: 560px; display: flex; flex-direction: column; justify-content: space-between; box-shadow: 0 4px 6px rgba(0,0,0,0.05);'>
                        <div>
                            <div style='font-size: 32px; margin-bottom: 16px;'>💼</div>
                            <h3 style='color: {t['text_primary']}; margin-top: 0; font-size: 20px; font-weight: 700; margin-bottom: 28px;'>Strategic Flashcard</h3>
                            <div style='margin-bottom: 24px;'>
                                <div style='color: {t['accent_primary']}; font-weight: 700; font-size: 13px; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 6px;'>🔥 Key Shift</div>
                                <div style='color: {t['text_primary']}; font-size: 16px; font-weight: 500; line-height: 1.4;'>Comfort & Durability now outrank Hype.</div>
                            </div>
                            <div style='margin-bottom: 24px;'>
                                <div style='color: {t['accent_secondary']}; font-weight: 700; font-size: 13px; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 6px;'>🎯 Market Gap</div>
                                <div style='color: {t['text_primary']}; font-size: 16px; font-weight: 500; line-height: 1.4;'>Competitor A is failing on durability.</div>
                            </div>
                            <div style='margin-bottom: 24px;'>
                                <div style='color: {t['text_secondary']}; font-weight: 700; font-size: 13px; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 6px;'>💡 Primary Action</div>
                                <div style='color: {t['text_primary']}; font-size: 16px; font-weight: 500; line-height: 1.4;'>Target the <span style='color: {t['accent_primary']}; font-weight: 800;'>$110-$120</span> volume peak.</div>
                            </div>
                        </div>
                        <div style='background: {t['accent_primary']}15; color: {t['accent_primary']}; padding: 14px; border-radius: 10px; font-weight: 600; text-align: center; font-size: 14px; border: 1px solid {t['accent_primary']}40;'>
                            🎨 Visual-Aide Triggered<br>
                            <span style='font-size: 12px; font-weight: 400; color:{t['text_secondary']}'>Relationships deemed necessary</span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
            
                # 2. Brand Competition (Radar)
                with c_plot1:
                    with st.container(border=True):
                        st.markdown(f"<div class='custom-title'>🎯 Brand Competition Leveler</div>", unsafe_allow_html=True)
                        
                        tab_plot, tab_data = st.tabs(["📊 Plotly Visual", "📋 Table Data"])
                        
                        radar_df = pd.DataFrame(dict(
                            r=[85, 90, 70, 80, 85, 60, 70, 90, 85, 40],
                            theta=['Comfort', 'Durability', 'Price', 'Hype', 'Sustainability'] * 2,
                            Brand=['Our Brand']*5 + ['Competitor A']*5
                        ))
                        
                        with tab_plot:
                            fig = px.line_polar(radar_df, r='r', theta='theta', color='Brand', line_close=True,
                                                color_discrete_sequence=[t['accent_primary'], t['accent_secondary']])
                            fig.update_traces(fill='toself')
                            fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color=t['text_primary'],
                                              margin=dict(l=30, r=30, t=30, b=30), height=300)
                            st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': True})
                            
                        with tab_data:
                            fig_tbl = go.Figure(data=[go.Table(
                                header=dict(values=list(radar_df.columns),
                                            fill_color=t['card_border'],
                                            align='left',
                                            font=dict(color=t['text_primary'], size=12)),
                                cells=dict(values=[radar_df.r, radar_df.theta, radar_df.Brand],
                                           fill_color=t['card_background'],
                                           align='left',
                                           font=dict(color=t['text_secondary'], size=11))
                            )])
                            fig_tbl.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=250, paper_bgcolor='rgba(0,0,0,0)')
                            st.plotly_chart(fig_tbl, use_container_width=True)
                
                # 3. Market Sizing (Range Slider)
                with c_plot2:
                    with st.container(border=True):
                        st.markdown(f"<div class='custom-title'>📈 Market Price Distribution</div>", unsafe_allow_html=True)
                        
                        tab_plot2, tab_data2 = st.tabs(["📊 Plotly Visual", "📋 Table Data"])
                        
                        price_points = list(range(50, 200, 5))
                        np.random.seed(42)
                        sales_volume = [int(1000 * np.exp(-0.5 * ((p - 110) / 20) ** 2) + np.random.randint(10, 50)) for p in price_points]
                        
                        with tab_plot2:
                            fig2 = go.Figure()
                            fig2.add_trace(go.Scatter(x=price_points, y=sales_volume, mode='lines', fill='tozeroy', line=dict(color=t['accent_primary'])))
                            fig2.update_xaxes(rangeslider_visible=True, title="Price Range")
                            fig2.update_yaxes(title="Volume")
                            fig2.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color=t['text_primary'],
                                               margin=dict(l=0, r=0, t=20, b=0), height=300)
                            st.plotly_chart(fig2, use_container_width=True, config={'displayModeBar': True})
                            
                        with tab_data2:
                            fig_tbl2 = go.Figure(data=[go.Table(
                                header=dict(values=["Price ($)", "Volume"],
                                            fill_color=t['card_border'],
                                            align='left',
                                            font=dict(color=t['text_primary'], size=12)),
                                cells=dict(values=[price_points, sales_volume],
                                           fill_color=t['card_background'],
                                           align='left',
                                           font=dict(color=t['text_secondary'], size=11))
                            )])
                            fig_tbl2.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=250, paper_bgcolor='rgba(0,0,0,0)')
                            st.plotly_chart(fig_tbl2, use_container_width=True)
                
                # Budget interactive tool
                with st.container(border=True):
                    st.markdown(f"<div class='custom-title'>💰 Adjust Campaign Scope / Budget</div>", unsafe_allow_html=True)
                    b_col1, b_col2 = st.columns([3, 1])
                    with b_col1:
                        st.slider("Total Media Spend", min_value=10000, max_value=250000, value=150000, step=10000, label_visibility="collapsed")
                    with b_col2:
                        st.metric(label="Expected Reach", value="2.4M+")
                        
                # Metadata / Spec bar
                st.markdown(f"""
                <div class='metadata-bar'>
                    <span>⏱️ <b>Time to Answer:</b> 8.4s</span>
                    <span>🪙 <b>Tokens:</b> 842 (Prompt) / 1,204 (Completion)</span>
                    <span>🛠️ <b>Agents:</b> WebScraper, VectorDB, BusinessAnalyst, VisualAide</span>
                </div>
                """, unsafe_allow_html=True)

            if st.button("✨ Generate Creative Assets", type="primary"):
                st.session_state.current_screen = 'screen2'
                st.session_state.generating = True
                st.rerun()

    # Chat Input Area (Including File/Inventory Upload)

    chat_col1, chat_col2 = st.columns([1, 10])
    with chat_col1:
        with st.popover("📎 Attach"):
            st.file_uploader("Upload Inventory CSV / Assets", accept_multiple_files=True)
    with chat_col2:
        prompt = st.chat_input("Ask a question, request a new plot, or adjust parameters...")
        if prompt:
            st.session_state.chat_messages.append({"role": "user", "content": prompt})
            st.session_state.active_chat = "custom"
            st.session_state.is_thinking = True
            st.rerun()

# ==========================================
# SCREEN 2: CREATIVE WORKSPACE
# ==========================================
elif st.session_state.current_screen == 'screen2':
    
    if st.session_state.generating:
        with st.spinner("✨ Building your campaign creative based on intelligence..."):
            time.sleep(2.5)
        st.session_state.generating = False
        st.rerun()
        
    # Spacer to clear the fixed Streamlit top header
    st.markdown("<div style='height: 60px;'></div>", unsafe_allow_html=True)
    
    header_col1, header_col2, header_col3 = st.columns([3, 1, 1])
    with header_col1:
        st.markdown(f"<h2 style='margin-top:0px; color:{t['text_primary']};'>✨ Creative Workspace</h2>", unsafe_allow_html=True)
    with header_col2:
        st.download_button("📥 Download All (.zip)", data=b"dummy_zip_content", file_name="campaign_assets.zip", use_container_width=True)
    with header_col3:
        if st.button("⬅️ Back to Chat", use_container_width=True):
            st.session_state.current_screen = 'screen1'
            st.rerun()
            
    st.divider()
    
    row1_col1, row1_col2 = st.columns([1.5, 1])
    
    with row1_col1:
        with st.container(border=True):
            st.markdown(f"<div class='custom-title'>🎬 Hero Video Ad (15s)</div>", unsafe_allow_html=True)
            st.markdown(f"""
            <div style="background: #000; height: 280px; border-radius: 8px; display: flex; align-items: center; justify-content: center; color: white; margin-bottom: 15px;">
                <div style="text-align:center;">
                    <div style="font-size:48px; margin-bottom:12px; cursor:pointer;">▶️</div>
                    <div style="font-size:14px; color:#A0A0A5;">Urban skatepark to cafe transition</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            c1, c2 = st.columns([4, 1])
            with c1: st.chat_input("Refine Video...", key="vid")
            with c2: st.download_button("📥 Video", data=b"vid", file_name="ad.mp4", use_container_width=True)

    with row1_col2:
        with st.container(border=True):
            st.markdown(f"<div class='custom-title'>🎨 Visual Identity</div>", unsafe_allow_html=True)
            st.markdown(f"<div class='custom-subtext' style='margin-bottom:8px;'>Color Palette</div>", unsafe_allow_html=True)
            st.markdown(f"""
            <div style='display:flex; gap:12px; margin-bottom:20px;'>
                <div style='width:40px; height:40px; background:{t['sidebar_background']}; border-radius:6px;'></div>
                <div style='width:40px; height:40px; background:{t['accent_primary']}; border-radius:6px;'></div>
                <div style='width:40px; height:40px; background:{t['accent_secondary']}; border-radius:6px;'></div>
            </div>
            """, unsafe_allow_html=True)
            
            c1, c2 = st.columns([4, 1])
            with c1: st.chat_input("Refine Style...", key="style")
            with c2: st.download_button("📥 Guide", data=b"pdf", file_name="style.pdf", use_container_width=True)

    row2_col1, row2_col2 = st.columns([1, 1])
    
    with row2_col1:
        with st.container(border=True):
            st.markdown(f"<div class='custom-title'>🖼️ Key Visuals / Posters</div>", unsafe_allow_html=True)
            img_c1, img_c2, img_c3 = st.columns(3)
            img_style = f"background: {t['sidebar_background']}; height: 160px; border-radius: 8px; display:flex; flex-direction:column; align-items:center; justify-content:center; color:{t['sidebar_text']}; font-size:13px; border:1px solid {t['sidebar_border']};"
            with img_c1: st.markdown(f"<div style='{img_style}'><span style='font-size:32px'>📸</span><br>Shot 1</div>", unsafe_allow_html=True)
            with img_c2: st.markdown(f"<div style='{img_style}'><span style='font-size:32px'>📸</span><br>Shot 2</div>", unsafe_allow_html=True)
            with img_c3: st.markdown(f"<div style='{img_style}'><span style='font-size:32px'>📸</span><br>Shot 3</div>", unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            c1, c2 = st.columns([4, 1])
            with c1: st.chat_input("Refine Image...", key="img")
            with c2: st.download_button("📥 Images", data=b"zip", file_name="posters.zip", use_container_width=True)

    with row2_col2:
        audio_col, script_col = st.columns(2)
        with audio_col:
            with st.container(border=True):
                st.markdown(f"<div class='custom-title'>🔊 Audio</div>", unsafe_allow_html=True)
                st.markdown(f"""
                <div style='background:{t['sidebar_background']}; height:90px; border-radius:8px; display:flex; align-items:center; justify-content:center; margin-bottom:15px; border:1px solid {t['sidebar_border']};'>
                    <span style='margin-right:10px; font-size:24px; cursor:pointer;'>▶️</span> 
                    <span style='color:{t['accent_primary']}; font-size:18px;'>ılıılılıılıılı</span>
                </div>
                """, unsafe_allow_html=True)
                st.download_button("📥 MP3", data=b"mp3", file_name="audio.mp3", use_container_width=True)
                
        with script_col:
            with st.container(border=True):
                st.markdown(f"<div class='custom-title'>📝 Storyboard</div>", unsafe_allow_html=True)
                st.markdown(f"""
                <div style='background:{t['sidebar_background']}; padding:12px; border-radius:8px; border:1px solid {t['sidebar_border']}; margin-bottom:15px; height:90px; font-size:13px; color:{t['sidebar_text']}; overflow-y:auto;'>
                    <b>[0:00]</b> Feet hitting pavement.<br>
                    <b>[0:03]</b> VO: "Never stop."
                </div>
                """, unsafe_allow_html=True)
                st.download_button("📥 TXT", data=b"txt", file_name="script.txt", use_container_width=True)
