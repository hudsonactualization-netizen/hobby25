import time
import sqlite3
import publish_engine

DB_PATH = "data/control_panel.db"

def get_db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def main():
    print("GROWBIZ PUBLISH WORKER (Part 20.2)")
    print("Polling for queued publish jobs (target=subdomain). Ctrl+C to stop.")
    while True:
        con = get_db()
        try:
            n = publish_engine.process_publish_queue(con, limit=10)
        finally:
            con.close()
        if n:
            print(f"Processed {n} job(s).")
        time.sleep(3)

if __name__ == "__main__":
    main()
