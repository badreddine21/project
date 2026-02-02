"""
Authentication Module - Simple login system for Boss and Department users
"""

# Simple user database (in production, use a real database)
USERS = {
    'boss': {
        'password': 'boss123',
        'role': 'boss',
        'department': None  # Boss has access to all departments
    },
    'sales': {
        'password': 'sales123',
        'role': 'department',
        'department': 'Sales'
    },
    'marketing': {
        'password': 'marketing123',
        'role': 'department',
        'department': 'Marketing'
    },
    'finance': {
        'password': 'finance123',
        'role': 'department',
        'department': 'Finance'
    },
    'hr': {
        'password': 'hr123',
        'role': 'department',
        'department': 'HR'
    }
}

def check_login(username, password):
    """
    Check if username and password are valid
    Returns user data if valid, None otherwise
    """
    username = username.lower().strip()
    
    if username in USERS:
        if USERS[username]['password'] == password:
            return {
                'username': username,
                'role': USERS[username]['role'],
                'department': USERS[username]['department']
            }
    
    return None

def get_user_role(username):
    """Get user role (boss or department)"""
    username = username.lower().strip()
    if username in USERS:
        return USERS[username]['role']
    return None

def get_user_department(username):
    """Get user's department"""
    username = username.lower().strip()
    if username in USERS:
        return USERS[username].get('department')
    return None

def can_access_file(user_role, user_department, file_department):
    """
    Check if user can access a file
    Boss can access all files
    Department users can only access their own files
    """
    if user_role == 'boss':
        return True
    
    return user_department == file_department

def is_boss(user_role):
    """Check if user is boss"""
    return user_role == 'boss'

def add_user(username, password, role, department=None):
    """Add a new user (for future expansion)"""
    username = username.lower().strip()
    
    if username in USERS:
        return False  # User already exists
    
    USERS[username] = {
        'password': password,
        'role': role,
        'department': department
    }
    return True
