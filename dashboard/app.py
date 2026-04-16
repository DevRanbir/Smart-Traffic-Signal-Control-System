"""
Smart Traffic Signal Control System Dashboard
============================================
Streamlit-based real-time monitoring and analytics dashboard.
Launch:  streamlit run dashboard/app.py
"""
import sys, os, json, time, math
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime

# == Project imports =====================================
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
try:
    from config import RESULTS_FILE, VISION_API_PORT, PROJECT_ROOT
except SystemExit:
    PROJECT_ROOT = os.path.join(os.path.dirname(__file__), "..")
    RESULTS_FILE = os.path.join(PROJECT_ROOT, "results.json")
    VISION_API_PORT = 8000

# == Page config =========================================
st.set_page_config(
    page_title="Smart Traffic Signal Control System Dashboard",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded",
)


# == Theming State ========
config_path = os.path.join(PROJECT_ROOT, ".streamlit", "config.toml")
is_dark = True
if os.path.exists(config_path):
    with open(config_path, "r", encoding="utf-8") as f:
        if 'base = "light"' in f.read():
            is_dark = False

active_vars = """
        --background: #1c2433;
        --foreground: #e5e5e5;
        --card: #2a3040;
        --card-foreground: #e5e5e5;
        --popover: #262b38;
        --popover-foreground: #e5e5e5;
        --primary: #e05d38;
        --primary-foreground: #ffffff;
        --secondary: #2a303e;
        --secondary-foreground: #e5e5e5;
        --muted: #2a303e;
        --muted-foreground: #a3a3a3;
        --accent: #2a3656;
        --accent-foreground: #bfdbfe;
        --destructive: #ef4444;
        --destructive-foreground: #ffffff;
        --border: #3d4354;
        --input: #3d4354;
        --ring: #e05d38;
        --chart-1: #86a7c8;
        --chart-2: #e6a08f;
        --chart-3: #5a7ca6;
        --chart-4: #466494;
        --chart-5: #334c82;
        --sidebar: #2a303f;
        --sidebar-foreground: #e5e5e5;
        --sidebar-primary: #e05d38;
        --sidebar-primary-foreground: #ffffff;
        --sidebar-accent: #2a3656;
        --sidebar-accent-foreground: #bfdbfe;
        --sidebar-border: #3d4354;
        --sidebar-ring: #e05d38;
        --shadow-sm: 0px 2px 4px rgba(0, 0, 0, 0.15);
        --shadow-lg: 0px 10px 15px -3px rgba(0, 0, 0, 0.3);
""" if is_dark else """
        --background: #e8ebed;
        --foreground: #333333;
        --card: #ffffff;
        --card-foreground: #333333;
        --popover: #ffffff;
        --popover-foreground: #333333;
        --primary: #e05d38;
        --primary-foreground: #ffffff;
        --secondary: #f3f4f6;
        --secondary-foreground: #4b5563;
        --muted: #f9fafb;
        --muted-foreground: #6b7280;
        --accent: #d6e4f0;
        --accent-foreground: #1e3a8a;
        --destructive: #ef4444;
        --destructive-foreground: #ffffff;
        --border: #dcdfe2;
        --input: #f4f5f7;
        --ring: #e05d38;
        --chart-1: #86a7c8;
        --chart-2: #eea591;
        --chart-3: #5a7ca6;
        --chart-4: #466494;
        --chart-5: #334c82;
        --sidebar: #dddfe2;
        --sidebar-foreground: #333333;
        --sidebar-primary: #e05d38;
        --sidebar-primary-foreground: #ffffff;
        --sidebar-accent: #d6e4f0;
        --sidebar-accent-foreground: #1e3a8a;
        --sidebar-border: #e5e7eb;
        --sidebar-ring: #e05d38;
        --shadow-sm: 0px 2px 4px rgba(0, 0, 0, 0.05);
        --shadow-lg: 0px 10px 15px -3px rgba(0, 0, 0, 0.1);
"""

# == Custom CSS ==========================================
st.markdown("""
<style>
    :root {
""" + active_vars + """
        --font-sans: Inter, sans-serif;
        --font-serif: "Source Serif 4", serif;
        --font-mono: "JetBrains Mono", monospace;
        --radius: 0.75rem;
    }

    html, body, [data-testid="stAppViewContainer"] {

        font-family: var(--font-sans) !important;
        background-color: var(--background) !important;
        color: var(--foreground) !important;
    }

    .stApp {
        background-color: var(--background) !important;
        color: var(--foreground) !important;
    }

    header[data-testid="stHeader"] {
        background-color: transparent !important;
    }

    section[data-testid="stSidebar"] {
        background-color: var(--sidebar) !important;
        color: var(--sidebar-foreground) !important;
        border-right: 1px solid var(--sidebar-border) !important;
    }

    [data-testid="stSidebar"] * {
        color: var(--sidebar-foreground) !important;
    }

    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stTextArea textarea,
    .stSelectbox div[data-baseweb="select"] > div {
        background-color: var(--input) !important;
        border: 1px solid var(--border) !important;
        color: var(--foreground) !important;
        border-radius: var(--radius) !important;
    }

    .stButton > button {
        background-color: var(--primary) !important;
        color: var(--primary-foreground) !important;
        border: 1px solid var(--primary) !important;
        border-radius: var(--radius) !important;
        box-shadow: var(--shadow-sm) !important;
        font-weight: 600 !important;
        transition: all 0.2s ease-in-out;
    }

    .stButton > button:hover {
        filter: brightness(1.1);
        box-shadow: var(--shadow-lg) !important;
        transform: translateY(-1px);
        border-color: var(--primary) !important;
        color: var(--primary-foreground) !important;
    }
    
    .stTabs [data-baseweb="tab-list"] {
        background-color: transparent !important;
        gap: 1rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        padding: 0.75rem 1.25rem !important;
        border-radius: var(--radius) var(--radius) 0 0 !important;
        color: var(--muted-foreground) !important;
    }
    .stTabs [aria-selected="true"] {
        color: var(--primary) !important;
        font-weight: 600 !important;
    }

    /* ---- MODERN METRIC CARD ---- */
    .dashboard-card {
        background: var(--card);
        border: 1px solid var(--border);
        border-radius: var(--radius);
        padding: 1.5rem;
        box-shadow: var(--shadow-sm);
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        transition: all 0.25s ease;
        height: 100%;
        margin-bottom: 1rem;
    }
    .dashboard-card:hover {
        box-shadow: var(--shadow-lg);
        transform: translateY(-3px);
        border-color: var(--primary);
    }
    .dashboard-card-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.75rem;
    }
    .dashboard-card-title {
        color: var(--muted-foreground);
        font-size: 0.875rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .dashboard-card-icon {
        font-size: 1.2rem;
        color: var(--primary);
        opacity: 0.8;
    }
    .dashboard-card-value {
        color: var(--card-foreground);
        font-size: 2.2rem;
        font-weight: 800;
        line-height: 1.2;
        margin-bottom: 0.25rem;
    }
    .dashboard-card-delta {
        font-size: 0.85rem;
        font-weight: 500;
        display: inline-flex;
        align-items: center;
        border-radius: 4px;
        padding: 4px 8px;
        margin-top: 5px;
    }
    """ + (
    """
    .delta-good { background: rgba(34, 197, 94, 0.15); color: #4ade80; }
    .delta-bad  { background: rgba(239, 68, 68, 0.15); color: #f87171; }
    .delta-neutral { background: var(--secondary); color: var(--secondary-foreground); }
    """ if is_dark else """
    .delta-good { background: rgba(34, 197, 94, 0.1); color: #16a34a; }
    .delta-bad  { background: rgba(239, 68, 68, 0.1); color: #dc2626; }
    .delta-neutral { background: var(--secondary); color: var(--secondary-foreground); }
    """) + """ 

    h1, h2, h3, h4, h5, p, span { color: var(--foreground) !important; }
    

    /* Radio and Toggle Styling inside Sidebar */
    [data-testid="stSidebar"] [data-testid="stRadio"] > div {
        gap: 0.5rem;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] label[data-baseweb="radio"] {
        padding: 0.6rem 0.8rem;
        background: var(--input) !important;
        border: 1px solid var(--border) !important;
        border-radius: 0.5rem;
        transition: all 0.2s ease;
        margin: 0;
        cursor: pointer;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] label[data-baseweb="radio"]:hover {
        border-color: var(--primary) !important;
        background: var(--background) !important;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] [data-checked="true"] {
        border-color: var(--primary) !important;
        box-shadow: 0 0 0 1px var(--primary);
    }
    
    /* Hide the radio circles to make them look like buttons */
    [data-testid="stSidebar"] [data-testid="stRadio"] div[data-baseweb="radio"] > div:first-child {
        display: none;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] div[data-baseweb="radio"] > div:last-child {
        margin-left: 0;
        font-weight: 600;
        font-size: 0.85rem;
    }
    
    /* True Custom Matches based on Provided Images */
    [data-testid="stSidebar"] [data-testid="stCheckbox"] {
        background: transparent !important;
        border: none !important;
    }
    
    /* -----------------------------------------
       Switch 1: Auto-Refresh (White Box, Black Rect)
       ----------------------------------------- */
    [data-testid="stSidebar"] [data-testid="stCheckbox"]:nth-of-type(1) label {
        display: flex;
        align-items: center;
        justify-content: space-between;
        font-weight: 600;
        font-size: 0.85rem;
        padding: 0.25rem 0;
    }
    
    [data-testid="stSidebar"] [data-testid="stCheckbox"]:nth-of-type(1) div[data-baseweb="checkbox"] > div:first-child {
        background-color: #f8f9fa !important;
        border-radius: 12px !important;
        width: 55px !important;
        height: 32px !important;
        border: 2px solid transparent !important;
        padding: 0 !important;
        box-sizing: border-box !important;
        display: flex;
        align-items: center;
        transition: background-color 0.2s ease !important;
    }
    
    [data-testid="stSidebar"] [data-testid="stCheckbox"]:nth-of-type(1) div[data-baseweb="checkbox"] > div:first-child > div {
        background-color: #0f172a !important;
        border-radius: 8px !important;
        width: 24px !important;
        height: 24px !important;
        box-shadow: none !important;
        margin-left: 2px !important;
        top: auto !important; left: auto !important; position: relative !important;
        transition: transform 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }
    
    [data-testid="stSidebar"] [data-testid="stCheckbox"]:nth-of-type(1) div[data-checked="true"] > div:first-child > div {
        transform: translateX(23px) !important;
    }
    
    /* -----------------------------------------
       Switch 2: Theme Switch (Moon / Pill / Sun)
       ----------------------------------------- */
    [data-testid="stSidebar"] [data-testid="stCheckbox"]:nth-of-type(2) label {
        display: flex; align-items: center; justify-content: center;
        padding: 0.25rem 0;
    }
    
    [data-testid="stSidebar"] [data-testid="stCheckbox"]:nth-of-type(2) label p {
        display: none !important; /* Hide "Theme" text */
    }
    
    [data-testid="stSidebar"] [data-testid="stCheckbox"]:nth-of-type(2) label::before {
        content: "";
        width: 20px; height: 20px;
        background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23f8fafc' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z'/%3E%3C/svg%3E");
        background-size: contain; background-repeat: no-repeat;
        margin-right: 14px;
        opacity: 0.9;
    }
    
    [data-testid="stSidebar"] [data-testid="stCheckbox"]:nth-of-type(2) label::after {
        content: "";
        width: 21px; height: 21px;
        background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%2364748b' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='12' r='4'/%3E%3Cpath d='M12 2v2'/%3E%3Cpath d='M12 20v2'/%3E%3Cpath d='m4.93 4.93 1.41 1.41'/%3E%3Cpath d='m17.66 17.66 1.41 1.41'/%3E%3Cpath d='M2 12h2'/%3E%3Cpath d='M20 12h2'/%3E%3Cpath d='m6.34 17.66-1.41 1.41'/%3E%3Cpath d='m19.07 4.93-1.41 1.41'/%3E%3C/svg%3E");
        background-size: contain; background-repeat: no-repeat;
        margin-left: 14px;
        opacity: 0.6;
    }
    
    /* Highlight the opposite icon when toggled (sun active) */
    [data-testid="stSidebar"] [data-testid="stCheckbox"]:nth-of-type(2) div[data-checked="true"] + label::before {
        opacity: 0.4;
    }
    [data-testid="stSidebar"] [data-testid="stCheckbox"]:nth-of-type(2) div[data-checked="true"] + label::after {
        opacity: 1;
    }
    
    [data-testid="stSidebar"] [data-testid="stCheckbox"]:nth-of-type(2) div[data-baseweb="checkbox"] > div:first-child {
        background-color: #0f172a !important; /* Very dark blue black */
        border-radius: 99px !important;
        width: 70px !important;
        height: 36px !important;
        border: none !important;
        padding: 0 !important;
        box-sizing: border-box !important;
        display: flex; align-items: center;
        transition: background-color 0.3s ease !important;
    }
    
    [data-testid="stSidebar"] [data-testid="stCheckbox"]:nth-of-type(2) div[data-baseweb="checkbox"] > div:first-child > div {
        background-color: #1e293b !important; /* Slightly lighter pill circle */
        border-radius: 50% !important;
        width: 30px !important;
        height: 30px !important;
        box-shadow: none !important;
        margin-left: 3px !important;
        top: auto !important; left: auto !important; position: relative !important;
        transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }
    
    [data-testid="stSidebar"] [data-testid="stCheckbox"]:nth-of-type(2) div[data-checked="true"] > div:first-child > div {
        transform: translateX(34px) !important;
        background-color: #334155 !important;
    }

    /* Clean layout tweaks */
    .block-container { padding-top: 2.5rem !important; }
    [data-testid="stMetric"] { display: none !important; } /* hide defaults if any leak */
</style>
""", unsafe_allow_html=True)


# == Helper: load results ================================
@st.cache_data(ttl=3)
def load_results():
    if not os.path.exists(RESULTS_FILE): return None
    with open(RESULTS_FILE, encoding='utf-8') as f: return json.load(f)

def render_metric(title, value, delta_text="", delta_status="neutral", icon=""):
    """Render a modern dashboard card layout."""
    status_cls = "delta-neutral"
    if delta_status == "good": status_cls = "delta-good"
    elif delta_status == "bad": status_cls = "delta-bad"
    
    delta_html = f'<div class="dashboard-card-delta {status_cls}">{delta_text}</div>' if delta_text else ""
    
    html = f"""
    <div class="dashboard-card">
        <div class="dashboard-card-header">
            <span class="dashboard-card-title">{title}</span>
            <span class="dashboard-card-icon">{icon}</span>
        </div>
        <div>
            <div class="dashboard-card-value">{value}</div>
            {delta_html}
        </div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)

# == Load Data ============================================
data = load_results()

# == Sidebar Container ====================================
with st.sidebar:
    st.markdown('''
    <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 25px;">
        <svg xmlns="http://www.w3.org/2000/svg" width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="var(--primary)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="filter: drop-shadow(0px 2px 4px rgba(0,0,0,0.1));">          
            <rect x="5" y="2" width="14" height="20" rx="3" fill="var(--background)" stroke="var(--border)"/>
            <circle cx="12" cy="7" r="2" fill="#ef4444" stroke="none"/>
            <circle cx="12" cy="12" r="2" fill="#eab308" stroke="none"/>
            <circle cx="12" cy="17" r="2" fill="#10b981" stroke="none"/>
        </svg>
        <div>
            <h2 style="margin:0; padding:0; font-size:1.3rem; font-weight:800; line-height:1.2; letter-spacing:-0.02em;">Control Panel</h2>
            <div style="font-size:0.7rem; color:var(--primary); font-weight:700; text-transform:uppercase; letter-spacing:0.05em;">AI Traffic Engine</div>
        </div>
    </div>
    ''', unsafe_allow_html=True)

    st.markdown("<div style='margin-top:0.5rem; margin-bottom:0.8rem; font-weight:700; font-size:0.75rem; color:var(--muted-foreground); text-transform:uppercase; letter-spacing:1px;'>Simulation Mode</div>", unsafe_allow_html=True)

    mode = st.radio(
        "Simulation Mode",
        ["adaptive", "static", "vision_linked"],
        index=0,
        help="Select intended AI mode",
        label_visibility="collapsed"
    )

    st.markdown("<div style='margin-top:1.5rem; margin-bottom:0.8rem; font-weight:700; font-size:0.75rem; color:var(--muted-foreground); text-transform:uppercase; letter-spacing:1px;'>Live Engine</div>", unsafe_allow_html=True)
    auto_refresh = st.toggle("Auto-Refresh (3s)", value=False, key="auto_refresh_switch")
    if auto_refresh:
        time.sleep(3)
        st.rerun()

    st.markdown("<div style='margin-top:1.5rem; margin-bottom:0.8rem; font-weight:700; font-size:0.75rem; color:var(--muted-foreground); text-transform:uppercase; letter-spacing:1px;'>UI Theme</div>", unsafe_allow_html=True)

    config_path = os.path.join(PROJECT_ROOT, ".streamlit", "config.toml")
    current_base = "dark"
    if os.path.exists(config_path):
        with open(config_path, "r", encoding="utf-8") as f:
            if 'base = "light"' in f.read():
                current_base = "light"

    is_dark = current_base == "dark"
    theme_toggle = st.toggle("Theme", value=is_dark, key="theme_mode_switch")

    if theme_toggle != is_dark:
        if theme_toggle:
            new_theme = '''[theme]
base = "dark"
primaryColor = "#e05d38"
backgroundColor = "#1c2433"
secondaryBackgroundColor = "#2a303f"
textColor = "#e5e5e5"
font = "sans serif"

[server]
headless = true
port = 8501
enableCORS = false
enableXsrfProtection = true'''
        else:
            new_theme = '''[theme]
base = "light"
primaryColor = "#e05d38"
backgroundColor = "#e8ebed"
secondaryBackgroundColor = "#dddfe2"
textColor = "#333333"
font = "sans serif"

[server]
headless = true
port = 8501
enableCORS = false
enableXsrfProtection = true'''
        with open(config_path, "w", encoding="utf-8") as f:
            f.write(new_theme)
        st.rerun()

    st.markdown("<div style='margin-top:2rem; padding-top:1.5rem; border-top:1px solid var(--sidebar-border);'></div>", unsafe_allow_html=True)

    st.markdown("<div style='margin-bottom:1rem; font-weight:700; font-size:0.75rem; color:var(--muted-foreground); text-transform:uppercase; letter-spacing:1px;'>Connection Status</div>", unsafe_allow_html=True)

    res_filename = os.path.basename(RESULTS_FILE)

    st.markdown(f'''
    <div style="display: flex; flex-direction: column; gap: 12px;">
        <div style="background: var(--input); padding: 12px; border-radius: var(--radius); border: 1px solid var(--border); box-shadow: var(--shadow-sm); display: flex; align-items:flex-start; gap: 10px;">
            <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="var(--muted-foreground)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="margin-top:2px;">
                <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                <polyline points="14 2 14 8 20 8"></polyline>
                <line x1="16" y1="13" x2="8" y2="13"></line>
                <line x1="16" y1="17" x2="8" y2="17"></line>
                <polyline points="10 9 9 9 8 9"></polyline>
            </svg>
            <div>
                <div style="color: var(--muted-foreground); font-size: 0.65rem; font-weight: 700; text-transform: uppercase; margin-bottom: 2px;">Data Source</div>
                <div style="color: var(--foreground); font-family: var(--font-mono); font-size: 0.8rem; font-weight: 600; word-break: break-all;">{res_filename}</div>
            </div>
        </div>
        <div style="background: var(--input); padding: 12px; border-radius: var(--radius); border: 1px solid var(--border); box-shadow: var(--shadow-sm); display: flex; align-items:flex-start; gap: 10px;">
            <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#10b981" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="margin-top:2px;">
                <path d="M22 12h-4l-3 9L9 3l-3 9H2"></path>
            </svg>
            <div>
                <div style="color: var(--muted-foreground); font-size: 0.65rem; font-weight: 700; text-transform: uppercase; margin-bottom: 2px;">Vision API</div>
                <div style="color: var(--foreground); font-family: var(--font-mono); font-size: 0.8rem; font-weight: 600;">localhost:{VISION_API_PORT}</div>
            </div>
        </div>
    </div>
    ''', unsafe_allow_html=True)

    st.markdown("<div style='margin-top: 3rem; text-align: center; color: var(--muted-foreground); font-size: 0.75rem; font-weight:500; font-style: italic;'>Built by Team Smart Traffic Signal Control System</div>", unsafe_allow_html=True)

if data is None:
    st.warning("No results found. Booting simulation first...")
    st.code("python run_all.py --sim-only", language="bash")
    st.stop()

# == Hero Header ==========================================
status_color = "var(--primary)" if data.get('mode') == 'adaptive' else "var(--chart-1)"
st.markdown(f"""
<div style="display:flex; justify-content: space-between; align-items: flex-end; margin-bottom: 2rem;">
    <div>
        <h1 style='margin-bottom: 0.2rem; font-size: 2.2rem; font-weight: 800;'>Smart Traffic Signal Control System Dashboard</h1>
        <p style='color: var(--muted-foreground); margin: 0; font-size: 1.1rem;'>Real-Time Traffic Network Monitoring</p>
    </div>
    <div style="display:flex; align-items:center; gap: 12px; background: var(--card); padding: 12px 20px; border-radius: var(--radius); border: 1px solid var(--border); box-shadow: var(--shadow-sm);">
        <div style="width: 12px; height: 12px; border-radius: 50%; background: {status_color}; box-shadow: 0 0 8px {status_color};"></div>
        <div style="line-height: 1.1;">
            <div style="font-size: 0.75rem; color: var(--muted-foreground); font-weight: 600; text-transform: uppercase;">Active Mode</div>
            <div style="font-size: 1.1rem; color: var(--foreground); font-weight: 700;">{data.get('mode', 'N/A').upper()}</div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)


# == KPI Cards Layer ======================================
c1, c2, c3, c4 = st.columns(4)

with c1:
    render_metric(
        title="Total Processed", 
        value=f"{data['total_vehicles']:,}", 
        delta_text=f"{data['simulation_steps']:,} sim steps", 
        delta_status="neutral",
        icon="car"
    )

with c2:
    baseline = data.get('baseline_idle_time', 1) * data.get('emission_factor', 0.5)
    reduction = data['saved_co2_kg'] / max(baseline, 0.01) * 100
    render_metric(
        title="CO2 Mitigated", 
        value=f"{data['saved_co2_kg']:.1f}kg", 
        delta_text=f"{reduction:.1f}% vs basic", 
        delta_status="good",
        icon="env"
    )

with c3:
    avg_delay = data.get("avg_delay_per_vehicle", 0)
    render_metric(
        title="Avg Est. Delay", 
        value=f"{avg_delay:.0f}s", 
        delta_text="optimal pathing" if avg_delay < 2000 else "bottleneck detected", 
        delta_status="good" if avg_delay < 2000 else "bad",
        icon="timer"
    )

with c4:
    perf = data.get("wall_clock_seconds", 0)
    render_metric(
        title="Engine Runtime", 
        value=f"{perf:.1f}s", 
        delta_text=f"{data['simulation_steps']/max(perf,1):.0f} iter/s", 
        delta_status="neutral",
        icon="hz"
    )

st.markdown("<br>", unsafe_allow_html=True)

# == Dynamic Tabs =========================================
tab1, tab2, tab3 = st.tabs(["Command & Analytics", "Environmental Map", "Core Data Sets"])

step_data = data.get("step_data", [])
df = pd.DataFrame(step_data) if step_data else pd.DataFrame()

with tab1:
    st.markdown("<br>", unsafe_allow_html=True)
    col_chart1, col_chart2 = st.columns([12, 11])
    
    with col_chart1:
        st.markdown("<h3 style='margin-bottom:0.5rem; font-size:1.3rem;'>Fleet Distribution Flow</h3>", unsafe_allow_html=True)
        if not df.empty:
            fig1 = go.Figure()
            fig1.add_trace(go.Scatter(x=df["step"], y=df["active_vehicles"], mode="lines", name="Active Fleet", line=dict(color="#86a7c8", width=3), fill="tozeroy", fillcolor="rgba(134,167,200,0.1)"))
            fig1.add_trace(go.Scatter(x=df["step"], y=df["idle_vehicles"], mode="lines", name="Idle / Queue", line=dict(color="#eea591", width=3), fill="tozeroy", fillcolor="rgba(238,165,145,0.1)"))
            fig1.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font={"color": "var(--foreground)", "family": "var(--font-sans)"}, margin=dict(l=0, r=0, t=10, b=0),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                xaxis=dict(showgrid=True, gridcolor="rgba(107,114,128,0.1)"),
                yaxis=dict(showgrid=True, gridcolor="rgba(107,114,128,0.1)", title="Units")
            )
            st.plotly_chart(fig1, use_container_width=True, config={'displayModeBar': False})
            
    with col_chart2:
        st.markdown("<h3 style='margin-bottom:0.5rem; font-size:1.3rem;'>Congestion Ratio</h3>", unsafe_allow_html=True)
        if not df.empty:
            df["congestion_ratio"] = df["idle_vehicles"] / df["active_vehicles"].clip(lower=1)
            fig3 = go.Figure()
            fig3.add_trace(go.Scatter(x=df["step"], y=df["congestion_ratio"], mode="lines", name="Congestion", line=dict(color="#466494", width=3), fill="tozeroy", fillcolor="rgba(70,100,148,0.1)"))
            fig3.add_hline(y=0.8, line_dash="dash", line_color="#ef4444", annotation_text="Critical Threshold", annotation_font_color="#ef4444")
            fig3.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font={"color": "var(--foreground)", "family": "var(--font-sans)"}, margin=dict(l=0, r=0, t=10, b=0),
                xaxis=dict(showgrid=True, gridcolor="rgba(107,114,128,0.1)"),
                yaxis=dict(showgrid=True, gridcolor="rgba(107,114,128,0.1)", title="Hold/Active Scale")
            )
            st.plotly_chart(fig3, use_container_width=True, config={'displayModeBar': False})
            
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("<h3 style='font-size:1.3rem;'>Operational Delay Accrual</h3>", unsafe_allow_html=True)
    if not df.empty:
        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(
            x=df["step"], y=df["total_delay"], mode="lines", name="Cumulative Delay",
            line=dict(color="#5a7ca6", width=4), fill="tozeroy", fillcolor="rgba(90,124,166,0.1)"
        ))
        fig2.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font={"color": "var(--foreground)", "family": "var(--font-sans)"}, height=300, margin=dict(l=0, r=0, t=10, b=0),
            xaxis=dict(showgrid=True, gridcolor="rgba(107,114,128,0.1)"), yaxis=dict(showgrid=True, gridcolor="rgba(107,114,128,0.1)")
        )
        st.plotly_chart(fig2, use_container_width=True, config={'displayModeBar': False})


with tab2:
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("<p style='color: var(--muted-foreground);'>Visualizing physical impact and network grid telemetry.</p>", unsafe_allow_html=True)
    
    ec1, ec2 = st.columns([1, 1])
    with ec1:
        st.markdown("<h4 style='margin-bottom:1rem; font-weight:600;'>CO2 Mitigation Index</h4>", unsafe_allow_html=True)
        baseline_co2 = data.get("baseline_idle_time", 1) * data.get("emission_factor", 1)
        reduction_pct = (data.get("saved_co2_kg", 0) / max(baseline_co2, 0.01)) * 100
        
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number+delta", value=reduction_pct,
            number={"suffix": "%", "font": {"size": 40, "color": "var(--foreground)", "family": "var(--font-sans)"}},
            delta={"reference": 0, "increasing": {"color": "var(--primary)"}},
            gauge={
                "axis": {"range": [0, 100], "tickcolor": "var(--border)", "tickwidth": 1},
                "bar": {"color": "var(--primary)"},
                "bgcolor": "rgba(0,0,0,0)",
                "bordercolor": "rgba(0,0,0,0)",
                "steps": [
                    {"range": [0, 30], "color": "rgba(238,165,145,0.2)"},
                    {"range": [30, 60], "color": "rgba(134,167,200,0.2)"},
                    {"range": [60, 100], "color": "rgba(90,124,166,0.2)"}
                ],
            }
        ))
        fig_gauge.update_layout(paper_bgcolor="rgba(0,0,0,0)", font={"color": "var(--foreground)", "family": "var(--font-sans)"}, height=240, margin=dict(l=20, r=20, t=10, b=10))
        st.plotly_chart(fig_gauge, use_container_width=True, config={'displayModeBar': False})
        
        co2_data = pd.DataFrame({
            "Emission Stats": ["Projected Baseline", "AI Managed Profile", "Absolute Savings"],
            "Volume": [f"{baseline_co2:.1f} kg", f"{data.get('ai_idle_time',0)*data.get('emission_factor',1):.1f} kg", f"{data.get('saved_co2_kg',0):.1f} kg"]
        })
        st.dataframe(co2_data, use_container_width=True, hide_index=True)
        
    with ec2:
        try:
            import folium
            from streamlit_folium import st_folium
            import xml.etree.ElementTree as ET

            net_file = os.path.join(PROJECT_ROOT, "simulation_module", "osm.net.xml")
            junctions = []
            orig_boundary = None
            conv_boundary = None
            if os.path.exists(net_file):
                tree = ET.parse(net_file)
                root = tree.getroot()
                location = root.find("location")
                if location is not None:
                    orig_boundary = location.get("origBoundary", "")
                    conv_boundary = location.get("convBoundary", "")
                for junc in root.findall("junction"):
                    if junc.get("type", "") == "traffic_light":
                        junctions.append({"id": junc.get("id", "unknown"), "x": float(junc.get("x", 0)), "y": float(junc.get("y", 0))})

            if junctions and orig_boundary:
                b = list(map(float, orig_boundary.split(",")))
                cb = list(map(float, conv_boundary.split(",")))
                center_lat, center_lon = (b[1] + b[3]) / 2, (b[0] + b[2]) / 2

                m = folium.Map(location=[center_lat, center_lon], zoom_start=15, tiles="CartoDB dark_matter", control_scale=True)
                for j in junctions:
                    frac_x = (j["x"] - cb[0]) / max(cb[2] - cb[0], 1)
                    frac_y = (j["y"] - cb[1]) / max(cb[3] - cb[1], 1)
                    lat = b[1] + frac_y * (b[3] - b[1])
                    lon = b[0] + frac_x * (b[2] - b[0])
                    
                    folium.CircleMarker(
                        location=[lat, lon], radius=9, color="#e05d38", fill=True, fill_color="#e05d38", fill_opacity=0.8,
                        popup=f"<b>Signal: {j['id']}</b><br>Dyna-Control Active", tooltip=j["id"]
                    ).add_to(m)

                st_folium(m, width="100%", height=450, returned_objects=[])
            else:
                st.info("Map data unavailable. Showing static network count.")
                st.markdown(f"<h1 style='text-align:center;'>{data.get('traffic_lights_count', 0)} Signals</h1>", unsafe_allow_html=True)
        except ImportError:
            st.info("Pip install folium & streamlit-folium enabled for map rendering.")
            

with tab3:
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("<p style='color: var(--muted-foreground);'>Direct programmatic access to iteration state and raw variables.</p>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        with st.expander("Core Execution State", expanded=True):
            st.json({k: v for k, v in data.items() if k != "step_data"})
    with c2:
        with st.expander("Granular Time-Series Snapshot", expanded=True):
            if not df.empty:
                st.dataframe(df, use_container_width=True, height=350)
            else:
                st.warning("Awaiting engine ticks...")


st.markdown("<div style='margin-top: 3rem; text-align:center; padding-top: 1rem; border-top: 1px solid var(--border); color:var(--muted-foreground); font-size:0.85rem;'>"
    "<b>Smart Traffic Signal Control System</b> • Engine Core Dashboard V2.0 • Data Visualization Unit"
    "</div>", unsafe_allow_html=True)
