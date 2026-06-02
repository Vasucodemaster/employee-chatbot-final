"""
HCLTech Employee ChatBot — Database Layer v2
Added: meetings, projects, attendance tables
"""
import sqlite3, os, hashlib, json
from datetime import datetime, date, timedelta

DB_PATH = os.path.join(os.path.dirname(__file__), "hcltech_chatbot.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def hash_password(p): return hashlib.sha256(p.encode()).hexdigest()

def init_db():
    conn = get_db(); c = conn.cursor()
    c.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL,
        full_name TEXT NOT NULL, email TEXT NOT NULL, department TEXT NOT NULL,
        role TEXT DEFAULT 'employee', designation TEXT DEFAULT 'Software Engineer',
        employee_id TEXT UNIQUE NOT NULL, leave_balance INTEGER DEFAULT 20,
        xp_points INTEGER DEFAULT 0, streak_days INTEGER DEFAULT 0,
        last_login TEXT, last_briefing TEXT, badge TEXT DEFAULT 'Newcomer',
        joined_date TEXT DEFAULT (DATE('now')), avatar_initials TEXT DEFAULT 'EE',
        is_new_joiner INTEGER DEFAULT 0
    );
    CREATE TABLE IF NOT EXISTS leave_requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
        leave_type TEXT NOT NULL, start_date TEXT NOT NULL, end_date TEXT NOT NULL,
        days INTEGER NOT NULL DEFAULT 1, reason TEXT, status TEXT DEFAULT 'Pending',
        applied_at TEXT DEFAULT (DATETIME('now')), FOREIGN KEY (user_id) REFERENCES users(id)
    );
    CREATE TABLE IF NOT EXISTS it_tickets (
        id INTEGER PRIMARY KEY AUTOINCREMENT, ticket_id TEXT UNIQUE NOT NULL,
        user_id INTEGER NOT NULL, title TEXT NOT NULL, description TEXT NOT NULL,
        category TEXT DEFAULT 'General', priority TEXT DEFAULT 'Medium',
        status TEXT DEFAULT 'Open', created_at TEXT DEFAULT (DATETIME('now')),
        updated_at TEXT DEFAULT (DATETIME('now')), FOREIGN KEY (user_id) REFERENCES users(id)
    );
    CREATE TABLE IF NOT EXISTS chat_messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
        message TEXT NOT NULL, sender TEXT NOT NULL, intent TEXT DEFAULT '',
        sentiment_score REAL DEFAULT 0.0, sentiment_label TEXT DEFAULT 'Neutral',
        timestamp TEXT DEFAULT (DATETIME('now')), FOREIGN KEY (user_id) REFERENCES users(id)
    );
    CREATE TABLE IF NOT EXISTS announcements (
        id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, content TEXT NOT NULL,
        priority TEXT DEFAULT 'Normal', created_by INTEGER,
        created_at TEXT DEFAULT (DATETIME('now')), is_active INTEGER DEFAULT 1
    );
    CREATE TABLE IF NOT EXISTS anonymous_feedback (
        id INTEGER PRIMARY KEY AUTOINCREMENT, feedback_text TEXT NOT NULL,
        category TEXT DEFAULT 'General', sentiment_score REAL DEFAULT 0.0,
        sentiment_label TEXT DEFAULT 'Neutral', submitted_at TEXT DEFAULT (DATETIME('now'))
    );
    CREATE TABLE IF NOT EXISTS quiz_questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT, policy_name TEXT NOT NULL,
        question TEXT NOT NULL, option_a TEXT NOT NULL, option_b TEXT NOT NULL,
        option_c TEXT NOT NULL, option_d TEXT NOT NULL, correct_answer TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS quiz_completions (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
        policy_name TEXT NOT NULL, score INTEGER, total INTEGER, passed INTEGER DEFAULT 0,
        completed_at TEXT DEFAULT (DATETIME('now')), FOREIGN KEY (user_id) REFERENCES users(id)
    );
    CREATE TABLE IF NOT EXISTS xp_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
        points INTEGER NOT NULL, reason TEXT NOT NULL, logged_at TEXT DEFAULT (DATETIME('now')),
        FOREIGN KEY (user_id) REFERENCES users(id)
    );
    CREATE TABLE IF NOT EXISTS meetings (
        id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL,
        description TEXT, organizer_id INTEGER, date TEXT NOT NULL,
        time TEXT NOT NULL, duration_mins INTEGER DEFAULT 60,
        meeting_link TEXT DEFAULT '', attendees TEXT DEFAULT '[]',
        status TEXT DEFAULT 'Scheduled', platform TEXT DEFAULT 'Teams',
        created_at TEXT DEFAULT (DATETIME('now')),
        FOREIGN KEY (organizer_id) REFERENCES users(id)
    );
    CREATE TABLE IF NOT EXISTS projects (
        id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
        description TEXT, manager_id INTEGER, status TEXT DEFAULT 'Active',
        progress INTEGER DEFAULT 0, deadline TEXT, team_members TEXT DEFAULT '[]',
        tech_stack TEXT DEFAULT '', client TEXT DEFAULT 'Internal',
        department TEXT DEFAULT 'Engineering',
        created_at TEXT DEFAULT (DATETIME('now')),
        FOREIGN KEY (manager_id) REFERENCES users(id)
    );
    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
        date TEXT NOT NULL, check_in TEXT, check_out TEXT,
        status TEXT DEFAULT 'Present', hours_worked REAL DEFAULT 0,
        work_mode TEXT DEFAULT 'Office',
        UNIQUE(user_id, date), FOREIGN KEY (user_id) REFERENCES users(id)
    );
    """)
    conn.commit()
    _seed(conn, c)
    conn.close()

def _seed(conn, c):
    c.execute("SELECT COUNT(*) as n FROM users"); 
    if c.fetchone()["n"] > 0: return

    users = [
        ("admin",        hash_password("admin123"), "Admin User",    "admin@hcltech.com",         "Human Resources","admin",   "HR Manager",              "HCL001",25,850,30,"Champion","AU",0),
        ("aarav.sharma", hash_password("pass123"),  "Aarav Sharma",  "aarav.sharma@hcltech.com",  "Engineering",    "employee","Senior Software Engineer", "HCL002",18,340,7, "Regular", "AS",0),
        ("priya.patel",  hash_password("pass123"),  "Priya Patel",   "priya.patel@hcltech.com",   "Product",        "employee","Product Manager",          "HCL003",20,150,3, "Newcomer","PP",0),
        ("rohan.gupta",  hash_password("pass123"),  "Rohan Gupta",   "rohan.gupta@hcltech.com",   "Design",         "employee","UI/UX Designer",           "HCL004",22,90, 1, "Newcomer","RG",1),
        ("sneha.singh",  hash_password("pass123"),  "Sneha Singh",   "sneha.singh@hcltech.com",   "Engineering",    "employee","DevOps Engineer",          "HCL005",19,520,14,"Champion","SS",0),
        ("demo",         hash_password("demo"),     "Demo Employee", "demo@hcltech.com",          "Engineering",    "employee","Software Engineer",        "HCL006",20,0,  0, "Newcomer","DE",1),
    ]
    c.executemany("INSERT INTO users (username,password_hash,full_name,email,department,role,designation,employee_id,leave_balance,xp_points,streak_days,badge,avatar_initials,is_new_joiner) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)", users)

    anns = [
        ("🏆 Q1 2025 Top Performers Announced","Congratulations to Q1 2025 top performers! Felicitation at All-Hands on Jan 31st. Check HCL Connect portal for the full list.","High",1),
        ("📅 Performance Review Cycle — Jan 2025","Annual performance review cycle begins January 6th. All employees must complete self-assessments by January 20th via HCL HR Portal.","High",1),
        ("🏥 Enhanced Health Insurance Benefits","HCL upgraded employee health insurance. Sum insured increased to ₹5 Lakhs effective Feb 1, 2025.","Normal",1),
        ("🌴 Holiday Calendar 2025","Updated holiday calendar for 2025 published — 13 public holidays. Download from HR portal under Policies.","Normal",1),
        ("💻 New Laptop Refresh Program","Employees with laptops older than 3 years are eligible for 2025 Laptop Refresh. Raise an IT ticket with subject 'Laptop Refresh Request'.","Low",1),
    ]
    c.executemany("INSERT INTO announcements (title,content,priority,created_by) VALUES (?,?,?,?)", anns)

    c.executemany("INSERT INTO leave_requests (user_id,leave_type,start_date,end_date,days,reason,status) VALUES (?,?,?,?,?,?,?)", [
        (2,"Casual Leave","2025-01-10","2025-01-10",1,"Personal work","Approved"),
        (2,"Sick Leave","2025-01-22","2025-01-23",2,"High fever","Pending"),
        (3,"Earned Leave","2025-02-05","2025-02-07",3,"Family vacation","Approved"),
        (5,"Casual Leave","2025-01-15","2025-01-15",1,"Doctor appointment","Approved"),
        (4,"Earned Leave","2025-03-01","2025-03-05",5,"Wedding in family","Pending"),
    ])

    c.executemany("INSERT INTO it_tickets (ticket_id,user_id,title,description,category,priority,status) VALUES (?,?,?,?,?,?,?)", [
        ("TK-2025-001",2,"VPN not connecting","Unable to connect to office VPN. Error code 789 shown.","Network","High","In Progress"),
        ("TK-2025-002",3,"Outlook sync issue","Mobile Outlook app not syncing emails since 2 days.","Email","Medium","Open"),
        ("TK-2025-003",4,"Laptop refresh request","Current laptop (2020) is very slow. Requesting upgrade.","Hardware","Low","Resolved"),
        ("TK-2025-004",5,"GitHub access required","Need access to HCL-DevOps org GitHub repo.","Access","Medium","Open"),
        ("TK-2025-005",2,"Printer not working","3rd floor printer is offline since morning.","Hardware","Low","Resolved"),
    ])

    # Meetings — today + upcoming
    today = date.today().isoformat()
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    day3 = (date.today() + timedelta(days=2)).isoformat()
    day5 = (date.today() + timedelta(days=4)).isoformat()
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    meetings = [
        ("Daily Standup","Team standup — share updates, blockers, plans",1,today,"09:30",20,"https://teams.microsoft.com/l/meet/standup","[2,3,4,5]","Scheduled","Teams"),
        ("Sprint Review — Q1 Sprint 3","Review completed sprint stories and demo to stakeholders",2,today,"15:00",60,"https://teams.microsoft.com/l/meet/sprint3","[2,3,5]","Scheduled","Teams"),
        ("1:1 with Manager","Weekly 1:1 sync — discuss goals, blockers, career path",1,today,"11:00",30,"https://teams.microsoft.com/l/meet/1on1-aarav","[2]","Scheduled","Teams"),
        ("Client Call — Accenture","Weekly project status call with Accenture client team",2,tomorrow,"14:00",60,"https://zoom.us/j/accenture-hcl","[2,3]","Scheduled","Zoom"),
        ("Design Review — Portal v3","Review new UI designs for HCL Portal v3 with stakeholders",3,tomorrow,"11:30",45,"https://teams.microsoft.com/l/meet/designrev","[3,4]","Scheduled","Teams"),
        ("All Hands — Q1 Review","Company-wide town hall — Q1 business review and roadmap",1,day5,"16:00",90,"https://teams.microsoft.com/l/meet/allhands","[2,3,4,5]","Scheduled","Teams"),
        ("Team Retrospective","Sprint retrospective — what went well, improvements",1,yesterday,"16:00",45,"https://teams.microsoft.com/l/meet/retro","[2,3,4,5]","Completed","Teams"),
    ]
    c.executemany("INSERT INTO meetings (title,description,organizer_id,date,time,duration_mins,meeting_link,attendees,status,platform) VALUES (?,?,?,?,?,?,?,?,?,?)", meetings)

    # Projects
    projects = [
        ("Project Phoenix","Enterprise digital transformation platform for Accenture client",2,"Active",65,"2025-04-30","[2,5]","React, Node.js, AWS, PostgreSQL","Accenture","Engineering"),
        ("HCL Portal v3","Internal employee portal redesign with new design system",3,"Active",40,"2025-06-15","[3,4]","Next.js, Figma, Tailwind CSS","Internal","Product"),
        ("DevOps CI/CD Pipeline","Automated deployment pipeline for all Engineering projects",5,"In Progress",80,"2025-02-28","[2,5]","Jenkins, Docker, Kubernetes, AWS","Internal","Engineering"),
        ("Design System v2","Component library and design tokens for all HCL products",4,"On Hold",20,"2025-07-31","[4,3]","Figma, Storybook, React","Internal","Design"),
        ("AI Chatbot Platform","AI-powered employee assist chatbot (this project!)",2,"Active",70,"2025-03-31","[2,3,4,5]","Python, Rasa, Flask, SQLite","Internal","Engineering"),
    ]
    c.executemany("INSERT INTO projects (name,description,manager_id,status,progress,deadline,team_members,tech_stack,client,department) VALUES (?,?,?,?,?,?,?,?,?,?)", projects)

    # Attendance — last 10 days for key employees
    statuses = ["Present","Present","Present","WFH","Present","Present","Half Day","Present","WFH","Present"]
    modes    = ["Office","Office","WFH","WFH","Office","Office","Office","WFH","WFH","Office"]
    check_ins  = ["09:15","09:02","09:45","09:30","09:10","09:22","10:05","09:18","09:40","09:08"]
    check_outs = ["18:30","18:45","18:15","18:00","19:00","18:20","14:30","18:35","18:10","18:55"]
    hours_w    = [9.25,9.71,8.5,8.5,9.83,9.0,4.41,9.28,8.5,9.78]

    for uid in [2,3,4,5]:
        for i in range(10):
            d = (date.today() - timedelta(days=9-i)).isoformat()
            s = statuses[i]; m = modes[i]
            ci = check_ins[i]; co = check_outs[i]
            hw = hours_w[i] if s != "Absent" else 0
            if s == "Absent": ci = None; co = None
            try:
                c.execute("INSERT INTO attendance (user_id,date,check_in,check_out,status,hours_worked,work_mode) VALUES (?,?,?,?,?,?,?)",(uid,d,ci,co,s,hw,m))
            except: pass

    c.executemany("INSERT INTO quiz_questions (policy_name,question,option_a,option_b,option_c,option_d,correct_answer) VALUES (?,?,?,?,?,?,?)",[
        ("Code of Conduct","What is the official notice period for resignation at HCL Tech?","15 days","30 days","60 days","90 days","B"),
        ("Code of Conduct","Which action violates HCL Acceptable Use Policy?","Using office WiFi","Sharing work on LinkedIn","Sharing confidential client data externally","Working remotely","C"),
        ("Code of Conduct","How many annual Earned Leaves are employees entitled to?","10","12","15","18","C"),
        ("Code of Conduct","What should you do FIRST if you suspect a data security breach?","Ignore if minor","Tell a colleague","Report to InfoSec team immediately","Delete affected files","C"),
        ("Code of Conduct","Standard probation period for new joiners at HCL Tech:","3 months","6 months","9 months","12 months","B"),
    ])
    conn.commit()

def grant_xp(conn, user_id, points, reason):
    c = conn.cursor()
    c.execute("UPDATE users SET xp_points=xp_points+? WHERE id=?",(points,user_id))
    c.execute("INSERT INTO xp_log (user_id,points,reason) VALUES (?,?,?)",(user_id,points,reason))
    c.execute("SELECT xp_points FROM users WHERE id=?",(user_id,))
    xp = c.fetchone()["xp_points"]
    badge = "Newcomer" if xp<100 else "Regular" if xp<400 else "Champion"
    c.execute("UPDATE users SET badge=? WHERE id=?",(badge,user_id))
    conn.commit()

def update_streak(conn, user_id):
    today = date.today().isoformat()
    c = conn.cursor()
    c.execute("SELECT last_login,streak_days FROM users WHERE id=?",(user_id,))
    row = c.fetchone()
    if row:
        last=row["last_login"]; streak=row["streak_days"] or 0
        yesterday=(date.today()-timedelta(days=1)).isoformat()
        new_streak=streak+1 if last==yesterday else (streak if last==today else 1)
        c.execute("UPDATE users SET last_login=?,streak_days=? WHERE id=?",(today,new_streak,user_id))
        conn.commit()
        if last!=today:
            grant_xp(conn,user_id,5,"Daily login")
            if new_streak>=3: grant_xp(conn,user_id,10,f"{new_streak}-day streak bonus")
