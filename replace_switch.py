import re

app_path = r"dashboard/app.py"
with open(app_path, "r", encoding="utf-8") as f:
    text = f.read()

# Replace the previous switch styling with a highly customized toggle identical to the request
new_css = """    /* Heavy Custom Switch to Exact Match */
    [data-testid="stSidebar"] [data-testid="stCheckbox"] {
        background: transparent !important;
        border: none !important;
        padding: 0 !important;
    }
    
    [data-testid="stSidebar"] [data-testid="stCheckbox"] label {
        display: flex;
        justify-content: space-between;
        align-items: center;
        width: 100%;
        color: var(--foreground) !important;
        font-weight: 600;
        font-size: 0.85rem;
    }
    
    /* Target the actual track of the toggle */
    [data-testid="stSidebar"] [data-testid="stCheckbox"] div[data-baseweb="checkbox"] > div:first-child {
        background-color: transparent !important;
        border: 2px solid var(--border) !important;
        border-radius: 8px !important;
        width: 46px !important;
        height: 26px !important;
        transition: all 0.2s ease !important;
    }
    
    /* Target the thumb inside the track */
    [data-testid="stSidebar"] [data-testid="stCheckbox"] div[data-baseweb="checkbox"] > div:first-child > div {
        background-color: var(--foreground) !important;
        border-radius: 5px !important;
        width: 18px !important;
        height: 18px !important;
        top: 2px !important;
        left: 2px !important;
        box-shadow: none !important;
        transition: transform 0.2s ease, background-color 0.2s ease !important;
    }
    
    /* Checked State */
    [data-testid="stSidebar"] [data-testid="stCheckbox"] div[data-checked="true"] > div:first-child {
        background-color: var(--foreground) !important;
        border-color: var(--foreground) !important;
    }
    [data-testid="stSidebar"] [data-testid="stCheckbox"] div[data-checked="true"] > div:first-child > div {
        background-color: var(--background) !important;
        transform: translateX(20px) !important;
    }
    
"""

# Try to find what to replace
idx_start = text.find('/* Custom Switch')
idx_start_alt = text.find('/* Toggles styling */')
idx_end = text.find('/* Clean layout tweaks */')

if idx_start != -1:
    text = text[:idx_start] + new_css + text[idx_end:]
elif idx_start_alt != -1:
    text = text[:idx_start_alt] + new_css + text[idx_end:]
else:
    print("Could not find start index")
    
with open(app_path, "w", encoding="utf-8") as f:
    f.write(text)
print("done")
