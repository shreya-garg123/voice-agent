import os
from datetime import datetime, timezone

import psycopg
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()
mongo = MongoClient(os.environ["MONGODB_URI"])["voice_agent"]

def pg():
    return psycopg.connect(os.environ["DATABASE_URL"])

def save_response(customer_id, response, raw_input=None):
    with pg() as conn:
        conn.execute(
            "INSERT INTO call_responses (customer_id, response, raw_input) VALUES (%s, %s, %s)",
            (customer_id, response, raw_input))

def book_slot(conn, customer_id, date, slot, status, reason):
    """Returns the technician id, or None if the slot is full."""
    techs = conn.execute("SELECT id FROM technicians ORDER BY id").fetchall()
    for (tech_id,) in techs:
        row = conn.execute(
            """INSERT INTO schedule (customer_id, technician_id, visit_date, slot, status, reason)
               VALUES (%s, %s, %s, %s, %s, %s)
               ON CONFLICT DO NOTHING RETURNING id""",
            (customer_id, tech_id, date, slot, status, reason)).fetchone()
        if row:
            return tech_id
    return None

def log(collection, customer_id, data):
    """collection: transcripts, extractions or decision_logs"""
    mongo[collection].insert_one(
        {"customer_id": customer_id, **data, "created_at": datetime.now(timezone.utc)})
    if collection == "decision_logs":
        with pg() as conn:
            conn.execute(
                """UPDATE schedule SET reason = %s WHERE id =
                   (SELECT max(id) FROM schedule WHERE customer_id = %s)""",
                (data["reason"], customer_id))

def set_status(customer_id, status):
    with pg() as conn:
        conn.execute(
            "UPDATE schedule SET status = %s WHERE customer_id = %s AND status <> 'cancelled'",
            (status, customer_id))
        conn.execute("UPDATE visits SET status = %s WHERE customer_id = %s",
                     (status, customer_id))

def say(text):
    print("AGENT:", text)