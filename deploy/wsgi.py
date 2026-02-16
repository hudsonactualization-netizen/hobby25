"""Gunicorn entrypoint for GrowBiz CoreV2.
Usage:
  gunicorn -w 2 -b 127.0.0.1:8000 deploy.wsgi:app
"""
import os
from core_v2.app_v2 import create_app

# optional env support
def _env(k, d=None):
    v = os.environ.get(k)
    return v if v not in (None, "") else d

app = create_app()
