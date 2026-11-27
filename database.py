"""
database.py
-----------
Handles all database operations for the Content Management Tracker.
Creates the SQLite database, defines the schema, and seeds sample data.
"""

import sqlite3
import os
from datetime import datetime, timedelta
import random

# Path to the SQLite database file
DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'content_tracker.db')


def get_db():
    """
    Returns a database connection.
    Sets row_factory so rows can be accessed like dictionaries.
    """
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row  # Allows dict-like row access
    return conn


def init_db():
    """
    Initializes the database:
    1. Creates the 'content' table if it doesn't exist.
    2. Creates the 'activity_log' table if it doesn't exist.
    3. Seeds 10 sample content records if the database is empty.
    """
    conn = get_db()
    cursor = conn.cursor()

    # ── Create 'content' table ──────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS content (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            title       TEXT    NOT NULL,
            category    TEXT    NOT NULL,
            description TEXT,
            author      TEXT    NOT NULL,
            status      TEXT    NOT NULL DEFAULT 'draft',
            created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at  DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # ── Create 'activity_log' table ─────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS activity_log (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            content_id  INTEGER,
            action      TEXT    NOT NULL,
            details     TEXT,
            timestamp   DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()

    # ── Seed sample data only if the content table is empty ─────────────────
    cursor.execute("SELECT COUNT(*) FROM content")
    count = cursor.fetchone()[0]

    if count == 0:
        _seed_sample_data(conn, cursor)

    conn.close()


def _seed_sample_data(conn, cursor):
    """
    Inserts 10 realistic sample content records and corresponding activity log entries.
    """

    # Sample records with varied statuses and categories
    sample_records = [
        {
            "title": "Getting Started with Cloud Computing",
            "category": "Tutorial",
            "description": "A comprehensive beginner's guide to understanding cloud computing concepts, service models (IaaS, PaaS, SaaS), and major providers like AWS, Azure, and Google Cloud.",
            "author": "Sarah Johnson",
            "status": "published",
            "days_ago": 30
        },
        {
            "title": "2026 Annual Company Report",
            "category": "Report",
            "description": "Official annual report covering financial performance, key achievements, strategic goals, and outlook for the upcoming fiscal year.",
            "author": "Michael Chen",
            "status": "approved",
            "days_ago": 7
        },
        {
            "title": "Remote Work Best Practices",
            "category": "Blog",
            "description": "Practical tips and proven strategies for staying productive, maintaining work-life balance, and fostering team collaboration in a remote work environment.",
            "author": "Emily Rodriguez",
            "status": "published",
            "days_ago": 15
        },
        {
            "title": "New Product Launch — SmartTrack Pro",
            "category": "News",
            "description": "Announcing the official launch of SmartTrack Pro, our latest productivity platform designed for mid-sized enterprises.",
            "author": "David Kim",
            "status": "under_review",
            "days_ago": 2
        },
        {
            "title": "Data Privacy Policy Update",
            "category": "Policy",
            "description": "Updated company data privacy policy in compliance with GDPR 2026 amendments. All employees must review and acknowledge this document.",
            "author": "Legal Team",
            "status": "draft",
            "days_ago": 1
        },
        {
            "title": "Introduction to Machine Learning",
            "category": "Tutorial",
            "description": "A step-by-step tutorial covering machine learning fundamentals, including supervised learning, unsupervised learning, and model evaluation techniques.",
            "author": "Priya Nair",
            "status": "published",
            "days_ago": 45
        },
        {
            "title": "Q3 Marketing Campaign Strategy",
            "category": "Report",
            "description": "Detailed strategy document for the Q3 digital marketing campaign, including target audience analysis, channel selection, budget allocation, and KPIs.",
            "author": "James Wilson",
            "status": "approved",
            "days_ago": 10
        },
        {
            "title": "Employee Onboarding Handbook",
            "category": "Policy",
            "description": "Complete guide for new employees covering company culture, HR policies, IT setup, benefits information, and first-30-day checklist.",
            "author": "HR Department",
            "status": "published",
            "days_ago": 60
        },
        {
            "title": "Cybersecurity Awareness Training",
            "category": "Tutorial",
            "description": "Mandatory cybersecurity awareness content covering phishing attacks, password hygiene, secure data handling, and incident reporting procedures.",
            "author": "IT Security Team",
            "status": "under_review",
            "days_ago": 3
        },
        {
            "title": "Company Blog: Industry Trends 2026",
            "category": "Blog",
            "description": "Editorial piece exploring the top 10 technology and business trends shaping our industry in 2026, with expert insights and actionable takeaways.",
            "author": "Sarah Johnson",
            "status": "draft",
            "days_ago": 0
        },
    ]

    for record in sample_records:
        # Calculate timestamps
        created_dt = datetime.now() - timedelta(days=record["days_ago"] + 5)
        updated_dt = datetime.now() - timedelta(days=record["days_ago"])

        cursor.execute("""
            INSERT INTO content (title, category, description, author, status, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            record["title"],
            record["category"],
            record["description"],
            record["author"],
            record["status"],
            created_dt.strftime("%Y-%m-%d %H:%M:%S"),
            updated_dt.strftime("%Y-%m-%d %H:%M:%S"),
        ))

        content_id = cursor.lastrowid

        # Log the creation in activity_log
        cursor.execute("""
            INSERT INTO activity_log (content_id, action, details, timestamp)
            VALUES (?, 'created', ?, ?)
        """, (
            content_id,
            f'Content "{record["title"]}" was created by {record["author"]}.',
            created_dt.strftime("%Y-%m-%d %H:%M:%S"),
        ))

        # For non-draft content, add an extra 'updated' or 'status changed' log entry
        if record["status"] != "draft":
            cursor.execute("""
                INSERT INTO activity_log (content_id, action, details, timestamp)
                VALUES (?, 'updated', ?, ?)
            """, (
                content_id,
                f'Status changed to "{record["status"]}" for "{record["title"]}".',
                updated_dt.strftime("%Y-%m-%d %H:%M:%S"),
            ))

    conn.commit()
    print("Database seeded with 10 sample content records.")
