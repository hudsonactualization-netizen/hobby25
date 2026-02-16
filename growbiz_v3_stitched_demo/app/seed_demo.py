#!/usr/bin/env python3
import sqlite3
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent
DB = ROOT / "data" / "control_panel.db"
TOKEN = "8kb2kDRzVUVkq0bR"

def now():
    return datetime.utcnow().isoformat() + "Z"

con = sqlite3.connect(DB)
con.execute("CREATE TABLE IF NOT EXISTS change_requests (id INTEGER PRIMARY KEY AUTOINCREMENT, token TEXT, client_id TEXT, business_name TEXT, submitted_at_utc TEXT, channel TEXT, request_summary TEXT, details TEXT, asset_links TEXT, urgency TEXT, status TEXT DEFAULT 'new')")
con.execute("CREATE TABLE IF NOT EXISTS payments (id INTEGER PRIMARY KEY AUTOINCREMENT, token TEXT, client_id TEXT, invoice_id TEXT, amount_kes INTEGER, payment_type TEXT, method TEXT, reference TEXT, status TEXT DEFAULT 'pending', submitted_at_utc TEXT, confirmed_at_utc TEXT, notes TEXT)")

con.execute("INSERT INTO change_requests (token,client_id,business_name,submitted_at_utc,channel,request_summary,details,asset_links,urgency,status) VALUES (?,?,?,?,?,?,?,?,?,?)",
            (TOKEN,"CL-0001","Amigos Kinyozi & Nailbar",now(),"portal","Add a 'Kids haircut' service","Price KES 300","", "normal","new"))
con.execute("INSERT INTO payments (token,client_id,invoice_id,amount_kes,payment_type,method,reference,status,submitted_at_utc,notes) VALUES (?,?,?,?,?,?,?,?,?,?)",
            (TOKEN,"CL-0001","INV-0002",1500,"maintenance","mpesa","QZZ88HHH","pending",now(),"Maintenance payment"))

con.commit()
con.close()
print("✅ Seeded demo rows into", DB)
