"""
HCLTech ChatBot — Database Reset Script
Run from employee_chatbot/backend/:
    python3 reset_db.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hcltech_chatbot.db")

print("🗑  Removing old database...")
if os.path.exists(DB_PATH):
    os.remove(DB_PATH)
    print("   Removed:", DB_PATH)
else:
    print("   No existing database found — will create fresh one")

print("🔧 Creating new database with seed data...")
from database import init_db, get_db, hash_password
init_db()

print("✅ Database created!")
conn = get_db(); c = conn.cursor()
c.execute("SELECT username, full_name, role FROM users")
print()
print(f"  {'Username':<20} {'Full Name':<22} Role")
print("  " + "-"*50)
for r in c.fetchall():
    print(f"  {r['username']:<20} {r['full_name']:<22} {r['role']}")

print()
print("Login credentials:")
print("  aarav.sharma  / pass123   (Employee)")
print("  admin         / admin123  (HR Admin)")
print("  demo          / demo      (New Joiner)")
print()
print("Now start the server:  python3 app.py")
conn.close()
