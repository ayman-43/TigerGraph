"""Vercel entry point: serves the synthetic investigator, benchmark, and blog."""
import os

os.environ.setdefault("GRAPHSENTINEL_MODE", "demo")
os.environ.setdefault("GRAPHSENTINEL_DB", "/tmp/cases.sqlite")

from graphsentinel.server import create_from_env  # noqa: E402

app = create_from_env()
