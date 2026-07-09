import sqlite3
import hashlib
import json
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'database.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create Students table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            name TEXT NOT NULL,
            grade TEXT NOT NULL,
            avatar TEXT DEFAULT 'avatar1.png',
            xp INTEGER DEFAULT 0,
            badges TEXT DEFAULT '[]',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create QuizResults table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS QuizResults (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            disaster_type TEXT NOT NULL,
            score INTEGER NOT NULL,
            total_questions INTEGER NOT NULL,
            performance_level TEXT NOT NULL,
            date_taken TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES Students (id)
        )
    ''')
    
    # Create Analytics table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Analytics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER UNIQUE NOT NULL,
            earthquake_progress INTEGER DEFAULT 0,
            flood_progress INTEGER DEFAULT 0,
            fire_progress INTEGER DEFAULT 0,
            cyclone_progress INTEGER DEFAULT 0,
            tsunami_progress INTEGER DEFAULT 0,
            simulation_score INTEGER DEFAULT 0,
            preparedness_percentage INTEGER DEFAULT 0,
            FOREIGN KEY (student_id) REFERENCES Students (id)
        )
    ''')
    
    # Create ChatHistory table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ChatHistory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            sender TEXT NOT NULL,
            message TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES Students (id)
        )
    ''')
    
    # Create DisasterVideos table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS DisasterVideos (
            disaster_type TEXT PRIMARY KEY,
            video_url TEXT NOT NULL
        )
    ''')
    
    conn.commit()
    conn.close()
    print("Database initialized successfully.")

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# Student Operations
def register_student(username, password, name, grade, avatar='avatar1.png'):
    conn = get_db_connection()
    cursor = conn.cursor()
    hashed_pw = hash_password(password)
    try:
        cursor.execute(
            'INSERT INTO Students (username, password, name, grade, avatar, xp, badges) VALUES (?, ?, ?, ?, ?, 0, ?)',
            (username, hashed_pw, name, grade, avatar, json.dumps([]))
        )
        student_id = cursor.lastrowid
        
        # Initialize Analytics for this student
        cursor.execute(
            'INSERT INTO Analytics (student_id, earthquake_progress, flood_progress, fire_progress, cyclone_progress, tsunami_progress, simulation_score, preparedness_percentage) VALUES (?, 0, 0, 0, 0, 0, 0, 0)',
            (student_id,)
        )
        
        conn.commit()
        return student_id
    except sqlite3.IntegrityError:
        return None
    finally:
        conn.close()

def login_student(username, password):
    conn = get_db_connection()
    cursor = conn.cursor()
    hashed_pw = hash_password(password)
    cursor.execute('SELECT * FROM Students WHERE username = ? AND password = ?', (username, hashed_pw))
    student = cursor.fetchone()
    conn.close()
    return dict(student) if student else None

def get_student_by_id(student_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM Students WHERE id = ?', (student_id,))
    student = cursor.fetchone()
    conn.close()
    return dict(student) if student else None

def update_student_xp(student_id, xp_gain):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('UPDATE Students SET xp = xp + ? WHERE id = ?', (xp_gain, student_id))
    conn.commit()
    
    # Retrieve updated student details
    cursor.execute('SELECT xp, badges FROM Students WHERE id = ?', (student_id,))
    student = cursor.fetchone()
    conn.close()
    return dict(student) if student else None

def add_badge(student_id, badge_name):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT badges FROM Students WHERE id = ?', (student_id,))
    row = cursor.fetchone()
    if row:
        badges = json.loads(row['badges'])
        if badge_name not in badges:
            badges.append(badge_name)
            cursor.execute('UPDATE Students SET badges = ? WHERE id = ?', (json.dumps(badges), student_id))
            conn.commit()
            conn.close()
            return True, badges
        conn.close()
        return False, badges
    conn.close()
    return False, []

# Quiz Result Operations
def add_quiz_result(student_id, disaster_type, score, total_questions, performance_level):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO QuizResults (student_id, disaster_type, score, total_questions, performance_level) VALUES (?, ?, ?, ?, ?)',
        (student_id, disaster_type, score, total_questions, performance_level)
    )
    result_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    # Recalculate preparedness percentage
    recalculate_preparedness(student_id)
    
    return result_id

def get_quiz_results_by_student(student_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM QuizResults WHERE student_id = ? ORDER BY date_taken DESC', (student_id,))
    results = cursor.fetchall()
    conn.close()
    return [dict(r) for r in results]

# Analytics & Progress Operations
def get_analytics_by_student(student_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM Analytics WHERE student_id = ?', (student_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def update_disaster_progress(student_id, disaster_type, progress):
    """
    progress is 1 for exploration completed, 2 for concept development completed, 3 for simulation completed, 4 for quiz completed.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    field_map = {
        'earthquake': 'earthquake_progress',
        'flood': 'flood_progress',
        'fire': 'fire_progress',
        'cyclone': 'cyclone_progress',
        'tsunami': 'tsunami_progress'
    }
    
    field = field_map.get(disaster_type.lower())
    if not field:
        conn.close()
        return False
        
    # Get current progress first so we don't downgrade it
    cursor.execute(f'SELECT {field} FROM Analytics WHERE student_id = ?', (student_id,))
    row = cursor.fetchone()
    current_progress = row[field] if row else 0
    
    if progress > current_progress:
        cursor.execute(f'UPDATE Analytics SET {field} = ? WHERE student_id = ?', (progress, student_id))
        conn.commit()
        
    conn.close()
    
    # Recalculate preparedness
    recalculate_preparedness(student_id)
    return True

def update_simulation_score(student_id, score_gain):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('UPDATE Analytics SET simulation_score = simulation_score + ? WHERE student_id = ?', (score_gain, student_id))
    conn.commit()
    conn.close()
    
    # Recalculate preparedness
    recalculate_preparedness(student_id)

def recalculate_preparedness(student_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 1. Fetch disaster progress values (max 4 per disaster, total max = 20)
    cursor.execute('SELECT * FROM Analytics WHERE student_id = ?', (student_id,))
    analytics = cursor.fetchone()
    if not analytics:
        conn.close()
        return
        
    progress_sum = (
        analytics['earthquake_progress'] +
        analytics['flood_progress'] +
        analytics['fire_progress'] +
        analytics['cyclone_progress'] +
        analytics['tsunami_progress']
    )
    
    # Progress max is 20, contributes 50%
    progress_score = (progress_sum / 20.0) * 50.0
    
    # 2. Fetch average quiz scores
    cursor.execute('SELECT AVG(CAST(score AS FLOAT)/total_questions) as avg_quiz FROM QuizResults WHERE student_id = ?', (student_id,))
    avg_quiz_row = cursor.fetchone()
    avg_quiz = avg_quiz_row['avg_quiz'] if avg_quiz_row and avg_quiz_row['avg_quiz'] is not None else 0.0
    
    # Quiz contributes 30%
    quiz_score = avg_quiz * 30.0
    
    # 3. Fetch simulation score (caps at 1000 for calculation, contributes 20%)
    sim_raw = analytics['simulation_score']
    sim_score = min(sim_raw / 1000.0, 1.0) * 20.0
    
    preparedness = int(progress_score + quiz_score + sim_score)
    preparedness = min(preparedness, 100)
    
    cursor.execute('UPDATE Analytics SET preparedness_percentage = ? WHERE student_id = ?', (preparedness, student_id))
    conn.commit()
    conn.close()

# Chat History Operations
def add_chat_message(student_id, sender, message):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO ChatHistory (student_id, sender, message) VALUES (?, ?, ?)',
        (student_id, sender, message)
    )
    conn.commit()
    conn.close()

def get_chat_history(student_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM ChatHistory WHERE student_id = ? ORDER BY timestamp ASC', (student_id,))
    history = cursor.fetchall()
    conn.close()
    return [dict(h) for h in history]

# Leaderboard
def get_leaderboard(limit=10):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT name, grade, avatar, xp FROM Students ORDER BY xp DESC LIMIT ?', (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

# Disaster Safety Video Operations
def get_disaster_video(disaster_type):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT video_url FROM DisasterVideos WHERE disaster_type = ?', (disaster_type.lower(),))
    row = cursor.fetchone()
    conn.close()
    return row['video_url'] if row else None

def set_disaster_video(disaster_type, video_url):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT 1 FROM DisasterVideos WHERE disaster_type = ?', (disaster_type.lower(),))
    exists = cursor.fetchone()
    if exists:
        cursor.execute('UPDATE DisasterVideos SET video_url = ? WHERE disaster_type = ?', (video_url, disaster_type.lower()))
    else:
        cursor.execute('INSERT INTO DisasterVideos (disaster_type, video_url) VALUES (?, ?)', (disaster_type.lower(), video_url))
    conn.commit()
    conn.close()
