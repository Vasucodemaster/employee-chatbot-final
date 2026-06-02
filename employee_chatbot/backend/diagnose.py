"""
HCLTech ChatBot — Login Diagnostic Script
Run this from the employee_chatbot/backend/ folder:
    python3 diagnose.py
"""
import sys, os, sqlite3, hashlib, subprocess, socket

print()
print("=" * 55)
print("  HCLTech ChatBot — Login Diagnostic")
print("=" * 55)

# ── Check 1: Python version ──────────────────────────
print("\n[1] Python version")
v = sys.version_info
if v.major == 3 and v.minor >= 8:
    print(f"  ✅ Python {v.major}.{v.minor}.{v.micro} — OK")
else:
    print(f"  ❌ Python {v.major}.{v.minor} — Need Python 3.8+")
    print("     Download: https://python.org/downloads")

# ── Check 2: Required packages ───────────────────────
print("\n[2] Required packages")
packages = {
    "flask":         "flask",
    "flask_cors":    "flask-cors",
    "vaderSentiment":"vaderSentiment",
    "requests":      "requests",
}
all_ok = True
for import_name, pip_name in packages.items():
    try:
        __import__(import_name)
        print(f"  ✅ {pip_name}")
    except ImportError:
        print(f"  ❌ {pip_name} NOT installed")
        print(f"     Fix: pip3 install {pip_name}")
        all_ok = False

# ── Check 3: Database file ───────────────────────────
print("\n[3] Database file")
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hcltech_chatbot.db")
if os.path.exists(DB_PATH):
    size = os.path.getsize(DB_PATH)
    print(f"  ✅ Found: {DB_PATH}")
    print(f"     Size: {size:,} bytes")
else:
    print(f"  ⚠️  Not found at: {DB_PATH}")
    print("     Will be auto-created when you run app.py")

# ── Check 4: Database contents & passwords ───────────
print("\n[4] User accounts & password verification")
try:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from database import init_db, get_db, hash_password
    init_db()
    conn = get_db(); c = conn.cursor()
    c.execute("SELECT username, password_hash, full_name, role FROM users ORDER BY role DESC")
    users = c.fetchall()
    conn.close()

    test_creds = {
        "admin":        "admin123",
        "aarav.sharma": "pass123",
        "priya.patel":  "pass123",
        "demo":         "demo",
    }

    print(f"  {'Username':<20} {'Password':<12} {'Match?':<10} {'Full Name'}")
    print("  " + "-"*60)
    for user in users:
        uname = user["username"]
        pwd   = test_creds.get(uname, "pass123")
        computed = hash_password(pwd)
        match = "✅ OK" if user["password_hash"] == computed else "❌ FAIL"
        print(f"  {uname:<20} {pwd:<12} {match:<10} {user['full_name']}")

except Exception as e:
    print(f"  ❌ Database error: {e}")

# ── Check 5: Port 5000 availability ──────────────────
print("\n[5] Port 5000 status")
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.settimeout(1)
result = sock.connect_ex(("127.0.0.1", 5000))
sock.close()
if result == 0:
    print("  ✅ Port 5000 is OPEN — Flask server is running!")
    print("     → Open http://localhost:5000 in your browser")
else:
    print("  ⚠️  Port 5000 is NOT open — Flask is not running")
    print("     → Start it: python3 app.py")

# ── Check 6: Quick API test (if server is running) ────
print("\n[6] API login test (only works if server is running)")
if result == 0:
    try:
        import urllib.request, json as json_mod
        req_data = json_mod.dumps({"username":"aarav.sharma","password":"pass123"}).encode()
        req = urllib.request.Request(
            "http://127.0.0.1:5000/api/auth/login",
            data=req_data,
            headers={"Content-Type":"application/json"},
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=3) as resp:
            data = json_mod.loads(resp.read())
        if data.get("user"):
            print(f"  ✅ Login API works! User: {data['user']['full_name']}")
        else:
            print(f"  ❌ Login returned error: {data.get('error','unknown')}")
    except Exception as e:
        print(f"  ❌ API call failed: {e}")
else:
    print("  ⏭  Skipped (server not running)")

# ── Summary ───────────────────────────────────────────
print()
print("=" * 55)
print("  SUMMARY & NEXT STEPS")
print("=" * 55)
print("""
  To start the chatbot:
  ─────────────────────
  1. Open terminal in employee_chatbot/backend/
  2. Run: python3 app.py
  3. Open browser: http://localhost:5000
  
  Login with:
  ──────────
  aarav.sharma / pass123  (Employee)
  admin        / admin123 (HR Admin)
  demo         / demo     (New Joiner)
  
  If login still fails:
  ─────────────────────
  Run: python3 reset_db.py   ← resets database
  Then try again.
""")
