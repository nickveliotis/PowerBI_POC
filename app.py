import streamlit as st
import subprocess
import os
import sys
from pathlib import Path

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="PowerBI POC",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Constants ─────────────────────────────────────────────────────────────────
PBIX_PATH = r"C:\Users\Nick Veliotis\Documents\POC\PowerBI_POC\pbi_POC_report.pbix"

PBI_DESKTOP_PATHS = [
    r"C:\Program Files\Microsoft Power BI Desktop\bin\PBIDesktop.exe",
    r"C:\Program Files (x86)\Microsoft Power BI Desktop\bin\PBIDesktop.exe",
    # Microsoft Store install location
    r"C:\Users\Nick Veliotis\AppData\Local\Microsoft\WindowsApps\PBIDesktop.exe",
]

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600&family=Syne:wght@700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    /* Background */
    .stApp {
        background: #0d0f14;
    }

    /* Hide default streamlit chrome */
    #MainMenu, footer, header { visibility: hidden; }

    /* ── Hero banner ── */
    .hero {
        background: linear-gradient(135deg, #1a1f2e 0%, #12161f 60%, #1e1428 100%);
        border: 1px solid #2a2f40;
        border-radius: 16px;
        padding: 40px 48px;
        margin-bottom: 32px;
        position: relative;
        overflow: hidden;
    }
    .hero::before {
        content: '';
        position: absolute;
        top: -60px; right: -60px;
        width: 260px; height: 260px;
        background: radial-gradient(circle, rgba(243,130,47,0.15) 0%, transparent 70%);
        pointer-events: none;
    }
    .hero-label {
        font-family: 'DM Sans', sans-serif;
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 3px;
        text-transform: uppercase;
        color: #f3822f;
        margin-bottom: 10px;
    }
    .hero-title {
        font-family: 'Syne', sans-serif;
        font-size: 38px;
        font-weight: 800;
        color: #f0f2f7;
        margin: 0 0 8px 0;
        line-height: 1.1;
    }
    .hero-sub {
        font-size: 15px;
        color: #8891a8;
        margin: 0;
    }

    /* ── Status card ── */
    .status-card {
        background: #14181f;
        border: 1px solid #1f2535;
        border-radius: 12px;
        padding: 20px 24px;
        margin-bottom: 20px;
    }
    .status-card.ok  { border-left: 4px solid #3ddc97; }
    .status-card.err { border-left: 4px solid #e05555; }
    .status-card.warn{ border-left: 4px solid #f3c94a; }
    .status-label {
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 2px;
        text-transform: uppercase;
        margin-bottom: 4px;
    }
    .status-label.ok   { color: #3ddc97; }
    .status-label.err  { color: #e05555; }
    .status-label.warn { color: #f3c94a; }
    .status-text {
        font-size: 13px;
        color: #a0aabf;
        word-break: break-all;
    }

    /* ── Info grid ── */
    .info-grid {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 14px;
        margin-bottom: 28px;
    }
    .info-tile {
        background: #14181f;
        border: 1px solid #1f2535;
        border-radius: 10px;
        padding: 16px 20px;
    }
    .info-tile-label {
        font-size: 10px;
        font-weight: 600;
        letter-spacing: 2px;
        text-transform: uppercase;
        color: #555e75;
        margin-bottom: 6px;
    }
    .info-tile-value {
        font-size: 14px;
        color: #c8d0e0;
        font-weight: 500;
    }

    /* ── Launch button override ── */
    .stButton > button {
        width: 100%;
        background: linear-gradient(135deg, #f3822f, #e8621a) !important;
        color: white !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 16px 24px !important;
        font-family: 'DM Sans', sans-serif !important;
        font-size: 15px !important;
        font-weight: 600 !important;
        letter-spacing: 0.3px !important;
        cursor: pointer !important;
        transition: all 0.2s ease !important;
        box-shadow: 0 4px 20px rgba(243,130,47,0.3) !important;
    }
    .stButton > button:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 6px 28px rgba(243,130,47,0.45) !important;
    }

    /* ── Instructions box ── */
    .instructions {
        background: #14181f;
        border: 1px solid #1f2535;
        border-radius: 12px;
        padding: 22px 26px;
        margin-top: 20px;
    }
    .instructions h4 {
        font-family: 'Syne', sans-serif;
        font-size: 14px;
        color: #c8d0e0;
        margin: 0 0 14px 0;
        letter-spacing: 0.5px;
    }
    .instructions ol {
        margin: 0;
        padding-left: 18px;
        color: #8891a8;
        font-size: 13px;
        line-height: 2;
    }
    .instructions ol li { margin-bottom: 2px; }
    .instructions code {
        background: #1e2435;
        color: #f3822f;
        padding: 2px 6px;
        border-radius: 4px;
        font-size: 12px;
    }
    
    /* Streamlit success/error/info override */
    .stAlert { border-radius: 10px !important; }
</style>
""", unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────────────────────────

def find_pbi_desktop() -> str | None:
    """Return the path to PBIDesktop.exe if found, else None."""
    for p in PBI_DESKTOP_PATHS:
        if os.path.exists(p):
            return p
    return None


def check_pbix() -> tuple[bool, str]:
    """Check if the .pbix file exists. Returns (ok, message)."""
    p = Path(PBIX_PATH)
    if p.exists():
        size_mb = p.stat().st_size / (1024 * 1024)
        return True, f"{size_mb:.1f} MB"
    return False, "File not found"


def launch_report() -> tuple[bool, str]:
    """Open the .pbix in Power BI Desktop. Returns (ok, message)."""
    pbi_exe = find_pbi_desktop()
    if not pbi_exe:
        # Fallback: let Windows choose the default app for .pbix
        try:
            os.startfile(PBIX_PATH)
            return True, "Launched via Windows default application handler."
        except Exception as e:
            return False, str(e)
    try:
        subprocess.Popen([pbi_exe, PBIX_PATH])
        return True, f"Opened with Power BI Desktop at:\n{pbi_exe}"
    except Exception as e:
        return False, str(e)


# ── UI ────────────────────────────────────────────────────────────────────────

# Hero
st.markdown("""
<div class="hero">
    <div class="hero-label">Analytics Dashboard</div>
    <div class="hero-title">PowerBI POC</div>
    <p class="hero-sub">Proof of concept — launch and explore your Power BI report from Streamlit.</p>
</div>
""", unsafe_allow_html=True)

# Check statuses
pbix_ok, pbix_detail = check_pbix()
pbi_exe = find_pbi_desktop()

col1, col2 = st.columns([2, 1])

with col1:
    # Status cards
    if pbix_ok:
        st.markdown(f"""
        <div class="status-card ok">
            <div class="status-label ok">✓ Report File</div>
            <div class="status-text">{PBIX_PATH}</div>
            <div class="status-text" style="margin-top:4px;color:#3ddc97;">{pbix_detail}</div>
        </div>""", unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="status-card err">
            <div class="status-label err">✗ Report File Not Found</div>
            <div class="status-text">{PBIX_PATH}</div>
        </div>""", unsafe_allow_html=True)

    if pbi_exe:
        st.markdown(f"""
        <div class="status-card ok">
            <div class="status-label ok">✓ Power BI Desktop</div>
            <div class="status-text">{pbi_exe}</div>
        </div>""", unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="status-card warn">
            <div class="status-label warn">⚠ Power BI Desktop</div>
            <div class="status-text">Not found at standard paths — will use Windows default handler (.pbix association).</div>
        </div>""", unsafe_allow_html=True)

    # Info grid
    pbix_name = Path(PBIX_PATH).name
    pbix_folder = str(Path(PBIX_PATH).parent)
    st.markdown(f"""
    <div class="info-grid">
        <div class="info-tile">
            <div class="info-tile-label">Report File</div>
            <div class="info-tile-value">{pbix_name}</div>
        </div>
        <div class="info-tile">
            <div class="info-tile-label">Location</div>
            <div class="info-tile-value" style="font-size:12px;">{pbix_folder}</div>
        </div>
        <div class="info-tile">
            <div class="info-tile-label">Platform</div>
            <div class="info-tile-value">{sys.platform.title()}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Launch button
    if st.button("🚀  Open Report in Power BI Desktop", disabled=not pbix_ok):
        ok, msg = launch_report()
        if ok:
            st.success(f"**Report launched!**  \n{msg}")
        else:
            st.error(f"**Launch failed:**  \n{msg}")

with col2:
    st.markdown("""
    <div class="instructions">
        <h4>How it works</h4>
        <ol>
            <li>Verify both status indicators are <span style="color:#3ddc97">green</span></li>
            <li>Click <strong>Open Report</strong></li>
            <li>Power BI Desktop launches with your <code>.pbix</code> file</li>
            <li>Interact with visuals, slicers, and filters natively</li>
        </ol>
        <br>
        <h4>Want in-app embedding?</h4>
        <ol>
            <li>Publish report to <strong>Power BI Service</strong></li>
            <li>Copy the embed URL from <em>File → Embed report</em></li>
            <li>Add the URL to <code>config.toml</code> in this project</li>
            <li>The report will render in an iframe here</li>
        </ol>
    </div>
    """, unsafe_allow_html=True)
