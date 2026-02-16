import time, traceback
from core_v2.services.jobs import pop_due_job, mark_done, mark_failed
from core_v2.services.job_handlers import handle

DEFAULT_POLL_SEC = 2

def run_once():
    job = pop_due_job()
    if not job:
        return False
    job_id = job["id"]
    kind = job["kind"]
    payload = job["payload"]
    try:
        handle(job_id, kind, payload)
        mark_done(job_id)
    except Exception as e:
        err = f"{e}\n{traceback.format_exc()}"
        attempt = int(job.get("attempts",0)) + 1
        delay = [5,15,60,300,900,1800][min(attempt-1,5)]
        mark_failed(job_id, err, retry_delay_sec=delay)
    return True

def main():
    print("GrowBiz CoreV2 Worker started. Ctrl+C to stop.")
    while True:
        ran = run_once()
        time.sleep(DEFAULT_POLL_SEC if ran else DEFAULT_POLL_SEC)

if __name__ == "__main__":
    main()
