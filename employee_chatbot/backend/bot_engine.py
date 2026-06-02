"""
HCLTech ChatBot Engine v2
Added: meeting_schedule, project_status, attendance_status intents
"""
import re, random, json
from datetime import date, datetime, timedelta
from database import get_db, grant_xp

INTENT_PATTERNS = {
    "greet":             [r"\b(hi|hello|hey|good morning|good afternoon|good evening|namaste|howdy)\b"],
    "goodbye":           [r"\b(bye|goodbye|see you|cya|take care|logout|exit|signout)\b"],
    "thanks":            [r"\b(thanks|thank you|thx|ty|much appreciated|cheers|great)\b"],
    "leave_balance":     [r"\b(leave balance|how many leaves|remaining leaves|check leave|my leaves|leave left)\b"],
    "apply_leave":       [r"\b(apply leave|request leave|take leave|need leave|book leave|apply for leave|day off)\b"],
    "leave_history":     [r"\b(leave history|past leaves|previous leaves|leave record)\b"],
    "raise_ticket":      [r"\b(raise ticket|create ticket|it help|report issue|it problem|new ticket|submit ticket|technical issue)\b"],
    "ticket_status":     [r"\b(ticket status|my ticket|check ticket|TK-\d+|open tickets)\b"],
    "faq":               [r"\b(policy|policies|notice period|working hours|work hours|office hours|wfh|work from home|holiday|holidays|insurance|health cover|benefits|probation|sick leave|casual leave|earned leave|how many leaves|how many days leave|maternity|paternity|salary|payslip|pay slip|increment|appraisal hike|dress code|travel policy|referral|code of conduct|grievance|overtime|comp off|compensatory)\b"],
    "job_query":         [r"\b(my role|my job|my responsibilities|career|career growth|career path|career at hcl|grow at hcl|promotion|skills|training|certification|certif|hcl learn|upskill|learning courses|internal job|job posting|transfer|department change|team change|mentor|buddy|performance review|kra|kpi|goal setting|appraisal cycle|appraisal process|self appraisal|self assessment|how to grow|how many casual leaves)\b"],
    "announcements":     [r"\b(announcement|news|update|what.s new|notice|latest|circular)\b"],
    "onboarding":        [r"\b(onboard|new joiner|getting started|first day|orientation|new employee)\b"],
    "feedback":          [r"\b(anonymous feedback|feedback|suggestion|complaint|culture|management issue)\b"],
    "quiz":              [r"\b(quiz|policy quiz|knowledge test|assessment|test my)\b"],
    "morning_briefing":  [r"\b(briefing|morning brief|daily update|today.s update|my day|daily digest)\b"],
    "xp_points":         [r"\b(my xp|points|badge|streak|level|leaderboard|gamification|rank)\b"],
    "help":              [r"\b(help|what can you do|commands|features|options|menu)\b"],
    "chitchat":          [r"\b(what is hcl|about hcl|who are you|are you a bot|are you human|your name)\b"],
    # ── MEETINGS  (create must come BEFORE schedule so it matches first) ──
    "create_meeting":    [r"\b(schedule a meeting|create a meeting|book a (meeting|call)|new meeting|set up a (meeting|call)|arrange a meeting|organise a meeting|organize a meeting|add meeting|plan a .* meeting|create meeting|schedule meeting)\b"],
    "meeting_schedule":  [r"\b(my meetings|today.s meeting|upcoming|show meetings|view meetings|calendar|standup|sync|call today|join meeting|meeting list|all meetings|meetings)\b"],
    "project_status":    [r"\b(project|projects|my project|project status|project update|what project|current project|project progress|sprint)\b"],
    "attendance_status": [r"\b(attendance|check in|check out|checkin|checkout|mark attendance|my attendance|attendance report|hours worked|present|absent|wfh status|work from home today)\b"],
}

def detect_intent(text):
    t = text.lower().strip()
    for intent, patterns in INTENT_PATTERNS.items():
        for p in patterns:
            if re.search(p, t):
                return intent
    return "fallback"

def handle_intent(intent, user_id, user_data, extra=None):
    extra = extra or {}
    handlers = {
        "greet": _greet, "goodbye": _goodbye, "thanks": _thanks,
        "leave_balance": _leave_balance, "apply_leave": _apply_leave_prompt,
        "leave_history": _leave_history, "raise_ticket": _raise_ticket_prompt,
        "ticket_status": _ticket_status, "faq": _faq, "job_query": _job_query,
        "announcements": _announcements, "onboarding": _onboarding,
        "feedback": _feedback_prompt, "quiz": _quiz_start,
        "morning_briefing": _briefing, "xp_points": _xp_status,
        "help": _help, "chitchat": _chitchat,
        "meeting_schedule": _meeting_schedule,
        "create_meeting":   _create_meeting_form,
        "project_status": _project_status,
        "attendance_status": _attendance_status,
        "fallback": _fallback,
    }
    return handlers.get(intent, _fallback)(user_id, user_data, extra)

# ── existing handlers (condensed) ──

def _greet(uid, u, ex):
    h = datetime.now().hour
    tod = "Good morning" if h<12 else "Good afternoon" if h<17 else "Good evening"
    name = u.get("full_name","").split()[0]
    return {"text": f"{tod}, **{name}!** 👋 Welcome back to HCLTech Assist. How can I help you today?",
            "type":"text","quick_replies":["📋 Leave Balance","🎫 Raise Ticket","📅 My Meetings","🚀 Projects","📢 Announcements","❓ Help"]}

def _goodbye(uid, u, ex):
    return {"text":f"Goodbye! 👋 Have a great day, **{u.get('full_name','').split()[0]}**!","type":"text","quick_replies":[]}

def _thanks(uid, u, ex):
    return {"text":"You're very welcome! 😊 Anything else I can help with?","type":"text","quick_replies":["📋 Leave Balance","📅 My Meetings","🚀 Projects"]}

def _leave_balance(uid, u, ex):
    conn = get_db(); c = conn.cursor()
    c.execute("SELECT leave_balance FROM users WHERE id=?",(uid,))
    bal = c.fetchone()["leave_balance"]
    c.execute("SELECT COUNT(*) as n FROM leave_requests WHERE user_id=? AND status='Pending'",(uid,))
    pending = c.fetchone()["n"]; conn.close()
    return {"text":f"Here's your leave summary, **{u.get('full_name','').split()[0]}**:",
            "type":"card","data":{"title":"Leave Balance","items":[
                {"label":"Available Balance","value":f"{bal} days","color":"green"},
                {"label":"Pending Requests","value":str(pending),"color":"orange"},
                {"label":"Leave Year","value":"Jan–Dec 2025","color":"blue"}]},
            "quick_replies":["📝 Apply Leave","📜 Leave History"]}

def _apply_leave_prompt(uid, u, ex):
    return {"text":"Sure! Let me help you apply for leave. Please fill in the form below 📝","type":"form","data":{"form_type":"apply_leave"},"quick_replies":[]}

def _leave_history(uid, u, ex):
    conn = get_db(); c = conn.cursor()
    c.execute("SELECT leave_type,start_date,end_date,days,status FROM leave_requests WHERE user_id=? ORDER BY applied_at DESC LIMIT 5",(uid,))
    rows = [dict(r) for r in c.fetchall()]; conn.close()
    if not rows: return {"text":"No leave records yet. Apply for your first leave! 🌴","type":"text","quick_replies":["📝 Apply Leave"]}
    return {"text":"Here are your last 5 leave requests:","type":"table",
            "data":{"headers":["Type","Start","End","Days","Status"],
                    "rows":[[r["leave_type"],r["start_date"],r["end_date"],str(r["days"]),r["status"]] for r in rows]},
            "quick_replies":["📝 Apply Leave","📋 Leave Balance"]}

def _raise_ticket_prompt(uid, u, ex):
    return {"text":"I'll help you raise an IT support ticket 🎫 Please fill in the details:","type":"form","data":{"form_type":"raise_ticket"},"quick_replies":[]}

def _ticket_status(uid, u, ex):
    conn = get_db(); c = conn.cursor()
    c.execute("SELECT ticket_id,title,priority,status FROM it_tickets WHERE user_id=? ORDER BY created_at DESC LIMIT 5",(uid,))
    rows = [dict(r) for r in c.fetchall()]; conn.close()
    if not rows: return {"text":"No IT tickets yet. Raise one if you have an issue!","type":"text","quick_replies":["🎫 Raise Ticket"]}
    return {"text":"Here are your recent IT tickets:","type":"table",
            "data":{"headers":["Ticket ID","Title","Priority","Status"],
                    "rows":[[r["ticket_id"],r["title"][:30]+"...",r["priority"],r["status"]] for r in rows]},
            "quick_replies":["🎫 Raise New Ticket"]}

def _faq(uid, u, ex):
    t = ex.get("original_text", "").lower()
    KB = [
        ("earned leave",       ["earned leave","el ","annual leave"],
         "🌴 **Earned Leave (EL)**\n\n• **15 EL** per calendar year\n• Accrued at **1.25 days/month**\n• Can accumulate up to 45 days\n• Min 3 days at a stretch, max 30 days\n• Apply at least 7 days in advance\n• Encashable at separation"),
        ("casual leave",       ["casual leave","cl ","casual"],
         "🏖️ **Casual Leave (CL)**\n\n• **12 CL** per calendar year\n• Maximum **3 CL at a stretch**\n• Cannot be carried forward\n• Apply at least **24 hours** in advance"),
        ("sick leave",         ["sick leave","sl ","sick","medical leave"],
         "🏥 **Sick Leave (SL)**\n\n• **10 SL** per calendar year\n• Medical certificate for >3 consecutive days\n• Report to manager + HR portal on Day 1\n• Cannot be combined with EL"),
        ("maternity",          ["maternity"],
         "🤱 **Maternity Leave**\n\n• **26 weeks** for first 2 children; 12 weeks from 3rd child\n• 100% paid leave\n• As per Maternity Benefit (Amendment) Act 2017\n• Includes 6 weeks before expected delivery"),
        ("paternity",          ["paternity"],
         "👶 **Paternity Leave**\n\n• **5 working days** for birth/adoption\n• Must be availed within 30 days of birth\n• Apply via HR portal with birth certificate"),
        ("comp off",           ["comp off","compensatory"],
         "📅 **Compensatory Off**\n\n• Earned for working on weekends or holidays\n• Must be availed within **30 days**\n• Requires prior manager approval\n• Log via HR portal under Comp Off Request"),
        ("leave without pay",  ["leave without pay","lwp","lop","loss of pay"],
         "⚠️ **Leave Without Pay (LWP)**\n\n• Applied when all balances are exhausted\n• Salary deducted proportionally\n• Requires prior manager + HR approval\n• >10 consecutive LWP days triggers HR review"),
        ("working hours",      ["working hours","work hours","office hours","timing","shift","how many hours","what time"],
         "🕐 **Working Hours**\n\n• **9 hours/day** including 1-hr lunch break\n• **5 days a week** (Mon–Fri)\n• Core hours: **10:00 AM – 5:00 PM IST**\n• Flexible start: 8:00 AM – 11:00 AM (manager approval)\n• Total: **45 hours/week**"),
        ("wfh",                ["wfh","work from home","remote work","hybrid","work remotely"],
         "🏠 **WFH / Hybrid Policy**\n\n• Hybrid model: max **3 WFH days/week**\n• Requires **manager prior approval**\n• Must be on MS Teams during core hours\n• Respond within **30 minutes** to messages\n• Some client roles require 5 days in office"),
        ("overtime",           ["overtime","extra hours","work late","weekend work"],
         "⏰ **Overtime**\n\n• No overtime pay for salaried staff\n• Extra work on weekends/holidays earns **Comp Off**\n• Comp Off claimable within 30 days\n• Always get manager approval in advance"),
        ("dress code",         ["dress code","attire","what to wear","formal","smart casual"],
         "👔 **Dress Code**\n\n• Regular days: **Business Casual**\n• Client meetings / Town Halls: **Formal**\n• Avoid: torn jeans, sleeveless tops\n• Casual Fridays allowed (no client visits)\n• WFH: Professional look for video calls"),
        ("salary",             ["salary","salary date","pay date","when is salary","salary credit","ctc","in hand","pay day"],
         "💰 **Salary & Payroll**\n\n• Credited on the **last working day** of each month\n• Payslip available on **HCL HR portal** by the 5th\n• TDS deducted per income tax slab\n• **Form 16** issued by June 15th annually\n• Salary revisions effective **April 1st** each year"),
        ("payslip",            ["payslip","pay slip","salary slip"],
         "📄 **Payslip**\n\nLogin to **HCL HR Self-Service Portal → Payroll → Payslip**\nAvailable by the **5th of every month** — download as PDF for visa/loan applications"),
        ("increment",          ["increment","hike","salary hike","raise","pay raise"],
         "📈 **Salary Increment**\n\n• Annual increment effective **April 1st**\n• Range: **0% – 25%** based on performance rating\n• Ratings: A (Outstanding) → D (Needs Improvement)\n• Increment communicated by **March end**"),
        ("benefits",           ["benefits","perks","employee benefits","what benefits","facilities"],
         "🎁 **Employee Benefits**\n\n• 🏥 Health Insurance: ₹5 Lakhs\n• 💼 Provident Fund: 12% matched\n• 🍽️ Meal Vouchers: ₹2,200/month\n• 📚 HCL Learn: 1,00,000+ free courses\n• 🎖️ Gratuity: Eligible after 5 years\n• 💻 Laptop: Provided on Day 1"),
        ("insurance",          ["insurance","health insurance","mediclaim","medical cover","hospitalization"],
         "🏥 **Health Insurance**\n\n• Sum Insured: **₹5,00,000/year**\n• Covered: Employee + Spouse + 2 Children\n• Pre-existing conditions: covered from **Day 1**\n• Maternity: up to ₹75,000\n• Parents can be added at subsidized premium\n• Claims via InsureMyHealth portal"),
        ("pf",                 ["pf","provident fund","epf","retirement fund"],
         "💼 **Provident Fund (PF)**\n\n• **12% of Basic salary** deducted + matched by HCL\n• Check balance: EPFO portal / UMANG app (use your UAN)\n• Tax-free after 5 years of continuous service\n• Withdrawal allowed 2 months after resignation"),
        ("gratuity",           ["gratuity"],
         "🎖️ **Gratuity**\n\n• Eligible after **5 years** of continuous service\n• Formula: (Last Basic × 15 × Years) / 26\n• Tax-free up to ₹20 Lakhs"),
        ("notice period",      ["notice period","notice","resignation notice","resign"],
         "📋 **Notice Period**\n\n• **Band A** (0–3 yrs): 30 days\n• **Band B** (3–7 yrs): 45 days\n• **Band C** (7+ yrs): 60 days\n• Notice buy-out allowed\n• Cannot take leave during notice period"),
        ("probation",          ["probation","confirmation","on probation"],
         "📝 **Probation Period**\n\n• Duration: **6 months** from joining\n• No EL accrual (CL available)\n• May be extended by 3 months for performance concerns\n• Confirmation letter issued on successful completion"),
        ("holiday",            ["holiday","public holiday","holiday list","holiday calendar","holidays"],
         "🗓️ **Holidays 2025**\n\n• **13 Public Holidays** declared\n• Key: Jan 26, Aug 15, Oct 2, Diwali, Christmas\n• Full list on **HCL HR Portal → Policies → Holiday Calendar**\n• Regional offices may have additional local holidays"),
        ("code of conduct",    ["code of conduct","conduct","ethics","integrity","harassment","whistleblower"],
         "⚖️ **Code of Conduct**\n\n• Zero tolerance for harassment / discrimination\n• No sharing of confidential data externally\n• Annual InfoSec & Ethics training mandatory\n• Report violations: ethics@hcltech.com (anonymous)\n• Violations → Disciplinary action up to termination"),
        ("grievance",          ["grievance","complaint","raise complaint","escalate","ombudsperson","speak up"],
         "📣 **Grievance Process**\n\n1. Discuss with your manager\n2. Escalate to HR Business Partner (HRBP)\n3. Raise formal grievance on **HCL Connect** portal\n4. Anonymous: ethics@hcltech.com\n\nAll grievances resolved within **21 working days**"),
        ("travel",             ["travel policy","business travel","travel allowance","travel claim"],
         "✈️ **Travel Policy**\n\n• All travel requires prior manager + Finance approval\n• Book via **HCL Travel portal** (SBT Online)\n• Economy for domestic; Business for flights >6 hrs (Band C+)\n• Submit bills on **iExpense** within 15 days of travel"),
        ("referral",           ["referral","employee referral","refer a friend","referral bonus"],
         "🤝 **Employee Referral Program**\n\n• Bonus: ₹30,000–₹80,000 (role-dependent)\n• Paid in 2 tranches: 50% at joining + 50% after 6 months\n• Refer via **HCL Connect → Referral → Refer Now**\n• Not applicable for direct relatives or consultants"),
    ]
    for topic, keywords, answer in KB:
        if any(kw in t for kw in keywords):
            return {"text": answer + "\n\n*Source: HCLTech HR Policy Guide 2025 · For full details visit HCL HR Portal*",
                    "type": "text",
                    "quick_replies": ["🌴 Leave Policy", "🕐 Work Hours", "💰 Salary", "🎁 Benefits", "📋 Notice Period"]}
    return {"text": "I can answer HR policy questions! Here are the topics I cover:", "type": "faq_menu",
            "data": {"categories": [
                {"icon": "🌴", "title": "Leave Policy",     "topics": ["Earned Leave", "Casual Leave", "Sick Leave", "Maternity/Paternity", "Comp Off"]},
                {"icon": "🕐", "title": "Work & Hours",     "topics": ["Working Hours", "WFH Policy", "Overtime", "Dress Code"]},
                {"icon": "💰", "title": "Pay & Benefits",   "topics": ["Salary Date", "Increment", "Health Insurance", "PF & Gratuity"]},
                {"icon": "📋", "title": "Company Policies", "topics": ["Notice Period", "Probation", "Code of Conduct", "Grievance"]},
                {"icon": "🌏", "title": "Other",            "topics": ["Holiday Calendar", "Travel Policy", "Referral Program"]},
            ]},
            "quick_replies": ["🌴 Leave Policy", "🕐 Work Hours", "💰 Salary", "🏥 Insurance", "📋 Notice Period"]}


def _job_query(uid, u, ex):
    t = ex.get("original_text", "").lower()
    name = u.get("full_name", "").split()[0]
    conn = get_db(); c = conn.cursor()
    c.execute("SELECT department, designation FROM users WHERE id=?", (uid,))
    row = dict(c.fetchone()); conn.close()
    dept = row.get("department", "Engineering"); desig = row.get("designation", "Software Engineer")
    JOB_KB = [
        (["career","career path","career growth","grow at hcl","promotion","career ladder","career track"],
         f"📈 **Career Growth at HCLTech**\n\nAs a **{desig}** in {dept}:\n\n"
         f"• **IC track**: SE → SSE → Lead → Principal → Architect\n"
         f"• **Management track**: SE → SSE → Team Lead → Manager → Director\n\n"
         f"**Promotion criteria:**\n• Rating A or B for **2 consecutive years**\n"
         f"• Required certifications for next band\n• Manager nomination + HRBP review\n• Announced in **April** each year"),
        (["training","certification","hcl learn","upskill","learning","courses","skill"],
         "📚 **Learning & Development**\n\n"
         "• **HCL Learn**: 1,00,000+ free courses (Coursera, Udemy, LinkedIn Learning)\n"
         "• **Certification reimbursement**: Up to ₹25,000/year for approved certs (AWS, Azure, PMP)\n"
         "• **Mandatory trainings**: InfoSec, POSH, Ethics (annual)\n"
         "• **Hackathons**: TechBee Challenge, HCL HACK\n"
         "• **Mentorship**: Request via HCL Connect → Mentorship"),
        (["my role","my job","my responsibility","job description","what do i do"],
         f"💼 **Your Role**\n\n• **Designation**: {desig}\n• **Department**: {dept}\n\n"
         f"Typical responsibilities for a {desig}:\n"
         f"• Deliver quality work per project KRAs/KPIs\n"
         f"• Participate in sprint standups, reviews, retrospectives\n"
         f"• Complete mandatory compliance trainings\n\n"
         f"For your detailed JD: **HCL Connect → My Profile → Job Description**"),
        (["performance review","appraisal","kra","kpi","goal","self appraisal","self assessment","review cycle"],
         "🎯 **Performance Review Cycle**\n\n"
         "• **Review period**: January–March\n"
         "• **Self-appraisal deadline**: January 20th\n"
         "• **Manager assessment**: Jan 21 – Feb 15\n"
         "• **Ratings**: A (Outstanding) / B (Exceeds) / C (Meets) / D (Needs Improvement)\n"
         "• **KRA setting**: Every April with your manager\n"
         "• Tip: Document your achievements throughout the year!"),
        (["internal job","job posting","transfer","change team","change department","ijp","move to another"],
         "🔄 **Internal Job Postings (IJP)**\n\n"
         "• Eligibility: Minimum **18 months** in current role\n"
         "• Apply: **HCL Jobs → Internal Openings**\n"
         "• Inform your current manager before applying\n"
         "• Transfer timeline: 30–60 days after selection\n"
         "• Ensure proper handover from current project"),
        (["mentor","buddy","buddy program","new joiner buddy","mentorship"],
         "🤝 **Buddy & Mentorship**\n\n"
         "• Every new joiner gets a **buddy for first 90 days**\n"
         "• **Formal mentorship**: HCL Connect → Mentorship → Find a Mentor\n"
         "• Sessions: Monthly 1-hour meetings\n"
         "• Mentors are senior employees across all departments"),
    ]
    for keywords, answer in JOB_KB:
        if any(kw in t for kw in keywords):
            return {"text": answer, "type": "text",
                    "quick_replies": ["📈 Career Growth", "📚 Training & Learning", "🎯 Performance Review", "🔄 Internal Jobs"]}
    return {"text": f"💼 **Career & Job Info for {name}** — what would you like to know?", "type": "help_card",
            "data": {"categories": [
                {"icon": "📈", "title": "Career Growth",   "items": ["Career tracks & ladder", "Promotion process", "Band progression"]},
                {"icon": "📚", "title": "Learning",         "items": ["HCL Learn platform", "Certification reimbursement", "Mandatory trainings"]},
                {"icon": "🎯", "title": "Performance",      "items": ["KRA/KPI setting", "Appraisal cycle", "Self-assessment tips"]},
                {"icon": "🔄", "title": "Internal Moves",   "items": ["Internal job postings", "Team transfers", "Mentorship program"]},
            ]}, "quick_replies": ["📈 Career Growth", "📚 Training", "🎯 Appraisal Process", "🔄 Internal Jobs"]}

def _announcements(uid, u, ex):
    conn = get_db(); c = conn.cursor()
    c.execute("SELECT title,content,priority FROM announcements WHERE is_active=1 ORDER BY created_at DESC LIMIT 4")
    rows = [dict(r) for r in c.fetchall()]; conn.close()
    if not rows: return {"text":"No active announcements right now.","type":"text","quick_replies":[]}
    return {"text":"📢 **Latest HCLTech Announcements:**","type":"announcements",
            "data":{"announcements":rows},"quick_replies":["📋 Leave Balance","🎫 Raise Ticket"]}

def _onboarding(uid, u, ex):
    steps = [
        {"step":1,"title":"Complete your profile","desc":"Update photo, emergency contact, bank details on HR portal.","done":True},
        {"step":2,"title":"IT Asset Setup","desc":"Collect laptop, access card, set up corporate email.","done":True},
        {"step":3,"title":"Security & Compliance Training","desc":"Complete mandatory InfoSec training on HCL Learn platform.","done":False},
        {"step":4,"title":"Meet your team","desc":"Schedule 30-min 1:1s with your manager and key team members.","done":False},
        {"step":5,"title":"Code of Conduct Quiz","desc":"Pass the policy knowledge assessment via this bot.","done":False},
        {"step":6,"title":"Project Onboarding","desc":"Get access to repos, Jira, and attend the project kickoff.","done":False},
    ]
    return {"text":f"Welcome to HCLTech, **{u.get('full_name','').split()[0]}**! 🎉 Here's your onboarding checklist:",
            "type":"onboarding","data":{"steps":steps},"quick_replies":["📝 Take Policy Quiz","❓ Help"]}

def _feedback_prompt(uid, u, ex):
    return {"text":"Your voice matters 💙 Submit anonymous feedback — **your identity will NOT be recorded.**",
            "type":"form","data":{"form_type":"anonymous_feedback"},"quick_replies":[]}

def _quiz_start(uid, u, ex):
    conn = get_db(); c = conn.cursor()
    c.execute("SELECT * FROM quiz_questions WHERE policy_name='Code of Conduct' ORDER BY RANDOM() LIMIT 5")
    questions = [dict(r) for r in c.fetchall()]; conn.close()
    if not questions: return {"text":"No quiz available right now.","type":"text","quick_replies":[]}
    return {"text":"📚 **Code of Conduct Quiz** — 5 questions. Type A, B, C, or D to answer.\n\nReady? Here's your first question:",
            "type":"quiz","data":{"questions":questions,"current":0,"score":0},"quick_replies":["A","B","C","D"]}

def _briefing(uid, u, ex):
    conn = get_db(); c = conn.cursor()
    c.execute("SELECT leave_balance,xp_points,streak_days,badge FROM users WHERE id=?",(uid,))
    usr = dict(c.fetchone())
    c.execute("SELECT COUNT(*) as n FROM it_tickets WHERE user_id=? AND status!='Resolved'",(uid,))
    open_t = c.fetchone()["n"]
    c.execute("SELECT COUNT(*) as n FROM leave_requests WHERE user_id=? AND status='Pending'",(uid,))
    pend_l = c.fetchone()["n"]
    today = date.today().isoformat()
    c.execute("SELECT title,time FROM meetings WHERE date=? AND attendees LIKE ? AND status='Scheduled' ORDER BY time",(today, f'%{uid}%'))
    meetings = [dict(r) for r in c.fetchall()]
    c.execute("SELECT title FROM announcements WHERE is_active=1 ORDER BY created_at DESC LIMIT 2")
    ann = [r["title"] for r in c.fetchall()]
    c.execute("SELECT check_in,status FROM attendance WHERE user_id=? AND date=?",(uid,today))
    att = c.fetchone()
    conn.close()
    quotes = ['"The secret of getting ahead is getting started." — Mark Twain',
              '"Success is not final; failure is not fatal." — Winston Churchill',
              '"Dream big and dare to fail." — Norman Vaughan',
              '"The only way to do great work is to love what you do." — Steve Jobs',
              '"It always seems impossible until it\'s done." — Nelson Mandela']
    try:
        import requests as req
        r = req.get("https://api.quotable.io/random?maxLength=80",timeout=2)
        q = r.json(); quote = f'"{q["content"]}" — {q["author"]}'
    except: quote = random.choice(quotes)
    return {"text":f"☀️ **Good morning, {u.get('full_name','').split()[0]}!** Here's your daily briefing:",
            "type":"briefing","data":{
                "leave_balance":usr["leave_balance"],"open_tickets":open_t,"pending_leaves":pend_l,
                "xp_points":usr["xp_points"],"streak_days":usr["streak_days"],"badge":usr["badge"],
                "meetings_today":meetings,"announcements":ann,"attendance":dict(att) if att else None,
                "quote":quote},"quick_replies":["📋 Leave Balance","📅 My Meetings","🎫 My Tickets"]}

def _xp_status(uid, u, ex):
    conn = get_db(); c = conn.cursor()
    c.execute("SELECT xp_points,streak_days,badge FROM users WHERE id=?",(uid,))
    row = dict(c.fetchone())
    c.execute("SELECT full_name,xp_points,badge FROM users WHERE role='employee' ORDER BY xp_points DESC LIMIT 5")
    lb = [dict(r) for r in c.fetchall()]; conn.close()
    xp = row["xp_points"]
    next_xp = 100 if xp<100 else 400 if xp<400 else 1000
    next_badge = "Regular" if xp<100 else "Champion" if xp<400 else "Legend"
    return {"text":"🎮 **Your Gamification Status:**","type":"xp_card",
            "data":{"xp":xp,"streak":row["streak_days"],"badge":row["badge"],
                    "next_badge":next_badge,"next_xp":next_xp,"leaderboard":lb},
            "quick_replies":["📝 Take Quiz","📋 Leave Balance"]}

def _help(uid, u, ex):
    return {"text":"Here's everything I can help you with 🤖","type":"help_card",
            "data":{"categories":[
                {"icon":"🌴","title":"Leave Management","items":["Check leave balance","Apply for leave","View leave history"]},
                {"icon":"🎫","title":"IT HelpDesk","items":["Raise IT ticket","Check ticket status"]},
                {"icon":"📅","title":"Meeting Schedule","items":["View today's meetings","Upcoming meetings","Schedule new meeting"]},
                {"icon":"🚀","title":"Project Status","items":["My active projects","Project progress","Sprint status"]},
                {"icon":"🕐","title":"Attendance","items":["Check attendance status","Monthly report","Check-in / Check-out"]},
                {"icon":"📖","title":"HR Policies & FAQ","items":["Notice period","WFH policy","Leave types","Insurance"]},
                {"icon":"📢","title":"Announcements","items":["Latest company news","HR circulars","Events"]},
                {"icon":"🎮","title":"Gamification","items":["XP points & badges","Daily streak","Leaderboard"]},
                {"icon":"💬","title":"Anonymous Feedback","items":["Submit feedback","AI-categorized & anonymous"]},
                {"icon":"☀️","title":"Daily Briefing","items":["Morning digest","Your day at a glance"]},
            ]},"quick_replies":["📅 My Meetings","🚀 Projects","⏱ Attendance","📋 Leave Balance"]}

def _chitchat(uid, u, ex):
    t = ex.get("original_text","").lower()
    if "hcl" in t:
        return {"text":"**HCLTech** is a global IT services company headquartered in Noida, India 🌐. With 220,000+ employees across 60 countries, we deliver digital transformation, cloud, AI, and engineering solutions. One of India's most valuable tech companies! 💙","type":"text","quick_replies":["❓ Help","📢 Announcements"]}
    return {"text":"I'm **HCLTech Assist** 🤖 — your intelligent HR and IT support companion. Ask me anything! 😊","type":"text","quick_replies":["❓ What can you do?"]}

# ── NEW HANDLERS ──

def _create_meeting_form(uid, u, ex):
    return {
        "text": "Sure! Let's schedule a new meeting 📅 Fill in the details below and I'll add it to the calendar.",
        "type": "form",
        "data": {"form_type": "schedule_meeting"},
        "quick_replies": []
    }

def _meeting_schedule(uid, u, ex):
    conn = get_db(); c = conn.cursor()
    today = date.today().isoformat()
    tomorrow = (date.today()+timedelta(days=1)).isoformat()
    # Today's meetings where user is attendee or organizer
    c.execute("""SELECT m.id,m.title,m.time,m.duration_mins,m.platform,m.meeting_link,m.status,
                        u.full_name as organizer
                 FROM meetings m JOIN users u ON m.organizer_id=u.id
                 WHERE m.date=? AND (m.attendees LIKE ? OR m.organizer_id=?)
                 AND m.status='Scheduled' ORDER BY m.time""",(today,f'%{uid}%',uid))
    today_meetings = [dict(r) for r in c.fetchall()]
    # Upcoming (next 7 days)
    end = (date.today()+timedelta(days=7)).isoformat()
    c.execute("""SELECT m.id,m.title,m.date,m.time,m.duration_mins,m.platform,m.meeting_link,
                        u.full_name as organizer
                 FROM meetings m JOIN users u ON m.organizer_id=u.id
                 WHERE m.date>? AND m.date<=? AND (m.attendees LIKE ? OR m.organizer_id=?)
                 AND m.status='Scheduled' ORDER BY m.date,m.time LIMIT 5""",(today,end,f'%{uid}%',uid))
    upcoming = [dict(r) for r in c.fetchall()]; conn.close()
    name = u.get("full_name","").split()[0]
    if not today_meetings and not upcoming:
        return {"text":f"📅 You have **no meetings scheduled** for today or the upcoming week, **{name}**. Want to schedule one? 🎯",
                "type":"text","quick_replies":["📅 Schedule New Meeting","🚀 My Projects","❓ Help"]}
    return {"text":f"📅 **Your Meeting Schedule, {name}:**",
            "type":"meeting_card","data":{"today":today_meetings,"upcoming":upcoming,"today_date":today},
            "quick_replies":["📅 Schedule New Meeting","🚀 My Projects","📋 Leave Balance"]}

def _project_status(uid, u, ex):
    conn = get_db(); c = conn.cursor()
    c.execute("""SELECT p.id,p.name,p.description,p.status,p.progress,p.deadline,
                        p.tech_stack,p.client,p.department,
                        u.full_name as manager_name
                 FROM projects p JOIN users u ON p.manager_id=u.id
                 WHERE p.team_members LIKE ? OR p.manager_id=?
                 ORDER BY p.status,p.progress DESC""",(f'%{uid}%',uid))
    projects = [dict(r) for r in c.fetchall()]; conn.close()
    name = u.get("full_name","").split()[0]
    if not projects:
        return {"text":f"You are not assigned to any projects currently, **{name}**. Contact your manager for project assignment.",
                "type":"text","quick_replies":["📅 My Meetings","❓ Help"]}
    return {"text":f"🚀 **Your Active Projects, {name}:**",
            "type":"project_card","data":{"projects":projects},
            "quick_replies":["📅 My Meetings","🕐 Attendance","📋 Leave Balance"]}

def _attendance_status(uid, u, ex):
    conn = get_db(); c = conn.cursor()
    today = date.today().isoformat()
    # Today
    c.execute("SELECT check_in,check_out,status,hours_worked,work_mode FROM attendance WHERE user_id=? AND date=?",(uid,today))
    today_att = c.fetchone()
    today_att = dict(today_att) if today_att else None
    # Last 10 days
    start = (date.today()-timedelta(days=9)).isoformat()
    c.execute("SELECT date,check_in,check_out,status,hours_worked,work_mode FROM attendance WHERE user_id=? AND date>=? ORDER BY date DESC",(uid,start))
    history = [dict(r) for r in c.fetchall()]
    # Monthly summary
    month_start = date.today().replace(day=1).isoformat()
    c.execute("SELECT status,COUNT(*) as cnt FROM attendance WHERE user_id=? AND date>=? GROUP BY status",(uid,month_start))
    summary = {r["status"]:r["cnt"] for r in c.fetchall()}
    c.execute("SELECT ROUND(SUM(hours_worked),1) as total FROM attendance WHERE user_id=? AND date>=?",(uid,month_start))
    total_hours = c.fetchone()["total"] or 0
    conn.close()
    name = u.get("full_name","").split()[0]
    return {"text":f"🕐 **Attendance Status for {name}:**",
            "type":"attendance_card","data":{
                "today":today_att,"today_date":today,
                "history":history,"summary":summary,"total_hours":total_hours},
            "quick_replies":["✅ Check In","🚪 Check Out","🚀 My Projects","📅 My Meetings"]}

def _fallback(uid, u, ex):
    return {"text":"I didn't quite catch that 🤔 Here's what I can help with:",
            "type":"help_card","data":{"categories":[
                {"icon":"🌴","title":"Leave","items":["Leave balance","Apply leave"]},
                {"icon":"🎫","title":"IT Support","items":["Raise ticket","Ticket status"]},
                {"icon":"📅","title":"Meetings","items":["Today's meetings","Upcoming meetings"]},
                {"icon":"🚀","title":"Projects","items":["My projects","Project status"]},
                {"icon":"🕐","title":"Attendance","items":["Check attendance","Check-in/out"]},
            ]},"quick_replies":["📋 Leave Balance","📅 My Meetings","🚀 Projects","🕐 Attendance","❓ Help"]}
