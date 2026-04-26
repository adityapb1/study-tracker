# ============================================================
#  Smart Study Planner  –  main.py  (v2 with AI Notes Summarizer)
#
#  Pages:
#    🏠  Dashboard
#    📅  Study Planner
#    ✅  To-Do List
#    📊  Progress Tracker
#    🤖  Notes Summarizer          ← NEW
#
#  Run:  streamlit run main.py
# ============================================================

import streamlit as st
import uuid
import re
from math import ceil, log

# ── Import our new summarizer module ──────────────────────────
from summarizer import (
    extract_text_from_pdf,
    summarize_text,
    extract_key_points,
    get_topic_keywords,
    get_readability_stats,
)

# ─────────────────────────────────────────────
#  PAGE CONFIG  (must be the very first st call)
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Smart Study Planner",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
#  CUSTOM CSS  –  Soft-Pink Modern Theme
# ─────────────────────────────────────────────
st.markdown("""
<style>
/* ── Google Font ── */
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap');

/* ── Global reset ── */
html, body, [class*="css"] {
    font-family: 'Poppins', sans-serif;
}

/* ── App background ── */
.stApp {
    background: linear-gradient(135deg, #fff0f5 0%, #fce4ec 50%, #f8bbd0 100%);
    min-height: 100vh;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #f48fb1 0%, #f06292 100%) !important;
    border-right: none !important;
}
[data-testid="stSidebar"] * { color: #fff !important; }
[data-testid="stSidebar"] .stRadio label {
    color: #fff !important;
    font-weight: 500;
    font-size: 15px;
}
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 { color: #fff !important; }

/* ── Generic card ── */
.card {
    background: rgba(255,255,255,0.92);
    border-radius: 20px;
    padding: 28px 32px;
    box-shadow: 0 8px 32px rgba(240,98,146,0.12),
                0 2px 8px  rgba(240,98,146,0.08);
    margin-bottom: 22px;
    border: 1.5px solid rgba(255,255,255,0.7);
    backdrop-filter: blur(8px);
}

/* ── Section heading ── */
.section-title {
    font-size: 22px;
    font-weight: 700;
    color: #c2185b;
    margin-bottom: 18px;
    display: flex;
    align-items: center;
    gap: 10px;
}

/* ── KPI cards ── */
.kpi-row {
    display: flex;
    gap: 16px;
    flex-wrap: wrap;
    margin-bottom: 22px;
}
.kpi-card {
    flex: 1;
    min-width: 130px;
    background: linear-gradient(135deg, #f48fb1, #f06292);
    border-radius: 18px;
    padding: 22px 18px;
    text-align: center;
    box-shadow: 0 6px 20px rgba(240,98,146,0.25);
    color: #fff;
}
.kpi-card .kpi-num   { font-size: 34px; font-weight: 700; line-height: 1; }
.kpi-card .kpi-label { font-size: 11px; font-weight: 400; margin-top: 6px;
                        opacity: 0.9; text-transform: uppercase; letter-spacing: 0.8px; }

/* ── Timetable table ── */
.tt-table {
    width: 100%;
    border-collapse: separate;
    border-spacing: 0 8px;
}
.tt-table th {
    background: #f06292;
    color: #fff;
    padding: 12px 16px;
    font-weight: 600;
    font-size: 13px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}
.tt-table th:first-child { border-radius: 10px 0 0 10px; }
.tt-table th:last-child  { border-radius: 0 10px 10px 0; }
.tt-table td {
    background: #fff0f5;
    padding: 12px 16px;
    font-size: 14px;
    color: #4a0d27;
    border-top: 1px solid #fce4ec;
    border-bottom: 1px solid #fce4ec;
}
.tt-table td:first-child {
    border-left: 1px solid #fce4ec;
    border-radius: 10px 0 0 10px;
}
.tt-table td:last-child {
    border-right: 1px solid #fce4ec;
    border-radius: 0 10px 10px 0;
}
.diff-hard   { color: #c62828; font-weight: 600; }
.diff-medium { color: #f57c00; font-weight: 600; }
.diff-easy   { color: #2e7d32; font-weight: 600; }

/* ── To-do task cards ── */
.task-card {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #fff;
    border-radius: 14px;
    padding: 14px 18px;
    margin-bottom: 10px;
    box-shadow: 0 2px 12px rgba(240,98,146,0.10);
    border-left: 5px solid #f06292;
}
.task-card.done {
    border-left-color: #a5d6a7;
    background: #f9fbe7;
    opacity: 0.8;
}
.task-text          { font-size: 15px; color: #4a0d27; font-weight: 500; }
.task-text.done-text{ text-decoration: line-through; color: #9e9e9e; }
.task-badge         { font-size: 11px; padding: 4px 10px; border-radius: 20px;
                       font-weight: 600; letter-spacing: 0.4px; }
.badge-pending  { background:#fce4ec; color:#c2185b; }
.badge-done     { background:#dcedc8; color:#33691e; }
.badge-high     { background:#ffcdd2; color:#b71c1c; }
.badge-medium   { background:#fff3e0; color:#e65100; }
.badge-low      { background:#e8f5e9; color:#1b5e20; }

/* ── Progress bar ── */
.prog-wrap {
    background: #fce4ec;
    border-radius: 30px;
    height: 18px;
    overflow: hidden;
    margin: 8px 0 4px;
}
.prog-fill {
    height: 100%;
    border-radius: 30px;
    background: linear-gradient(90deg, #f48fb1, #e91e63);
    transition: width 0.5s ease;
}

/* ── Subject progress rows ── */
.subj-row {
    background: #fff;
    border-radius: 14px;
    padding: 16px 20px;
    margin-bottom: 10px;
    box-shadow: 0 2px 10px rgba(240,98,146,0.08);
}
.subj-name { font-weight: 600; color: #880e4f; font-size: 15px; }

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #f48fb1, #e91e63) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 10px 28px !important;
    font-family: 'Poppins', sans-serif !important;
    font-weight: 600 !important;
    font-size: 14px !important;
    box-shadow: 0 4px 15px rgba(233,30,99,0.25) !important;
    transition: all 0.2s ease !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 7px 20px rgba(233,30,99,0.35) !important;
}

/* ── Input fields ── */
.stTextInput input, .stNumberInput input,
.stSelectbox select, .stTextArea textarea {
    border-radius: 10px !important;
    border: 1.5px solid #f48fb1 !important;
    background: #fff0f5 !important;
    font-family: 'Poppins', sans-serif !important;
    color: #4a0d27 !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: #e91e63 !important;
    box-shadow: 0 0 0 3px rgba(233,30,99,0.12) !important;
}

label { color: #880e4f !important; font-weight: 500 !important; }

/* ── Page title banner ── */
.page-banner {
    background: linear-gradient(135deg, #e91e63 0%, #f06292 60%, #f48fb1 100%);
    border-radius: 22px;
    padding: 28px 36px;
    margin-bottom: 28px;
    color: #fff;
    box-shadow: 0 8px 30px rgba(233,30,99,0.28);
}
.page-banner h1 { font-size: 30px; font-weight: 700; margin: 0; letter-spacing: -0.5px; }
.page-banner p  { margin: 6px 0 0; font-size: 15px; opacity: 0.88; }

hr {
    border: none;
    height: 1.5px;
    background: linear-gradient(90deg, transparent, #f48fb1, transparent);
    margin: 22px 0;
}

/* ── Checkbox ── */
.stCheckbox label { color: #4a0d27 !important; font-weight: 400 !important; }

/* ── File uploader ── */
[data-testid="stFileUploader"] {
    border: 2px dashed #f48fb1 !important;
    border-radius: 14px !important;
    background: #fff0f5 !important;
    padding: 10px !important;
}

/* ══════════════════════════════════════════════
   SUMMARIZER-SPECIFIC STYLES
══════════════════════════════════════════════ */

/* Summary output block */
.summary-box {
    background: linear-gradient(135deg, #fff0f5, #fce4ec);
    border-radius: 16px;
    padding: 22px 26px;
    border-left: 5px solid #e91e63;
    font-size: 15px;
    line-height: 1.75;
    color: #3d0019;
    box-shadow: 0 4px 16px rgba(233,30,99,0.10);
    margin-bottom: 18px;
}

/* Key point bullet */
.kp-item {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    background: #fff;
    border-radius: 12px;
    padding: 12px 18px;
    margin-bottom: 8px;
    box-shadow: 0 2px 8px rgba(240,98,146,0.09);
    border-left: 4px solid #f48fb1;
    font-size: 14px;
    color: #4a0d27;
    line-height: 1.5;
}
.kp-dot {
    width: 26px;
    height: 26px;
    min-width: 26px;
    border-radius: 50%;
    background: linear-gradient(135deg, #f48fb1, #e91e63);
    color: #fff;
    font-size: 12px;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
}

/* Keyword chip */
.kw-chip {
    display: inline-block;
    background: linear-gradient(135deg, #f48fb1 0%, #f06292 100%);
    color: #fff;
    border-radius: 20px;
    padding: 5px 14px;
    font-size: 13px;
    font-weight: 600;
    margin: 4px;
    box-shadow: 0 2px 6px rgba(240,98,146,0.25);
}

/* Stat tile inside summarizer */
.stat-tile {
    background: #fff;
    border-radius: 14px;
    padding: 16px;
    text-align: center;
    box-shadow: 0 3px 12px rgba(240,98,146,0.10);
    border: 1.5px solid #fce4ec;
}
.stat-tile .st-num  { font-size: 26px; font-weight: 700; color: #e91e63; }
.stat-tile .st-lbl  { font-size: 11px; color: #999; text-transform: uppercase;
                       letter-spacing: 0.8px; margin-top: 3px; }

/* Text preview box */
.text-preview {
    background: #fff;
    border-radius: 14px;
    padding: 18px 22px;
    max-height: 220px;
    overflow-y: auto;
    font-size: 13px;
    line-height: 1.7;
    color: #555;
    border: 1.5px solid #fce4ec;
    white-space: pre-wrap;
}

/* Input mode selector pills */
.stRadio [role="radiogroup"] {
    display: flex;
    gap: 10px;
}
.stRadio label {
    background: #fce4ec !important;
    color: #c2185b !important;
    border-radius: 20px !important;
    padding: 6px 18px !important;
    font-size: 13px !important;
    cursor: pointer;
}

/* Scrollbar styling for text preview */
.text-preview::-webkit-scrollbar { width: 5px; }
.text-preview::-webkit-scrollbar-track { background: #fce4ec; border-radius: 10px; }
.text-preview::-webkit-scrollbar-thumb { background: #f48fb1; border-radius: 10px; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
#  SESSION STATE INITIALISATION
# ─────────────────────────────────────────────
def init_state():
    defaults = {
        "subjects":        [],
        "timetable":       [],
        "todos":           [],
        "hours_per_day":   6,
        # Summarizer state
        "summarizer_text": "",
        "summary_result":  None,
        "summary_done":    False,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

init_state()


# ─────────────────────────────────────────────
#  HELPERS  (shared across pages)
# ─────────────────────────────────────────────
DIFF_HOURS = {"Easy": 0.5, "Medium": 1.0, "Hard": 1.5}

def generate_timetable(subjects, hours_per_day):
    tasks = []
    for s in subjects:
        chs = [c.strip() for c in s["chapters"].split(",") if c.strip()]
        for ch in chs:
            tasks.append({"subject": s["name"], "chapter": ch,
                           "difficulty": s["difficulty"], "hours": DIFF_HOURS[s["difficulty"]]})
    if not tasks:
        return []
    schedule, day, used = [], 1, 0.0
    for t in tasks:
        if used + t["hours"] > hours_per_day and used > 0:
            day += 1; used = 0.0
        schedule.append({"day": f"Day {day}", **t})
        used += t["hours"]
    return schedule

def pct(done, total):
    return int(done / total * 100) if total else 0

def progress_bar_html(percent, color="#e91e63"):
    return f"""
    <div class="prog-wrap">
        <div class="prog-fill" style="width:{percent}%;background:{color};"></div>
    </div>
    <small style="color:#c2185b;font-weight:600;">{percent}% complete</small>
    """


# ─────────────────────────────────────────────
#  SIDEBAR  NAVIGATION
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center;padding:10px 0 20px;">
        <div style="font-size:48px;">📚</div>
        <div style="font-size:20px;font-weight:700;letter-spacing:-0.5px;">Smart Study</div>
        <div style="font-size:20px;font-weight:700;letter-spacing:-0.5px;">Planner</div>
        <div style="font-size:12px;opacity:0.8;margin-top:4px;">Your AI Study Companion</div>
    </div>
    <hr style="border-color:rgba(255,255,255,0.3);">
    """, unsafe_allow_html=True)

    page = st.radio(
        "Navigate",
        ["🏠  Dashboard",
         "📅  Study Planner",
         "✅  To-Do List",
         "📊  Progress Tracker",
         "🤖  Notes Summarizer"],   # ← NEW
        label_visibility="collapsed",
    )

    # Quick stats
    total_subjects = len(st.session_state.subjects)
    total_todos    = len(st.session_state.todos)
    done_todos     = sum(1 for t in st.session_state.todos if t["done"])
    total_chs      = sum(len([c for c in s["chapters"].split(",") if c.strip()])
                         for s in st.session_state.subjects)
    done_chs       = sum(s.get("completed", 0) for s in st.session_state.subjects)

    st.markdown(f"""
    <hr style="border-color:rgba(255,255,255,0.3);">
    <div style="font-size:12px;opacity:0.8;margin-bottom:10px;font-weight:600;
                text-transform:uppercase;letter-spacing:1px;">Quick Stats</div>
    <div style="display:flex;flex-direction:column;gap:8px;">
        <div style="background:rgba(255,255,255,0.18);border-radius:12px;padding:10px 14px;">
            📖 <b>{total_subjects}</b> subjects
        </div>
        <div style="background:rgba(255,255,255,0.18);border-radius:12px;padding:10px 14px;">
            ✅ <b>{done_todos}/{total_todos}</b> tasks
        </div>
        <div style="background:rgba(255,255,255,0.18);border-radius:12px;padding:10px 14px;">
            🎯 <b>{done_chs}/{total_chs}</b> chapters
        </div>
    </div>
    """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════
#  PAGE 1 – DASHBOARD
# ═══════════════════════════════════════════════════════════════
if page == "🏠  Dashboard":
    st.markdown("""
    <div class="page-banner">
        <h1>🏠 Dashboard</h1>
        <p>Welcome back! Here's your study overview for today.</p>
    </div>""", unsafe_allow_html=True)

    total_chs  = sum(len([c for c in s["chapters"].split(",") if c.strip()])
                     for s in st.session_state.subjects)
    done_chs   = sum(s.get("completed", 0) for s in st.session_state.subjects)
    done_todos = sum(1 for t in st.session_state.todos if t["done"])
    total_todos= len(st.session_state.todos)
    ov         = pct(done_chs, total_chs)

    st.markdown(f"""
    <div class="kpi-row">
        <div class="kpi-card">
            <div class="kpi-num">{len(st.session_state.subjects)}</div>
            <div class="kpi-label">Subjects</div>
        </div>
        <div class="kpi-card" style="background:linear-gradient(135deg,#ce93d8,#9c27b0);">
            <div class="kpi-num">{total_chs}</div>
            <div class="kpi-label">Chapters</div>
        </div>
        <div class="kpi-card" style="background:linear-gradient(135deg,#80cbc4,#009688);">
            <div class="kpi-num">{done_todos}/{total_todos}</div>
            <div class="kpi-label">Tasks Done</div>
        </div>
        <div class="kpi-card" style="background:linear-gradient(135deg,#ffcc80,#ff9800);">
            <div class="kpi-num">{ov}%</div>
            <div class="kpi-label">Overall Progress</div>
        </div>
    </div>""", unsafe_allow_html=True)

    col1, col2 = st.columns([3, 2], gap="large")

    with col1:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">📅 Today\'s Study Plan</div>', unsafe_allow_html=True)
        day1 = [e for e in st.session_state.timetable if e["day"] == "Day 1"]
        if day1:
            rows = "".join(
                f"<tr><td>{e['subject']}</td><td>{e['chapter']}</td>"
                f"<td class='diff-{e['difficulty'].lower()}'>{e['difficulty']}</td>"
                f"<td>{e['hours']}h</td></tr>"
                for e in day1
            )
            st.markdown(f"""<table class="tt-table">
                <tr><th>Subject</th><th>Chapter</th><th>Difficulty</th><th>Hours</th></tr>
                {rows}</table>""", unsafe_allow_html=True)
        else:
            st.info("No timetable yet. Head to **📅 Study Planner** to generate one!")
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">✅ Pending Tasks</div>', unsafe_allow_html=True)
        pending = [t for t in st.session_state.todos if not t["done"]]
        if pending:
            for t in pending[:5]:
                st.markdown(f"""
                <div class="task-card" style="margin-bottom:8px;">
                    <span class="task-text">{t['text']}</span>
                    <span class="task-badge badge-{t['priority'].lower()}">{t['priority']}</span>
                </div>""", unsafe_allow_html=True)
            if len(pending) > 5:
                st.caption(f"…and {len(pending)-5} more")
        else:
            st.success("🎉 All tasks done!")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">📊 Overall Study Progress</div>', unsafe_allow_html=True)
    if st.session_state.subjects:
        for s in st.session_state.subjects:
            chs = [c.strip() for c in s["chapters"].split(",") if c.strip()]
            tc  = len(chs)
            dc  = min(s.get("completed", 0), tc)
            p   = pct(dc, tc)
            clr = {"Easy":"#66bb6a","Medium":"#ffa726","Hard":"#ef5350"}.get(s["difficulty"],"#e91e63")
            st.markdown(f"""
            <div class="subj-row">
                <div style="display:flex;justify-content:space-between;margin-bottom:4px;">
                    <span class="subj-name">{s['name']}</span>
                    <span style="font-size:13px;color:#888;">{dc}/{tc} chapters</span>
                </div>
                {progress_bar_html(p, clr)}
            </div>""", unsafe_allow_html=True)
    else:
        st.info("Add subjects in **📅 Study Planner** to see progress here.")
    st.markdown('</div>', unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════
#  PAGE 2 – STUDY PLANNER
# ═══════════════════════════════════════════════════════════════
elif page == "📅  Study Planner":
    st.markdown("""
    <div class="page-banner">
        <h1>📅 Study Planner</h1>
        <p>Add subjects and generate a personalised daily timetable.</p>
    </div>""", unsafe_allow_html=True)

    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">➕ Add a Subject</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns([2, 3, 1])
    with c1: subj_name  = st.text_input("Subject Name", placeholder="e.g. Mathematics")
    with c2: chapters   = st.text_input("Chapters (comma-separated)", placeholder="e.g. Algebra, Geometry")
    with c3: difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"])
    if st.button("Add Subject ➕"):
        if subj_name.strip() and chapters.strip():
            st.session_state.subjects.append({
                "name": subj_name.strip(), "chapters": chapters.strip(),
                "difficulty": difficulty, "completed": 0})
            st.success(f"✅ **{subj_name}** added!")
            st.rerun()
        else:
            st.warning("Please enter both subject name and chapters.")
    st.markdown('</div>', unsafe_allow_html=True)

    if st.session_state.subjects:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">📚 Your Subjects</div>', unsafe_allow_html=True)
        for i, s in enumerate(st.session_state.subjects):
            chs = [c.strip() for c in s["chapters"].split(",") if c.strip()]
            ci, cd = st.columns([6, 1])
            with ci:
                st.markdown(f"""
                <div class="task-card" style="border-left-color:#ce93d8;">
                    <div>
                        <span class="task-text" style="color:#6a1b9a;">📖 {s['name']}</span>
                        <div style="font-size:12px;color:#888;margin-top:3px;">
                            {len(chs)} chapter(s): {', '.join(chs[:4])}{'…' if len(chs)>4 else ''}
                        </div>
                    </div>
                    <span class="task-badge diff-{s['difficulty'].lower()}"
                          style="background:#f3e5f5;color:#7b1fa2;">{s['difficulty']}</span>
                </div>""", unsafe_allow_html=True)
            with cd:
                if st.button("🗑️", key=f"ds{i}"):
                    st.session_state.subjects.pop(i)
                    st.session_state.timetable = []
                    st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">⚙️ Generate Timetable</div>', unsafe_allow_html=True)
        h = st.slider("Study hours per day", 1, 12, st.session_state.hours_per_day)
        st.session_state.hours_per_day = h
        if st.button("🗓️ Generate My Timetable"):
            tt = generate_timetable(st.session_state.subjects, h)
            if tt:
                st.session_state.timetable = tt
                days_count = len(set(e["day"] for e in tt))
                st.success(f"✅ Timetable generated! **{days_count} days** scheduled.")
                st.rerun()
            else:
                st.warning("No chapters to schedule.")
        st.markdown('</div>', unsafe_allow_html=True)

    if st.session_state.timetable:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">🗓️ Your Study Timetable</div>', unsafe_allow_html=True)
        tt   = st.session_state.timetable
        days = sorted(set(e["day"] for e in tt), key=lambda d: int(d.split()[1]))
        for day in days:
            entries = [e for e in tt if e["day"] == day]
            total_h = sum(e["hours"] for e in entries)
            st.markdown(f"""
            <div style="margin:16px 0 6px;font-weight:700;color:#c2185b;font-size:15px;">
                📆 {day} &nbsp;|&nbsp;
                <span style="color:#888;font-weight:400;">Total: {total_h}h</span>
            </div>""", unsafe_allow_html=True)
            rows = "".join(
                f"<tr><td>{e['subject']}</td><td>{e['chapter']}</td>"
                f"<td class='diff-{e['difficulty'].lower()}'>{e['difficulty']}</td>"
                f"<td>{e['hours']}h</td></tr>"
                for e in entries
            )
            st.markdown(f"""<table class="tt-table">
                <tr><th>Subject</th><th>Chapter</th><th>Difficulty</th><th>Hours</th></tr>
                {rows}</table>""", unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════
#  PAGE 3 – TO-DO LIST
# ═══════════════════════════════════════════════════════════════
elif page == "✅  To-Do List":
    st.markdown("""
    <div class="page-banner">
        <h1>✅ To-Do List</h1>
        <p>Manage tasks, stay organised, and crush your goals!</p>
    </div>""", unsafe_allow_html=True)

    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">➕ Add New Task</div>', unsafe_allow_html=True)
    c1, c2 = st.columns([4, 1])
    with c1: new_task = st.text_input("Task", placeholder="e.g. Revise Chapter 3 – Algebra", label_visibility="collapsed")
    with c2: priority = st.selectbox("Priority", ["High", "Medium", "Low"], label_visibility="collapsed")
    if st.button("Add Task ✅"):
        if new_task.strip():
            st.session_state.todos.append({"id": str(uuid.uuid4()), "text": new_task.strip(),
                                            "priority": priority, "done": False})
            st.success("Task added!")
            st.rerun()
        else:
            st.warning("Please enter a task description.")
    st.markdown('</div>', unsafe_allow_html=True)

    total  = len(st.session_state.todos)
    done   = sum(1 for t in st.session_state.todos if t["done"])
    pend   = total - done
    st.markdown(f"""
    <div class="kpi-row">
        <div class="kpi-card"><div class="kpi-num">{total}</div><div class="kpi-label">Total Tasks</div></div>
        <div class="kpi-card" style="background:linear-gradient(135deg,#ef9a9a,#e53935);">
            <div class="kpi-num">{pend}</div><div class="kpi-label">Pending</div></div>
        <div class="kpi-card" style="background:linear-gradient(135deg,#a5d6a7,#43a047);">
            <div class="kpi-num">{done}</div><div class="kpi-label">Completed</div></div>
        <div class="kpi-card" style="background:linear-gradient(135deg,#90caf9,#1976d2);">
            <div class="kpi-num">{pct(done,total)}%</div><div class="kpi-label">Done Rate</div></div>
    </div>""", unsafe_allow_html=True)

    flt = st.radio("Filter", ["All", "Pending", "Completed"], horizontal=True, label_visibility="collapsed")
    todos = st.session_state.todos
    visible = (todos if flt == "All"
               else [t for t in todos if not t["done"]] if flt == "Pending"
               else [t for t in todos if t["done"]])

    if not visible:
        st.markdown("""
        <div class="card" style="text-align:center;padding:40px;">
            <div style="font-size:48px;">🎉</div>
            <div style="font-size:18px;color:#c2185b;font-weight:600;margin-top:10px;">Nothing here yet!</div>
            <div style="color:#888;margin-top:4px;">Add a task above to get started.</div>
        </div>""", unsafe_allow_html=True)
    else:
        pending_v = [t for t in visible if not t["done"]]
        if pending_v:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<div class="section-title">⏳ Pending Tasks</div>', unsafe_allow_html=True)
            for t in pending_v:
                idx = next(i for i, x in enumerate(todos) if x["id"] == t["id"])
                cc, ci, cd = st.columns([0.5, 6, 0.5])
                with cc:
                    if st.checkbox("", key=f"chk_{t['id']}", label_visibility="collapsed"):
                        st.session_state.todos[idx]["done"] = True; st.rerun()
                with ci:
                    st.markdown(f"""
                    <div class="task-card">
                        <span class="task-text">{t['text']}</span>
                        <span class="task-badge badge-{t['priority'].lower()}">{t['priority']}</span>
                    </div>""", unsafe_allow_html=True)
                with cd:
                    if st.button("🗑️", key=f"dt_{t['id']}"):
                        st.session_state.todos.pop(idx); st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

        done_v = [t for t in visible if t["done"]]
        if done_v:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<div class="section-title">🎉 Completed Tasks</div>', unsafe_allow_html=True)
            for t in done_v:
                idx = next(i for i, x in enumerate(todos) if x["id"] == t["id"])
                ci, cu, cd = st.columns([6, 1, 0.5])
                with ci:
                    st.markdown(f"""
                    <div class="task-card done">
                        <span class="task-text done-text">{t['text']}</span>
                        <span class="task-badge badge-done">Done ✓</span>
                    </div>""", unsafe_allow_html=True)
                with cu:
                    if st.button("↩️", key=f"un_{t['id']}"):
                        st.session_state.todos[idx]["done"] = False; st.rerun()
                with cd:
                    if st.button("🗑️", key=f"dt2_{t['id']}"):
                        st.session_state.todos.pop(idx); st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

    if any(t["done"] for t in st.session_state.todos):
        st.markdown('<br>', unsafe_allow_html=True)
        if st.button("🧹 Clear All Completed Tasks"):
            st.session_state.todos = [t for t in st.session_state.todos if not t["done"]]
            st.rerun()


# ═══════════════════════════════════════════════════════════════
#  PAGE 4 – PROGRESS TRACKER
# ═══════════════════════════════════════════════════════════════
elif page == "📊  Progress Tracker":
    st.markdown("""
    <div class="page-banner">
        <h1>📊 Progress Tracker</h1>
        <p>Track your chapter completion and celebrate every milestone!</p>
    </div>""", unsafe_allow_html=True)

    if not st.session_state.subjects:
        st.markdown("""
        <div class="card" style="text-align:center;padding:50px;">
            <div style="font-size:56px;">📚</div>
            <div style="font-size:20px;color:#c2185b;font-weight:600;margin-top:12px;">No subjects added yet</div>
            <div style="color:#888;margin-top:6px;">Go to <b>📅 Study Planner</b> first.</div>
        </div>""", unsafe_allow_html=True)
    else:
        total_chs = sum(len([c for c in s["chapters"].split(",") if c.strip()])
                        for s in st.session_state.subjects)
        done_chs  = sum(s.get("completed", 0) for s in st.session_state.subjects)
        ov        = pct(done_chs, total_chs)

        st.markdown(f"""
        <div class="card" style="text-align:center;">
            <div style="font-size:64px;font-weight:800;color:#e91e63;line-height:1;">{ov}%</div>
            <div style="font-size:16px;color:#888;margin-top:8px;">Overall Completion</div>
            {progress_bar_html(ov)}
            <div style="margin-top:12px;font-size:14px;color:#4a0d27;">
                {done_chs} of {total_chs} chapters completed
            </div>
        </div>""", unsafe_allow_html=True)

        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">📖 Subject-wise Progress</div>', unsafe_allow_html=True)
        for i, s in enumerate(st.session_state.subjects):
            chs  = [c.strip() for c in s["chapters"].split(",") if c.strip()]
            tc   = len(chs)
            dc   = min(s.get("completed", 0), tc)
            p    = pct(dc, tc)
            clr  = {"Easy":"#66bb6a","Medium":"#ffa726","Hard":"#ef5350"}.get(s["difficulty"],"#e91e63")
            st.markdown(f"""
            <div class="subj-row">
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
                    <span class="subj-name">📖 {s['name']}</span>
                    <span style="font-size:13px;background:#fce4ec;color:#c2185b;
                          padding:3px 10px;border-radius:20px;font-weight:600;">{s['difficulty']}</span>
                </div>
                {progress_bar_html(p, clr)}
                <div style="font-size:13px;color:#888;margin-top:6px;">Chapters: {', '.join(chs)}</div>
            </div>""", unsafe_allow_html=True)
            cm, cn, cp = st.columns([1, 2, 1])
            with cm:
                if st.button("➖", key=f"mn{i}"):
                    if st.session_state.subjects[i]["completed"] > 0:
                        st.session_state.subjects[i]["completed"] -= 1; st.rerun()
            with cn:
                st.markdown(
                    f'<div style="text-align:center;padding:8px;font-weight:600;color:#c2185b;">'
                    f'{dc}/{tc} done</div>', unsafe_allow_html=True)
            with cp:
                if st.button("➕", key=f"pl{i}"):
                    if st.session_state.subjects[i]["completed"] < tc:
                        st.session_state.subjects[i]["completed"] += 1; st.rerun()

            badge = ("🏆 Subject Complete!" if p==100
                     else "🔥 Almost there!" if p>=75
                     else "💪 Halfway through!" if p>=50 else "")
            if badge:
                color_b = "#2e7d32" if p==100 else "#f57c00" if p>=75 else "#1976d2"
                st.markdown(
                    f'<div style="text-align:center;color:{color_b};font-weight:700;'
                    f'font-size:14px;margin:4px 0;">{badge}</div>', unsafe_allow_html=True)
            st.markdown("<hr>", unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        if st.button("🔄 Reset All Progress"):
            for s in st.session_state.subjects: s["completed"] = 0
            st.success("Progress reset."); st.rerun()


# ═══════════════════════════════════════════════════════════════
#  PAGE 5 – NOTES SUMMARIZER  (NEW)
# ═══════════════════════════════════════════════════════════════
elif page == "🤖  Notes Summarizer":

    st.markdown("""
    <div class="page-banner" style="background:linear-gradient(135deg,#ad1457 0%,#e91e63 55%,#f48fb1 100%);">
        <h1>🤖 AI Notes Summarizer</h1>
        <p>Upload your PDF or paste notes — get an instant smart summary & key points.</p>
    </div>""", unsafe_allow_html=True)

    # ── Input mode ──────────────────────────────────────────
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">📥 Input Your Notes</div>', unsafe_allow_html=True)

    input_mode = st.radio(
        "Choose input type",
        ["📄 Upload PDF", "✏️ Paste Text"],
        horizontal=True,
        label_visibility="collapsed",
    )

    raw_text = ""

    if input_mode == "📄 Upload PDF":
        st.markdown("""
        <div style="font-size:13px;color:#888;margin-bottom:12px;">
            Upload a PDF (lecture notes, textbook chapter, article…) and we'll extract &amp; summarise it.
        </div>""", unsafe_allow_html=True)

        uploaded = st.file_uploader(
            "Drop your PDF here",
            type=["pdf"],
            label_visibility="collapsed",
        )

        if uploaded is not None:
            with st.spinner("📖 Extracting text from PDF…"):
                raw_text = extract_text_from_pdf(uploaded)

            if raw_text.startswith("[PDF extraction error"):
                st.error(raw_text)
                raw_text = ""
            elif len(raw_text.strip()) < 50:
                st.warning("⚠️ Very little text was extracted. The PDF may be image-based (scanned). "
                           "Try the **Paste Text** mode instead.")
                raw_text = ""
            else:
                st.success(f"✅ PDF extracted — **{len(raw_text.split())} words** found.")

    else:   # Paste Text mode
        raw_text = st.text_area(
            "Paste your notes here",
            placeholder="Paste lecture notes, paragraphs, chapter text… (minimum 50 words for a good summary)",
            height=220,
            label_visibility="collapsed",
        )

    st.markdown('</div>', unsafe_allow_html=True)

    # ── Options ─────────────────────────────────────────────
    if raw_text and len(raw_text.split()) >= 20:

        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">⚙️ Summarizer Options</div>', unsafe_allow_html=True)

        oc1, oc2 = st.columns(2)
        with oc1:
            num_sentences = st.slider(
                "Summary length (sentences)", min_value=2, max_value=12, value=5,
                help="How many sentences to include in the summary.")
        with oc2:
            num_keypoints = st.slider(
                "Key points to extract", min_value=3, max_value=12, value=6,
                help="Number of key bullet points.")

        run_btn = st.button("✨ Summarize My Notes")
        st.markdown('</div>', unsafe_allow_html=True)

        if run_btn:
            with st.spinner("🧠 Analysing text and generating summary…"):
                summary   = summarize_text(raw_text, num_sentences)
                keypoints = extract_key_points(raw_text, num_keypoints)
                keywords  = get_topic_keywords(raw_text, 12)
                stats     = get_readability_stats(raw_text)

            # Save to session state so results persist across reruns
            st.session_state.summary_result = {
                "summary":   summary,
                "keypoints": keypoints,
                "keywords":  keywords,
                "stats":     stats,
                "text":      raw_text,
            }
            st.session_state.summary_done = True

    # ── Render results ───────────────────────────────────────
    if st.session_state.summary_done and st.session_state.summary_result:
        res = st.session_state.summary_result

        # ── Text preview ────────────────────────────────────
        with st.expander("📃 Extracted Text Preview", expanded=False):
            preview = res["text"][:2000] + ("…" if len(res["text"]) > 2000 else "")
            st.markdown(f'<div class="text-preview">{preview}</div>', unsafe_allow_html=True)

        # ── Readability stats ────────────────────────────────
        s = res["stats"]
        st.markdown(f"""
        <div class="kpi-row" style="margin-bottom:24px;">
            <div class="kpi-card" style="background:linear-gradient(135deg,#f48fb1,#e91e63);">
                <div class="kpi-num">{s['word_count']}</div>
                <div class="kpi-label">Words</div>
            </div>
            <div class="kpi-card" style="background:linear-gradient(135deg,#ce93d8,#9c27b0);">
                <div class="kpi-num">{s['sentence_count']}</div>
                <div class="kpi-label">Sentences</div>
            </div>
            <div class="kpi-card" style="background:linear-gradient(135deg,#80cbc4,#009688);">
                <div class="kpi-num">{s['unique_words']}</div>
                <div class="kpi-label">Unique Words</div>
            </div>
            <div class="kpi-card" style="background:linear-gradient(135deg,#ffcc80,#ff9800);">
                <div class="kpi-num">{s['reading_time_minutes']}m</div>
                <div class="kpi-label">Read Time</div>
            </div>
            <div class="kpi-card" style="background:linear-gradient(135deg,#90caf9,#1976d2);">
                <div class="kpi-num">{s['avg_sentence_length']}</div>
                <div class="kpi-label">Avg Sent Len</div>
            </div>
        </div>""", unsafe_allow_html=True)

        # ── Summary & Key Points columns ─────────────────────
        scol, kcol = st.columns([3, 2], gap="large")

        with scol:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<div class="section-title">📝 Smart Summary</div>', unsafe_allow_html=True)
            st.markdown(
                f'<div class="summary-box">{res["summary"]}</div>',
                unsafe_allow_html=True,
            )
            # Copy-to-clipboard hint
            st.caption("💡 Select the summary text above to copy it.")
            st.markdown('</div>', unsafe_allow_html=True)

        with kcol:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<div class="section-title">🎯 Key Points</div>', unsafe_allow_html=True)
            for idx, kp in enumerate(res["keypoints"], 1):
                st.markdown(f"""
                <div class="kp-item">
                    <div class="kp-dot">{idx}</div>
                    <div>{kp}</div>
                </div>""", unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        # ── Topic Keywords ───────────────────────────────────
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">🏷️ Topic Keywords</div>', unsafe_allow_html=True)
        st.markdown("""
        <div style="font-size:13px;color:#888;margin-bottom:14px;">
            The most significant content words in your notes, ranked by frequency.
        </div>""", unsafe_allow_html=True)

        # Chips row
        chips = ""
        for kw, score in res["keywords"]:
            opacity = max(0.55, score)
            chips += (f'<span class="kw-chip" style="opacity:{opacity:.2f};">'
                      f'{kw} <span style="font-size:10px;opacity:0.8;">({score:.2f})</span></span>')
        st.markdown(f'<div style="line-height:2.4;">{chips}</div>', unsafe_allow_html=True)

        # Horizontal bar chart via HTML/CSS
        st.markdown('<hr>', unsafe_allow_html=True)
        st.markdown('<div style="font-weight:600;color:#c2185b;margin-bottom:10px;font-size:14px;">Keyword Frequency Chart</div>',
                    unsafe_allow_html=True)
        for kw, score in res["keywords"][:8]:
            bar_w = int(score * 100)
            st.markdown(f"""
            <div style="display:flex;align-items:center;gap:12px;margin-bottom:8px;">
                <div style="width:110px;font-size:13px;color:#4a0d27;font-weight:500;text-align:right;">
                    {kw}
                </div>
                <div style="flex:1;background:#fce4ec;border-radius:20px;height:14px;overflow:hidden;">
                    <div style="width:{bar_w}%;height:100%;border-radius:20px;
                         background:linear-gradient(90deg,#f48fb1,#e91e63);"></div>
                </div>
                <div style="width:36px;font-size:12px;color:#888;">{score:.2f}</div>
            </div>""", unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

        # ── Reset button ─────────────────────────────────────
        st.markdown('<br>', unsafe_allow_html=True)
        if st.button("🔄 Clear & Start Over"):
            st.session_state.summary_result = None
            st.session_state.summary_done   = False
            st.session_state.summarizer_text = ""
            st.rerun()

    elif raw_text and len(raw_text.split()) < 20:
        st.warning("⚠️ Please enter at least 20 words for a meaningful summary.")

    elif not raw_text and not st.session_state.summary_done:
        # Empty state illustration
        st.markdown("""
        <div class="card" style="text-align:center;padding:50px 30px;">
            <div style="font-size:64px;">🧠</div>
            <div style="font-size:20px;font-weight:700;color:#c2185b;margin-top:16px;">
                Ready to summarize your notes!
            </div>
            <div style="color:#888;margin-top:8px;font-size:14px;line-height:1.7;">
                Upload a <b>PDF</b> or <b>paste your text</b> above, then hit
                <b style="color:#e91e63;">✨ Summarize</b>.<br>
                You'll get a smart summary, key points, and top keywords — instantly.
            </div>
            <div style="margin-top:24px;display:flex;justify-content:center;gap:20px;flex-wrap:wrap;">
                <div style="background:#fce4ec;border-radius:14px;padding:14px 20px;font-size:13px;color:#880e4f;">
                    📄 Supports PDF files
                </div>
                <div style="background:#fce4ec;border-radius:14px;padding:14px 20px;font-size:13px;color:#880e4f;">
                    ✏️ Accepts pasted text
                </div>
                <div style="background:#fce4ec;border-radius:14px;padding:14px 20px;font-size:13px;color:#880e4f;">
                    ⚡ No internet API needed
                </div>
                <div style="background:#fce4ec;border-radius:14px;padding:14px 20px;font-size:13px;color:#880e4f;">
                    🏷️ Keyword extraction
                </div>
            </div>
        </div>""", unsafe_allow_html=True)


# ── Footer ──
st.markdown("""
<div style="text-align:center;margin-top:40px;padding:20px;
     font-size:13px;color:#c2185b;opacity:0.7;">
    Made with ❤️ · Smart Study Planner v2 · Stay focused, stay awesome!
</div>""", unsafe_allow_html=True)
