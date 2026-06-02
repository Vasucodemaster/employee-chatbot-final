"""
HCLTech Employee ChatBot — Flask Backend v2
Serves index.html + all API routes including meetings, projects, attendance
"""
import os, sys, json, random, string
from datetime import datetime, date, timedelta
from functools import wraps
from flask import Flask, request, jsonify, session, send_from_directory
from flask_cors import CORS

sys.path.insert(0, os.path.dirname(__file__))
from database import get_db, init_db, hash_password, grant_xp, update_streak
from sentiment_analyzer import analyze as analyze_sentiment, adaptive_prefix
from bot_engine import detect_intent, handle_intent

FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "..", "frontend")

app = Flask(__name__, static_folder=os.path.join(FRONTEND_DIR, "static"))
app.secret_key = "hcltech-chatbot-secret-2025-fixed"

# ── Session / Cookie config (critical for login to work) ──
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"]   = False   # False for localhost (no HTTPS)
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_NAME"]     = "hcl_session"

# ── CORS: allow everything on localhost for development ──
CORS(app, supports_credentials=True, origins="*",
     allow_headers=["Content-Type", "Authorization"],
     methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"])

# ── Health check (no auth required — use this to test if server is up) ──
@app.route("/api/ping")
def ping():
    return jsonify({"status": "ok", "message": "HCLTech ChatBot server is running ✅"})

# ── Debug login (shows exactly why login fails) ──
@app.route("/api/debug/login", methods=["POST"])
def debug_login():
    data = request.get_json() or {}
    username = data.get("username", "").strip()
    password = data.get("password", "")
    conn = get_db(); c = conn.cursor()
    c.execute("SELECT id, username, password_hash FROM users WHERE username=?", (username,))
    row = c.fetchone(); conn.close()
    if not row:
        return jsonify({"step": "username_check", "result": "FAIL",
                        "reason": f"No user found with username '{username}'",
                        "hint": "Check spelling. Demo users: aarav.sharma, admin, demo"})
    computed = hash_password(password)
    if row["password_hash"] != computed:
        return jsonify({"step": "password_check", "result": "FAIL",
                        "reason": "Password does not match",
                        "hint": "Demo passwords: pass123 (employees), admin123 (admin), demo (demo)"})
    return jsonify({"step": "all_checks", "result": "PASS",
                    "message": f"Credentials for '{username}' are correct ✅ — login should work"})

# ── Serve frontend ──────────────────────────────
@app.route("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")

@app.route("/static/<path:filename>")
def static_files(filename):
    return send_from_directory(os.path.join(FRONTEND_DIR, "static"), filename)

# ── Auth helpers ────────────────────────────────
def login_required(f):
    @wraps(f)
    def d(*a, **kw):
        if not session.get("user_id"):
            return jsonify({"error":"Unauthorized"}), 401
        return f(*a, **kw)
    return d

def current_user():
    uid = session.get("user_id")
    if not uid: return None
    conn = get_db(); c = conn.cursor()
    c.execute("SELECT * FROM users WHERE id=?",(uid,))
    u = c.fetchone(); conn.close()
    return dict(u) if u else None

# ── Auth ────────────────────────────────────────
@app.route("/api/auth/login", methods=["POST"])
def login():
    data = request.get_json()
    conn = get_db(); c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username=?",(data.get("username","").strip(),))
    u = c.fetchone()
    if not u or u["password_hash"] != hash_password(data.get("password","")):
        conn.close(); return jsonify({"error":"Invalid username or password"}), 401
    uid = u["id"]; session["user_id"] = uid
    update_streak(conn, uid)
    today = date.today().isoformat()
    show_briefing = u["last_briefing"] != today
    if show_briefing:
        c.execute("UPDATE users SET last_briefing=? WHERE id=?",(today,uid))
        conn.commit()
    conn.close()
    return jsonify({"message":"Login successful","show_briefing":show_briefing,"user":{
        "id":uid,"username":u["username"],"full_name":u["full_name"],"email":u["email"],
        "department":u["department"],"role":u["role"],"designation":u["designation"],
        "employee_id":u["employee_id"],"badge":u["badge"],"xp_points":u["xp_points"],
        "streak_days":u["streak_days"],"avatar_initials":u["avatar_initials"],
        "is_new_joiner":u["is_new_joiner"]}})

@app.route("/api/auth/signup", methods=["POST"])
def signup():
    data = request.get_json()
    full_name  = data.get("full_name", "").strip()
    username   = data.get("username", "").strip().lower()
    password   = data.get("password", "")
    email      = data.get("email", "").strip()
    department = data.get("department", "Engineering")
    designation= data.get("designation", "Software Engineer")

    # Validation
    if not all([full_name, username, password, email]):
        return jsonify({"error": "Full name, username, password and email are required"}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400
    if len(username) < 3:
        return jsonify({"error": "Username must be at least 3 characters"}), 400

    conn = get_db(); c = conn.cursor()
    # Check duplicate username
    c.execute("SELECT id FROM users WHERE username=?", (username,))
    if c.fetchone():
        conn.close()
        return jsonify({"error": "Username already taken. Please choose another."}), 409
    # Check duplicate email
    c.execute("SELECT id FROM users WHERE email=?", (email,))
    if c.fetchone():
        conn.close()
        return jsonify({"error": "An account with this email already exists."}), 409

    # Auto-generate Employee ID
    c.execute("SELECT COUNT(*) as n FROM users"); cnt = c.fetchone()["n"] + 1
    emp_id = f"HCL{cnt:03d}"
    # Avatar initials from first letters of name
    parts = full_name.split()
    initials = (parts[0][0] + (parts[1][0] if len(parts) > 1 else parts[0][-1])).upper()

    c.execute("""
        INSERT INTO users
          (username, password_hash, full_name, email, department, role, designation,
           employee_id, leave_balance, xp_points, streak_days, badge, avatar_initials, is_new_joiner)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, (username, hash_password(password), full_name, email, department, "employee",
          designation, emp_id, 20, 0, 0, "Newcomer", initials, 1))
    uid = c.lastrowid
    conn.commit()

    # Auto-login
    session["user_id"] = uid
    update_streak(conn, uid)
    today = date.today().isoformat()
    c.execute("UPDATE users SET last_briefing=? WHERE id=?", (today, uid))
    conn.commit(); conn.close()

    return jsonify({
        "message": "Account created successfully! Welcome to HCLTech 🎉",
        "show_briefing": False,
        "user": {
            "id": uid, "username": username, "full_name": full_name,
            "email": email, "department": department, "role": "employee",
            "designation": designation, "employee_id": emp_id,
            "badge": "Newcomer", "xp_points": 0, "streak_days": 0,
            "avatar_initials": initials, "is_new_joiner": 1,
        }
    }), 201



    session.clear(); return jsonify({"message":"Logged out"})

@app.route("/api/auth/me")
@login_required
def me():
    return jsonify({"user": current_user()})

# ── Chat ────────────────────────────────────────
@app.route("/api/chat", methods=["POST"])
@login_required
def chat():
    data = request.get_json()
    message = data.get("message","").strip()
    if not message: return jsonify({"error":"Empty message"}), 400
    u = current_user(); uid = u["id"]
    sentiment = analyze_sentiment(message)
    intent = detect_intent(message)
    response = handle_intent(intent, uid, u, {"original_text": message})
    if adaptive_prefix(sentiment["mood"]) and response.get("type") == "text":
        response["text"] = adaptive_prefix(sentiment["mood"]) + response["text"]
    conn = get_db(); c = conn.cursor()
    c.execute("INSERT INTO chat_messages (user_id,message,sender,intent,sentiment_score,sentiment_label) VALUES (?,?,?,?,?,?)",
              (uid,message,"user",intent,sentiment["score"],sentiment["label"]))
    c.execute("INSERT INTO chat_messages (user_id,message,sender,intent,sentiment_score,sentiment_label) VALUES (?,?,?,?,?,?)",
              (uid,response["text"],"bot",intent,0.0,"N/A"))
    conn.commit()
    if intent not in ("greet","goodbye","fallback","chitchat"):
        grant_xp(conn, uid, 2, f"Used: {intent}")
    conn.close()
    return jsonify({"response":response,"sentiment":sentiment,"intent":intent})

# ── Leave ───────────────────────────────────────
@app.route("/api/leave/apply", methods=["POST"])
@login_required
def apply_leave():
    data = request.get_json(); uid = session["user_id"]
    lt=data.get("leave_type"); sd=data.get("start_date"); ed=data.get("end_date"); reason=data.get("reason","")
    if not all([lt,sd,ed]): return jsonify({"error":"Missing fields"}), 400
    from datetime import datetime as dt
    days=(dt.strptime(ed,"%Y-%m-%d")-dt.strptime(sd,"%Y-%m-%d")).days+1
    conn=get_db(); c=conn.cursor()
    c.execute("INSERT INTO leave_requests (user_id,leave_type,start_date,end_date,days,reason) VALUES (?,?,?,?,?,?)",(uid,lt,sd,ed,days,reason))
    conn.commit(); grant_xp(conn,uid,10,"Applied for leave"); conn.close()
    return jsonify({"message":f"✅ Leave application submitted! {days} day(s) of {lt} from {sd} to {ed}. Status: Pending"})

# ── Tickets ─────────────────────────────────────
@app.route("/api/tickets/create", methods=["POST"])
@login_required
def create_ticket():
    data=request.get_json(); uid=session["user_id"]
    title=data.get("title",""); desc=data.get("description","")
    cat=data.get("category","General"); pri=data.get("priority","Medium")
    if not title or not desc: return jsonify({"error":"Title and description required"}), 400
    conn=get_db(); c=conn.cursor()
    c.execute("SELECT COUNT(*) as n FROM it_tickets"); cnt=c.fetchone()["n"]+1
    tid=f"TK-{datetime.now().year}-{cnt:03d}"
    c.execute("INSERT INTO it_tickets (ticket_id,user_id,title,description,category,priority) VALUES (?,?,?,?,?,?)",(tid,uid,title,desc,cat,pri))
    conn.commit(); grant_xp(conn,uid,10,"Raised IT ticket"); conn.close()
    return jsonify({"message":f"✅ Ticket **{tid}** created! IT team will respond within 24 hours.","ticket_id":tid})

# ── Meetings ─────────────────────────────────────
@app.route("/api/users/list")
@login_required
def users_list():
    conn = get_db(); c = conn.cursor()
    c.execute("SELECT id, full_name, department, designation, avatar_initials FROM users WHERE role='employee' ORDER BY full_name")
    users = [dict(r) for r in c.fetchall()]; conn.close()
    return jsonify({"users": users})

@app.route("/api/meetings")
@login_required
def get_meetings():
    uid=session["user_id"]; conn=get_db(); c=conn.cursor()
    view = request.args.get("view", "upcoming")   # upcoming | all | past
    today=date.today().isoformat()
    if view == "all":
        c.execute("""SELECT m.*,u.full_name as organizer_name FROM meetings m
                     JOIN users u ON m.organizer_id=u.id
                     WHERE (m.attendees LIKE ? OR m.organizer_id=?)
                     ORDER BY m.date DESC, m.time DESC""",(f'%{uid}%',uid))
    elif view == "past":
        c.execute("""SELECT m.*,u.full_name as organizer_name FROM meetings m
                     JOIN users u ON m.organizer_id=u.id
                     WHERE m.date < ? AND (m.attendees LIKE ? OR m.organizer_id=?)
                     ORDER BY m.date DESC, m.time DESC LIMIT 20""",(today,f'%{uid}%',uid))
    else:
        end=(date.today()+timedelta(days=30)).isoformat()
        c.execute("""SELECT m.*,u.full_name as organizer_name FROM meetings m
                     JOIN users u ON m.organizer_id=u.id
                     WHERE m.date>=? AND m.date<=? AND (m.attendees LIKE ? OR m.organizer_id=?)
                     ORDER BY m.date, m.time""",(today,end,f'%{uid}%',uid))
    meetings=[dict(r) for r in c.fetchall()]; conn.close()
    return jsonify({"meetings":meetings})

@app.route("/api/meetings/create", methods=["POST"])
@login_required
def create_meeting():
    data=request.get_json(); uid=session["user_id"]
    title=data.get("title","").strip()
    dt_=data.get("date",""); time_=data.get("time","")
    if not all([title,dt_,time_]): return jsonify({"error":"Title, date and time are required"}), 400

    # Build attendees list — always include organizer
    attendees = data.get("attendees", [])
    if uid not in attendees: attendees.insert(0, uid)
    attendees_json = json.dumps(attendees)

    conn=get_db(); c=conn.cursor()
    c.execute("""INSERT INTO meetings
                 (title,description,organizer_id,date,time,duration_mins,platform,meeting_link,attendees,status)
                 VALUES (?,?,?,?,?,?,?,?,?,?)""",
              (title, data.get("description",""), uid, dt_, time_,
               int(data.get("duration", 60)), data.get("platform","Teams"),
               data.get("meeting_link",""), attendees_json, "Scheduled"))
    meeting_id = c.lastrowid
    conn.commit(); grant_xp(conn,uid,15,"Scheduled a meeting")

    # Fetch back to confirm
    c.execute("SELECT * FROM meetings WHERE id=?", (meeting_id,))
    m = dict(c.fetchone()); conn.close()

    return jsonify({
        "message": f"✅ Meeting **'{title}'** scheduled for **{dt_}** at **{time_}** ({data.get('platform','Teams')})!",
        "meeting_id": meeting_id,
        "meeting": m
    })

@app.route("/api/meetings/<int:meeting_id>", methods=["DELETE"])
@login_required
def cancel_meeting(meeting_id):
    uid=session["user_id"]; conn=get_db(); c=conn.cursor()
    c.execute("SELECT organizer_id FROM meetings WHERE id=?", (meeting_id,))
    row = c.fetchone()
    if not row: return jsonify({"error":"Meeting not found"}), 404
    if row["organizer_id"] != uid:
        u = current_user()
        if u["role"] != "admin": return jsonify({"error":"Only the organizer can cancel this meeting"}), 403
    c.execute("UPDATE meetings SET status='Cancelled' WHERE id=?", (meeting_id,))
    conn.commit(); conn.close()
    return jsonify({"message":"Meeting cancelled successfully"})

# ── Attendance ───────────────────────────────────
@app.route("/api/attendance/checkin", methods=["POST"])
@login_required
def check_in():
    uid=session["user_id"]; today=date.today().isoformat()
    now=datetime.now().strftime("%H:%M")
    mode=request.get_json().get("work_mode","Office")
    conn=get_db(); c=conn.cursor()
    c.execute("SELECT id,check_in FROM attendance WHERE user_id=? AND date=?",(uid,today))
    row=c.fetchone()
    if row and row["check_in"]:
        conn.close(); return jsonify({"error":f"Already checked in at {row['check_in']}"}), 400
    if row:
        c.execute("UPDATE attendance SET check_in=?,work_mode=? WHERE user_id=? AND date=?",(now,mode,uid,today))
    else:
        c.execute("INSERT INTO attendance (user_id,date,check_in,status,work_mode) VALUES (?,?,?,?,?)",(uid,today,now,"Present",mode))
    conn.commit(); grant_xp(conn,uid,5,"Checked in"); conn.close()
    return jsonify({"message":f"✅ Checked in at **{now}** ({mode}). Have a productive day! 🚀"})

@app.route("/api/attendance/checkout", methods=["POST"])
@login_required
def check_out():
    uid=session["user_id"]; today=date.today().isoformat()
    now=datetime.now().strftime("%H:%M")
    conn=get_db(); c=conn.cursor()
    c.execute("SELECT check_in FROM attendance WHERE user_id=? AND date=?",(uid,today))
    row=c.fetchone()
    if not row or not row["check_in"]:
        conn.close(); return jsonify({"error":"You haven't checked in today"}), 400
    ci=row["check_in"]
    from datetime import datetime as dt2
    hours=round((dt2.strptime(now,"%H:%M")-dt2.strptime(ci,"%H:%M")).seconds/3600,2)
    c.execute("UPDATE attendance SET check_out=?,hours_worked=? WHERE user_id=? AND date=?",(now,hours,uid,today))
    conn.commit(); grant_xp(conn,uid,5,"Checked out"); conn.close()
    return jsonify({"message":f"✅ Checked out at **{now}**. You worked **{hours} hours** today. Great work! 👏"})

@app.route("/api/attendance/history")
@login_required
def attendance_history():
    uid=session["user_id"]
    start=(date.today()-timedelta(days=29)).isoformat()
    conn=get_db(); c=conn.cursor()
    c.execute("SELECT * FROM attendance WHERE user_id=? AND date>=? ORDER BY date DESC",(uid,start))
    hist=[dict(r) for r in c.fetchall()]
    c.execute("SELECT status,COUNT(*) as cnt FROM attendance WHERE user_id=? AND date>=? GROUP BY status",(uid,start))
    summary={r["status"]:r["cnt"] for r in c.fetchall()}
    conn.close()
    return jsonify({"history":hist,"summary":summary})

# ── Feedback ─────────────────────────────────────
@app.route("/api/feedback/submit", methods=["POST"])
@login_required
def submit_feedback():
    text=request.get_json().get("feedback_text","").strip()
    if not text: return jsonify({"error":"Feedback cannot be empty"}), 400
    cats={"Culture":["culture","team","environment","toxic","inclusive","diversity"],
          "Management":["manager","lead","management","boss","leadership","promotion","appraisal"],
          "Tools":["laptop","tool","software","vpn","system","access","jira","github","slow"],
          "Wellbeing":["stress","burnout","health","mental","overtime","pressure"],
          "Suggestion":["suggest","idea","improve","should","could","better","recommend"]}
    tl=text.lower(); cat="General"
    for k,kws in cats.items():
        if any(w in tl for w in kws): cat=k; break
    s=analyze_sentiment(text)
    conn=get_db(); c=conn.cursor()
    c.execute("INSERT INTO anonymous_feedback (feedback_text,category,sentiment_score,sentiment_label) VALUES (?,?,?,?)",(text,cat,s["score"],s["label"]))
    conn.commit(); grant_xp(conn,session["user_id"],25,"Submitted anonymous feedback"); conn.close()
    return jsonify({"message":"✅ Anonymous feedback submitted. Your identity has NOT been recorded. Thank you! 💙","category":cat})

# ── Briefing ─────────────────────────────────────
@app.route("/api/briefing")
@login_required
def get_briefing():
    uid=session["user_id"]; u=current_user()
    r=handle_intent("morning_briefing",uid,u,{})
    grant_xp(get_db(),uid,5,"Checked daily briefing")
    return jsonify(r)

# ── Admin ─────────────────────────────────────────
@app.route("/api/admin/stats")
@login_required
def admin_stats():
    u=current_user()
    if u["role"]!="admin": return jsonify({"error":"Forbidden"}),403
    conn=get_db(); c=conn.cursor()
    def q(sql,*a):
        c.execute(sql,a); return c.fetchone()
    stats={
        "total_employees":q("SELECT COUNT(*) n FROM users WHERE role='employee'")["n"],
        "open_tickets":q("SELECT COUNT(*) n FROM it_tickets WHERE status='Open'")["n"],
        "pending_leaves":q("SELECT COUNT(*) n FROM leave_requests WHERE status='Pending'")["n"],
        "total_feedback":q("SELECT COUNT(*) n FROM anonymous_feedback")["n"],
        "msgs_today":q("SELECT COUNT(*) n FROM chat_messages WHERE date(timestamp)=date('now')")["n"],
        "meetings_today":q("SELECT COUNT(*) n FROM meetings WHERE date=date('now') AND status='Scheduled'")["n"],
        "active_projects":q("SELECT COUNT(*) n FROM projects WHERE status IN ('Active','In Progress')")["n"],
        "present_today":q("SELECT COUNT(*) n FROM attendance WHERE date=date('now') AND status='Present'")["n"],
    }
    def rows(sql): c.execute(sql); return [dict(r) for r in c.fetchall()]
    return jsonify({
        "stats":stats,
        "feedback_categories":rows("SELECT category,COUNT(*) cnt FROM anonymous_feedback GROUP BY category ORDER BY cnt DESC"),
        "leaderboard":rows("SELECT full_name,department,xp_points,badge FROM users WHERE role='employee' ORDER BY xp_points DESC LIMIT 5"),
        "open_tickets_list":rows("SELECT t.ticket_id,t.title,t.priority,t.status,u.full_name FROM it_tickets t JOIN users u ON t.user_id=u.id WHERE t.status!='Resolved' ORDER BY t.created_at DESC LIMIT 5"),
        "pending_leaves_list":rows("SELECT l.id,l.leave_type,l.start_date,l.end_date,l.days,u.full_name FROM leave_requests l JOIN users u ON l.user_id=u.id WHERE l.status='Pending' ORDER BY l.applied_at DESC LIMIT 5"),
        "sentiment_dist":rows("SELECT sentiment_label,COUNT(*) cnt FROM chat_messages WHERE sender='user' GROUP BY sentiment_label"),
        "attendance_today":rows("SELECT u.full_name,a.check_in,a.check_out,a.status,a.work_mode FROM attendance a JOIN users u ON a.user_id=u.id WHERE a.date=date('now')"),
        "projects_overview":rows("SELECT name,status,progress,deadline FROM projects ORDER BY progress DESC"),
    })

@app.route("/api/admin/leave/<int:lid>", methods=["PATCH"])
@login_required
def update_leave(lid):
    u=current_user()
    if u["role"]!="admin": return jsonify({"error":"Forbidden"}),403
    status=request.get_json().get("status")
    if status not in ("Approved","Rejected"): return jsonify({"error":"Invalid status"}),400
    conn=get_db(); c=conn.cursor()
    c.execute("UPDATE leave_requests SET status=? WHERE id=?",(status,lid))
    conn.commit(); conn.close()
    return jsonify({"message":f"Leave request {status.lower()}"})

@app.route("/api/admin/ticket/<tid>", methods=["PATCH"])
@login_required
def update_ticket(tid):
    u=current_user()
    if u["role"]!="admin": return jsonify({"error":"Forbidden"}),403
    status=request.get_json().get("status","Resolved")
    conn=get_db(); c=conn.cursor()
    c.execute("UPDATE it_tickets SET status=?,updated_at=DATETIME('now') WHERE ticket_id=?",(status,tid))
    conn.commit(); conn.close()
    return jsonify({"message":"Ticket updated"})

if __name__=="__main__":
    print("🚀 Initializing HCLTech ChatBot Database...")
    init_db()
    print("✅ Database ready! Open http://localhost:5000")
    app.run(debug=True, port=5000, host="0.0.0.0")
