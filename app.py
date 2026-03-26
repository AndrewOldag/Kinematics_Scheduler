import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, date, time, timedelta
import pytz
from icalendar import Calendar, Event, Alarm
from uuid import uuid4
import random
from collections import defaultdict

st.set_page_config(
    page_title="Kinematics Imaging Scheduler",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Global CSS ───────────────────────────────────────────────────────────────

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
/* ─── DARK THEME — mint / teal accent ─────────────────────────────────────── */

/* ─────────────────────────────────────────────────────────────────
   COLOUR TOKENS
   bg0  = deepest background   #0d1117
   bg1  = card / surface        #161b22
   bg2  = elevated surface      #1c2333
   bd   = border                #30363d
   tx0  = primary text          #e6edf3
   tx1  = secondary text        #8b949e
   mint = accent                #a8c265   (teal-400)
   mint2= accent dim            #5a8020
   warn = amber                 #f59e0b
───────────────────────────────────────────────────────────────── */

/* ── App shell ── */
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stMainBlockContainer"] {
    background-color: #0d1117 !important;
}
.block-container {
    padding-top: 1.5rem !important;
    padding-bottom: 2rem !important;
    max-width: 1200px !important;
}

/* ── Sidebar ── */
[data-testid="stSidebar"],
[data-testid="stSidebar"] > div:first-child {
    background-color: #0d1117 !important;
    border-right: 1px solid #30363d !important;
}

/* ── Typography — targeted, NOT * to avoid icon font breakage ── */
body, html,
.stMarkdown, .stMarkdown p, .stMarkdown li, .stMarkdown h1,
.stMarkdown h2, .stMarkdown h3, .stMarkdown h4,
[data-testid="stText"], [data-testid="stMarkdownContainer"],
p, h1, h2, h3, h4, h5, h6,
[data-testid="stWidgetLabel"] p,
[data-testid="stCaptionContainer"] p {
    font-family: 'Inter', sans-serif !important;
    color: #e6edf3 !important;
}
label, [data-testid="stWidgetLabel"] {
    font-family: 'Inter', sans-serif !important;
    color: #8b949e !important;
}
[data-testid="stCaptionContainer"] { color: #8b949e !important; }

/* ── Inputs ── */
input[type="text"], input[type="number"],
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input {
    background-color: #161b22 !important;
    color: #e6edf3 !important;
    border-color: #30363d !important;
    border-radius: 6px !important;
    font-family: 'Inter', sans-serif !important;
}
[data-baseweb="input"] {
    background-color: #161b22 !important;
    border-color: #30363d !important;
}
[data-baseweb="input"] > div {
    background-color: #161b22 !important;
    border-color: #30363d !important;
}

/* ── Time inputs — leave icon font alone, just fix bg/color ── */
[data-testid="stTimeInput"] [data-baseweb="input"] {
    background-color: #161b22 !important;
    border-color: #30363d !important;
}
[data-testid="stTimeInput"] input {
    background-color: #161b22 !important;
    color: #e6edf3 !important;
    border-color: #30363d !important;
}

/* ── Selectbox ── */
[data-testid="stSelectbox"] [data-baseweb="select"] > div {
    background-color: #161b22 !important;
    border-color: #30363d !important;
    color: #e6edf3 !important;
}

/* ── Date input ── */
[data-testid="stDateInput"] input {
    background-color: #161b22 !important;
    color: #e6edf3 !important;
    border-color: #30363d !important;
}

/* ── Number input stepper buttons ── */
[data-testid="stNumberInput"] button {
    background-color: #1c2333 !important;
    color: #8b949e !important;
    border-color: #30363d !important;
}

/* ── Checkbox ── */
[data-testid="stCheckbox"] label span { color: #e6edf3 !important; }

/* ── Toggle ── */
[data-testid="stToggle"] label p { color: #e6edf3 !important; }
[data-testid="stToggle"] [role="switch"][aria-checked="true"] {
    background-color: #a8c265 !important;
}

/* ── Expander ── */
[data-testid="stExpander"] {
    background-color: #161b22 !important;
    border: 1px solid #30363d !important;
    border-radius: 10px !important;
}
[data-testid="stExpander"] summary {
    background-color: #161b22 !important;
    color: #e6edf3 !important;
}
[data-testid="stExpander"] summary:hover {
    background-color: #1c2333 !important;
}
[data-testid="stExpander"] > div > div {
    background-color: #161b22 !important;
}
/* Only colour the text label, never touch font-family here
   (icon span uses Material Icons — overriding breaks the chevron) */
[data-testid="stExpander"] summary p {
    color: #e6edf3 !important;
    font-family: 'Inter', sans-serif !important;
}

/* ── Dataframe ── */
[data-testid="stDataFrame"] iframe,
[data-testid="stDataFrame"] { background: #161b22 !important; }

/* ── Spinner ── */
[data-testid="stSpinner"] p { color: #a8c265 !important; }

/* ── Alert / st.error / st.warning ── */
[data-testid="stAlert"] {
    background-color: #1c1a00 !important;
    border-color: #f59e0b !important;
    color: #fcd34d !important;
}

/* ── Horizontal rule ── */
hr { border-color: #30363d !important; }

/* ── Primary button ── */
[data-testid="stButton"] button[kind="primary"],
[data-testid="stFormSubmitButton"] button {
    background: linear-gradient(135deg, #a8c265, #4a7018) !important;
    border: none !important;
    color: #0d1117 !important;
    font-weight: 700 !important;
    font-family: 'Inter', sans-serif !important;
    border-radius: 8px !important;
    letter-spacing: 0.01em !important;
}
[data-testid="stButton"] button[kind="primary"]:hover {
    background: linear-gradient(135deg, #c4d98a, #5a8020) !important;
}

/* ── Secondary / ghost buttons ── */
[data-testid="stButton"] button:not([kind="primary"]) {
    background-color: #1c2333 !important;
    border: 1px solid #30363d !important;
    color: #8b949e !important;
    font-family: 'Inter', sans-serif !important;
    border-radius: 6px !important;
}
[data-testid="stButton"] button:not([kind="primary"]):hover {
    background-color: #1e2c10 !important;
    color: #e6edf3 !important;
    border-color: #a8c265 !important;
}

/* ── Download button ── */
[data-testid="stDownloadButton"] button {
    background: linear-gradient(135deg, #a8c265, #4a7018) !important;
    border: none !important;
    color: #0d1117 !important;
    font-weight: 700 !important;
    font-family: 'Inter', sans-serif !important;
    border-radius: 8px !important;
    width: 100% !important;
}

/* ── Hide Streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }

/* ─────────────────────────────────────────
   SIDEBAR SECTION LABELS  (### markdown)
───────────────────────────────────────── */
[data-testid="stSidebar"] h3 {
    font-size: 0.68rem !important;
    font-weight: 700 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.12em !important;
    color: #a8c265 !important;
    margin: 1.4rem 0 0.4rem 0 !important;
    padding-bottom: 0.35rem !important;
    border-bottom: 1px solid #30363d !important;
    font-family: 'Inter', sans-serif !important;
}

/* ─────────────────────────────────────────
   CUSTOM HTML COMPONENTS
───────────────────────────────────────── */

/* App header */
.app-header {
    background: linear-gradient(135deg, #111a06 0%, #1c2e0a 50%, #131e07 100%);
    border: 1px solid #a8c26533;
    border-radius: 14px;
    padding: 2rem 2.5rem;
    margin-bottom: 1.5rem;
    box-shadow: 0 0 40px rgba(45,212,191,0.1);
}
.app-header h1 {
    margin: 0 0 0.3rem 0;
    font-size: 1.85rem;
    font-weight: 700;
    letter-spacing: -0.5px;
    color: #e6edf3 !important;
    font-family: 'Inter', sans-serif !important;
}
.app-header p {
    margin: 0;
    font-size: 0.93rem;
    color: #a8c265 !important;
    font-weight: 400;
    font-family: 'Inter', sans-serif !important;
}

/* Section headers */
.section-header {
    display: flex;
    align-items: center;
    gap: 0.6rem;
    margin: 1.8rem 0 1rem 0;
    padding-bottom: 0.5rem;
    border-bottom: 1px solid #30363d;
}
.section-header h2 {
    margin: 0;
    font-size: 1rem;
    font-weight: 700;
    color: #e6edf3 !important;
    letter-spacing: -0.1px;
    font-family: 'Inter', sans-serif !important;
}

/* Metric cards */
.metric-grid { display: grid; gap: 0.8rem; margin-bottom: 1.5rem; }
.metric-grid-5 { grid-template-columns: repeat(5, 1fr); }

.metric-card {
    background: #161b22;
    border-radius: 12px;
    padding: 1.1rem 1.3rem 1rem;
    border: 1px solid #30363d;
    position: relative;
    overflow: hidden;
}
.metric-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: var(--accent, #a8c265);
}
.metric-card .metric-label {
    font-size: 0.66rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: #8b949e !important;
    margin-bottom: 0.4rem;
    font-family: 'Inter', sans-serif !important;
}
.metric-card .metric-value {
    font-size: 1.85rem;
    font-weight: 700;
    color: #e6edf3 !important;
    line-height: 1.1;
    font-family: 'Inter', sans-serif !important;
}
.metric-card .metric-sub {
    font-size: 0.73rem;
    color: #8b949e !important;
    margin-top: 0.2rem;
    font-family: 'Inter', sans-serif !important;
}
.metric-card.warn { background: #1a1500; border-color: #f59e0b66; }
.metric-card.warn::before { background: #f59e0b; }
.metric-card.warn .metric-value { color: #fcd34d !important; }
.metric-card.warn .metric-sub   { color: #f59e0b !important; }

/* Condition cards */
.cond-grid {
    display: grid;
    gap: 0.7rem;
    grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
    margin-bottom: 1.5rem;
}
.cond-card {
    background: #161b22;
    border-radius: 10px;
    padding: 0.95rem 1.15rem;
    border: 1px solid #30363d;
    border-left: 3px solid var(--cond-color, #a8c265);
}
.cond-card .cond-name {
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--cond-color, #a8c265) !important;
    margin-bottom: 0.55rem;
    font-family: 'Inter', sans-serif !important;
}
.cond-card .cond-stat {
    display: flex;
    justify-content: space-between;
    font-size: 0.86rem;
    color: #8b949e !important;
    margin-bottom: 0.2rem;
    font-family: 'Inter', sans-serif !important;
}
.cond-card .cond-stat span:last-child {
    font-weight: 600;
    color: #e6edf3 !important;
}

/* Chart card wrapper */
.chart-card {
    background: #161b22;
    border-radius: 12px;
    border: 1px solid #30363d;
    padding: 0.25rem 0.25rem;
    margin-bottom: 1rem;
    overflow: hidden;
}

/* Warning banner */
.warn-banner {
    background: #1a1200;
    border: 1px solid #f59e0b55;
    border-left: 3px solid #f59e0b;
    border-radius: 8px;
    padding: 0.7rem 1rem;
    margin-bottom: 0.5rem;
    font-size: 0.84rem;
    color: #fcd34d !important;
    font-family: 'Inter', sans-serif !important;
}

/* Mode pill */
.mode-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 99px;
    padding: 0.3rem 0.85rem;
    font-size: 0.76rem;
    color: #8b949e !important;
    font-weight: 500;
    margin-bottom: 1.2rem;
    font-family: 'Inter', sans-serif !important;
}

/* Task list */
.task-container {
    background: #161b22;
    border-radius: 12px;
    border: 1px solid #30363d;
    padding: 0.25rem 1.25rem 1rem;
    margin-bottom: 1rem;
}
.task-day-header {
    font-size: 0.68rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    color: #a8c265 !important;
    margin: 1.1rem 0 0.35rem 0;
    padding-bottom: 0.3rem;
    border-bottom: 1px solid #30363d;
    font-family: 'Inter', sans-serif !important;
}
.task-item {
    display: flex;
    align-items: center;
    gap: 0.8rem;
    padding: 0.5rem 0;
    border-bottom: 1px solid #1c2333;
}
.task-item:last-child { border-bottom: none; }
.task-time {
    font-size: 0.76rem;
    font-weight: 600;
    color: #8b949e !important;
    min-width: 58px;
    font-variant-numeric: tabular-nums;
    font-family: 'Inter', sans-serif !important;
}
.task-badge {
    display: inline-block;
    font-size: 0.6rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    padding: 3px 8px;
    border-radius: 99px;
    min-width: 50px;
    text-align: center;
    flex-shrink: 0;
    font-family: 'Inter', sans-serif !important;
}
.badge-setup { background: #1a2410; color: #a8c265 !important; border: 1px solid #a8c26555; }
.badge-image { background: #182310; color: #7ec850 !important; border: 1px solid #7ec85055; }
.task-desc {
    font-size: 0.85rem;
    color: #c9d1d9 !important;
    line-height: 1.4;
    font-family: 'Inter', sans-serif !important;
}
.task-desc strong { color: #e6edf3 !important; font-weight: 600; }
.sample-chip {
    display: inline-block;
    background: #1c2333;
    border: 1px solid #30363d;
    border-radius: 4px;
    padding: 1px 6px;
    font-family: 'Courier New', monospace !important;
    font-size: 0.79rem;
    color: #a8c265 !important;
}

/* Empty state */
.empty-state {
    text-align: center;
    padding: 5rem 2rem;
    background: #161b22;
    border-radius: 14px;
    border: 1px solid #30363d;
}
.empty-state h3 {
    font-size: 1.05rem;
    font-weight: 600;
    color: #8b949e !important;
    margin-bottom: 0.4rem;
    font-family: 'Inter', sans-serif !important;
}
.empty-state p {
    font-size: 0.875rem;
    color: #484f58 !important;
    font-family: 'Inter', sans-serif !important;
}

/* Export info */
.export-info {
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 10px;
    padding: 0.85rem 1.1rem;
    font-size: 0.82rem;
    color: #8b949e !important;
    line-height: 1.9;
    font-family: 'Inter', sans-serif !important;
}
.export-info strong { color: #e6edf3 !important; }

/* Footer */
.app-footer {
    margin-top: 3rem;
    padding: 1.25rem 0 0.5rem;
    border-top: 1px solid #30363d;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0.6rem;
}
.app-footer .footer-text {
    font-size: 0.75rem;
    color: #484f58 !important;
    font-family: 'Inter', sans-serif !important;
    font-style: italic;
    letter-spacing: 0.02em;
}
.app-footer .ca-flag {
    font-size: 1.1rem;
    line-height: 1;
}
</style>
""", unsafe_allow_html=True)

# ─── Session State Init ────────────────────────────────────────────────────────

def init_state():
    if "conditions" not in st.session_state:
        st.session_state.conditions = ["Control", "Drought"]
    if "time_points" not in st.session_state:
        st.session_state.time_points = [0, 0.5, 1, 2, 4, 8, 16, 24]
    if "schedule_df" not in st.session_state:
        st.session_state.schedule_df = None
    if "schedule_meta" not in st.session_state:
        st.session_state.schedule_meta = None
    if "exp_n_windows" not in st.session_state:
        st.session_state.exp_n_windows = 1
    if "prev_n_windows" not in st.session_state:
        st.session_state.prev_n_windows = 1
    if "after_n_windows" not in st.session_state:
        st.session_state.after_n_windows = 1

init_state()

# ─── Helpers ───────────────────────────────────────────────────────────────────

def abbrev(name):
    return name[:3].upper()

def sample_id(cond, tp, rep):
    tp_str = str(int(tp)) if tp == int(tp) else str(tp)
    return f"{abbrev(cond)}-{tp_str}h-R{rep}"

def mins_to_dt(base_dt, minutes):
    return base_dt + timedelta(minutes=minutes)

def build_working_windows(start_date, day_configs):
    """Returns (setup_windows, imaging_windows).
    Each day config has:
      - can_setup: True  → windows are added to setup_windows
      - can_image: True  → windows are added to imaging_windows
    Supports multiple non-contiguous windows per day (exclusion hours)."""
    base = datetime.combine(start_date, time(0, 0))
    setup_windows = []
    imaging_windows = []
    for i, cfg in enumerate(day_configs):
        if not cfg["working"]:
            continue
        day_start = base + timedelta(days=i)
        for win_start, win_end in cfg.get("windows", []):
            ws = (day_start + timedelta(hours=win_start.hour, minutes=win_start.minute) - base).total_seconds() / 60
            we = (day_start + timedelta(hours=win_end.hour, minutes=win_end.minute) - base).total_seconds() / 60
            if ws >= we:
                continue
            if cfg.get("can_setup", True):
                setup_windows.append((ws, we))
            if cfg.get("can_image", True):
                imaging_windows.append((ws, we))
    return setup_windows, imaging_windows

def next_valid_setup_slot(after_min, setup_dur, working_windows):
    candidate = after_min
    for ws, we in working_windows:
        if candidate > we:
            continue
        start = max(candidate, ws)
        if start + setup_dur <= we:
            return start
    return None

def find_available_microscope(imaging_start, imaging_dur, microscope_busy, num_microscopes=8):
    for mid in range(1, num_microscopes + 1):
        busy = microscope_busy.get(mid, [])
        overlap = any(not (imaging_start >= e or imaging_start + imaging_dur <= s) for s, e in busy)
        if not overlap:
            return mid
    return None

def wait_for_microscope(imaging_target, imaging_dur, microscope_busy, max_wait_mins=240, num_microscopes=8):
    t = imaging_target
    end_search = imaging_target + max_wait_mins
    while t <= end_search:
        mid = find_available_microscope(t, imaging_dur, microscope_busy, num_microscopes)
        if mid is not None:
            return t, mid
        t += 1
    return None, None

def find_free_chamber(before_time, chamber_busy):
    used = set(chamber_busy.keys())
    for cid in sorted(used):
        intervals = chamber_busy[cid]
        if all(before_time >= end for _, end in intervals):
            return cid
    return max(used, default=0) + 1

def compute_effective_setup_windows(setup_windows, imaging_windows, tp_min,
                                    setup_dur, imaging_dur, max_dev_min=10):
    """Return sub-windows of setup_windows where imaging will land within
    max_dev_min of the target incubation time.

    For each imaging window [iws, iwe] and each setup window [sws, swe]:
      setup_end must satisfy: iws - max_dev_min <= setup_end + tp_min <= iwe - imaging_dur
      => setup_start in [iws - tp_min - max_dev_min - setup_dur,
                         iwe - imaging_dur - tp_min - setup_dur]
    Intersect with [sws, swe - setup_dur] (valid start range of setup window).
    """
    effective = []
    for sws, swe in setup_windows:
        for iws, iwe in imaging_windows:
            cand_start = iws - tp_min - max_dev_min - setup_dur
            cand_end   = iwe - imaging_dur - tp_min - setup_dur
            if cand_end < cand_start:
                continue
            actual_s = max(sws, cand_start)
            actual_e = min(swe - setup_dur, cand_end)
            if actual_s <= actual_e:
                # Store as (window_open, window_close) in the same format as setup_windows
                effective.append((actual_s, actual_e + setup_dur))
    effective.sort()
    # Merge overlapping windows
    merged = []
    for ws, we in effective:
        if merged and ws <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], we)
        else:
            merged.append([ws, we])
    return [(ws, we) for ws, we in merged]

# ─── Scheduler ────────────────────────────────────────────────────────────────

def check_feasibility(time_points, setup_dur, imaging_dur, setup_windows, imaging_windows,
                      max_dev_min=10):
    """Return list of (tp, reason) for time points that cannot be scheduled at all."""
    infeasible = []
    for tp in time_points:
        tp_min = tp * 60
        eff = compute_effective_setup_windows(
            setup_windows, imaging_windows, tp_min, setup_dur, imaging_dur, max_dev_min
        )
        if not eff:
            if not imaging_windows:
                reason = "no imaging day configured"
            else:
                max_img_end = max(we for _, we in imaging_windows)
                min_img_start = min(ws for ws, _ in imaging_windows)
                max_span = max_img_end - min(ws for ws, _ in setup_windows) if setup_windows else 0
                if tp_min > max_span:
                    reason = f"requires >{max_span/60:.0f}h span — add a day-after imaging window"
                else:
                    reason = "setup must happen outside available hours — extend your working windows"
            infeasible.append((tp, reason))
    return infeasible

def _interleave_random(samples, rng):
    """Round-robin interleave across time points in random order."""
    groups = defaultdict(list)
    for s in samples:
        groups[s["tp"]].append(s)
    for tp in groups:
        rng.shuffle(groups[tp])
    tp_keys = list(groups.keys())
    ordered = []
    while any(groups[tp] for tp in tp_keys):
        rng.shuffle(tp_keys)
        for tp in tp_keys:
            if groups[tp]:
                ordered.append(groups[tp].pop(0))
    return ordered



def _generate_candidates(setup_windows, imaging_windows, tp_min, setup_dur, imaging_dur):
    """Return sorted list of (setup_start, imaging_start) pairs.

    Candidates are generated by stepping through imaging windows at setup_dur-minute
    intervals. For each imaging_start, the required setup_start = imaging_start - tp_min
    - setup_dur is computed and checked against setup_windows. Only exact-fit pairs
    (no incubation deviation) are returned.
    """
    seen = set()
    candidates = []
    for iws, iwe in imaging_windows:
        t = iws
        while t + imaging_dur <= iwe + 1e-9:
            img_start = t
            setup_start = img_start - tp_min - setup_dur
            setup_end = setup_start + setup_dur
            in_setup = any(ws <= setup_start and setup_end <= we
                           for ws, we in setup_windows)
            if in_setup:
                key = (round(setup_start, 3), round(img_start, 3))
                if key not in seen:
                    seen.add(key)
                    candidates.append((setup_start, img_start))
            t += setup_dur
    candidates.sort()
    return candidates


def _peak_concurrent(intervals):
    """Maximum number of simultaneously overlapping [start, end) intervals."""
    if not intervals:
        return 0
    events = []
    for s, e in intervals:
        events.append((s, 1))
        events.append((e, -1))
    events.sort(key=lambda x: (x[0], x[1]))
    cur = best = 0
    for _, delta in events:
        cur += delta
        best = max(best, cur)
    return best


def _schedule_samples(samples_ordered, setup_dur, imaging_dur, num_microscopes,
                      base_dt, setup_windows, imaging_windows,
                      max_incubation_dev_min=10, batch_setup_dur=1):
    """Score-based scheduler with batch-setup support.

    When a setup starts exactly when the previous one ended (no gap), the user is
    already at the bench, so only batch_setup_dur (e.g. 1 min) is needed instead
    of the full setup_dur (e.g. 10 min).  The candidate grid is therefore at
    1-minute resolution so these back-to-back slots are reachable.

    For each sample, every valid (setup_start, microscope) combination is scored;
    the lowest-scoring feasible option is committed.  Returns (rows, warnings, n_dropped).
    """
    # ── Candidate setup starts at 1-min resolution ──────────────────────────
    # Pre-generate all possible setup start times across all setup windows.
    all_setup_starts = []
    for sws, swe in setup_windows:
        t = sws
        while t < swe - 1e-9:
            all_setup_starts.append(round(t, 3))
            t += 1.0
    all_setup_starts = sorted(set(all_setup_starts))

    # ── Sort: fewest non-batched candidates first, then longest tp ──────────
    # Use _generate_candidates (full-duration, no batching) to count feasibility
    # so hardest time-points get first pick.
    tp_cand_count = {}
    for s in samples_ordered:
        tp = s["tp"]
        if tp not in tp_cand_count:
            tp_cand_count[tp] = len(_generate_candidates(
                setup_windows, imaging_windows, tp * 60, setup_dur, imaging_dur))
    samples_sorted = sorted(samples_ordered,
                            key=lambda s: (tp_cand_count[s["tp"]], -s["tp"]))

    # ── Scheduling state ─────────────────────────────────────────────────────
    operator_bookings = []              # [(start_min, end_min)]
    batch_ends        = set()           # set of times when a setup ended — next setup there is batched
    microscope_busy   = {i: [] for i in range(1, num_microscopes + 1)}
    chamber_busy      = {}
    ch_intervals      = []              # (setup_start, img_end) for peak-concurrent scoring
    scope_counts      = {i: 0 for i in range(1, num_microscopes + 1)}
    rows, warnings    = [], []
    n_dropped         = 0

    # ── Scoring constants ────────────────────────────────────────────────────
    all_wins      = setup_windows + imaging_windows
    day_start_min = min(ws for ws, _ in all_wins) if all_wins else 0
    day_span      = (max(we for _, we in all_wins) - day_start_min) if all_wins else 1440
    if day_span <= 0:
        day_span = 1

    W_CHAMBERS      = 200.0
    W_PREFERRED_HRS = 500.0

    SOFT_AVOID = [
        (   0,  600),   # before 10:00 AM
        (1080, 1140),   # 6:00 PM – 7:00 PM
        (1320, 1440),   # after 10:00 PM
    ]

    def _preferred_hours_pen(t):
        tod = t % 1440
        return W_PREFERRED_HRS if any(a <= tod < b for a, b in SOFT_AVOID) else 0.0

    # ── Main scheduling loop ─────────────────────────────────────────────────
    for s in samples_sorted:
        sid, tp, cond, rep = s["sid"], s["tp"], s["cond"], s["rep"]
        tp_min = tp * 60

        best_choice = None
        best_score  = float("inf")
        peak_before = _peak_concurrent(ch_intervals)

        for setup_start in all_setup_starts:
            # Effective setup duration: 1 min if user is already at the bench
            # (i.e. this slot starts exactly when the previous setup ended)
            is_batch  = round(setup_start, 3) in batch_ends
            eff_dur   = batch_setup_dur if is_batch else setup_dur
            setup_end = setup_start + eff_dur

            # Setup must fit inside a setup window
            if not any(ws <= setup_start and setup_end <= we
                       for ws, we in setup_windows):
                continue

            img_start = setup_end + tp_min
            img_end   = img_start + imaging_dur

            # Imaging must start inside an imaging window (can run past end)
            if not any(ws <= img_start <= we for ws, we in imaging_windows):
                continue

            # Operator constraint: no overlapping setups
            if any(not (setup_end <= os or oe <= setup_start)
                   for os, oe in operator_bookings):
                continue

            # ── Scores that don't depend on microscope choice ────────────────
            x        = (img_start - day_start_min) / day_span
            time_pen = 2.0 * (x - 0.5) ** 2
            hrs_pen  = _preferred_hours_pen(setup_start)

            # Chamber penalty: only call _peak_concurrent when overlap count
            # reaches the current peak (common case: 0 extra cost, skip the call)
            n_ovlp   = sum(1 for cs, ce in ch_intervals
                           if not (setup_start >= ce or img_end <= cs))
            if n_ovlp < peak_before:
                ch_pen = 0.0
            else:
                ch_pen = W_CHAMBERS * (
                    _peak_concurrent(ch_intervals + [(setup_start, img_end)]) - peak_before)

            base_score = time_pen + hrs_pen + ch_pen

            for mid in range(1, num_microscopes + 1):
                # Microscope constraint
                if any(not (img_start >= e or img_end <= s_)
                       for s_, e in microscope_busy[mid]):
                    continue

                avg_cnt = sum(scope_counts.values()) / num_microscopes
                bal_pen = 0.2 * max(0.0, scope_counts[mid] - avg_cnt)

                score = base_score + bal_pen
                if score < best_score:
                    best_score  = score
                    best_choice = (setup_start, eff_dur, img_start, mid)

        if best_choice is None:
            warnings.append(
                f"❌ {sid}: no feasible slot — all microscopes or user time occupied. "
                f"Expand working hours."
            )
            n_dropped += 1
            continue

        setup_start, eff_dur, img_start, mid = best_choice
        setup_end = setup_start + eff_dur
        img_end   = img_start   + imaging_dur
        batched   = eff_dur < setup_dur

        cid = find_free_chamber(setup_start, chamber_busy)
        if cid not in chamber_busy:
            chamber_busy[cid] = []
        chamber_busy[cid].append((setup_start, img_end))
        ch_intervals.append((setup_start, img_end))
        microscope_busy[mid].append((img_start, img_end))
        scope_counts[mid] += 1
        operator_bookings.append((setup_start, setup_end))
        batch_ends.add(round(setup_end, 3))   # next setup at this time = batched

        note = f"Batched setup ({int(eff_dur)} min)" if batched else ""
        rows.append({
            "sid": sid, "cond": cond, "tp": tp, "rep": rep,
            "setup_start_min":   setup_start, "setup_end_min":   setup_end,
            "imaging_start_min": img_start,   "imaging_end_min": img_end,
            "chamber": cid, "microscope": mid, "note": note,
            "setup_start_dt":   mins_to_dt(base_dt, setup_start),
            "setup_end_dt":     mins_to_dt(base_dt, setup_end),
            "imaging_start_dt": mins_to_dt(base_dt, img_start),
            "imaging_end_dt":   mins_to_dt(base_dt, img_end),
        })

    return rows, warnings, n_dropped


def run_scheduler(conditions, time_points, replicates, setup_dur, imaging_dur,
                  num_microscopes, start_date, day_configs,
                  randomize=False, random_seed=None, n_attempts=50,
                  max_incubation_dev_min=10, batch_setup_dur=1):
    setup_windows, imaging_windows = build_working_windows(start_date, day_configs)
    if not setup_windows:
        return None, {"warnings": ["No working days configured."]}
    if not imaging_windows:
        return None, {"warnings": ["No imaging day configured. The experiment day must be a working day."]}

    base_dt = datetime.combine(start_date, time(0, 0))

    samples = []
    for tp in time_points:
        for cond in conditions:
            for rep in range(1, replicates + 1):
                samples.append({"cond": cond, "tp": tp, "rep": rep,
                                 "sid": sample_id(cond, tp, rep)})
    total_samples = len(samples)

    if randomize:
        # Try multiple random tiebreak orderings; keep the best result.
        # The scorer evaluates all candidates per sample, so randomisation mainly
        # affects which sample gets "first pick" when two samples contest the same slot.
        best_rows, best_warnings, best_dropped = [], [], total_samples
        best_attempt = 0
        total_attempts_run = 0
        for attempt in range(n_attempts):
            total_attempts_run += 1
            seed = (random_seed * 1000 + attempt) if random_seed is not None else attempt
            rng = random.Random(seed)
            ordered = _interleave_random(list(samples), rng)
            rows, warns, dropped = _schedule_samples(
                ordered, setup_dur, imaging_dur, num_microscopes,
                base_dt, setup_windows, imaging_windows,
                max_incubation_dev_min=max_incubation_dev_min,
                batch_setup_dur=batch_setup_dur)
            if dropped < best_dropped:
                best_rows, best_warnings, best_dropped = rows, warns, dropped
                best_attempt = attempt + 1
            if best_dropped == 0:
                break

        rows, warnings = best_rows, best_warnings
        if best_dropped > 0:
            warnings.insert(0,
                f"⚠️ After {total_attempts_run} randomized attempts, "
                f"{best_dropped} sample(s) could not be scheduled (best result on attempt {best_attempt}). "
                f"Expand your working hours.")
        else:
            warnings.insert(0,
                f"✓ Complete schedule found on attempt {best_attempt} of {total_attempts_run}.")
    else:
        # Non-randomized: pass samples in longest-tp order; scorer re-sorts by
        # fewest-candidates-first using longest-tp as the tiebreaker.
        ordered = sorted(samples, key=lambda x: -x["tp"])
        rows, warnings, dropped = _schedule_samples(
            ordered, setup_dur, imaging_dur, num_microscopes,
            base_dt, setup_windows, imaging_windows,
            max_incubation_dev_min=max_incubation_dev_min,
            batch_setup_dur=batch_setup_dur)

    df = pd.DataFrame(rows)

    if len(df) > 0:
        for i, r1 in df.iterrows():
            for j, r2 in df.iterrows():
                if i >= j: continue
                if not (r1.setup_end_min <= r2.setup_start_min or r2.setup_end_min <= r1.setup_start_min):
                    warnings.append(f"SETUP OVERLAP: {r1.sid} and {r2.sid}")
                if r1.chamber == r2.chamber:
                    if not (r1.imaging_end_min <= r2.setup_start_min or r2.imaging_end_min <= r1.setup_start_min):
                        warnings.append(f"CHAMBER CONFLICT: {r1.sid} and {r2.sid} on C{r1.chamber}")
                if r1.microscope == r2.microscope:
                    if not (r1.imaging_end_min <= r2.imaging_start_min or r2.imaging_end_min <= r1.imaging_start_min):
                        warnings.append(f"MICROSCOPE CONFLICT: {r1.sid} and {r2.sid} on M{r1.microscope}")

    return df, {"warnings": warnings, "base_dt": base_dt}

# ─── ICS Export ────────────────────────────────────────────────────────────────

def build_ics(df, exp_name, tz_name):
    tz = pytz.timezone(tz_name)
    cal = Calendar()
    cal.add("prodid", "-//Kinematics Scheduler//EN")
    cal.add("version", "2.0")

    def loc(dt):
        return tz.localize(dt)

    for _, r in df.iterrows():
        sid, cid, mid = r["sid"], f"C{r['chamber']}", f"M{r['microscope']}"

        e = Event()
        e.add("uid", str(uuid4()))
        e.add("summary", f"[{exp_name}] SETUP: {sid} → {cid}")
        e.add("dtstart", loc(r["setup_start_dt"]))
        e.add("dtend",   loc(r["setup_end_dt"]))
        e.add("description",
            f"Transfer root to agar pad. Mount in {cid}.\n"
            f"Condition: {r['cond']}  |  Time point: {r['tp']}h  |  Replicate: {r['rep']}\n"
            f"Imaging starts: {r['imaging_start_dt'].strftime('%H:%M on %Y-%m-%d')}\n"
            + (f"\nNote: {r['note']}" if r['note'] else ""))
        a = Alarm(); a.add("action","DISPLAY"); a.add("description",f"Setup: {sid}"); a.add("trigger",timedelta(minutes=-2))
        e.add_component(a); cal.add_component(e)

        e2 = Event()
        e2.add("uid", str(uuid4()))
        e2.add("summary", f"[{exp_name}] IMAGE: {sid} | {cid} → {mid}")
        e2.add("dtstart", loc(r["imaging_start_dt"]))
        e2.add("dtend",   loc(r["imaging_start_dt"] + timedelta(minutes=5)))
        e2.add("description",
            f"Place {cid} on {mid}. Imaging runs for {int(r['imaging_end_min']-r['imaging_start_min'])} min.\n"
            f"Done at: {r['imaging_end_dt'].strftime('%H:%M')}\n"
            + (f"Note: {r['note']}" if r['note'] else ""))
        a2 = Alarm(); a2.add("action","DISPLAY"); a2.add("description",f"Place on scope: {sid}"); a2.add("trigger",timedelta(minutes=-5))
        e2.add_component(a2); cal.add_component(e2)

        e3 = Event()
        e3.add("uid", str(uuid4()))
        e3.add("summary", f"[{exp_name}] DONE: {sid} | Free {cid} & {mid}")
        e3.add("dtstart", loc(r["imaging_end_dt"]))
        e3.add("dtend",   loc(r["imaging_end_dt"] + timedelta(minutes=5)))
        e3.add("description", f"Remove {cid} from {mid}. Clean and return to pool.")
        cal.add_component(e3)

    return cal.to_ical()

# ─── Color palette ─────────────────────────────────────────────────────────────

# Rich, distinct scientific palette
PALETTE = [
    "#a8c265", "#e09a3a", "#7ec850", "#e07070",
    "#c4a030", "#b888e0", "#78c49e", "#e8d060",
]

def condition_color_map(conditions):
    return {c: PALETTE[i % len(PALETTE)] for i, c in enumerate(conditions)}

def hex_to_rgba(hex_color, alpha=1.0):
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2],16), int(h[2:4],16), int(h[4:6],16)
    return f"rgba({r},{g},{b},{alpha})"

# ─── Plotting ─────────────────────────────────────────────────────────────────

CHART_LAYOUT = dict(
    font=dict(family="Inter, sans-serif", size=12, color="#8b949e"),
    paper_bgcolor="#161b22",
    plot_bgcolor="#161b22",
    margin=dict(l=20, r=20, t=50, b=20),
    legend=dict(
        orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1,
        bgcolor="#1c2333", bordercolor="#30363d", borderwidth=1,
        font=dict(size=11, color="#c9d1d9"),
    ),
    xaxis=dict(
        gridcolor="#21262d", gridwidth=1, linecolor="#30363d",
        showgrid=True, tickfont=dict(color="#8b949e"),
        title_font=dict(color="#8b949e"),
    ),
)
BASE_YAXIS = dict(
    gridcolor="#21262d", gridwidth=1, linecolor="#30363d",
    showgrid=False, tickfont=dict(color="#8b949e"),
)

def make_gantt(df, color_map):
    fig = go.Figure()
    base_dt = df["setup_start_dt"].min()
    chambers = sorted(df["chamber"].unique())
    shown_legend = set()

    for cid in chambers:
        sub = df[df["chamber"] == cid]
        for _, r in sub.iterrows():
            color = color_map[r["cond"]]
            y = f"C{cid}"
            show = r["cond"] not in shown_legend
            if show:
                shown_legend.add(r["cond"])

            # Setup bar — solid
            fig.add_trace(go.Bar(
                x=[(r["setup_end_dt"] - r["setup_start_dt"]).total_seconds()/3600],
                y=[y],
                base=[(r["setup_start_dt"] - base_dt).total_seconds()/3600],
                orientation="h",
                marker=dict(color=hex_to_rgba(color, 1.0), line=dict(color="white", width=0.5)),
                name=r["cond"], legendgroup=r["cond"], showlegend=show,
                hovertemplate=(
                    f"<b>{r['sid']}</b>  ·  Setup<br>"
                    f"{r['setup_start_dt'].strftime('%b %d %H:%M')} – {r['setup_end_dt'].strftime('%H:%M')}"
                    "<extra></extra>"
                )
            ))
            # Incubation bar — hatched look via low alpha
            if r["tp"] > 0:
                fig.add_trace(go.Bar(
                    x=[(r["imaging_start_dt"] - r["setup_end_dt"]).total_seconds()/3600],
                    y=[y],
                    base=[(r["setup_end_dt"] - base_dt).total_seconds()/3600],
                    orientation="h",
                    marker=dict(color=hex_to_rgba(color, 0.18),
                                line=dict(color=hex_to_rgba(color, 0.4), width=1)),
                    showlegend=False,
                    hovertemplate=(
                        f"<b>{r['sid']}</b>  ·  Incubation ({r['tp']}h)<br>"
                        f"{r['setup_end_dt'].strftime('%H:%M')} – {r['imaging_start_dt'].strftime('%H:%M')}"
                        "<extra></extra>"
                    )
                ))
            # Imaging bar — medium alpha
            fig.add_trace(go.Bar(
                x=[(r["imaging_end_dt"] - r["imaging_start_dt"]).total_seconds()/3600],
                y=[y],
                base=[(r["imaging_start_dt"] - base_dt).total_seconds()/3600],
                orientation="h",
                marker=dict(color=hex_to_rgba(color, 0.6),
                            line=dict(color=hex_to_rgba(color, 0.85), width=1)),
                showlegend=False,
                hovertemplate=(
                    f"<b>{r['sid']}</b>  ·  Imaging on M{r['microscope']}<br>"
                    f"{r['imaging_start_dt'].strftime('%H:%M')} – {r['imaging_end_dt'].strftime('%H:%M')}"
                    "<extra></extra>"
                )
            ))

    fig.update_layout(
        **CHART_LAYOUT,
        barmode="overlay",
        title=dict(text="Chamber Usage Timeline", font=dict(size=14, color="#e6edf3"), x=0),
        xaxis_title="Hours from experiment start",
        yaxis=dict(**BASE_YAXIS, categoryorder="array",
                   categoryarray=[f"C{c}" for c in sorted(chambers, reverse=True)]),
        height=max(320, len(chambers) * 32 + 120),
    )
    return fig

def make_microscope_gantt(df, color_map):
    fig = go.Figure()
    base_dt = df["imaging_start_dt"].min()
    scopes = sorted(df["microscope"].unique())

    for mid in scopes:
        sub = df[df["microscope"] == mid]
        for _, r in sub.iterrows():
            color = color_map[r["cond"]]
            fig.add_trace(go.Bar(
                x=[(r["imaging_end_dt"] - r["imaging_start_dt"]).total_seconds()/3600],
                y=[f"M{mid}"],
                base=[(r["imaging_start_dt"] - base_dt).total_seconds()/3600],
                orientation="h",
                marker=dict(color=hex_to_rgba(color, 0.75),
                            line=dict(color=hex_to_rgba(color, 0.95), width=1)),
                showlegend=False,
                hovertemplate=(
                    f"<b>{r['sid']}</b>  ·  M{mid}<br>"
                    f"{r['imaging_start_dt'].strftime('%b %d %H:%M')} – {r['imaging_end_dt'].strftime('%H:%M')}"
                    "<extra></extra>"
                )
            ))

    fig.update_layout(
        **CHART_LAYOUT,
        barmode="overlay",
        title=dict(text="Microscope Occupancy", font=dict(size=14, color="#e6edf3"), x=0),
        xaxis_title="Hours from first imaging",
        yaxis=dict(**BASE_YAXIS, categoryorder="array",
                   categoryarray=[f"M{m}" for m in sorted(scopes, reverse=True)]),
        height=max(220, len(scopes) * 38 + 100),
    )
    return fig

# ─── Hour picker options (avoids st.time_input rendering bugs) ────────────────
# Half-hour granularity: 7:00 AM through 11:30 PM

_HALF_HOURS = [(h, m) for h in range(7, 24) for m in (0, 30)]
HOUR_LABELS = [f"{h % 12 or 12}:{m:02d} {'AM' if h < 12 else 'PM'}" for h, m in _HALF_HOURS]
HOUR_TIMES  = {lbl: time(h, m) for lbl, (h, m) in zip(HOUR_LABELS, _HALF_HOURS)}

def default_idx(label):
    if label in HOUR_LABELS:
        return HOUR_LABELS.index(label)
    return 4  # fallback: 9:00 AM (index 4 = (7+2)*2 offset)

# ─── HTML helpers ─────────────────────────────────────────────────────────────

def metric_card(label, value, sub=None, accent="#a8c265", warn=False):
    warn_cls = "warn" if warn else ""
    sub_html = f'<div class="metric-sub">{sub}</div>' if sub else ""
    return f"""
    <div class="metric-card {warn_cls}" style="--accent:{accent}">
      <div class="metric-label">{label}</div>
      <div class="metric-value">{value}</div>
      {sub_html}
    </div>"""

def section_header(icon, title):
    st.markdown(f"""
    <div class="section-header">
      <span class="icon">{icon}</span>
      <h2>{title}</h2>
    </div>""", unsafe_allow_html=True)

# ─── Sidebar ──────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("### Experiment")
    exp_name = st.text_input("Name", value="KinematicsExp", label_visibility="collapsed",
                             placeholder="Experiment name")
    exp_start = st.date_input("Start Date", value=date.today())
    tz_name = st.selectbox("Timezone", options=[
        "America/Los_Angeles", "America/Denver", "America/Chicago",
        "America/New_York", "Europe/London", "Europe/Berlin",
        "Asia/Tokyo", "Australia/Sydney",
    ], index=0, label_visibility="collapsed")

    # ── Working hours — day before + day of only ──
    day_before = exp_start - timedelta(days=1)

    st.markdown("### Working Hours")

    def _render_windows(day_label, day_color, n_key, win_prefix, default_end="5:00 PM", enabled=True):
        """Render add/remove time window rows. Returns list of (start_time, end_time) or None if disabled."""
        if not enabled:
            return []
        n = st.session_state.get(n_key, 1)

        def _rm_window(idx):
            for j in range(idx, n - 1):
                st.session_state[f"{win_prefix}_{j}_s"] = st.session_state.get(f"{win_prefix}_{j+1}_s", HOUR_LABELS[default_idx("9:00 AM")])
                st.session_state[f"{win_prefix}_{j}_e"] = st.session_state.get(f"{win_prefix}_{j+1}_e", HOUR_LABELS[default_idx(default_end)])
            st.session_state[n_key] = max(1, n - 1)
            st.rerun()

        for i in range(n):
            c1, c2, c3 = st.columns([4, 4, 1])
            s_def = default_idx("9:00 AM")
            e_def = default_idx(default_end)
            with c1:
                st.caption("From")
                st.selectbox("s", HOUR_LABELS, index=s_def,
                             key=f"{win_prefix}_{i}_s", label_visibility="collapsed")
            with c2:
                st.caption("To")
                st.selectbox("e", HOUR_LABELS, index=e_def,
                             key=f"{win_prefix}_{i}_e", label_visibility="collapsed")
            with c3:
                st.caption(" ")
                if n > 1:
                    if st.button("✕", key=f"rm_{win_prefix}_{i}"):
                        _rm_window(i)

        if st.button("＋ Add time block", key=f"add_{win_prefix}", use_container_width=True):
            st.session_state[n_key] = n + 1
            st.rerun()

        # Collect and return the window times
        windows = []
        for i in range(n):
            s_lbl = st.session_state.get(f"{win_prefix}_{i}_s", HOUR_LABELS[default_idx("9:00 AM")])
            e_lbl = st.session_state.get(f"{win_prefix}_{i}_e", HOUR_LABELS[default_idx(default_end)])
            if s_lbl in HOUR_TIMES and e_lbl in HOUR_TIMES:
                windows.append((HOUR_TIMES[s_lbl], HOUR_TIMES[e_lbl]))
        return windows

    # Day before
    st.markdown(
        f'<div style="font-size:0.78rem;font-weight:600;color:#8b949e;'
        f'margin:0.6rem 0 0.3rem">DAY BEFORE &nbsp;·&nbsp; '
        f'{day_before.strftime("%a %b %d")}</div>',
        unsafe_allow_html=True,
    )
    prev_enabled = st.checkbox("Available for transfers (setups only — no imaging)", value=False, key="prev_enabled")
    prev_wins = _render_windows(
        day_before.strftime("%a %b %d"), "#8b949e",
        "prev_n_windows", "prev_win",
        default_end="5:00 PM", enabled=prev_enabled,
    )

    # Day of experiment
    st.markdown(
        f'<div style="font-size:0.78rem;font-weight:600;color:#a8c265;'
        f'margin:0.9rem 0 0.3rem">EXPERIMENT DAY &nbsp;·&nbsp; '
        f'{exp_start.strftime("%a %b %d")}</div>',
        unsafe_allow_html=True,
    )
    exp_wins = _render_windows(
        exp_start.strftime("%a %b %d"), "#a8c265",
        "exp_n_windows", "exp_win",
        default_end="5:00 PM", enabled=True,
    )

    # Day after experiment (imaging only — for 16h / 24h time points)
    day_after = exp_start + timedelta(days=1)
    st.markdown(
        f'<div style="font-size:0.78rem;font-weight:600;color:#8b949e;'
        f'margin:0.9rem 0 0.3rem">DAY AFTER &nbsp;·&nbsp; '
        f'{day_after.strftime("%a %b %d")}'
        f'<span style="font-size:0.66rem;color:#484f58;font-weight:400;margin-left:0.4rem">'
        f'(imaging only — for 16h/24h time points)</span></div>',
        unsafe_allow_html=True,
    )
    after_enabled = st.checkbox("Imaging available day after", value=False, key="after_enabled")
    after_wins = _render_windows(
        day_after.strftime("%a %b %d"), "#8b949e",
        "after_n_windows", "after_win",
        default_end="5:00 PM", enabled=after_enabled,
    )

    day_configs = [
        {"working": prev_enabled,  "windows": prev_wins,  "can_setup": True,  "can_image": False},
        {"working": True,          "windows": exp_wins,   "can_setup": True,  "can_image": True},
        {"working": after_enabled, "windows": after_wins, "can_setup": False, "can_image": True},
    ]
    sched_start_date = day_before   # scheduler base = day before

    st.markdown("### Conditions")
    new_conds, rm_conds = [], []
    for i, cond in enumerate(st.session_state.conditions):
        c1, c2 = st.columns([5, 1])
        with c1:
            v = st.text_input(f"c{i}", value=cond, key=f"cond_{i}",
                              label_visibility="collapsed")
            new_conds.append(v)
        with c2:
            if st.button("✕", key=f"rm_cond_{i}") and len(st.session_state.conditions) > 1:
                rm_conds.append(i)
    st.session_state.conditions = [c for i,c in enumerate(new_conds) if i not in rm_conds]
    if st.button("＋ Add Condition", use_container_width=True):
        st.session_state.conditions.append(f"Condition {len(st.session_state.conditions)+1}")
        st.rerun()

    st.markdown("### Time Points (hours)")
    new_tps, rm_tps = [], []
    for i, tp in enumerate(st.session_state.time_points):
        c1, c2 = st.columns([5, 1])
        with c1:
            v = st.number_input(f"tp{i}", value=float(tp), min_value=0.0, step=0.5,
                                key=f"tp_{i}", label_visibility="collapsed")
            new_tps.append(v)
        with c2:
            if st.button("✕", key=f"rm_tp_{i}") and len(st.session_state.time_points) > 1:
                rm_tps.append(i)
    st.session_state.time_points = [t for i,t in enumerate(new_tps) if i not in rm_tps]
    if st.button("＋ Add Time Point", use_container_width=True):
        st.session_state.time_points.append(0.0)
        st.rerun()

    st.markdown("### Parameters")
    replicates            = st.number_input("Replicates per condition × time point", min_value=1, value=2)
    num_microscopes       = st.number_input("Microscopes available", min_value=1, max_value=8, value=8)
    setup_dur             = st.number_input("Setup duration (min)", min_value=1, value=10,
                                           help="Time for the first root transfer in a session.")
    batch_setup_dur       = st.number_input("Batch setup duration (min)", min_value=1, value=1,
                                           help=(
                                               "If you start a new setup immediately after finishing one "
                                               "(no gap), you are already at the bench — each additional "
                                               "transfer only takes this long. Set equal to Setup duration "
                                               "to disable batching."
                                           ))
    imaging_dur           = st.number_input("Imaging duration (min)", min_value=1, value=30)
    max_incubation_dev_min = st.number_input(
        "Incubation tolerance (min)",
        min_value=1, value=10,
        help=(
            "Maximum allowed deviation from the target incubation time. "
            "Samples whose imaging cannot start within this window (e.g. because all microscopes are busy) "
            "are dropped. Increase this to allow the scheduler more flexibility and improve microscope utilization."
        ),
    )

    st.markdown("### Randomization")
    randomize = st.toggle(
        "Randomize imaging times",
        value=False,
        help=(
            "Interleaves setup order across time points so that e.g. 2h, 4h, and 8h "
            "samples are not all imaged at the same time of day. "
            "Prevents time-of-day from being confounded with time point. "
            "May require slightly more chambers than the default optimized schedule."
        ),
    )
    if randomize:
        n_attempts = st.number_input("Attempts", min_value=1, value=100, step=10,
                                     help="Number of random orderings to try. Higher = more likely to find a complete schedule.")
        use_seed = st.checkbox("Fix random seed (for reproducibility)", value=False)
        random_seed = st.number_input("Seed", min_value=0, value=42, step=1,
                                      disabled=not use_seed, label_visibility="collapsed")
        random_seed = int(random_seed) if use_seed else None
    else:
        n_attempts = 50
        random_seed = None

    st.markdown("---")
    recalc = st.button("Calculate Schedule", type="primary", use_container_width=True)

# ─── App Header ───────────────────────────────────────────────────────────────

st.markdown(f"""
<div class="app-header">
  <h1>Kinematics Imaging Scheduler</h1>
  <p>Optimized lab schedule for root kinematics imaging &nbsp;·&nbsp; {exp_name}</p>
</div>
""", unsafe_allow_html=True)

# ─── Schedule Calculation ─────────────────────────────────────────────────────

if recalc:
    # Pre-check: identify time points that physically can't be scheduled before running
    _sw_check, _iw_check = build_working_windows(sched_start_date, day_configs)
    _infeasible = check_feasibility(
        st.session_state.time_points, setup_dur, imaging_dur,
        _sw_check, _iw_check, max_incubation_dev_min,
    )
    if _infeasible:
        _infeasible_msg = ", ".join(
            f"**{tp}h** ({reason})" for tp, reason in _infeasible
        )
        st.warning(
            f"⚠️ **Cannot schedule within ±{max_incubation_dev_min}min tolerance:** {_infeasible_msg}. "
            f"These samples will be skipped. "
            + ("Enable **Imaging available day after** in Working Hours to fix 16h/24h." if
               any(tp >= 8 for tp, _ in _infeasible) else
               "Expand your working hour windows to cover the required incubation spans.")
        )

    with st.spinner("Building optimized schedule..."):
        df, meta = run_scheduler(
            conditions=st.session_state.conditions,
            time_points=st.session_state.time_points,
            replicates=replicates,
            setup_dur=setup_dur,
            imaging_dur=imaging_dur,
            num_microscopes=num_microscopes,
            start_date=sched_start_date,
            day_configs=day_configs,
            randomize=randomize,
            random_seed=random_seed,
            n_attempts=int(n_attempts),
            max_incubation_dev_min=int(max_incubation_dev_min),
            batch_setup_dur=int(batch_setup_dur),
        )
        meta["randomize"] = randomize
        meta["random_seed"] = random_seed
    st.session_state.schedule_df = df
    st.session_state.schedule_meta = meta

df   = st.session_state.schedule_df
meta = st.session_state.schedule_meta

# ─── Footer (always rendered) ─────────────────────────────────────────────────

import base64 as _b64, os as _os
_flag_path = _os.path.join(_os.path.dirname(__file__), "Flag_of_California.svg.png")
with open(_flag_path, "rb") as _f:
    _flag_b64 = _b64.b64encode(_f.read()).decode()
_flag_uri = f"data:image/png;base64,{_flag_b64}"

FOOTER_HTML = f"""
<div style="margin-top:3rem;padding:1.2rem 0 0.75rem;border-top:1px solid #30363d;
            display:flex;align-items:center;justify-content:center;gap:0.8rem;">
  <img src="{_flag_uri}"
       style="height:22px;border-radius:2px;box-shadow:0 1px 6px rgba(0,0,0,0.6);"/>
  <span style="font-size:0.74rem;color:#484f58;font-style:italic;
               font-family:Inter,sans-serif;letter-spacing:0.03em;">
    Proudly made in the Bear Flag Republic
  </span>
</div>
"""
st.markdown(FOOTER_HTML, unsafe_allow_html=True)

# ─── Empty State ──────────────────────────────────────────────────────────────

if df is None:
    st.markdown("""
    <div class="empty-state">
      <div class="icon">🔬</div>
      <h3>No schedule yet</h3>
      <p>Configure your experiment in the sidebar and click <strong>Calculate Schedule</strong>.</p>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

if len(df) == 0:
    st.error("No samples could be scheduled. Check your working hours configuration.")
    st.stop()

# ─── Warnings ─────────────────────────────────────────────────────────────────

warnings = meta.get("warnings", [])
if warnings:
    section_header("⚠️", f"{len(warnings)} Warning{'s' if len(warnings)>1 else ''}")
    for w in warnings:
        st.markdown(f'<div class="warn-banner">{w}</div>', unsafe_allow_html=True)

# ─── Computed Stats ───────────────────────────────────────────────────────────

color_map = condition_color_map(st.session_state.conditions)
num_chambers   = df["chamber"].nunique()
total_samples  = len(df)
exp_end_dt     = df["imaging_end_dt"].max()
exp_start_dt   = df["setup_start_dt"].min()
total_hours    = (exp_end_dt - exp_start_dt).total_seconds() / 3600
scope_util     = (total_samples * imaging_dur) / (num_microscopes * total_hours * 60) * 100 if total_hours else 0
roots_per_cond = df.groupby("cond").size()

# ─── Summary Metrics ──────────────────────────────────────────────────────────

_rand_mode  = meta.get("randomize", False)
_rand_seed  = meta.get("random_seed", None)
_mode_label = (
    f"🎲 Randomized imaging times" +
    (f" &nbsp;·&nbsp; seed {_rand_seed}" if _rand_seed is not None else " &nbsp;·&nbsp; unseeded")
    if _rand_mode else
    "📐 Optimized for minimum chambers"
)
st.markdown(f'<div class="mode-pill">{_mode_label}</div>', unsafe_allow_html=True)

section_header("📊", "Summary")

cards_html = '<div class="metric-grid metric-grid-5">'
cards_html += metric_card("Total Roots",        str(total_samples),    "one root per sample",  accent="#a8c265")
cards_html += metric_card("Chambers Required",  str(num_chambers),
                          "⚠️ consider reducing" if num_chambers > 20 else "minimum needed",
                          accent="#f59e0b" if num_chambers > 20 else "#a8c265",
                          warn=num_chambers > 20)
cards_html += metric_card("Total Agar Pads",    str(total_samples),    "one pad per root",     accent="#7ec850")
cards_html += metric_card("Experiment Duration",f"{total_hours:.1f}h", f"ends {exp_end_dt.strftime('%b %d %H:%M')}", accent="#c4a030")
cards_html += metric_card("Scope Utilization",  f"{scope_util:.0f}%",  f"{num_microscopes} microscopes", accent="#e09a3a")
cards_html += "</div>"
st.markdown(cards_html, unsafe_allow_html=True)

# ─── Per-Condition Breakdown ──────────────────────────────────────────────────

section_header("🧪", "Roots & Agar Pads by Condition")

cond_html = '<div class="cond-grid">'
for cond, count in roots_per_cond.items():
    c = color_map.get(cond, "#a8c265")
    cond_html += f"""
    <div class="cond-card" style="--cond-color:{c}">
      <div class="cond-name">{cond}</div>
      <div class="cond-stat"><span>Roots</span><span>{count}</span></div>
      <div class="cond-stat"><span>Agar pads</span><span>{count}</span></div>
      <div class="cond-stat"><span>Time points</span><span>{df[df['cond']==cond]['tp'].nunique()}</span></div>
    </div>"""
cond_html += "</div>"
st.markdown(cond_html, unsafe_allow_html=True)

# ─── Gantt Charts ─────────────────────────────────────────────────────────────

section_header("📅", "Schedule Timeline")

with st.container():
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    st.plotly_chart(make_gantt(df, color_map), use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

with st.container():
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    st.plotly_chart(make_microscope_gantt(df, color_map), use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

# ─── Detailed Table ───────────────────────────────────────────────────────────

with st.expander("Detailed Schedule Table", expanded=False):
    disp = df[[
        "setup_start_dt","setup_end_dt","imaging_start_dt","imaging_end_dt",
        "sid","cond","tp","rep","chamber","microscope","note"
    ]].copy()
    disp.columns = ["Setup Start","Setup End","Imaging Start","Imaging End",
                    "Sample ID","Condition","Time Point (h)","Replicate",
                    "Chamber","Microscope","Notes"]
    disp["Chamber"]   = "C" + disp["Chamber"].astype(str)
    disp["Microscope"] = "M" + disp["Microscope"].astype(str)
    for col in ["Setup Start","Setup End","Imaging Start","Imaging End"]:
        disp[col] = disp[col].dt.strftime("%Y-%m-%d %H:%M")

    def row_style(row):
        c = color_map.get(row["Condition"], "#ffffff")
        h = c.lstrip("#")
        r2, g2, b2 = int(h[0:2],16), int(h[2:4],16), int(h[4:6],16)
        return [f"background-color: rgba({r2},{g2},{b2},0.08)"] * len(row)

    st.dataframe(disp.style.apply(row_style, axis=1), use_container_width=True, height=400)

# ─── Task List ────────────────────────────────────────────────────────────────

section_header("📋", "Your Task List")

tasks = []
for _, r in df.iterrows():
    tasks.append({
        "dt": r["setup_start_dt"], "type": "setup",
        "sid": r["sid"], "chamber": r["chamber"], "microscope": r["microscope"],
        "tp": r["tp"], "cond": r["cond"],
    })
    tp_label = "0h — immediate" if r["tp"] == 0 else f"{r['tp']}h incubation done"
    tasks.append({
        "dt": r["imaging_start_dt"], "type": "image",
        "sid": r["sid"], "chamber": r["chamber"], "microscope": r["microscope"],
        "tp": r["tp"], "tp_label": tp_label, "cond": r["cond"],
    })
tasks.sort(key=lambda x: x["dt"])

inner = ""
prev_day = None
for t in tasks:
    d = t["dt"].date()
    if d != prev_day:
        inner += f'<div class="task-day-header">{d.strftime("%A, %B %d, %Y")}</div>'
        prev_day = d

    time_str = t["dt"].strftime("%I:%M %p").lstrip("0")
    color = color_map.get(t["cond"], "#a8c265")

    if t["type"] == "setup":
        badge = '<span class="task-badge badge-setup">Setup</span>'
        desc  = (f'<span class="sample-chip">{t["sid"]}</span> &nbsp;'
                 f'&#8594; Chamber <strong>C{t["chamber"]}</strong>'
                 f' &nbsp;<span style="color:{color};font-size:0.75rem;font-weight:700;'
                 f'text-transform:uppercase;letter-spacing:0.05em">{t["cond"]}</span>')
    else:
        badge = '<span class="task-badge badge-image">Image</span>'
        desc  = (f'Place <strong>C{t["chamber"]}</strong> on <strong>M{t["microscope"]}</strong>'
                 f' &nbsp;<span style="color:#94a3b8;font-size:0.8rem">({t["tp_label"]})</span>')

    inner += f"""
    <div class="task-item">
      <span class="task-time">{time_str}</span>
      {badge}
      <span class="task-desc">{desc}</span>
    </div>"""

st.markdown(f'<div class="task-container">{inner}</div>', unsafe_allow_html=True)

# ─── Export ───────────────────────────────────────────────────────────────────

section_header("📆", "Export to Calendar")

col_dl, col_info = st.columns([1, 2])
with col_dl:
    ics_bytes = build_ics(df, exp_name, tz_name)
    st.download_button(
        label="Download .ics File",
        data=ics_bytes,
        file_name=f"{exp_name.replace(' ','_')}_schedule.ics",
        mime="text/calendar",
        type="primary",
        use_container_width=True,
    )
with col_info:
    st.markdown(f"""
    <div class="export-info">
      <strong>{total_samples * 3}</strong> calendar events &nbsp;·&nbsp;
      <strong>{total_samples}</strong> setup reminders &nbsp;·&nbsp;
      <strong>{total_samples}</strong> imaging reminders<br>
      Timezone: <strong>{tz_name}</strong><br>
      Compatible with Google Calendar, Apple Calendar, and Outlook
    </div>
    """, unsafe_allow_html=True)

