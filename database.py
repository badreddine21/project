"""
Database Module - SQLite Database Operations
"""

import sqlite3
import json
from datetime import datetime
import os

# SQLite Configuration
DB_FILE = 'smart_dashboard.db'

def get_connection():
    """Create and return SQLite connection"""
    try:
        connection = sqlite3.connect(DB_FILE)
        connection.row_factory = sqlite3.Row  # Return rows as dictionaries
        return connection
    except Exception as e:
        print(f"Error connecting to SQLite: {e}")
        return None

def init_database():
    """Initialize database and create tables"""
    try:
        connection = get_connection()
        if not connection:
            return False
        
        cursor = connection.cursor()
        
        # Create users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('boss', 'department')),
                department TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create files table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS files (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_id TEXT UNIQUE NOT NULL,
                original_name TEXT NOT NULL,
                uploaded_by TEXT NOT NULL,
                department TEXT,
                upload_date TEXT NOT NULL,
                filepath TEXT NOT NULL,
                cleaning_summary TEXT,
                columns TEXT,
                rows INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (uploaded_by) REFERENCES users(username)
            )
        """)
        
        # Create comments table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_id TEXT NOT NULL,
                user TEXT NOT NULL,
                comment_text TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user) REFERENCES users(username)
            )
        """)
        
        connection.commit()
        
        # Insert default users if not exist
        insert_default_users(connection)
        
        cursor.close()
        connection.close()
        
        print("✓ Database initialized successfully!")
        return True
        
    except Exception as e:
        print(f"Error initializing database: {e}")
        return False

def insert_default_users(connection):
    """Insert default users into database"""
    cursor = connection.cursor()
    
    default_users = [
        ('boss', 'boss123', 'boss', None),
        ('sales', 'sales123', 'department', 'Sales'),
        ('marketing', 'marketing123', 'department', 'Marketing'),
        ('finance', 'finance123', 'department', 'Finance'),
        ('hr', 'hr123', 'department', 'HR')
    ]
    
    for username, password, role, department in default_users:
        try:
            cursor.execute("""
                INSERT OR IGNORE INTO users (username, password, role, department)
                VALUES (?, ?, ?, ?)
            """, (username, password, role, department))
        except Exception:
            pass  # User already exists
    
    connection.commit()
    cursor.close()

# ============= USER OPERATIONS =============

def get_user(username):
    """Get user by username"""
    connection = get_connection()
    if not connection:
        return None
    
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        row = cursor.fetchone()
        cursor.close()
        connection.close()
        
        if row:
            return dict(row)
        return None
    except Exception as e:
        print(f"Error getting user: {e}")
        return None

# ============= FILE OPERATIONS =============

def save_file_metadata(file_id, original_name, uploaded_by, department, upload_date, filepath, cleaning_summary, columns, rows):
    """Save file metadata to database"""
    connection = get_connection()
    if not connection:
        return False
    
    try:
        cursor = connection.cursor()
        cursor.execute("""
            INSERT INTO files (file_id, original_name, uploaded_by, department, upload_date, filepath, cleaning_summary, columns, rows)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (file_id, original_name, uploaded_by, department, upload_date, filepath, 
              json.dumps(cleaning_summary), json.dumps(columns), rows))
        
        connection.commit()
        cursor.close()
        connection.close()
        return True
    except Exception as e:
        print(f"Error saving file metadata: {e}")
        return False

def get_all_files():
    """Get all files from database"""
    connection = get_connection()
    if not connection:
        return {}
    
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM files ORDER BY created_at DESC")
        files = cursor.fetchall()
        cursor.close()
        connection.close()
        
        # Convert to dictionary format
        result = {}
        for file in files:
            file_dict = dict(file)
            result[file_dict['file_id']] = {
                'original_name': file_dict['original_name'],
                'uploaded_by': file_dict['uploaded_by'],
                'department': file_dict['department'],
                'upload_date': file_dict['upload_date'],
                'filepath': file_dict['filepath'],
                'cleaning_summary': json.loads(file_dict['cleaning_summary']),
                'columns': json.loads(file_dict['columns']),
                'rows': file_dict['rows']
            }
        
        return result
    except Exception as e:
        print(f"Error getting files: {e}")
        return {}

def get_file_by_id(file_id):
    """Get file by file_id"""
    connection = get_connection()
    if not connection:
        return None
    
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM files WHERE file_id = ?", (file_id,))
        file = cursor.fetchone()
        cursor.close()
        connection.close()
        
        if file:
            file_dict = dict(file)
            return {
                'original_name': file_dict['original_name'],
                'uploaded_by': file_dict['uploaded_by'],
                'department': file_dict['department'],
                'upload_date': file_dict['upload_date'],
                'filepath': file_dict['filepath'],
                'cleaning_summary': json.loads(file_dict['cleaning_summary']),
                'columns': json.loads(file_dict['columns']),
                'rows': file_dict['rows']
            }
        return None
    except Exception as e:
        print(f"Error getting file: {e}")
        return None

def get_files_by_department(department):
    """Get files by department"""
    connection = get_connection()
    if not connection:
        return {}
    
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM files WHERE department = ? ORDER BY created_at DESC", (department,))
        files = cursor.fetchall()
        cursor.close()
        connection.close()
        
        # Convert to dictionary format
        result = {}
        for file in files:
            file_dict = dict(file)
            result[file_dict['file_id']] = {
                'original_name': file_dict['original_name'],
                'uploaded_by': file_dict['uploaded_by'],
                'department': file_dict['department'],
                'upload_date': file_dict['upload_date'],
                'filepath': file_dict['filepath'],
                'cleaning_summary': json.loads(file_dict['cleaning_summary']),
                'columns': json.loads(file_dict['columns']),
                'rows': file_dict['rows']
            }
        
        return result
    except Exception as e:
        print(f"Error getting files by department: {e}")
        return {}

# ============= COMMENT OPERATIONS =============

def add_comment(file_id, user, comment_text):
    """Add comment to database"""
    connection = get_connection()
    if not connection:
        return False
    
    try:
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        cursor = connection.cursor()
        cursor.execute("""
            INSERT INTO comments (file_id, user, comment_text, timestamp)
            VALUES (?, ?, ?, ?)
        """, (file_id, user, comment_text, timestamp))
        
        connection.commit()
        cursor.close()
        connection.close()
        return True
    except Exception as e:
        print(f"Error adding comment: {e}")
        return False

def get_comments(file_id):
    """Get all comments for a file"""
    connection = get_connection()
    if not connection:
        return []
    
    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT user, comment_text, timestamp 
            FROM comments 
            WHERE file_id = ? 
            ORDER BY created_at DESC
        """, (file_id,))
        comments = cursor.fetchall()
        cursor.close()
        connection.close()
        
        return [
            {
                'user': dict(comment)['user'],
                'text': dict(comment)['comment_text'],
                'timestamp': dict(comment)['timestamp']
            }
            for comment in comments
        ]
    except Exception as e:
        print(f"Error getting comments: {e}")
        return []
