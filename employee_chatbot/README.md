# 🤖 HCLTech Employee ChatBot
### AI-Powered HR & IT Support Assist Portal

[![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.0-black?logo=flask)](https://flask.palletsprojects.com)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.32-red?logo=streamlit)](https://streamlit.io)
[![Rasa](https://img.shields.io/badge/Rasa-3.6-purple?logo=rasa)](https://rasa.com)

> An enterprise-grade AI chatbot built for HCLTech employees — handling leave management, IT support, HR policies, onboarding, and more through a beautiful conversational interface.

---

## 🌟 Features

| Feature | Description |
|---|---|
| 🌴 **Leave Management** | Apply, check balance, view history — all via chat |
| 🎫 **IT HelpDesk** | Raise tickets, check status, auto-priority assignment |
| 📖 **FAQ / RAG Engine** | Answers from HR policy documents via semantic search |
| 📢 **Announcements** | HR pushes company news; employees see it via bot |
| 🎓 **Smart Onboarding** | Step-by-step new joiner checklist + policy quiz |
| ☀️ **Daily Briefing** | Personalized morning digest on first login |
| 😊 **Mood-Adaptive Responses** | Bot tone shifts based on VADER sentiment analysis |
| 🎮 **Gamification** | XP points, badges, daily streaks, leaderboard |
| 💬 **Anonymous Feedback** | AI-categorized, identity-free feedback vault |
| 🛠 **Admin Dashboard** | Charts, leave approvals, ticket management |

---

## 🏗 Architecture

```
employee_chatbot/
├── backend/
│   ├── app.py               ← Flask REST API (all routes)
│   ├── database.py          ← SQLite schema + seeded data
│   ├── bot_engine.py        ← Intent routing & response builder
│   └── sentiment_analyzer.py← VADER sentiment scoring
├── rasa_bot/
│   ├── data/nlu.yml         ← NLU training data (20+ intents)
│   ├── data/stories.yml     ← Dialogue stories
│   ├── data/rules.yml       ← Rules
│   ├── domain.yml           ← Rasa domain config
│   ├── config.yml           ← NLP pipeline (DIET classifier)
│   └── actions/actions.py   ← Custom Rasa actions
├── frontend/
│   └── app.py               ← Streamlit chat UI (HCLTech branded)
├── policies/
│   └── hr_policy.txt        ← HR policy document for RAG
├── run.sh                   ← One-command startup script
└── requirements.txt
```

---

## 🚀 Quick Start

### Step 1 — Clone & Install
```bash
git clone <your-repo-url>
cd employee_chatbot
pip install -r requirements.txt
```

### Step 2 — Setup & Run
```bash
# Setup database and run everything
bash run.sh setup
bash run.sh all
```

### Step 3 — Open
- **Chat UI:** http://localhost:8501
- **Flask API:** http://localhost:5000

---

## 🔑 Demo Credentials

| Role | Username | Password |
|---|---|---|
| 👤 Employee | `aarav.sharma` | `pass123` |
| 👤 Employee | `priya.patel` | `pass123` |
| 🌱 New Joiner | `demo` | `demo` |
| 🔑 HR Admin | `admin` | `admin123` |

---

## 💬 Try These Commands

```
"check my leave balance"        → Shows leave days remaining
"apply casual leave"            → Opens leave application form
"I need to raise an IT ticket"  → Opens ticket form
"show announcements"            → Lists latest HCL news
"morning briefing"              → Personalized daily digest
"take a quiz"                   → Policy knowledge quiz
"anonymous feedback"            → Opens feedback vault
"my xp points"                  → Gamification status + leaderboard
"what is WFH policy"            → HR policy FAQ
"help"                          → All features
```

---

## ⚙️ Running with Rasa (Optional)

The bot works standalone (keyword NLU). To enable full Rasa NLU:

```bash
# Terminal 1 — Train Rasa
cd rasa_bot
rasa train

# Terminal 2 — Run Rasa actions server
rasa run actions --port 5055

# Terminal 3 — Run Rasa server
rasa run --enable-api --port 5005

# Terminal 4 — Run Flask + Streamlit
bash run.sh all
```

---

## 🛠 Tech Stack

- **NLU:** Rasa 3.6 (DIET classifier), keyword NLU fallback
- **Sentiment:** VADER (vaderSentiment)
- **Backend:** Python Flask 3.0, SQLite
- **Frontend:** Streamlit 1.32 with custom CSS
- **Charts:** Plotly Express
- **Auth:** SHA-256 hashed passwords + Flask sessions
- **Gamification:** XP points, streaks, badge system
- **Deployment:** Render.com / Railway.app (free tier)

---

## 📸 Interface Preview

```
┌──────────────────────────────────────────────────────────┐
│  HCLTech Assist  🟢 AI-powered HR & IT Support          │
├──────────┬───────────────────────────────────────────────┤
│ SIDEBAR  │  Chat Area                                    │
│          │  ┌────────────────────────────────────────┐   │
│ 🌱 Aarav │  │ 🤖 Hello Aarav! How can I help?        │   │
│ 340 XP   │  └────────────────────────────────────────┘   │
│ 🔥 7-day │  ┌────────────────────────────────────────┐   │
│          │  │ You: check my leave balance      →     │   │
│ Quick    │  └────────────────────────────────────────┘   │
│ Actions: │  ┌────────────────────────────────────────┐   │
│ 🌴 Leave │  │ 🤖 ● Available: 18 days ● Pending: 1  │   │
│ 🎫 Ticket│  └────────────────────────────────────────┘   │
│ 📢 News  │  ─────────────────────────────────────────    │
│ 🎮 XP    │  [ Type your message...          ] [Send →]   │
└──────────┴───────────────────────────────────────────────┘
```

---

## 📄 License
Built for HCLTech as a student AI/ML project. For educational and demonstration purposes.

---

*Made with 💙 by a solo developer in 30 days*
