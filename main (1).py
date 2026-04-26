# ============================================================
#  Smart Study Planner  –  main.py
#  A beautiful, single-file Streamlit student productivity app
#  Run with:  streamlit run main.py
# ============================================================

import streamlit as st
import json
import uuid
from datetime import date, timedelta
from math import ceil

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
[data-testid="stSidebar"] * {
    color: #fff !important;
}
[data-testid="stSidebar"] .stRadio label {
    color: #fff !important;
    font-weight: 500;
    font-size: 15px;
}
[data-testid="stSidebar"] [data-testid="stRadio"] > div {
    gap: 6px;
}
[data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #fff !important;
}

/* ── Generic card ── */
.card {
    background: rgba(255, 255, 255, 0.92);
    border-radius: 20px;
    padding: 28px 32px;
    box-shadow: 0 8px 32px rgba(240, 98, 146, 0.12),
                0 2px 8px  rgba(240, 98, 146, 0.08);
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

/* ── Stat / KPI cards ── */
.kpi-row {
    display: flex;
    gap: 16px;
    flex-wrap: wrap;
    margin-bottom: 22px;
}
.kpi-card {
    flex: 1;
    min-width: 140px;
    background: linear-gradient(135deg, #f48fb1, #f06292);
    border-radius: 18px;
    padding: 22px 18px;
    text-align: center;
    box-shadow: 0 6px 20px rgba(240,98,146,0.25);
    color: #fff;
}
.kpi-card .kpi-num {
    font-size: 36px;
    font-weight: 700;
    line-height: 1;
}
.kpi-card .kpi-label {
    font-size: 12px;
    font-weight: 400;
    margin-top: 6px;
    opacity: 0.9;
    text-transform: uppercase;
    letter-spacing: 0.8px;
}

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
    transition: box-shadow 0.2s;
}
.task-card.done {
    border-left-color: #a5d6a7;
    background: #f9fbe7;
    opacity: 0.8;
}
.task-text {
    font-size: 15px;
    color: #4a0d27;
    font-weight: 500;
}
.task-text.done-text {
    text-decoration: line-through;
    color: #9e9e9e;
}
.task-badge {
    font-size: 11px;
    padding: 4px 10px;
    border-radius: 20px;
    font-weight: 600;
    letter-spacing: 0.4px;
}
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
.subj-name {
    font-weight: 600;
    color: #880e4f;
    font-size: 15px;
}

/* ── Buttons override ── */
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
.stTextInput input:focus, .stNumberInput input:focus {
    border-color: #e91e63 !important;
    box-shadow: 0 0 0 3px rgba(233,30,99,0.12) !important;
}

/* ── Selectbox label ── */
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
.page-banner h1 {
    font-size: 30px;
    font-weight: 700;
    margin: 0;
    letter-spacing: -0.5px;
}
.page-banner p {
    margin: 6px 0 0;
    font-size: 15px;
    opacity: 0.88;
}

/* ── Divider ── */
hr {
    border: none;
    height: 1.5px;
    background: linear-gradient(90deg, transparent, #f48fb1, transparent);
    margin: 22px 0;
}

/* ── Success / warning message ── */
.stSuccess, .stWarning, .stInfo {
    border-radius: 12px !important;
}

/* ── Metric delta text ── */
[data-testid="stMetricDelta"] { display: none; }

/* ── Checkbox ── */
.stCheckbox label { color: #4a0d27 !important; font-weight: 400 !important; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
#  SESSION STATE INITIALISATION
# ─────────────────────────────────────────────
def init_state():
    """Initialise all session-state keys once."""
    defaults = {
        "subjects":    [],        # list of {name, chapters, difficulty, completed}
        "timetable":   [],        # list of {day, subject, chapter, hours, difficulty}
        "todos":       [],        # list of {id, text, priority, done}
        "hours_per_day": 6,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

init_state()


# ─────────────────────────────────────────────
#  HELPER UTILITIES
# ─────────────────────────────────────────────
DIFF_WEIGHT = {"Easy": 1, "Medium": 1.5, "Hard": 2.0}
DIFF_HOURS  = {"Easy": 0.5, "Medium": 1.0, "Hard": 1.5}

def generate_timetable(subjects: list, hours_per_day: int) -> list:
    """
    Distribute chapters across days, weighting by difficulty.
    Returns a list of {day, subject, chapter, hours, difficulty}.
    """
    # Build task pool: each chapter is a task with allocated hours
    tasks = []
    for subj in subjects:
        chapter_list = [c.strip() for c in subj["chapters"].split(",") if c.strip()]
        diff = subj["difficulty"]
        ch_hours = DIFF_HOURS[diff]
        for ch in chapter_list:
            tasks.append({
                "subject":    subj["name"],
                "chapter":    ch,
                "difficulty": diff,
                "hours":      ch_hours,
            })

    if not tasks:
        return []

    schedule = []
    day = 1
    day_used = 0.0

    for task in tasks:
        needed = task["hours"]
        # If task spills past today's limit, advance to next day
        if day_used + needed > hours_per_day and day_used > 0:
            day += 1
            day_used = 0.0
        schedule.append({
            "day":        f"Day {day}",
            "subject":    task["subject"],
            "chapter":    task["chapter"],
            "difficulty": task["difficulty"],
            "hours":      task["hours"],
        })
        day_used += needed

    return schedule


def pct(done, total):
    """Safe integer percentage."""
    return int(done / total * 100) if total else 0


def progress_bar_html(percent: int, color: str = "#e91e63") -> str:
    """Return an HTML progress bar string."""
    return f"""
    <div class="prog-wrap">
        <div class="prog-fill" style="width:{percent}%; background:{color};"></div>
    </div>
    <small style="color:#c2185b; font-weight:600;">{percent}% complete</small>
    """


# ─────────────────────────────────────────────
#  SIDEBAR NAVIGATION
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding: 10px 0 20px;">
        <div style="font-size:48px;">📚</div>
        <div style="font-size:20px; font-weight:700; letter-spacing:-0.5px;">Smart Study</div>
        <div style="font-size:20px; font-weight:700; letter-spacing:-0.5px;">Planner</div>
        <div style="font-size:12px; opacity:0.8; margin-top:4px;">Your AI Study Companion</div>
    </div>
    <hr style="border-color:rgba(255,255,255,0.3);">
    """, unsafe_allow_html=True)

    page = st.radio(
        "Navigate",
        ["🏠  Dashboard", "📅  Study Planner", "✅  To-Do List", "📊  Progress Tracker"],
        label_visibility="collapsed",
    )

    # Quick stats in sidebar
    total_subjects  = len(st.session_state.subjects)
    total_todos     = len(st.session_state.todos)
    done_todos      = sum(1 for t in st.session_state.todos if t["done"])
    total_chapters  = sum(
        len([c for c in s["chapters"].split(",") if c.strip()])
        for s in st.session_state.subjects
    )
    done_chapters   = sum(s.get("completed", 0) for s in st.session_state.subjects)

    st.markdown(f"""
    <hr style="border-color:rgba(255,255,255,0.3);">
    <div style="font-size:13px; opacity:0.85; margin-bottom:10px; font-weight:600; text-transform:uppercase; letter-spacing:1px;">
        Quick Stats
    </div>
    <div style="display:flex; flex-direction:column; gap:8px;">
        <div style="background:rgba(255,255,255,0.18); border-radius:12px; padding:10px 14px;">
            📖 <b>{total_subjects}</b> subjects added
        </div>
        <div style="background:rgba(255,255,255,0.18); border-radius:12px; padding:10px 14px;">
            ✅ <b>{done_todos}/{total_todos}</b> tasks done
        </div>
        <div style="background:rgba(255,255,255,0.18); border-radius:12px; padding:10px 14px;">
            🎯 <b>{done_chapters}/{total_chapters}</b> chapters done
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
    </div>
    """, unsafe_allow_html=True)

    # ── KPI row ──
    total_subjects  = len(st.session_state.subjects)
    total_chapters  = sum(
        len([c for c in s["chapters"].split(",") if c.strip()])
        for s in st.session_state.subjects
    )
    done_chapters   = sum(s.get("completed", 0) for s in st.session_state.subjects)
    total_todos     = len(st.session_state.todos)
    done_todos      = sum(1 for t in st.session_state.todos if t["done"])
    pending_todos   = total_todos - done_todos
    overall_pct     = pct(done_chapters, total_chapters)

    st.markdown(f"""
    <div class="kpi-row">
        <div class="kpi-card">
            <div class="kpi-num">{total_subjects}</div>
            <div class="kpi-label">Subjects</div>
        </div>
        <div class="kpi-card" style="background:linear-gradient(135deg,#ce93d8,#9c27b0);">
            <div class="kpi-num">{total_chapters}</div>
            <div class="kpi-label">Total Chapters</div>
        </div>
        <div class="kpi-card" style="background:linear-gradient(135deg,#80cbc4,#009688);">
            <div class="kpi-num">{done_todos}/{total_todos}</div>
            <div class="kpi-label">Tasks Done</div>
        </div>
        <div class="kpi-card" style="background:linear-gradient(135deg,#ffcc80,#ff9800);">
            <div class="kpi-num">{overall_pct}%</div>
            <div class="kpi-label">Overall Progress</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([3, 2], gap="large")

    # ── Today's timetable (first 5 entries) ──
    with col1:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">📅 Today\'s Study Plan</div>', unsafe_allow_html=True)

        tt = st.session_state.timetable
        day1_entries = [e for e in tt if e["day"] == "Day 1"]

        if day1_entries:
            rows = "".join([
                f"""<tr>
                    <td>{e['subject']}</td>
                    <td>{e['chapter']}</td>
                    <td class="diff-{e['difficulty'].lower()}">{e['difficulty']}</td>
                    <td>{e['hours']}h</td>
                </tr>"""
                for e in day1_entries
            ])
            st.markdown(f"""
            <table class="tt-table">
                <tr><th>Subject</th><th>Chapter</th><th>Difficulty</th><th>Hours</th></tr>
                {rows}
            </table>
            """, unsafe_allow_html=True)
        else:
            st.info("No timetable yet. Head to **📅 Study Planner** to generate one!")

        st.markdown('</div>', unsafe_allow_html=True)

    # ── Pending To-Dos summary ──
    with col2:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">✅ Pending Tasks</div>', unsafe_allow_html=True)

        pending = [t for t in st.session_state.todos if not t["done"]]
        if pending:
            for t in pending[:5]:
                priority_class = f"badge-{t['priority'].lower()}"
                st.markdown(f"""
                <div class="task-card" style="margin-bottom:8px;">
                    <span class="task-text">{t['text']}</span>
                    <span class="task-badge {priority_class}">{t['priority']}</span>
                </div>
                """, unsafe_allow_html=True)
            if len(pending) > 5:
                st.caption(f"…and {len(pending)-5} more tasks")
        else:
            st.success("🎉 All tasks are done!")

        st.markdown('</div>', unsafe_allow_html=True)

    # ── Overall progress bar ──
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">📊 Overall Study Progress</div>', unsafe_allow_html=True)

    if st.session_state.subjects:
        for subj in st.session_state.subjects:
            ch_list  = [c.strip() for c in subj["chapters"].split(",") if c.strip()]
            total_ch = len(ch_list)
            done_ch  = min(subj.get("completed", 0), total_ch)
            p        = pct(done_ch, total_ch)

            colors = {"Easy": "#66bb6a", "Medium": "#ffa726", "Hard": "#ef5350"}
            color  = colors.get(subj["difficulty"], "#e91e63")

            st.markdown(f"""
            <div class="subj-row">
                <div style="display:flex; justify-content:space-between; margin-bottom:4px;">
                    <span class="subj-name">{subj['name']}</span>
                    <span style="font-size:13px; color:#888;">{done_ch}/{total_ch} chapters</span>
                </div>
                {progress_bar_html(p, color)}
            </div>
            """, unsafe_allow_html=True)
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
        <p>Add your subjects and generate a personalised daily timetable.</p>
    </div>
    """, unsafe_allow_html=True)

    # ── Add subject form ──
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">➕ Add a Subject</div>', unsafe_allow_html=True)

    col1, col2, col3 = st.columns([2, 3, 1])
    with col1:
        subj_name = st.text_input("Subject Name", placeholder="e.g. Mathematics")
    with col2:
        chapters = st.text_input("Chapters (comma-separated)", placeholder="e.g. Algebra, Geometry, Trigonometry")
    with col3:
        difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"])

    col_btn1, col_btn2 = st.columns([1, 5])
    with col_btn1:
        if st.button("Add Subject ➕"):
            if subj_name.strip() and chapters.strip():
                st.session_state.subjects.append({
                    "name":       subj_name.strip(),
                    "chapters":   chapters.strip(),
                    "difficulty": difficulty,
                    "completed":  0,
                })
                st.success(f"✅ **{subj_name}** added successfully!")
                st.rerun()
            else:
                st.warning("Please enter both a subject name and at least one chapter.")

    st.markdown('</div>', unsafe_allow_html=True)

    # ── Subject list ──
    if st.session_state.subjects:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">📚 Your Subjects</div>', unsafe_allow_html=True)

        for i, subj in enumerate(st.session_state.subjects):
            ch_list = [c.strip() for c in subj["chapters"].split(",") if c.strip()]
            col_info, col_del = st.columns([6, 1])
            with col_info:
                diff_class = f"diff-{subj['difficulty'].lower()}"
                ch_count   = len(ch_list)
                st.markdown(f"""
                <div class="task-card" style="border-left-color:#ce93d8;">
                    <div>
                        <span class="task-text" style="color:#6a1b9a;">📖 {subj['name']}</span>
                        <div style="font-size:12px; color:#888; margin-top:3px;">
                            {ch_count} chapter(s): {', '.join(ch_list[:4])}{'…' if ch_count > 4 else ''}
                        </div>
                    </div>
                    <span class="task-badge {diff_class}" style="background:#f3e5f5; color:#7b1fa2;">
                        {subj['difficulty']}
                    </span>
                </div>
                """, unsafe_allow_html=True)
            with col_del:
                if st.button("🗑️", key=f"del_subj_{i}", help="Remove subject"):
                    st.session_state.subjects.pop(i)
                    st.session_state.timetable = []   # reset timetable
                    st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)

        # ── Generate timetable ──
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">⚙️ Generate Timetable</div>', unsafe_allow_html=True)

        hours_per_day = st.slider(
            "Study hours per day",
            min_value=1, max_value=12,
            value=st.session_state.hours_per_day,
            step=1,
        )
        st.session_state.hours_per_day = hours_per_day

        if st.button("🗓️ Generate My Timetable"):
            tt = generate_timetable(st.session_state.subjects, hours_per_day)
            if tt:
                st.session_state.timetable = tt
                st.success(f"✅ Timetable generated! **{len(set(e['day'] for e in tt))} days** scheduled.")
                st.rerun()
            else:
                st.warning("No chapters to schedule. Please add subjects with chapters first.")

        st.markdown('</div>', unsafe_allow_html=True)

    # ── Display timetable ──
    if st.session_state.timetable:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">🗓️ Your Study Timetable</div>', unsafe_allow_html=True)

        tt = st.session_state.timetable
        days = sorted(set(e["day"] for e in tt), key=lambda d: int(d.split()[1]))

        for day in days:
            day_entries = [e for e in tt if e["day"] == day]
            total_hours = sum(e["hours"] for e in day_entries)
            st.markdown(f"""
            <div style="margin:16px 0 6px; font-weight:700; color:#c2185b; font-size:15px;">
                📆 {day} &nbsp;|&nbsp; <span style="color:#888; font-weight:400;">Total: {total_hours}h</span>
            </div>
            """, unsafe_allow_html=True)

            rows = "".join([
                f"""<tr>
                    <td>{e['subject']}</td>
                    <td>{e['chapter']}</td>
                    <td class="diff-{e['difficulty'].lower()}">{e['difficulty']}</td>
                    <td>{e['hours']}h</td>
                </tr>"""
                for e in day_entries
            ])
            st.markdown(f"""
            <table class="tt-table">
                <tr><th>Subject</th><th>Chapter</th><th>Difficulty</th><th>Hours</th></tr>
                {rows}
            </table>
            """, unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════
#  PAGE 3 – TO-DO LIST
# ═══════════════════════════════════════════════════════════════
elif page == "✅  To-Do List":

    st.markdown("""
    <div class="page-banner">
        <h1>✅ To-Do List</h1>
        <p>Manage your tasks, stay organised, and crush your goals!</p>
    </div>
    """, unsafe_allow_html=True)

    # ── Add task form ──
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">➕ Add New Task</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([4, 1])
    with col1:
        new_task = st.text_input("Task description", placeholder="e.g. Revise Chapter 3 – Algebra", label_visibility="collapsed")
    with col2:
        priority = st.selectbox("Priority", ["High", "Medium", "Low"], label_visibility="collapsed")

    if st.button("Add Task ✅"):
        if new_task.strip():
            st.session_state.todos.append({
                "id":       str(uuid.uuid4()),
                "text":     new_task.strip(),
                "priority": priority,
                "done":     False,
            })
            st.success("Task added!")
            st.rerun()
        else:
            st.warning("Please enter a task description.")

    st.markdown('</div>', unsafe_allow_html=True)

    # ── Task summary ──
    total  = len(st.session_state.todos)
    done   = sum(1 for t in st.session_state.todos if t["done"])
    pending_count = total - done

    st.markdown(f"""
    <div class="kpi-row">
        <div class="kpi-card">
            <div class="kpi-num">{total}</div>
            <div class="kpi-label">Total Tasks</div>
        </div>
        <div class="kpi-card" style="background:linear-gradient(135deg,#ef9a9a,#e53935);">
            <div class="kpi-num">{pending_count}</div>
            <div class="kpi-label">Pending</div>
        </div>
        <div class="kpi-card" style="background:linear-gradient(135deg,#a5d6a7,#43a047);">
            <div class="kpi-num">{done}</div>
            <div class="kpi-label">Completed</div>
        </div>
        <div class="kpi-card" style="background:linear-gradient(135deg,#90caf9,#1976d2);">
            <div class="kpi-num">{pct(done, total)}%</div>
            <div class="kpi-label">Done Rate</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Filter tabs ──
    filter_tab = st.radio(
        "Filter",
        ["All", "Pending", "Completed"],
        horizontal=True,
        label_visibility="collapsed",
    )

    todos = st.session_state.todos
    if filter_tab == "Pending":
        visible = [t for t in todos if not t["done"]]
    elif filter_tab == "Completed":
        visible = [t for t in todos if t["done"]]
    else:
        visible = todos

    # ── Render tasks ──
    if not visible:
        st.markdown("""
        <div class="card" style="text-align:center; padding:40px;">
            <div style="font-size:48px;">🎉</div>
            <div style="font-size:18px; color:#c2185b; font-weight:600; margin-top:10px;">
                Nothing here yet!
            </div>
            <div style="color:#888; margin-top:4px;">Add a task above to get started.</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        # Pending tasks
        pending_visible = [t for t in visible if not t["done"]]
        if pending_visible:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<div class="section-title">⏳ Pending Tasks</div>', unsafe_allow_html=True)

            for t in pending_visible:
                col_chk, col_info, col_del = st.columns([0.5, 6, 0.5])
                idx = next(i for i, x in enumerate(st.session_state.todos) if x["id"] == t["id"])

                with col_chk:
                    if st.checkbox("", key=f"chk_{t['id']}", value=False, label_visibility="collapsed"):
                        st.session_state.todos[idx]["done"] = True
                        st.rerun()

                with col_info:
                    pri_class = f"badge-{t['priority'].lower()}"
                    st.markdown(f"""
                    <div class="task-card">
                        <span class="task-text">{t['text']}</span>
                        <span class="task-badge {pri_class}">{t['priority']}</span>
                    </div>
                    """, unsafe_allow_html=True)

                with col_del:
                    if st.button("🗑️", key=f"del_{t['id']}", help="Delete task"):
                        st.session_state.todos.pop(idx)
                        st.rerun()

            st.markdown('</div>', unsafe_allow_html=True)

        # Completed tasks
        done_visible = [t for t in visible if t["done"]]
        if done_visible:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<div class="section-title">🎉 Completed Tasks</div>', unsafe_allow_html=True)

            for t in done_visible:
                col_info, col_undo, col_del = st.columns([6, 1, 0.5])
                idx = next(i for i, x in enumerate(st.session_state.todos) if x["id"] == t["id"])

                with col_info:
                    st.markdown(f"""
                    <div class="task-card done">
                        <span class="task-text done-text">{t['text']}</span>
                        <span class="task-badge badge-done">Done ✓</span>
                    </div>
                    """, unsafe_allow_html=True)

                with col_undo:
                    if st.button("↩️", key=f"undo_{t['id']}", help="Mark as pending"):
                        st.session_state.todos[idx]["done"] = False
                        st.rerun()

                with col_del:
                    if st.button("🗑️", key=f"del2_{t['id']}", help="Delete task"):
                        st.session_state.todos.pop(idx)
                        st.rerun()

            st.markdown('</div>', unsafe_allow_html=True)

    # ── Clear all completed button ──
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
    </div>
    """, unsafe_allow_html=True)

    if not st.session_state.subjects:
        st.markdown("""
        <div class="card" style="text-align:center; padding:50px;">
            <div style="font-size:56px;">📚</div>
            <div style="font-size:20px; color:#c2185b; font-weight:600; margin-top:12px;">
                No subjects added yet
            </div>
            <div style="color:#888; margin-top:6px;">
                Go to <b>📅 Study Planner</b> and add your subjects first.
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        # ── Overall progress summary ──
        total_chapters = sum(
            len([c for c in s["chapters"].split(",") if c.strip()])
            for s in st.session_state.subjects
        )
        done_chapters = sum(s.get("completed", 0) for s in st.session_state.subjects)
        overall = pct(done_chapters, total_chapters)

        st.markdown(f"""
        <div class="card" style="text-align:center;">
            <div style="font-size:64px; font-weight:800; color:#e91e63; line-height:1;">{overall}%</div>
            <div style="font-size:16px; color:#888; margin-top:8px;">Overall Completion</div>
            {progress_bar_html(overall)}
            <div style="margin-top:12px; font-size:14px; color:#4a0d27;">
                {done_chapters} of {total_chapters} chapters completed
            </div>
        </div>
        """, unsafe_allow_html=True)

        # ── Per-subject progress ──
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">📖 Subject-wise Progress</div>', unsafe_allow_html=True)

        for i, subj in enumerate(st.session_state.subjects):
            ch_list  = [c.strip() for c in subj["chapters"].split(",") if c.strip()]
            total_ch = len(ch_list)
            done_ch  = min(subj.get("completed", 0), total_ch)
            p        = pct(done_ch, total_ch)

            colors = {"Easy": "#66bb6a", "Medium": "#ffa726", "Hard": "#ef5350"}
            color  = colors.get(subj["difficulty"], "#e91e63")

            st.markdown(f"""
            <div class="subj-row">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
                    <span class="subj-name">📖 {subj['name']}</span>
                    <span style="font-size:13px; background:#fce4ec; color:#c2185b;
                          padding:3px 10px; border-radius:20px; font-weight:600;">
                        {subj['difficulty']}
                    </span>
                </div>
                {progress_bar_html(p, color)}
                <div style="font-size:13px; color:#888; margin-top:6px;">
                    Chapters: {', '.join(ch_list)}
                </div>
            </div>
            """, unsafe_allow_html=True)

            # Stepper to mark chapters done
            col_minus, col_num, col_plus = st.columns([1, 2, 1])
            with col_minus:
                if st.button("➖", key=f"minus_{i}", help="Mark one chapter undone"):
                    if st.session_state.subjects[i]["completed"] > 0:
                        st.session_state.subjects[i]["completed"] -= 1
                        st.rerun()
            with col_num:
                st.markdown(
                    f'<div style="text-align:center; padding:8px; font-weight:600; color:#c2185b;">'
                    f'{done_ch} / {total_ch} done</div>',
                    unsafe_allow_html=True,
                )
            with col_plus:
                if st.button("➕", key=f"plus_{i}", help="Mark one chapter done"):
                    if st.session_state.subjects[i]["completed"] < total_ch:
                        st.session_state.subjects[i]["completed"] += 1
                        st.rerun()

            # Milestone badge
            if p == 100:
                st.markdown(
                    '<div style="text-align:center; color:#2e7d32; font-weight:700; '
                    'font-size:15px; margin:4px 0;">🏆 Subject Complete!</div>',
                    unsafe_allow_html=True,
                )
            elif p >= 75:
                st.markdown(
                    '<div style="text-align:center; color:#f57c00; font-weight:600; '
                    'font-size:13px; margin:4px 0;">🔥 Almost there!</div>',
                    unsafe_allow_html=True,
                )
            elif p >= 50:
                st.markdown(
                    '<div style="text-align:center; color:#1976d2; font-weight:600; '
                    'font-size:13px; margin:4px 0;">💪 Halfway through!</div>',
                    unsafe_allow_html=True,
                )

            st.markdown("<hr>", unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

        # ── Reset all progress ──
        if st.button("🔄 Reset All Progress"):
            for s in st.session_state.subjects:
                s["completed"] = 0
            st.success("Progress reset.")
            st.rerun()

# ── Footer ──
st.markdown("""
<div style="text-align:center; margin-top:40px; padding:20px;
     font-size:13px; color:#c2185b; opacity:0.7;">
    Made with ❤️ · Smart Study Planner · Stay focused, stay awesome!
</div>
""", unsafe_allow_html=True)
