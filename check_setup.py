"""Run: python check_setup.py
Add GEMINI_MODEL=<a free Flash model id from the pricing page> to .env first.
"""
import os

from dotenv import load_dotenv

load_dotenv()

import psycopg
from langchain_google_genai import ChatGoogleGenerativeAI
from pymongo import MongoClient

from data import VISITS, WAITING_LIST


def check_data():
    assert len(VISITS) == 10 and len(WAITING_LIST) == 4
    booked = [(v["technician_id"], v["slot"]) for v in VISITS]
    assert len(booked) == len(set(booked)), "double booking in mock data"


def check_postgres():
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        conn.execute("SELECT 1")


def check_mongo():
    MongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=5000).admin.command("ping")


def check_gemini():
    ChatGoogleGenerativeAI(model=os.environ["GEMINI_MODEL"]).invoke("Say OK")


for check in (check_data, check_postgres, check_mongo, check_gemini):
    try:
        check()
        print("PASS", check.__name__)
    except Exception as error:
        print("FAIL", check.__name__, "->", type(error).__name__, error)