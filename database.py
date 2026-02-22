import sqlite3
import json
from datetime import datetime
import os

DB_PATH = 'interview_reports.db'
REPORTS_DIR = 'reports'

def init_db():
    """Initialize the database with required tables."""
    # Create reports directory if it doesn't exist
    if not os.path.exists(REPORTS_DIR):
        os.makedirs(REPORTS_DIR)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP NOT NULL
        )
    ''')
    
    # Create interview_reports table with user_id
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS interview_reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            job_field TEXT NOT NULL,
            total_score INTEGER NOT NULL,
            max_score INTEGER NOT NULL,
            percentage REAL NOT NULL,
            report_path TEXT NOT NULL,
            created_at TIMESTAMP NOT NULL,
            history_json TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Check if user_id column exists (for migration)
    cursor.execute("PRAGMA table_info(interview_reports)")
    columns = [column[1] for column in cursor.fetchall()]
    if 'user_id' not in columns:
        cursor.execute('ALTER TABLE interview_reports ADD COLUMN user_id INTEGER')
    
    conn.commit()
    conn.close()
    print("✅ Database initialized successfully!")

# User Management Functions
def create_user(username, email, password_hash):
    """Create a new user in the database."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO users (username, email, password_hash, created_at)
            VALUES (?, ?, ?, ?)
        ''', (username, email, password_hash, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
        user_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return user_id
    except sqlite3.IntegrityError:
        return None

def get_user_by_username(username):
    """Retrieve user details by username."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def get_user_by_email(email):
    """Retrieve user details by email."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def save_report(report_data):
    """
    Save an interview report to the database.
    
    Args:
        report_data (dict): Dictionary containing:
            - user_id (int, optional)
            - job_field (str)
            - total_score (int)
            - max_score (int)
            - percentage (float)
            - report_path (str)
            - created_at (datetime)
            - history (list)
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    history_json = json.dumps(report_data['history'])
    created_at = report_data['created_at']
    if isinstance(created_at, datetime):
        created_at = created_at.strftime('%Y-%m-%d %H:%M:%S')
    
    user_id = report_data.get('user_id')
    
    cursor.execute('''
        INSERT INTO interview_reports 
        (user_id, job_field, total_score, max_score, percentage, report_path, created_at, history_json)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        user_id,
        report_data['job_field'],
        report_data['total_score'],
        report_data['max_score'],
        report_data['percentage'],
        report_data['report_path'],
        created_at,
        history_json
    ))
    
    report_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return report_id

def get_reports_by_user(user_id):
    """Retrieve reports for a specific user."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    if user_id is None:
        # Fallback for old/anon reports
        cursor.execute('''
            SELECT * FROM interview_reports WHERE user_id IS NULL
            ORDER BY created_at DESC
        ''')
    else:
        cursor.execute('''
            SELECT * FROM interview_reports WHERE user_id = ?
            ORDER BY created_at DESC
        ''', (user_id,))
    
    reports = []
    for row in cursor.fetchall():
        reports.append(dict(row))
    
    conn.close()
    return reports

def get_all_reports():
    """
    Retrieve all interview reports from the database.
    
    Returns:
        list: List of dictionaries containing report data
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, job_field, total_score, max_score, percentage, 
               report_path, created_at
        FROM interview_reports
        ORDER BY created_at DESC
    ''')
    
    reports = []
    for row in cursor.fetchall():
        reports.append({
            'id': row['id'],
            'job_field': row['job_field'],
            'total_score': row['total_score'],
            'max_score': row['max_score'],
            'percentage': row['percentage'],
            'report_path': row['report_path'],
            'created_at': row['created_at']
        })
    
    conn.close()
    return reports

def get_report_by_id(report_id):
    """
    Retrieve a specific report by its ID.
    
    Args:
        report_id (int): The ID of the report to retrieve
    
    Returns:
        dict: Report data including history, or None if not found
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, job_field, total_score, max_score, percentage,
               report_path, created_at, history_json
        FROM interview_reports
        WHERE id = ?
    ''', (report_id,))
    
    row = cursor.fetchone()
    conn.close()
    
    if row is None:
        return None
    
    return {
        'id': row['id'],
        'job_field': row['job_field'],
        'total_score': row['total_score'],
        'max_score': row['max_score'],
        'percentage': row['percentage'],
        'report_path': row['report_path'],
        'created_at': row['created_at'],
        'history': json.loads(row['history_json'])
    }

def delete_report(report_id):
    """
    Delete a report from the database and remove its PDF file.
    
    Args:
        report_id (int): The ID of the report to delete
    
    Returns:
        bool: True if successful, False otherwise
    """
    # Get report to find PDF path
    report = get_report_by_id(report_id)
    if not report:
        return False
    
    # Delete PDF file if it exists
    if os.path.exists(report['report_path']):
        try:
            os.remove(report['report_path'])
        except Exception as e:
            print(f"Warning: Could not delete PDF file: {e}")
    
    # Delete from database
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM interview_reports WHERE id = ?', (report_id,))
    conn.commit()
    conn.close()
    
    return True
