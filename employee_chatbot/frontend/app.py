"""
HCLTech Employee ChatBot — Streamlit Frontend
Visually polished enterprise-grade chat interface
"""
import streamlit as st
import requests
import json
from datetime import datetime

API = "http://localhost:5000/api"

st.set_page_config(
    page_title="HCLTech Assist",
    page_icon="💙",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────
# GLOBAL STYLES — HCLTech Brand
# ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

:root {
    --hcl-blue:      #005BAA;
    --hcl-blue-dark: #003D73;
    --hcl-blue-mid:  #0073D9;
    --hcl-green:     #00A850;
    --hcl-light:     #E8F4FD;
    --hcl-bg:        #F0F4F8;
    --chat-bg:       #F7FAFC;
    --white:         #FFFFFF;
    --text-dark:     #0D1B2A;
    --text-mid:      #3D5166;
    --text-light:    #6B8299;
    --border:        #DDE6EF;
    --shadow:        0 2px 12px rgba(0,91,170,0.10);
    --shadow-lg:     0 8px 32px rgba(0,91,170,0.15);
    --radius:        16px;
    --radius-sm:     10px;
    --radius-pill:   50px;
}

* { font-family: 'Plus Jakarta Sans', sans-serif !important; box-sizing: border-box; }

/* ─ Hide Streamlit chrome ─ */
#MainMenu, footer, header { display: none !important; }
.stDeployButton { display: none !important; }
[data-testid="stToolbar"] { display: none !important; }

/* ─ App background ─ */
.stApp {
    background: linear-gradient(135deg, #E8F4FD 0%, #F0F7FF 40%, #EEF8F3 100%);
    min-height: 100vh;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, var(--hcl-blue-dark) 0%, var(--hcl-blue) 100%) !important;
    border-right: none !important;
}
[data-testid="stSidebar"] * { color: white !important; }
[data-testid="stSidebar"] .stMarkdown { color: white !important; }
[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,0.15) !important; }
[data-testid="stSidebar"] [data-testid="stButton"] button {
    background: rgba(255,255,255,0.12) !important;
    border: 1px solid rgba(255,255,255,0.2) !important;
    color: white !important;
    border-radius: var(--radius-sm) !important;
    font-weight: 500 !important;
    width: 100% !important;
    margin-bottom: 4px !important;
    transition: all 0.2s ease !important;
}
[data-testid="stSidebar"] [data-testid="stButton"] button:hover {
    background: rgba(255,255,255,0.22) !important;
    transform: translateX(3px) !important;
}

/* ─ Primary buttons ─ */
.stButton > button {
    background: linear-gradient(135deg, var(--hcl-blue) 0%, var(--hcl-blue-mid) 100%) !important;
    color: white !important;
    border: none !important;
    border-radius: var(--radius-pill) !important;
    padding: 0.55rem 1.4rem !important;
    font-weight: 600 !important;
    font-size: 0.88rem !important;
    letter-spacing: 0.01em !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 3px 10px rgba(0,91,170,0.28) !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 20px rgba(0,91,170,0.35) !important;
}

/* ─ Text inputs ─ */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stSelectbox > div > div {
    border: 1.5px solid var(--border) !important;
    border-radius: var(--radius-sm) !important;
    background: white !important;
    font-size: 0.92rem !important;
    color: var(--text-dark) !important;
    transition: border 0.2s !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: var(--hcl-blue) !important;
    box-shadow: 0 0 0 3px rgba(0,91,170,0.10) !important;
}

/* ─ Chat bubble base ─ */
.msg-wrapper { display: flex; margin-bottom: 14px; animation: fadeUp 0.3s ease; }
.msg-wrapper.user  { justify-content: flex-end; }
.msg-wrapper.bot   { justify-content: flex-start; }

@keyframes fadeUp {
    from { opacity: 0; transform: translateY(8px); }
    to   { opacity: 1; transform: translateY(0); }
}

.bubble {
    max-width: 72%;
    padding: 12px 16px;
    border-radius: 18px;
    font-size: 0.9rem;
    line-height: 1.55;
    position: relative;
}
.bubble.user {
    background: linear-gradient(135deg, var(--hcl-blue) 0%, var(--hcl-blue-mid) 100%);
    color: white;
    border-bottom-right-radius: 4px;
    box-shadow: 0 3px 12px rgba(0,91,170,0.25);
}
.bubble.bot {
    background: white;
    color: var(--text-dark);
    border-bottom-left-radius: 4px;
    border: 1px solid var(--border);
    box-shadow: var(--shadow);
}

/* ─ Bot avatar ─ */
.bot-avatar {
    width: 36px; height: 36px;
    background: linear-gradient(135deg, var(--hcl-blue) 0%, var(--hcl-green) 100%);
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 18px; flex-shrink: 0; margin-right: 8px; margin-top: 2px;
    box-shadow: 0 2px 8px rgba(0,91,170,0.3);
}

/* ─ Cards ─ */
.hcl-card {
    background: white;
    border-radius: var(--radius);
    padding: 20px 24px;
    border: 1px solid var(--border);
    box-shadow: var(--shadow);
    margin: 8px 0;
}
.hcl-card-title {
    font-size: 1rem; font-weight: 700;
    color: var(--hcl-blue-dark);
    margin-bottom: 14px;
    display: flex; align-items: center; gap: 8px;
}

/* ─ Stat pills ─ */
.stat-pill {
    display: inline-flex; align-items: center; gap: 6px;
    padding: 6px 14px;
    border-radius: var(--radius-pill);
    font-size: 0.82rem; font-weight: 600;
    margin: 3px;
}
.stat-pill.blue   { background: #E8F4FD; color: var(--hcl-blue); }
.stat-pill.green  { background: #E8F5EC; color: #1B7A3E; }
.stat-pill.orange { background: #FFF4E8; color: #B85C00; }
.stat-pill.red    { background: #FFEEEE; color: #C0392B; }
.stat-pill.purple { background: #F3E8FF; color: #6B1FA8; }

/* ─ Badge ─ */
.badge-champion { color: #B8860B; background: #FFFACD; }
.badge-regular  { color: var(--hcl-blue); background: #E8F4FD; }
.badge-newcomer { color: var(--hcl-green); background: #E8F5EC; }

/* ─ Table ─ */
.hcl-table { width: 100%; border-collapse: collapse; font-size: 0.84rem; }
.hcl-table th {
    background: var(--hcl-blue); color: white;
    padding: 9px 12px; text-align: left; font-weight: 600;
    font-size: 0.78rem; letter-spacing: 0.04em; text-transform: uppercase;
}
.hcl-table th:first-child { border-radius: 8px 0 0 0; }
.hcl-table th:last-child  { border-radius: 0 8px 0 0; }
.hcl-table td {
    padding: 9px 12px;
    border-bottom: 1px solid var(--border);
    color: var(--text-dark);
}
.hcl-table tr:nth-child(even) td { background: #F7FAFC; }
.hcl-table tr:last-child td { border-bottom: none; }

/* ─ Status badges ─ */
.status { padding: 3px 10px; border-radius: 50px; font-size: 0.76rem; font-weight: 700; }
.status.open       { background: #FFF4E8; color: #B85C00; }
.status.inprogress { background: #E8F4FD; color: var(--hcl-blue); }
.status.resolved   { background: #E8F5EC; color: #1B7A3E; }
.status.pending    { background: #FFF4E8; color: #B85C00; }
.status.approved   { background: #E8F5EC; color: #1B7A3E; }
.status.rejected   { background: #FFEEEE; color: #C0392B; }
.status.high       { background: #FFEEEE; color: #C0392B; }
.status.medium     { background: #FFF4E8; color: #B85C00; }
.status.low        { background: #E8F5EC; color: #1B7A3E; }

/* ─ Quick replies ─ */
.qr-container { display: flex; flex-wrap: wrap; gap: 7px; margin-top: 10px; }
.qr-btn {
    background: var(--hcl-light);
    color: var(--hcl-blue);
    border: 1.5px solid rgba(0,91,170,0.2);
    border-radius: var(--radius-pill);
    padding: 5px 14px;
    font-size: 0.82rem; font-weight: 600;
    cursor: pointer;
    transition: all 0.2s;
    white-space: nowrap;
}
.qr-btn:hover { background: var(--hcl-blue); color: white; border-color: var(--hcl-blue); }

/* ─ Announcement card ─ */
.ann-card {
    background: white;
    border-left: 4px solid var(--hcl-blue);
    border-radius: 0 var(--radius-sm) var(--radius-sm) 0;
    padding: 12px 16px;
    margin: 8px 0;
    box-shadow: var(--shadow);
}
.ann-card.high   { border-left-color: #E74C3C; }
.ann-card.normal { border-left-color: var(--hcl-blue); }
.ann-card.low    { border-left-color: var(--hcl-green); }
.ann-title { font-weight: 700; font-size: 0.88rem; color: var(--text-dark); margin-bottom: 4px; }
.ann-body  { font-size: 0.82rem; color: var(--text-mid); line-height: 1.5; }

/* ─ Onboarding steps ─ */
.step-row {
    display: flex; align-items: center; gap: 12px;
    padding: 10px 0; border-bottom: 1px solid var(--border);
}
.step-icon {
    width: 28px; height: 28px; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 13px; font-weight: 700; flex-shrink: 0;
}
.step-icon.done { background: #E8F5EC; color: #1B7A3E; }
.step-icon.todo { background: var(--hcl-light); color: var(--hcl-blue); }
.step-title { font-size: 0.88rem; font-weight: 600; color: var(--text-dark); }
.step-desc  { font-size: 0.78rem; color: var(--text-mid); margin-top: 1px; }
.step-done  { text-decoration: line-through; color: var(--text-light); }

/* ─ XP bar ─ */
.xp-bar-outer {
    background: rgba(255,255,255,0.2);
    border-radius: 50px; height: 8px; width: 100%;
    margin: 6px 0;
}
.xp-bar-inner {
    background: linear-gradient(90deg, #00A850, #7FD9A8);
    height: 8px; border-radius: 50px;
    transition: width 0.6s ease;
}

/* ─ Briefing card ─ */
.briefing-grid {
    display: grid; grid-template-columns: 1fr 1fr 1fr;
    gap: 10px; margin: 10px 0;
}
.briefing-item {
    background: var(--hcl-light);
    border-radius: var(--radius-sm);
    padding: 10px 12px;
    text-align: center;
}
.briefing-val { font-size: 1.4rem; font-weight: 800; color: var(--hcl-blue-dark); }
.briefing-lbl { font-size: 0.75rem; color: var(--text-mid); margin-top: 2px; }
.quote-box {
    background: linear-gradient(135deg, var(--hcl-blue-dark), var(--hcl-blue));
    border-radius: var(--radius-sm);
    padding: 12px 16px; color: white;
    font-style: italic; font-size: 0.84rem;
    margin-top: 10px; line-height: 1.6;
}

/* ─ Help grid ─ */
.help-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.help-cat {
    background: var(--hcl-light);
    border-radius: var(--radius-sm);
    padding: 12px 14px;
    border: 1px solid rgba(0,91,170,0.12);
}
.help-cat-title { font-weight: 700; font-size: 0.9rem; color: var(--hcl-blue-dark); margin-bottom: 6px; }
.help-cat-item  { font-size: 0.8rem; color: var(--text-mid); padding: 2px 0; }

/* ─ Quiz ─ */
.quiz-q    { font-size: 0.95rem; font-weight: 600; color: var(--text-dark); margin-bottom: 12px; }
.quiz-opt  { padding: 8px 14px; border-radius: var(--radius-sm); border: 1.5px solid var(--border);
             margin: 5px 0; cursor: pointer; font-size: 0.87rem; background: white; transition: all 0.2s; }
.quiz-opt:hover { border-color: var(--hcl-blue); background: var(--hcl-light); }

/* ─ Chat container ─ */
.chat-area {
    background: var(--chat-bg);
    border-radius: var(--radius);
    border: 1px solid var(--border);
    min-height: 420px;
    max-height: 540px;
    overflow-y: auto;
    padding: 20px;
    scroll-behavior: smooth;
}

/* ─ Top header bar ─ */
.topbar {
    background: linear-gradient(135deg, var(--hcl-blue-dark) 0%, var(--hcl-blue) 100%);
    padding: 14px 24px;
    border-radius: var(--radius);
    color: white;
    display: flex; align-items: center;
    justify-content: space-between;
    box-shadow: var(--shadow-lg);
    margin-bottom: 16px;
}
.topbar-brand { display: flex; align-items: center; gap: 12px; }
.topbar-logo  { font-size: 1.4rem; font-weight: 900; letter-spacing: -0.02em; }
.topbar-sub   { font-size: 0.8rem; opacity: 0.8; }
.online-dot   {
    width: 9px; height: 9px; background: #4ADE80;
    border-radius: 50%; display: inline-block;
    margin-right: 5px;
    box-shadow: 0 0 0 2px rgba(74,222,128,0.3);
    animation: pulse 2s infinite;
}
@keyframes pulse {
    0%,100% { box-shadow: 0 0 0 2px rgba(74,222,128,0.3); }
    50%      { box-shadow: 0 0 0 5px rgba(74,222,128,0.1); }
}

/* ─ Typing indicator ─ */
.typing { display: flex; align-items: center; gap: 4px; padding: 8px 16px; }
.typing span {
    width: 7px; height: 7px; background: var(--hcl-blue);
    border-radius: 50%; opacity: 0.4;
    animation: typingDot 1.4s infinite;
}
.typing span:nth-child(2) { animation-delay: 0.2s; }
.typing span:nth-child(3) { animation-delay: 0.4s; }
@keyframes typingDot {
    0%,80%,100% { opacity: 0.4; transform: scale(0.9); }
    40%          { opacity: 1;   transform: scale(1.15); }
}

/* ─ Sidebar sections ─ */
.sidebar-section {
    background: rgba(255,255,255,0.08);
    border-radius: var(--radius-sm);
    padding: 14px;
    margin: 10px 0;
    border: 1px solid rgba(255,255,255,0.1);
}
.sidebar-label {
    font-size: 0.7rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    opacity: 0.6;
    margin-bottom: 8px;
    font-weight: 700;
}

/* ─ Scrollbar ─ */
::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(0,91,170,0.2); border-radius: 10px; }
::-webkit-scrollbar-thumb:hover { background: rgba(0,91,170,0.4); }

/* ─ Form panels ─ */
.form-panel {
    background: white;
    border-radius: var(--radius);
    border: 1.5px solid rgba(0,91,170,0.15);
    padding: 20px 24px;
    box-shadow: var(--shadow);
    margin: 10px 0;
}
.form-title {
    font-size: 1rem; font-weight: 700; color: var(--hcl-blue-dark);
    margin-bottom: 16px;
    padding-bottom: 10px;
    border-bottom: 2px solid var(--hcl-light);
}

/* ─ Metric cards ─ */
.metric-row { display: flex; gap: 10px; margin: 10px 0; }
.metric-card {
    flex: 1; background: white;
    border-radius: var(--radius-sm);
    padding: 14px 16px;
    border: 1px solid var(--border);
    box-shadow: var(--shadow);
    text-align: center;
}
.metric-num { font-size: 1.6rem; font-weight: 800; color: var(--hcl-blue-dark); }
.metric-lbl { font-size: 0.75rem; color: var(--text-mid); margin-top: 3px; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# Session helpers
# ─────────────────────────────────────────────────────────────

def get_session() -> requests.Session:
    if "http_session" not in st.session_state:
        st.session_state.http_session = requests.Session()
    return st.session_state.http_session

def call_api(method: str, endpoint: str, **kwargs):
    sess = get_session()
    try:
        r = getattr(sess, method)(f"{API}{endpoint}", **kwargs, timeout=8)
        return r.json(), r.status_code
    except Exception as e:
        return {"error": str(e)}, 500


def is_logged_in():
    return st.session_state.get("user") is not None


# ─────────────────────────────────────────────────────────────
# Message renderer
# ─────────────────────────────────────────────────────────────

def render_message(msg: dict):
    sender = msg.get("sender", "bot")
    text   = msg.get("text", "")
    mtype  = msg.get("type", "text")
    data   = msg.get("data", {})

    if sender == "user":
        st.markdown(f"""
        <div class="msg-wrapper user">
            <div class="bubble user">{text}</div>
        </div>""", unsafe_allow_html=True)
        return

    # ── Bot message ──
    st.markdown(f"""
    <div class="msg-wrapper bot">
        <div class="bot-avatar">🤖</div>
        <div style="flex:1">
            <div class="bubble bot">
                {text.replace('**','<b>').replace('**','</b>')}
            </div>""", unsafe_allow_html=True)

    if mtype == "card" and data:
        items = data.get("items", [])
        pills = "".join([f'<span class="stat-pill {i.get("color","blue")}">● {i["label"]}: <b>{i["value"]}</b></span>' for i in items])
        st.markdown(f'<div style="margin:8px 0 0 8px">{pills}</div>', unsafe_allow_html=True)

    elif mtype == "table" and data:
        headers = data.get("headers", [])
        rows    = data.get("rows", [])
        th = "".join([f"<th>{h}</th>" for h in headers])
        tbody = ""
        for row in rows:
            status_val = row[-1].lower().replace(" ", "") if rows else ""
            cells = "".join([
                f'<td><span class="status {status_val}">{c}</span></td>'
                if i == len(row)-1 and any(s in c.lower() for s in ["open","resolved","pending","approved","rejected","progress","high","medium","low"])
                else f"<td>{c}</td>"
                for i, c in enumerate(row)
            ])
            tbody += f"<tr>{cells}</tr>"
        st.markdown(f'<div style="margin:8px 0 0 8px"><table class="hcl-table"><thead><tr>{th}</tr></thead><tbody>{tbody}</tbody></table></div>', unsafe_allow_html=True)

    elif mtype == "announcements" and data:
        anns = data.get("announcements", [])
        html = ""
        for a in anns:
            prio = a.get("priority","Normal").lower()
            html += f"""<div class="ann-card {prio}">
                <div class="ann-title">{a['title']}</div>
                <div class="ann-body">{a['content'][:120]}...</div>
            </div>"""
        st.markdown(f'<div style="margin:8px 0 0 8px">{html}</div>', unsafe_allow_html=True)

    elif mtype == "onboarding" and data:
        steps = data.get("steps", [])
        html = '<div style="margin:8px 0 0 8px">'
        for s in steps:
            done = s.get("done", False)
            icon = "✓" if done else str(s["step"])
            cls  = "done" if done else "todo"
            title_cls = "step-done" if done else ""
            html += f"""<div class="step-row">
                <div class="step-icon {cls}">{icon}</div>
                <div>
                    <div class="step-title {title_cls}">{s['title']}</div>
                    <div class="step-desc">{s['desc']}</div>
                </div>
            </div>"""
        html += "</div>"
        st.markdown(html, unsafe_allow_html=True)

    elif mtype == "briefing" and data:
        d = data
        ann_html = "".join([f"<li style='margin:3px 0;font-size:0.8rem'>{a}</li>" for a in d.get("announcements",[])])
        st.markdown(f"""<div style="margin:8px 0 0 8px">
        <div class="briefing-grid">
            <div class="briefing-item">
                <div class="briefing-val">🌴 {d.get('leave_balance',0)}</div>
                <div class="briefing-lbl">Leave Days Left</div>
            </div>
            <div class="briefing-item">
                <div class="briefing-val">🎫 {d.get('open_tickets',0)}</div>
                <div class="briefing-lbl">Open Tickets</div>
            </div>
            <div class="briefing-item">
                <div class="briefing-val">🔥 {d.get('streak_days',0)}</div>
                <div class="briefing-lbl">Day Streak</div>
            </div>
        </div>
        <ul style="margin:8px 0;padding-left:18px;color:#3D5166">{ann_html}</ul>
        <div class="quote-box">💡 {d.get('quote','')}</div>
        </div>""", unsafe_allow_html=True)

    elif mtype == "xp_card" and data:
        d = data
        xp = d.get("xp", 0)
        next_xp = d.get("next_xp", 100)
        pct = min(int((xp / next_xp) * 100), 100)
        badge_cls = d.get("badge","Newcomer").lower()
        lb = d.get("leaderboard", [])
        lb_html = "".join([f"<tr><td>{i+1}</td><td>{r['full_name']}</td><td>{r['xp_points']} XP</td><td><span class='stat-pill blue'>{r['badge']}</span></td></tr>" for i, r in enumerate(lb)])
        st.markdown(f"""<div style="margin:8px 0 0 8px">
        <div class="hcl-card" style="margin-bottom:10px">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px">
                <span style="font-weight:700;color:#0D1B2A">🎮 {xp} XP</span>
                <span class="stat-pill {badge_cls}">{'🏆' if badge_cls=='champion' else '⭐' if badge_cls=='regular' else '🌱'} {d.get('badge')}</span>
            </div>
            <div style="font-size:0.78rem;color:#6B8299;margin-bottom:4px">Progress to {d.get('next_badge')} ({xp}/{next_xp} XP)</div>
            <div class="xp-bar-outer"><div class="xp-bar-inner" style="width:{pct}%"></div></div>
            <div style="font-size:0.82rem;margin-top:8px;color:#3D5166">🔥 <b>{d.get('streak',0)}-day</b> login streak</div>
        </div>
        <div style="font-size:0.82rem;font-weight:700;color:#003D73;margin-bottom:6px">🏆 Weekly Leaderboard</div>
        <table class="hcl-table"><thead><tr><th>#</th><th>Employee</th><th>XP</th><th>Badge</th></tr></thead><tbody>{lb_html}</tbody></table>
        </div>""", unsafe_allow_html=True)

    elif mtype == "list" and data:
        items = data.get("items", [])
        pills = "".join([f'<span class="stat-pill blue" style="margin:3px">📌 {i}</span>' for i in items])
        st.markdown(f'<div style="margin:8px 0 0 8px">{pills}</div>', unsafe_allow_html=True)

    elif mtype == "help_card" and data:
        cats = data.get("categories", [])
        html = '<div class="help-grid" style="margin:8px 0 0 8px">'
        for cat in cats:
            items_html = "".join([f'<div class="help-cat-item">→ {i}</div>' for i in cat.get("items",[])])
            html += f"""<div class="help-cat">
                <div class="help-cat-title">{cat['icon']} {cat['title']}</div>
                {items_html}
            </div>"""
        html += "</div>"
        st.markdown(html, unsafe_allow_html=True)

    # Quick replies
    qr = msg.get("quick_replies", [])
    if qr:
        qr_html = "".join([f'<span class="qr-btn" onclick="void(0)">{q}</span>' for q in qr])
        st.markdown(f'<div class="qr-container" style="margin:6px 0 0 44px">{qr_html}</div>', unsafe_allow_html=True)

    st.markdown("</div></div>", unsafe_allow_html=True)


def render_form(form_type: str):
    if form_type == "apply_leave":
        st.markdown('<div class="form-panel"><div class="form-title">📝 Apply for Leave</div>', unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        with c1:
            lt = st.selectbox("Leave Type", ["Casual Leave", "Earned Leave", "Sick Leave", "Compensatory Leave"])
            sd = st.date_input("Start Date")
        with c2:
            reason = st.text_input("Reason (optional)")
            ed = st.date_input("End Date")
        if st.button("✅ Submit Leave Application", key="leave_submit"):
            data, code = call_api("post", "/leave/apply", json={
                "leave_type": lt, "start_date": str(sd), "end_date": str(ed), "reason": reason
            })
            if code == 200:
                st.success(data.get("message", "Application submitted!"))
                st.session_state.pending_form = None
                st.rerun()
            else:
                st.error(data.get("error", "Failed to submit"))
        st.markdown("</div>", unsafe_allow_html=True)

    elif form_type == "raise_ticket":
        st.markdown('<div class="form-panel"><div class="form-title">🎫 Raise IT Support Ticket</div>', unsafe_allow_html=True)
        title = st.text_input("Issue Title", placeholder="e.g. VPN not connecting")
        desc  = st.text_area("Describe the issue", placeholder="Provide details about the problem...", height=100)
        c1, c2 = st.columns(2)
        with c1:
            cat = st.selectbox("Category", ["Network", "Email", "Hardware", "Software", "Access", "General"])
        with c2:
            pri = st.selectbox("Priority", ["Low", "Medium", "High", "Critical"])
        if st.button("🚀 Submit Ticket", key="ticket_submit"):
            if not title or not desc:
                st.error("Please fill in title and description")
            else:
                data, code = call_api("post", "/tickets/create", json={
                    "title": title, "description": desc, "category": cat, "priority": pri
                })
                if code == 200:
                    st.success(data.get("message", "Ticket created!"))
                    st.session_state.pending_form = None
                    st.rerun()
                else:
                    st.error(data.get("error", "Failed"))
        st.markdown("</div>", unsafe_allow_html=True)

    elif form_type == "anonymous_feedback":
        st.markdown('<div class="form-panel"><div class="form-title">💬 Anonymous Feedback Vault</div>', unsafe_allow_html=True)
        st.markdown('<p style="font-size:0.82rem;color:#6B8299;margin-bottom:12px">🔒 Your identity will NOT be recorded. This is completely anonymous.</p>', unsafe_allow_html=True)
        fb = st.text_area("Your feedback", placeholder="Share your thoughts about culture, management, tools, wellbeing...", height=120)
        if st.button("📤 Submit Anonymously", key="feedback_submit"):
            if not fb:
                st.error("Please enter your feedback")
            else:
                data, code = call_api("post", "/feedback/submit", json={"feedback_text": fb})
                if code == 200:
                    st.success(data.get("message", "Feedback submitted!"))
                    st.session_state.pending_form = None
                    st.rerun()
                else:
                    st.error(data.get("error", "Failed"))
        st.markdown("</div>", unsafe_allow_html=True)


def handle_quiz_state(response_data):
    """Manage quiz flow state."""
    if "quiz_state" not in st.session_state:
        st.session_state.quiz_state = None

    if response_data.get("type") == "quiz":
        st.session_state.quiz_state = {
            "questions": response_data["data"]["questions"],
            "current":   0,
            "score":     0,
        }

    if st.session_state.quiz_state:
        qs = st.session_state.quiz_state
        if qs["current"] < len(qs["questions"]):
            q = qs["questions"][qs["current"]]
            st.markdown(f"""<div class="form-panel">
            <div class="form-title">📚 Question {qs['current']+1} of {len(qs['questions'])}</div>
            <div class="quiz-q">{q['question']}</div>
            </div>""", unsafe_allow_html=True)
            cols = st.columns(2)
            opts = [("A", q["option_a"]), ("B", q["option_b"]), ("C", q["option_c"]), ("D", q["option_d"])]
            for i, (key, val) in enumerate(opts):
                with cols[i % 2]:
                    if st.button(f"{key}. {val}", key=f"quiz_{qs['current']}_{key}"):
                        if key == q["correct_answer"]:
                            qs["score"] += 1
                            st.toast("✅ Correct!", icon="✅")
                        else:
                            st.toast(f"❌ Wrong. Answer: {q['correct_answer']}", icon="❌")
                        qs["current"] += 1
                        st.rerun()
        else:
            score = qs["score"]
            total = len(qs["questions"])
            passed = score >= int(total * 0.6)
            emoji  = "🏆" if passed else "📚"
            color  = "#1B7A3E" if passed else "#B85C00"
            st.markdown(f"""<div class="form-panel">
            <div style="text-align:center;padding:20px">
                <div style="font-size:2.5rem">{emoji}</div>
                <div style="font-size:1.2rem;font-weight:800;color:{color};margin:8px 0">
                    {score}/{total} — {"Passed! 🎉" if passed else "Try Again"}
                </div>
                <div style="font-size:0.85rem;color:#6B8299">
                    {"Excellent! +50 XP awarded." if passed else "Score 60% or above to pass."}
                </div>
            </div></div>""", unsafe_allow_html=True)
            if passed:
                grant_data, _ = call_api("post", "/chat", json={"message": "quiz completed"})
            if st.button("✅ Done", key="quiz_done"):
                st.session_state.quiz_state = None
                st.rerun()


# ─────────────────────────────────────────────────────────────
# Login page
# ─────────────────────────────────────────────────────────────

def show_login():
    st.markdown("""
    <div style="display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:80vh">
    <div style="width:100%;max-width:440px">
    """, unsafe_allow_html=True)

    # Logo
    st.markdown("""
    <div style="text-align:center;margin-bottom:32px">
        <div style="background:linear-gradient(135deg,#003D73,#005BAA);display:inline-block;
            padding:14px 28px;border-radius:16px;margin-bottom:16px;
            box-shadow:0 8px 32px rgba(0,91,170,0.3)">
            <span style="color:white;font-size:1.8rem;font-weight:900;letter-spacing:-0.03em">HCL<span style="color:#4ADE80">Tech</span></span>
        </div>
        <div style="font-size:1.1rem;font-weight:600;color:#0D1B2A">Employee Assist Portal</div>
        <div style="font-size:0.82rem;color:#6B8299;margin-top:4px">Powered by AI 🤖</div>
    </div>
    """, unsafe_allow_html=True)

    # Login card
    st.markdown('<div class="hcl-card" style="padding:28px 32px">', unsafe_allow_html=True)
    st.markdown('<div style="font-size:1rem;font-weight:700;color:#003D73;margin-bottom:20px">Sign in to your account</div>', unsafe_allow_html=True)

    username = st.text_input("Employee Username", placeholder="e.g. aarav.sharma")
    password = st.text_input("Password", type="password", placeholder="Enter your password")

    if st.button("🔐 Sign In", use_container_width=True):
        if not username or not password:
            st.error("Please enter username and password")
        else:
            data, code = call_api("post", "/auth/login", json={"username": username, "password": password})
            if code == 200:
                st.session_state.user = data["user"]
                st.session_state.show_briefing = data.get("show_briefing", False)
                st.session_state.messages = []
                st.session_state.pending_form = None
                st.session_state.quiz_state = None
                st.rerun()
            else:
                st.error(data.get("error", "Login failed"))

    st.markdown("""
    <div style="margin-top:16px;padding-top:16px;border-top:1px solid #DDE6EF">
        <div style="font-size:0.78rem;color:#6B8299;margin-bottom:6px;font-weight:600">Demo Credentials:</div>
        <div style="font-size:0.78rem;color:#3D5166">
            👤 <b>aarav.sharma</b> / pass123 &nbsp;|&nbsp; 🔑 <b>admin</b> / admin123<br>
            🌱 <b>demo</b> / demo (new joiner onboarding)
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("</div></div></div>", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# Main chat interface
# ─────────────────────────────────────────────────────────────

def show_chat():
    user = st.session_state.user

    # ─ Sidebar ─
    with st.sidebar:
        # HCL Logo
        st.markdown(f"""
        <div style="text-align:center;padding:16px 0 20px">
            <div style="font-size:1.6rem;font-weight:900;letter-spacing:-0.02em">
                HCL<span style="color:#4ADE80">Tech</span>
            </div>
            <div style="font-size:0.72rem;opacity:0.7;margin-top:2px">Employee Assist Portal</div>
        </div>
        """, unsafe_allow_html=True)

        # Employee card
        initials = user.get("avatar_initials", "EE")
        badge = user.get("badge", "Newcomer")
        badge_icon = "🏆" if badge == "Champion" else "⭐" if badge == "Regular" else "🌱"
        xp = user.get("xp_points", 0)
        streak = user.get("streak_days", 0)
        next_xp = 400 if xp < 400 else 1000
        pct = min(int((xp / next_xp) * 100), 100)

        st.markdown(f"""
        <div class="sidebar-section">
            <div style="display:flex;align-items:center;gap:12px;margin-bottom:12px">
                <div style="width:44px;height:44px;background:linear-gradient(135deg,#00A850,#4ADE80);
                    border-radius:50%;display:flex;align-items:center;justify-content:center;
                    font-size:1rem;font-weight:800;color:white;flex-shrink:0">
                    {initials}
                </div>
                <div>
                    <div style="font-weight:700;font-size:0.9rem">{user['full_name']}</div>
                    <div style="font-size:0.72rem;opacity:0.75">{user['designation']}</div>
                    <div style="font-size:0.68rem;opacity:0.6">{user['department']} · {user['employee_id']}</div>
                </div>
            </div>
            <div style="font-size:0.72rem;opacity:0.7;margin-bottom:4px">
                {badge_icon} {badge} · {xp} XP · 🔥 {streak}-day streak
            </div>
            <div style="background:rgba(255,255,255,0.15);border-radius:50px;height:5px">
                <div style="background:linear-gradient(90deg,#4ADE80,#00A850);height:5px;
                    border-radius:50px;width:{pct}%"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="sidebar-label">Quick Actions</div>', unsafe_allow_html=True)

        actions = [
            ("📋 Leave Balance",    "leave balance"),
            ("📝 Apply for Leave",  "apply leave"),
            ("🎫 Raise IT Ticket",  "raise a ticket"),
            ("📢 Announcements",    "show announcements"),
            ("☀️ Morning Briefing", "morning briefing"),
            ("🎮 My XP & Streak",   "my xp points"),
            ("💬 Anonymous Feedback","anonymous feedback"),
            ("📖 HR Policies",      "hr policy"),
            ("🎓 Policy Quiz",      "take quiz"),
            ("❓ Help",             "help"),
        ]
        for label, msg_text in actions:
            if st.button(label, key=f"sb_{label}"):
                st.session_state.pending_message = msg_text
                st.rerun()

        if user.get("role") == "admin":
            st.markdown("---")
            st.markdown('<div class="sidebar-label">Admin</div>', unsafe_allow_html=True)
            if st.button("🛠 Admin Dashboard", key="admin_btn"):
                st.session_state.show_admin = True
                st.rerun()

        st.markdown("---")
        if st.button("🚪 Sign Out", key="logout_btn"):
            call_api("post", "/auth/logout")
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

    # ─ Main area ─
    st.markdown(f"""
    <div class="topbar">
        <div class="topbar-brand">
            <div style="background:rgba(255,255,255,0.15);padding:8px;border-radius:10px;font-size:1.3rem">🤖</div>
            <div>
                <div class="topbar-logo">HCLTech Assist</div>
                <div class="topbar-sub">
                    <span class="online-dot"></span>AI-powered HR & IT Support
                </div>
            </div>
        </div>
        <div style="text-align:right">
            <div style="font-size:0.82rem;opacity:0.85">Welcome, <b>{user['full_name'].split()[0]}</b></div>
            <div style="font-size:0.72rem;opacity:0.65">{datetime.now().strftime('%A, %B %d')}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Admin dashboard
    if st.session_state.get("show_admin") and user.get("role") == "admin":
        show_admin_dashboard()
        return

    # Show morning briefing on first load
    if st.session_state.get("show_briefing"):
        brief_data, code = call_api("get", "/briefing")
        if code == 200:
            st.session_state.messages.append({
                "sender": "bot",
                **brief_data
            })
        st.session_state.show_briefing = False

    # Welcome message on first load
    if not st.session_state.get("messages"):
        name = user["full_name"].split()[0]
        st.session_state.messages = [{
            "sender": "bot",
            "text": f"👋 Hello **{name}**! I'm **HCLTech Assist**, your intelligent workplace companion. I'm here to help with leave requests, IT support, HR policies, onboarding, and much more. What can I help you with today?",
            "type": "text",
            "quick_replies": ["📋 Leave Balance", "🎫 Raise Ticket", "📢 Announcements", "❓ Help"]
        }]

    # Handle sidebar quick action
    if "pending_message" in st.session_state:
        msg = st.session_state.pop("pending_message")
        st.session_state.messages.append({"sender": "user", "text": msg, "type": "text"})
        resp, code = call_api("post", "/chat", json={"message": msg})
        if code == 200:
            bot_resp = resp["response"]
            bot_resp["sender"] = "bot"
            st.session_state.messages.append(bot_resp)
            if bot_resp.get("type") == "form":
                st.session_state.pending_form = bot_resp["data"]["form_type"]

    # Chat history
    st.markdown('<div class="chat-area" id="chat-area">', unsafe_allow_html=True)
    for msg in st.session_state.messages:
        render_message(msg)
    st.markdown("</div>", unsafe_allow_html=True)

    # Active form
    if st.session_state.get("pending_form"):
        render_form(st.session_state.pending_form)

    # Quiz state
    if st.session_state.get("quiz_state"):
        handle_quiz_state({})

    # ─ Input area ─
    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
    col_input, col_send, col_clear = st.columns([8, 1.2, 1])
    with col_input:
        user_input = st.text_input("", placeholder="Type your message here…  (e.g. 'check my leave balance')", label_visibility="collapsed", key="chat_input")
    with col_send:
        send = st.button("Send →", use_container_width=True)
    with col_clear:
        if st.button("🗑", use_container_width=True, help="Clear chat"):
            st.session_state.messages = []
            st.session_state.pending_form = None
            st.session_state.quiz_state = None
            st.rerun()

    if (send or user_input) and user_input.strip():
        text = user_input.strip()
        st.session_state.messages.append({"sender": "user", "text": text, "type": "text"})

        with st.spinner(""):
            resp, code = call_api("post", "/chat", json={"message": text})

        if code == 200:
            bot_resp = resp["response"]
            bot_resp["sender"] = "bot"
            sentiment = resp.get("sentiment", {})
            if sentiment.get("mood") == "frustrated":
                bot_resp["text"] = "I understand your concern and I'm here to help. " + bot_resp.get("text","")
            st.session_state.messages.append(bot_resp)
            if bot_resp.get("type") == "form":
                st.session_state.pending_form = bot_resp["data"]["form_type"]
            elif bot_resp.get("type") == "quiz":
                handle_quiz_state(bot_resp)
        else:
            st.session_state.messages.append({
                "sender": "bot",
                "text": "⚠️ I'm having trouble connecting to the server. Please make sure the Flask backend is running on port 5000.",
                "type": "text"
            })
        st.rerun()


# ─────────────────────────────────────────────────────────────
# Admin dashboard
# ─────────────────────────────────────────────────────────────

def show_admin_dashboard():
    st.markdown("""
    <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:20px">
        <div>
            <div style="font-size:1.3rem;font-weight:800;color:#003D73">🛠 HR Admin Dashboard</div>
            <div style="font-size:0.82rem;color:#6B8299">Real-time overview of all employee activity</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    if st.button("← Back to Chat", key="back_chat"):
        st.session_state.show_admin = False
        st.rerun()

    data, code = call_api("get", "/admin/stats")
    if code != 200:
        st.error("Failed to load dashboard data")
        return

    stats   = data.get("stats", {})
    leaders = data.get("leaderboard", [])
    tickets = data.get("open_tickets_list", [])
    leaves  = data.get("pending_leaves_list", [])
    fb_cats = data.get("feedback_categories", [])
    sentiments = data.get("sentiment_dist", [])

    # Stat row
    cols = st.columns(5)
    metric_data = [
        ("👤", "Employees",      stats.get("total_employees", 0), "blue"),
        ("🎫", "Open Tickets",   stats.get("open_tickets", 0),    "orange"),
        ("🌴", "Pending Leaves", stats.get("pending_leaves", 0),  "purple"),
        ("💬", "Feedback Items", stats.get("total_feedback", 0),  "green"),
        ("📨", "Msgs Today",     stats.get("msgs_today", 0),      "blue"),
    ]
    for i, (icon, label, value, color) in enumerate(metric_data):
        with cols[i]:
            bg = {"blue":"#E8F4FD","orange":"#FFF4E8","green":"#E8F5EC","purple":"#F3E8FF"}[color]
            clr = {"blue":"#003D73","orange":"#B85C00","green":"#1B7A3E","purple":"#6B1FA8"}[color]
            st.markdown(f"""<div class="hcl-card" style="text-align:center;padding:16px;border-top:3px solid {clr}">
                <div style="font-size:1.8rem">{icon}</div>
                <div style="font-size:1.6rem;font-weight:800;color:{clr}">{value}</div>
                <div style="font-size:0.76rem;color:#6B8299">{label}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    # Charts
    try:
        import plotly.graph_objects as go
        import plotly.express as px

        col1, col2 = st.columns(2)
        with col1:
            st.markdown('<div class="hcl-card"><div class="hcl-card-title">💬 Feedback by Category</div>', unsafe_allow_html=True)
            if fb_cats:
                fig = px.pie(
                    values=[f["cnt"] for f in fb_cats],
                    names=[f["category"] for f in fb_cats],
                    color_discrete_sequence=["#005BAA","#00A850","#4A90D9","#E65C00","#8B5CF6","#EC4899"],
                    hole=0.5
                )
                fig.update_layout(showlegend=True, height=250, margin=dict(t=0,b=0,l=0,r=0),
                                  paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No feedback data yet")
            st.markdown("</div>", unsafe_allow_html=True)

        with col2:
            st.markdown('<div class="hcl-card"><div class="hcl-card-title">😊 Message Sentiment Distribution</div>', unsafe_allow_html=True)
            if sentiments:
                sentiment_colors = {"Positive":"#00A850","Slightly Positive":"#4ADE80","Neutral":"#4A90D9","Slightly Negative":"#FB8C00","Negative":"#E74C3C"}
                fig2 = go.Figure(go.Bar(
                    x=[s["sentiment_label"] for s in sentiments],
                    y=[s["cnt"] for s in sentiments],
                    marker_color=[sentiment_colors.get(s["sentiment_label"],"#005BAA") for s in sentiments],
                    text=[s["cnt"] for s in sentiments], textposition="auto"
                ))
                fig2.update_layout(height=250, margin=dict(t=0,b=40,l=0,r=0),
                                   paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                                   xaxis_tickfont_size=10, showlegend=False, bargap=0.3)
                st.plotly_chart(fig2, use_container_width=True)
            else:
                st.info("No sentiment data yet")
            st.markdown("</div>", unsafe_allow_html=True)

    except ImportError:
        st.info("Install plotly for charts: pip install plotly")

    # Pending leaves + tickets
    col3, col4 = st.columns(2)
    with col3:
        st.markdown('<div class="hcl-card"><div class="hcl-card-title">🌴 Pending Leave Requests</div>', unsafe_allow_html=True)
        if leaves:
            for lv in leaves:
                s_color = "#FFF4E8"; s_text = "#B85C00"
                st.markdown(f"""<div style="padding:10px;border-left:3px solid #E65C00;background:#FFF4E8;
                    border-radius:0 8px 8px 0;margin:6px 0">
                    <div style="font-weight:600;font-size:0.88rem">{lv['full_name']}</div>
                    <div style="font-size:0.78rem;color:#6B8299">{lv['leave_type']} · {lv['start_date']} → {lv['end_date']} ({lv['days']} days)</div>
                </div>""", unsafe_allow_html=True)
                c1, c2 = st.columns(2)
                with c1:
                    if st.button("✅ Approve", key=f"apv_{lv['id']}"):
                        call_api("patch", f"/admin/leave/{lv['id']}", json={"status":"Approved"})
                        st.rerun()
                with c2:
                    if st.button("❌ Reject", key=f"rej_{lv['id']}"):
                        call_api("patch", f"/admin/leave/{lv['id']}", json={"status":"Rejected"})
                        st.rerun()
        else:
            st.success("No pending leave requests! ✅")
        st.markdown("</div>", unsafe_allow_html=True)

    with col4:
        st.markdown('<div class="hcl-card"><div class="hcl-card-title">🎫 Open IT Tickets</div>', unsafe_allow_html=True)
        if tickets:
            for tk in tickets:
                p = tk["priority"].lower()
                p_color = {"high":"#E74C3C","medium":"#E65C00","low":"#00A850","critical":"#8B0000"}.get(p,"#005BAA")
                st.markdown(f"""<div style="padding:10px;border-left:3px solid {p_color};background:#F7FAFC;
                    border-radius:0 8px 8px 0;margin:6px 0">
                    <div style="font-weight:600;font-size:0.88rem">{tk['ticket_id']}: {tk['title'][:35]}...</div>
                    <div style="font-size:0.78rem;color:#6B8299">{tk['full_name']} · <span style="color:{p_color};font-weight:600">{tk['priority']}</span> · {tk['status']}</div>
                </div>""", unsafe_allow_html=True)
            c1, c2, c3 = st.columns(3)
            for tk in tickets[:3]:
                if st.button(f"Resolve {tk['ticket_id']}", key=f"rtk_{tk['ticket_id']}"):
                    call_api("patch", f"/admin/ticket/{tk['ticket_id']}", json={"status":"Resolved"})
                    st.rerun()
        else:
            st.success("No open tickets! ✅")
        st.markdown("</div>", unsafe_allow_html=True)

    # Leaderboard
    st.markdown('<div class="hcl-card"><div class="hcl-card-title">🏆 Employee Engagement Leaderboard</div>', unsafe_allow_html=True)
    for i, emp in enumerate(leaders):
        medal = ["🥇","🥈","🥉","4️⃣","5️⃣"][i]
        badge_cls = emp["badge"].lower()
        badge_icon = "🏆" if badge_cls=="champion" else "⭐" if badge_cls=="regular" else "🌱"
        bar_w = max(20, int((emp["xp_points"] / max([e["xp_points"] for e in leaders], default=1)) * 100))
        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:14px;padding:10px 0;border-bottom:1px solid #DDE6EF">
            <div style="font-size:1.3rem;width:30px;text-align:center">{medal}</div>
            <div style="flex:1">
                <div style="display:flex;justify-content:space-between;margin-bottom:4px">
                    <span style="font-weight:600;font-size:0.88rem">{emp['full_name']}</span>
                    <span class="stat-pill blue">{badge_icon} {emp['badge']} · {emp['xp_points']} XP</span>
                </div>
                <div style="background:#EEF2F7;border-radius:50px;height:5px">
                    <div style="background:linear-gradient(90deg,#005BAA,#4A90D9);height:5px;border-radius:50px;width:{bar_w}%"></div>
                </div>
            </div>
        </div>""", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# App entrypoint
# ─────────────────────────────────────────────────────────────

def main():
    # Init session state
    for key, default in [
        ("user", None), ("messages", []), ("pending_form", None),
        ("quiz_state", None), ("show_briefing", False), ("show_admin", False)
    ]:
        if key not in st.session_state:
            st.session_state[key] = default

    if not is_logged_in():
        show_login()
    else:
        show_chat()


if __name__ == "__main__":
    main()
