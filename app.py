"""
Smart Business Dashboard - Main Flask Application
Bachelor University Project for SMEs
"""

from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
import os
from werkzeug.utils import secure_filename
from datetime import datetime

# Import custom modules
from auth import check_login, get_user_role, can_access_file
from dashboard import process_uploaded_file, generate_dashboard
from compare import compare_files
from models import apply_ml_models
import database as db

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-in-production'  # Change this in production
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Create necessary directories
os.makedirs('uploads', exist_ok=True)

# Initialize database on startup
db.init_database()

# ============= ROUTES =============

@app.route('/')
def home():
    """Redirect to login or dashboard based on session"""
    if 'user' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page for Boss and Department users"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Check login credentials
        user_data = check_login(username, password)
        if user_data:
            session['user'] = username
            session['role'] = user_data['role']
            session['department'] = user_data.get('department', None)
            flash(f'Welcome {username}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    flash('Logged out successfully', 'success')
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    """Main dashboard page"""
    if 'user' not in session:
        return redirect(url_for('login'))
    
    # Load all files from database
    user_role = session.get('role')
    user_dept = session.get('department')
    
    if user_role == 'boss':
        # Boss can see all files
        user_files = db.get_all_files()
    else:
        # Department can only see their own files
        user_files = db.get_files_by_department(user_dept)
    
    return render_template('index.html', 
                         user=session.get('user'),
                         role=user_role,
                         files=user_files,
                         view_mode=False,
                         compare_mode=False)

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload (CSV or Excel)"""
    if 'user' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    # Check file extension
    allowed_extensions = {'.csv', '.xlsx', '.xls'}
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in allowed_extensions:
        return jsonify({'error': 'Only CSV and Excel files allowed'}), 400
    
    # Save file
    filename = secure_filename(file.filename)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    unique_filename = f"{timestamp}_{filename}"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
    file.save(filepath)
    
    # Process file (clean data)
    try:
        result = process_uploaded_file(filepath)
        
        # Save metadata to database
        file_id = unique_filename
        db.save_file_metadata(
            file_id=file_id,
            original_name=filename,
            uploaded_by=session.get('user'),
            department=session.get('department'),
            upload_date=timestamp,
            filepath=filepath,
            cleaning_summary=result['cleaning_summary'],
            columns=result['columns'],
            rows=result['rows']
        )
        
        flash('File uploaded and processed successfully!', 'success')
        return jsonify({
            'success': True,
            'file_id': file_id,
            'cleaning_summary': result['cleaning_summary']
        })
    
    except Exception as e:
        return jsonify({'error': f'Error processing file: {str(e)}'}), 500

@app.route('/view/<file_id>')
def view_file(file_id):
    """View dashboard for a specific file"""
    if 'user' not in session:
        return redirect(url_for('login'))
    
    # Load file from database
    file_info = db.get_file_by_id(file_id)
    if not file_info:
        flash('File not found', 'error')
        return redirect(url_for('dashboard'))
    
    # Check access permissions
    user_role = session.get('role')
    user_dept = session.get('department')
    
    if user_role != 'boss' and file_info.get('department') != user_dept:
        flash('You do not have permission to view this file', 'error')
        return redirect(url_for('dashboard'))
    
    # Generate dashboard with charts and insights
    try:
        dashboard_data = generate_dashboard(file_info['filepath'])
        
        # Load comments for this file
        file_comments = db.get_comments(file_id)
        
        return render_template('index.html',
                             user=session.get('user'),
                             role=user_role,
                             file_id=file_id,
                             file_info=file_info,
                             dashboard=dashboard_data,
                             comments=file_comments,
                             view_mode=True)
    
    except Exception as e:
        flash(f'Error generating dashboard: {str(e)}', 'error')
        return redirect(url_for('dashboard'))

@app.route('/compare', methods=['GET', 'POST'])
def compare():
    """Compare two files (Boss only)"""
    if 'user' not in session:
        return redirect(url_for('login'))
    
    if session.get('role') != 'boss':
        flash('Only Boss can compare files', 'error')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        file_id_1 = request.form.get('file1')
        file_id_2 = request.form.get('file2')
        
        file_1 = db.get_file_by_id(file_id_1)
        file_2 = db.get_file_by_id(file_id_2)
        
        if not file_1 or not file_2:
            return jsonify({'error': 'Invalid file selection'}), 400
        
        try:
            # Compare the two files
            comparison = compare_files(
                file_1['filepath'],
                file_2['filepath'],
                file_1['original_name'],
                file_2['original_name']
            )
            
            return jsonify({
                'success': True,
                'comparison': comparison
            })
        
        except Exception as e:
            return jsonify({'error': f'Error comparing files: {str(e)}'}), 500
    
    # GET request - show comparison page
    all_files = db.get_all_files()
    return render_template('index.html',
                         user=session.get('user'),
                         role=session.get('role'),
                         files=all_files,
                         compare_mode=True)

@app.route('/add_comment', methods=['POST'])
def add_comment():
    """Add comment to a file (Boss only)"""
    if 'user' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    if session.get('role') != 'boss':
        return jsonify({'error': 'Only Boss can add comments'}), 403
    
    data = request.json
    file_id = data.get('file_id')
    comment_text = data.get('comment')
    
    if not file_id or not comment_text:
        return jsonify({'error': 'Missing data'}), 400
    
    # Add comment to database
    if db.add_comment(file_id, session.get('user'), comment_text):
        return jsonify({
            'success': True,
            'comment': {
                'user': session.get('user'),
                'text': comment_text,
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
        })
    else:
        return jsonify({'error': 'Error adding comment'}), 500

@app.route('/get_comments/<file_id>')
def get_comments(file_id):
    """Get comments for a file"""
    if 'user' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    comments = db.get_comments(file_id)
    
    return jsonify({
        'success': True,
        'comments': comments
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
