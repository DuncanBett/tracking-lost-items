"""
Lost Items Tracking System - Flask Application
Main application file
"""

from flask import Flask, render_template, request, redirect, url_for, session, flash, send_from_directory
from werkzeug.utils import secure_filename
from werkzeug.security import check_password_hash, generate_password_hash
import mysql.connector
from mysql.connector import Error
from datetime import datetime
import os
import logging
from logging.handlers import RotatingFileHandler
import json

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production'  # Change this!

# Configure logging with rotating file handler
# Log file will rotate when it reaches 10MB, keeping up to 10 backups
LOG_FOLDER = 'logs'
os.makedirs(LOG_FOLDER, exist_ok=True)

log_file = os.path.join(LOG_FOLDER, 'lost_items_app.log')
file_handler = RotatingFileHandler(
    log_file,
    maxBytes=10 * 1024 * 1024,  # 10MB per log file
    backupCount=10  # Keep 10 backup files (100MB total logs)
)
file_handler.setFormatter(logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
))
file_handler.setLevel(logging.INFO)

# Also log to console
console_handler = logging.StreamHandler()
console_handler.setFormatter(logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
))
console_handler.setLevel(logging.WARNING)

# Add handlers to app logger
app.logger.addHandler(file_handler)
app.logger.addHandler(console_handler)
app.logger.setLevel(logging.INFO)

# Log startup message
app.logger.info("Lost Items Tracking System started")

# Context processor to add current_year to all templates
@app.context_processor
def inject_current_year():
    return {'current_year': datetime.now().year}


# Inject site logo filename into templates if present in uploads folder
@app.context_processor
def inject_site_logo():
    try:
        files = os.listdir(app.config['UPLOAD_FOLDER'])
    except Exception:
        files = []

    # Look for files that start with 'site_logo.' (e.g., site_logo.png)
    site_logo = None
    for f in files:
        if f.startswith('site_logo.'):
            site_logo = f
            break

    return {'site_logo': site_logo}

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# File used to persist cover page settings so changes survive server restarts
COVER_PAGE_FILE = os.path.join('database', 'cover_page.json')

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Dun48130#',
    'database': 'lost_items_db'
}

# Create uploads directory if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def get_db_connection():
    """Create and return database connection"""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        app.logger.info("Database connection established successfully")
        return conn
    except Error as e:
        app.logger.error(f"Error connecting to MySQL: {e}")
        return None


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def is_admin_logged_in():
    """Check if admin is logged in"""
    return session.get('admin_logged_in', False)


def is_user_logged_in():
    """Check if user is logged in"""
    return session.get('user_logged_in', False)


def get_current_user():
    """Get current logged-in user"""
    if is_user_logged_in():
        user_id = session.get('user_id')
        conn = get_db_connection()
        if conn:
            try:
                cursor = conn.cursor(dictionary=True)
                cursor.execute("SELECT * FROM users WHERE user_id = %s", (user_id,))
                user = cursor.fetchone()
                cursor.close()
                conn.close()
                return user
            except Error as e:
                conn.close()
    return None


# ==================== USER REGISTRATION & LOGIN ====================

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if is_user_logged_in():
        return redirect(url_for('user_dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        username = request.form.get('username', '').strip()
        full_name = request.form.get('full_name', '').strip()
        phone = request.form.get('phone', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        # Validation
        if not all([email, username, full_name, password]):
            app.logger.warning(f"Registration attempt with missing fields from IP: {request.remote_addr}")
            flash('Please fill in all required fields.', 'error')
            return render_template('register.html')

        if len(password) < 6:
            app.logger.warning(f"Registration attempt with weak password from IP: {request.remote_addr}")
            flash('Password must be at least 6 characters.', 'error')
            return render_template('register.html')

        if password != confirm_password:
            app.logger.warning(f"Registration attempt with non-matching passwords from IP: {request.remote_addr}")
            flash('Passwords do not match.', 'error')
            return render_template('register.html')

        if len(username) < 3:
            app.logger.warning(f"Registration attempt with short username from IP: {request.remote_addr}")
            flash('Username must be at least 3 characters.', 'error')
            return render_template('register.html')

        conn = get_db_connection()
        if not conn:
            app.logger.error(f"Database connection failed during registration from IP: {request.remote_addr}")
            flash('Database connection error.', 'error')
            return render_template('register.html')

        try:
            cursor = conn.cursor()
            
            # Check if email or username already exists
            cursor.execute("SELECT user_id FROM users WHERE email = %s OR username = %s", (email, username))
            if cursor.fetchone():
                app.logger.warning(f"Registration attempt with duplicate email/username - Email: {email}, Username: {username}, IP: {request.remote_addr}")
                flash('Email or username already registered.', 'error')
                cursor.close()
                conn.close()
                return render_template('register.html')

            # Hash password and insert user
            hashed_password = generate_password_hash(password)
            cursor.execute(
                """INSERT INTO users (email, username, password, full_name, phone) 
                   VALUES (%s, %s, %s, %s, %s)""",
                (email, username, hashed_password, full_name, phone if phone else None)
            )
            conn.commit()
            
            app.logger.info(f"New user registered successfully - Email: {email}, Username: {username}, IP: {request.remote_addr}")
            
            cursor.close()
            conn.close()

            flash('Account created successfully! Please log in.', 'success')
            return redirect(url_for('user_login'))

        except Error as e:
            app.logger.error(f"Database error during registration - Email: {email}, Username: {username}, Error: {e}, IP: {request.remote_addr}")
            conn.close()
            flash('Error creating account. Please try again.', 'error')
            return render_template('register.html')

    return render_template('register.html')


@app.route('/user_login', methods=['GET', 'POST'])
def user_login():
    """User login"""
    if is_user_logged_in():
        return redirect(url_for('user_dashboard'))

    if request.method == 'POST':
        username_or_email = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        if not username_or_email or not password:
            flash('Please enter username/email and password.', 'error')
            return render_template('user_login.html')

        conn = get_db_connection()
        if not conn:
            flash('Database connection error.', 'error')
            return render_template('user_login.html')

        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                """SELECT * FROM users WHERE (email = %s OR username = %s) AND is_active = TRUE""",
                (username_or_email, username_or_email)
            )
            user = cursor.fetchone()
            cursor.close()
            conn.close()

            if user and check_password_hash(user['password'], password):
                session['user_logged_in'] = True
                session['user_id'] = user['user_id']
                session['username'] = user['username']
                flash(f'Welcome back, {user["full_name"]}!', 'success')
                return redirect(url_for('user_dashboard'))
            else:
                flash('Invalid email/username or password.', 'error')
        except Error as e:
            conn.close()
            flash('Database error.', 'error')

    return render_template('user_login.html')


@app.route('/login', methods=['GET', 'POST'])
def smart_login():
    """Smart login - detects if user is admin or regular user"""
    # If already logged in as admin or user, redirect accordingly
    if is_admin_logged_in():
        return redirect(url_for('admin_dashboard'))
    if is_user_logged_in():
        return redirect(url_for('user_dashboard'))

    if request.method == 'POST':
        username_email = request.form.get('username_email', '').strip()
        password = request.form.get('password', '')
        remember = request.form.get('remember', False)

        if not username_email or not password:
            app.logger.warning(f"Login attempt with missing credentials from IP: {request.remote_addr}")
            flash('Please enter username/email and password.', 'error')
            return render_template('login.html')

        # First, check if it's an admin
        conn = get_db_connection()
        if not conn:
            app.logger.error(f"Database connection failed for login attempt from IP: {request.remote_addr}")
            flash('Database connection error.', 'error')
            return render_template('login.html')

        try:
            cursor = conn.cursor(dictionary=True)
            
            # Check admin_users table
            cursor.execute("SELECT admin_id, username, password FROM admin_users WHERE username = %s", (username_email,))
            admin = cursor.fetchone()
            
            if admin and check_password_hash(admin['password'], password):
                # Admin login successful
                session['admin_logged_in'] = True
                session['admin_id'] = admin['admin_id']
                session['admin_username'] = admin['username']
                
                app.logger.info(f"Admin login successful - Username: {admin['username']}, IP: {request.remote_addr}")
                
                # Set remember me cookie if requested
                if remember:
                    session.permanent = True
                    from datetime import timedelta
                    app.permanent_session_lifetime = timedelta(days=7)
                    app.logger.info(f"Remember me enabled for admin: {admin['username']}")
                
                flash(f'Welcome back, Admin {admin["username"]}!', 'success')
                return redirect(url_for('admin_dashboard'))
            
            # If not admin, check regular users table
            cursor.execute(
                """SELECT * FROM users WHERE (email = %s OR username = %s) AND is_active = TRUE""",
                (username_email, username_email)
            )
            user = cursor.fetchone()
            
            if user and check_password_hash(user['password'], password):
                # User login successful
                session['user_logged_in'] = True
                session['user_id'] = user['user_id']
                session['username'] = user['username']
                
                app.logger.info(f"User login successful - Username: {user['username']}, Email: {user['email']}, IP: {request.remote_addr}")
                
                # Set remember me cookie if requested
                if remember:
                    session.permanent = True
                    from datetime import timedelta
                    app.permanent_session_lifetime = timedelta(days=7)
                    app.logger.info(f"Remember me enabled for user: {user['username']}")
                
                flash(f'Welcome back, {user["full_name"]}!', 'success')
                return redirect(url_for('user_dashboard'))
            else:
                # No admin or user found with those credentials
                app.logger.warning(f"Failed login attempt - Username/Email: {username_email}, IP: {request.remote_addr}")
                flash('Invalid username/email or password.', 'error')
            
            cursor.close()
            conn.close()
        except Error as e:
            if conn:
                conn.close()
            app.logger.error(f"Database error during login: {e}, IP: {request.remote_addr}")
            flash('Database error. Please try again.', 'error')

    return render_template('login.html')


@app.route('/user_dashboard')
def user_dashboard():
    """User dashboard"""
    if not is_user_logged_in():
        return redirect(url_for('user_login'))

    user = get_current_user()
    if not user:
        session.clear()
        return redirect(url_for('user_login'))

    conn = get_db_connection()
    if not conn:
        return render_template('user_dashboard.html', user=user, stats={}, items=[])

    try:
        cursor = conn.cursor(dictionary=True)
        
        # Get stats for this user
        cursor.execute("""SELECT 
            COUNT(*) as total_lost,
            SUM(CASE WHEN status = 'Pending' THEN 1 ELSE 0 END) as pending,
            SUM(CASE WHEN status = 'Found' THEN 1 ELSE 0 END) as found,
            SUM(CASE WHEN status = 'Returned' THEN 1 ELSE 0 END) as returned
            FROM lost_items WHERE user_id = %s""", (user['user_id'],))
        stats = cursor.fetchone()

        # Get user's lost items
        cursor.execute("""SELECT * FROM lost_items WHERE user_id = %s ORDER BY date_reported DESC LIMIT 10""", 
                      (user['user_id'],))
        items = cursor.fetchall()

        cursor.close()
        conn.close()

        return render_template('user_dashboard.html', user=user, stats=stats, items=items)
    except Error as e:
        conn.close()
        return render_template('user_dashboard.html', user=user, stats={}, items=[])


@app.route('/user_profile', methods=['GET', 'POST'])
def user_profile():
    """User profile management"""
    if not is_user_logged_in():
        return redirect(url_for('user_login'))

    user = get_current_user()
    if not user:
        session.clear()
        return redirect(url_for('user_login'))

    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        phone = request.form.get('phone', '').strip()
        bio = request.form.get('bio', '').strip()

        if not full_name:
            flash('Full name is required.', 'error')
            return render_template('user_profile.html', user=user)

        conn = get_db_connection()
        if not conn:
            flash('Database connection error.', 'error')
            return render_template('user_profile.html', user=user)

        try:
            cursor = conn.cursor()
            
            # Handle profile picture upload
            profile_picture = user['profile_picture']
            if 'profile_picture' in request.files:
                file = request.files['profile_picture']
                if file and file.filename and allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    timestamp = str(int(datetime.now().timestamp()))
                    filename = f"profile_{user['user_id']}_{timestamp}_{filename}"
                    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    file.save(filepath)
                    profile_picture = filename

            # Update user profile
            cursor.execute("""UPDATE users 
                            SET full_name = %s, phone = %s, bio = %s, profile_picture = %s 
                            WHERE user_id = %s""",
                          (full_name, phone if phone else None, bio if bio else None, 
                           profile_picture, user['user_id']))
            conn.commit()
            cursor.close()
            conn.close()

            flash('Profile updated successfully!', 'success')
            return redirect(url_for('user_dashboard'))

        except Error as e:
            conn.close()
            flash('Error updating profile.', 'error')
            return render_template('user_profile.html', user=user)

    return render_template('user_profile.html', user=user)


@app.route('/user_lost_items')
def user_lost_items():
    """View user's lost items"""
    if not is_user_logged_in():
        return redirect(url_for('user_login'))

    user = get_current_user()
    if not user:
        session.clear()
        return redirect(url_for('user_login'))

    conn = get_db_connection()
    if not conn:
        return render_template('view_lost_items.html', items=[])

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""SELECT * FROM lost_items WHERE user_id = %s ORDER BY date_reported DESC""",
                      (user['user_id'],))
        items = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template('view_lost_items.html', items=items, user_items=True)
    except Error as e:
        conn.close()
        return render_template('view_lost_items.html', items=[])


@app.route('/change_password', methods=['POST'])
def change_password():
    """Change user password"""
    if not is_user_logged_in():
        return redirect(url_for('user_login'))

    user = get_current_user()
    if not user:
        session.clear()
        return redirect(url_for('user_login'))

    current_password = request.form.get('current_password', '')
    new_password = request.form.get('new_password', '')
    confirm_password = request.form.get('confirm_password', '')

    if not check_password_hash(user['password'], current_password):
        flash('Current password is incorrect.', 'error')
        return redirect(url_for('user_profile'))

    if len(new_password) < 6:
        flash('New password must be at least 6 characters.', 'error')
        return redirect(url_for('user_profile'))

    if new_password != confirm_password:
        flash('Passwords do not match.', 'error')
        return redirect(url_for('user_profile'))

    conn = get_db_connection()
    if not conn:
        flash('Database connection error.', 'error')
        return redirect(url_for('user_profile'))

    try:
        cursor = conn.cursor()
        hashed_password = generate_password_hash(new_password)
        cursor.execute("UPDATE users SET password = %s WHERE user_id = %s",
                      (hashed_password, user['user_id']))
        conn.commit()
        cursor.close()
        conn.close()

        flash('Password changed successfully!', 'success')
        return redirect(url_for('user_profile'))

    except Error as e:
        conn.close()
        flash('Error changing password.', 'error')
        return redirect(url_for('user_profile'))


@app.route('/user_logout')
def user_logout():
    """User logout"""
    username = session.get('username', 'Unknown')
    app.logger.info(f"User logout - Username: {username}, IP: {request.remote_addr}")
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))


# ==================== PUBLIC ROUTES ====================

@app.route('/')
def index():
    """Home page - Report lost item form"""
    return render_template('index.html')


@app.route('/submit_lost_item', methods=['POST'])
def submit_lost_item():
    """Process lost item submission"""
    # Get form data
    item_name = request.form.get('item_name', '').strip()
    description = request.form.get('description', '').strip()
    location_lost = request.form.get('location_lost', '').strip()
    date_lost = request.form.get('date_lost', '')
    owner_name = request.form.get('owner_name', '').strip()
    owner_contact = request.form.get('owner_contact', '').strip()

    # Validate required fields
    if not all([item_name, location_lost, date_lost, owner_name, owner_contact]):
        flash('Please fill in all required fields.', 'error')
        return redirect(url_for('index'))

    # Handle image upload
    image_url = None
    if 'image' in request.files:
        file = request.files['image']
        if file and file.filename and allowed_file(file.filename):
            try:
                filename = secure_filename(file.filename)
                timestamp = str(int(datetime.now().timestamp()))
                filename = f"{timestamp}_{filename}"
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                image_url = os.path.join(UPLOAD_FOLDER, filename).replace('\\', '/')
            except Exception as e:
                print(f"Error uploading file: {e}")
                flash('Error uploading image. Continuing without image.', 'warning')

    # Insert into database
    conn = get_db_connection()
    if not conn:
        flash('Database connection error. Please try again.', 'error')
        return redirect(url_for('index'))

    try:
        cursor = conn.cursor()
        # Get user_id if logged in
        user_id = session.get('user_id') if is_user_logged_in() else None
        
        query = """INSERT INTO lost_items 
                   (user_id, item_name, description, location_lost, date_lost, owner_name, owner_contact, image_url) 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"""
        cursor.execute(query, (user_id, item_name, description, location_lost, date_lost, 
                               owner_name, owner_contact, image_url))
        conn.commit()
        cursor.close()
        conn.close()
        flash('Your lost item has been reported successfully!', 'success')
        return redirect(url_for('index'))
    except Error as e:
        print(f"Database Error submitting lost item: {e}")
        print(f"SQL Error Details: {str(e)}")
        if conn:
            conn.close()
        
        # Check for specific error messages
        error_msg = str(e).lower()
        if 'column' in error_msg or 'unknown column' in error_msg:
            flash('Database schema error. Please contact administrator.', 'error')
        elif 'connection' in error_msg:
            flash('Database connection lost. Please try again.', 'error')
        else:
            flash(f'Error submitting report: {str(e)}', 'error')
        return redirect(url_for('index'))
    except Exception as e:
        print(f"Unexpected Error submitting lost item: {e}")
        if conn:
            try:
                conn.close()
            except:
                pass
        flash(f'Unexpected error: {str(e)}', 'error')
        return redirect(url_for('index'))


@app.route('/view_lost_items')
def view_lost_items():
    """View all lost items with filters"""
    status_filter = request.args.get('status', '')
    location_filter = request.args.get('location', '')
    search_query = request.args.get('search', '')

    conn = get_db_connection()
    if not conn:
        return render_template('view_lost_items.html', items=[])

    try:
        cursor = conn.cursor(dictionary=True)
        query = "SELECT * FROM lost_items WHERE 1=1"
        params = []

        if status_filter and status_filter in ['Pending', 'Found', 'Returned']:
            query += " AND status = %s"
            params.append(status_filter)

        if location_filter:
            query += " AND location_lost LIKE %s"
            params.append(f"%{location_filter}%")

        if search_query:
            query += " AND (item_name LIKE %s OR description LIKE %s)"
            params.extend([f"%{search_query}%", f"%{search_query}%"])

        query += " ORDER BY date_reported DESC"

        cursor.execute(query, params)
        items = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template('view_lost_items.html', items=items, 
                             status_filter=status_filter, location_filter=location_filter, 
                             search_query=search_query)
    except Error as e:
        conn.close()
        return render_template('view_lost_items.html', items=[])


@app.route('/found_item_form/<int:item_id>')
def found_item_form(item_id):
    """Form to report found item"""
    conn = get_db_connection()
    if not conn:
        flash('Database connection error.', 'error')
        return redirect(url_for('view_lost_items'))

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM lost_items WHERE id = %s", (item_id,))
        item = cursor.fetchone()
        cursor.close()
        conn.close()

        if not item:
            flash('Item not found.', 'error')
            return redirect(url_for('view_lost_items'))

        return render_template('found_item_form.html', item=item)
    except Error as e:
        conn.close()
        flash('Error loading item.', 'error')
        return redirect(url_for('view_lost_items'))


@app.route('/submit_found', methods=['POST'])
def submit_found():
    """Process found item submission"""
    lost_item_id = request.form.get('lost_item_id', type=int)
    finder_name = request.form.get('finder_name', '').strip()
    finder_contact = request.form.get('finder_contact', '').strip()
    message = request.form.get('message', '').strip()

    if not all([lost_item_id, finder_name, finder_contact]):
        flash('Please fill in all required fields.', 'error')
        return redirect(url_for('found_item_form', item_id=lost_item_id))

    conn = get_db_connection()
    if not conn:
        flash('Database connection error.', 'error')
        return redirect(url_for('view_lost_items'))

    try:
        cursor = conn.cursor()
        
        # Verify item exists
        cursor.execute("SELECT id FROM lost_items WHERE id = %s", (lost_item_id,))
        if not cursor.fetchone():
            cursor.close()
            conn.close()
            flash('Item not found.', 'error')
            return redirect(url_for('view_lost_items'))

        # Insert found notification
        cursor.execute("""INSERT INTO found_notifications 
                          (lost_item_id, finder_name, finder_contact, message) 
                          VALUES (%s, %s, %s, %s)""",
                       (lost_item_id, finder_name, finder_contact, message))
        
        # Update item status to Found
        cursor.execute("UPDATE lost_items SET status = 'Found' WHERE id = %s", (lost_item_id,))
        
        conn.commit()
        cursor.close()
        conn.close()
        flash('Thank you! Your report has been submitted. The owner will be notified.', 'success')
        return redirect(url_for('found_item_form', item_id=lost_item_id))
    except Error as e:
        conn.close()
        flash('Error submitting report.', 'error')
        return redirect(url_for('found_item_form', item_id=lost_item_id))


# ==================== ADMIN ROUTES ====================

@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    """Admin login page"""
    if is_admin_logged_in():
        return redirect(url_for('admin_dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        if not username or not password:
            flash('Please enter both username and password.', 'error')
            return render_template('admin_login.html')

        conn = get_db_connection()
        if not conn:
            flash('Database connection error.', 'error')
            return render_template('admin_login.html')

        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT admin_id, username, password FROM admin_users WHERE username = %s", (username,))
            admin = cursor.fetchone()
            cursor.close()
            conn.close()

            if admin and check_password_hash(admin['password'], password):
                session['admin_logged_in'] = True
                session['admin_id'] = admin['admin_id']
                session['admin_username'] = admin['username']
                return redirect(url_for('admin_dashboard'))
            else:
                flash('Invalid username or password.', 'error')
        except Error as e:
            conn.close()
            flash('Database error.', 'error')

    return render_template('admin_login.html')


@app.route('/admin_dashboard')
def admin_dashboard():
    """Admin dashboard"""
    if not is_admin_logged_in():
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    if not conn:
        return render_template('admin_dashboard.html', stats={}, items=[], notification_count=0)

    try:
        cursor = conn.cursor(dictionary=True)
        
        # Get statistics
        cursor.execute("""SELECT 
            COUNT(*) as total_items,
            SUM(CASE WHEN status = 'Pending' THEN 1 ELSE 0 END) as pending,
            SUM(CASE WHEN status = 'Found' THEN 1 ELSE 0 END) as found,
            SUM(CASE WHEN status = 'Returned' THEN 1 ELSE 0 END) as returned
            FROM lost_items""")
        stats = cursor.fetchone()

        # Get notification count
        cursor.execute("SELECT COUNT(*) as count FROM found_notifications")
        notif_result = cursor.fetchone()
        notification_count = notif_result['count'] if notif_result else 0

        # Get all items
        cursor.execute("SELECT * FROM lost_items ORDER BY date_reported DESC")
        items = cursor.fetchall()

        cursor.close()
        conn.close()
        
        # Get processed notifications from session if any
        processed_notifications = session.pop('processed_notifications', None)
        
        return render_template('admin_dashboard.html', 
                             stats=stats, 
                             items=items, 
                             notification_count=notification_count,
                             processed_notifications=processed_notifications)
    except Error as e:
        conn.close()
        return render_template('admin_dashboard.html', stats={}, items=[], notification_count=0, processed_notifications=None)


@app.route('/update_status', methods=['POST'])
def update_status():
    """Update item status"""
    if not is_admin_logged_in():
        return redirect(url_for('admin_login'))

    item_id = request.form.get('item_id', type=int)
    status = request.form.get('status', '')

    if not item_id or status not in ['Pending', 'Found', 'Returned']:
        flash('Invalid request.', 'error')
        return redirect(url_for('admin_dashboard'))

    conn = get_db_connection()
    if not conn:
        flash('Database connection error.', 'error')
        return redirect(url_for('admin_dashboard'))

    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE lost_items SET status = %s WHERE id = %s", (status, item_id))
        conn.commit()
        cursor.close()
        conn.close()
        flash('Status updated successfully.', 'success')
    except Error as e:
        conn.close()
        flash('Error updating status.', 'error')

    return redirect(url_for('admin_dashboard'))


@app.route('/process_found_items', methods=['POST'])
def process_found_items():
    """Process found items using MySQL cursor stored procedure"""
    if not is_admin_logged_in():
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    if not conn:
        flash('Database connection error.', 'error')
        return redirect(url_for('admin_dashboard'))

    try:
        cursor = conn.cursor(dictionary=True)
        
        # Call the stored procedure with cursor
        cursor.callproc('notify_owners')
        
        # Get results from the stored procedure
        notifications = []
        for result in cursor.stored_results():
            notifications = result.fetchall()
        
        cursor.close()
        conn.close()
        
        if notifications:
            # Store notifications in session to display on dashboard
            session['processed_notifications'] = notifications
            flash(f'Successfully processed {len(notifications)} found item(s)!', 'success')
        else:
            flash('No found items to process.', 'info')
        
        return redirect(url_for('admin_dashboard'))
    except Error as e:
        conn.close()
        flash(f'Error processing found items: {str(e)}', 'error')
        return redirect(url_for('admin_dashboard'))


@app.route('/notifications')
def notifications():
    """View found notifications"""
    if not is_admin_logged_in():
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    if not conn:
        return render_template('notifications.html', notifications=[])

    try:
        cursor = conn.cursor(dictionary=True)
        query = """SELECT fn.*, li.item_name, li.owner_name, li.owner_contact, li.location_lost 
                   FROM found_notifications fn 
                   JOIN lost_items li ON fn.lost_item_id = li.id 
                   ORDER BY fn.date_found DESC"""
        cursor.execute(query)
        notifications = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template('notifications.html', notifications=notifications)
    except Error as e:
        conn.close()
        return render_template('notifications.html', notifications=[])


@app.route('/admin_logout')
def admin_logout():
    """Admin logout"""
    admin_username = session.get('admin_username', 'Unknown')
    app.logger.info(f"Admin logout - Username: {admin_username}, IP: {request.remote_addr}")
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('admin_login'))


@app.route('/admin_upload_logo', methods=['GET', 'POST'])
def admin_upload_logo():
    """Allow admin to upload site logo"""
    if not is_admin_logged_in():
        return redirect(url_for('admin_login'))

    if request.method == 'POST':
        if 'logo' not in request.files:
            flash('No file part.', 'error')
            return redirect(url_for('admin_upload_logo'))

        file = request.files['logo']
        if file and file.filename and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            ext = filename.rsplit('.', 1)[1].lower()
            # Save as site_logo.<ext> (overwrite any existing)
            save_name = f"site_logo.{ext}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], save_name)
            try:
                file.save(filepath)
                flash('Site logo uploaded successfully!', 'success')
            except Exception as e:
                flash('Error saving logo file.', 'error')
        else:
            flash('Invalid file. Allowed: png, jpg, jpeg, gif', 'error')

        return redirect(url_for('admin_dashboard'))

    # GET: render simple upload form
    return render_template('admin_upload_logo.html')


# ==================== STATIC FILES ====================

@app.route('/admin_report_item', methods=['GET', 'POST'])
def admin_report_item():
    """Admin report lost item"""
    if not is_admin_logged_in():
        return redirect(url_for('admin_login'))

    if request.method == 'POST':
        item_name = request.form.get('item_name', '').strip()
        description = request.form.get('description', '').strip()
        location_lost = request.form.get('location_lost', '').strip()
        date_lost = request.form.get('date_lost', '')
        owner_name = request.form.get('owner_name', '').strip()
        owner_contact = request.form.get('owner_contact', '').strip()

        if not all([item_name, location_lost, date_lost, owner_name, owner_contact]):
            flash('Please fill in all required fields.', 'error')
            return render_template('admin_report_item.html')

        # Handle image upload
        image_url = None
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename and allowed_file(file.filename):
                try:
                    filename = secure_filename(file.filename)
                    timestamp = str(int(datetime.now().timestamp()))
                    filename = f"{timestamp}_{filename}"
                    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    file.save(filepath)
                    image_url = os.path.join(UPLOAD_FOLDER, filename).replace('\\', '/')
                except Exception as e:
                    flash('Error uploading image.', 'warning')

        conn = get_db_connection()
        if not conn:
            flash('Database connection error.', 'error')
            return render_template('admin_report_item.html')

        try:
            cursor = conn.cursor()
            query = """INSERT INTO lost_items 
                       (item_name, description, location_lost, date_lost, owner_name, owner_contact, image_url) 
                       VALUES (%s, %s, %s, %s, %s, %s, %s)"""
            cursor.execute(query, (item_name, description, location_lost, date_lost, 
                                   owner_name, owner_contact, image_url))
            conn.commit()
            cursor.close()
            conn.close()
            flash('Lost item reported successfully!', 'success')
            return redirect(url_for('admin_dashboard'))
        except Error as e:
            conn.close()
            flash('Error reporting item.', 'error')
            return render_template('admin_report_item.html')

    return render_template('admin_report_item.html')


@app.route('/admin_manage_items')
def admin_manage_items():
    """Admin manage lost items"""
    if not is_admin_logged_in():
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    if not conn:
        return render_template('admin_manage_items.html', items=[])

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM lost_items ORDER BY date_reported DESC")
        items = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template('admin_manage_items.html', items=items)
    except Error as e:
        conn.close()
        return render_template('admin_manage_items.html', items=[])


@app.route('/admin_edit_item/<int:item_id>', methods=['GET', 'POST'])
def admin_edit_item(item_id):
    """Admin edit lost item"""
    if not is_admin_logged_in():
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    if not conn:
        flash('Database connection error.', 'error')
        return redirect(url_for('admin_manage_items'))

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM lost_items WHERE id = %s", (item_id,))
        item = cursor.fetchone()

        if not item:
            flash('Item not found.', 'error')
            cursor.close()
            conn.close()
            return redirect(url_for('admin_manage_items'))

        if request.method == 'POST':
            item_name = request.form.get('item_name', '').strip()
            description = request.form.get('description', '').strip()
            location_lost = request.form.get('location_lost', '').strip()
            date_lost = request.form.get('date_lost', '')
            owner_name = request.form.get('owner_name', '').strip()
            owner_contact = request.form.get('owner_contact', '').strip()
            status = request.form.get('status', 'Pending')

            if not all([item_name, location_lost, date_lost, owner_name, owner_contact]):
                flash('Please fill in all required fields.', 'error')
                return render_template('admin_edit_item.html', item=item)

            image_url = item['image_url']
            if 'image' in request.files:
                file = request.files['image']
                if file and file.filename and allowed_file(file.filename):
                    try:
                        filename = secure_filename(file.filename)
                        timestamp = str(int(datetime.now().timestamp()))
                        filename = f"{timestamp}_{filename}"
                        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                        file.save(filepath)
                        image_url = os.path.join(UPLOAD_FOLDER, filename).replace('\\', '/')
                    except Exception as e:
                        flash('Error uploading image.', 'warning')

            cursor.execute("""UPDATE lost_items 
                            SET item_name = %s, description = %s, location_lost = %s, 
                                date_lost = %s, owner_name = %s, owner_contact = %s, 
                                status = %s, image_url = %s 
                            WHERE id = %s""",
                          (item_name, description, location_lost, date_lost, owner_name, 
                           owner_contact, status, image_url, item_id))
            conn.commit()
            cursor.close()
            conn.close()

            flash('Item updated successfully!', 'success')
            return redirect(url_for('admin_manage_items'))

        cursor.close()
        conn.close()
        return render_template('admin_edit_item.html', item=item)
    except Error as e:
        conn.close()
        flash('Database error.', 'error')
        return redirect(url_for('admin_manage_items'))


@app.route('/admin_delete_item/<int:item_id>', methods=['POST'])
def admin_delete_item(item_id):
    """Admin delete lost item"""
    if not is_admin_logged_in():
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    if not conn:
        flash('Database connection error.', 'error')
        return redirect(url_for('admin_manage_items'))

    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM lost_items WHERE id = %s", (item_id,))
        conn.commit()
        cursor.close()
        conn.close()
        flash('Item deleted successfully!', 'success')
    except Error as e:
        conn.close()
        flash('Error deleting item.', 'error')

    return redirect(url_for('admin_manage_items'))


@app.route('/admin_users')
def admin_users():
    """Admin manage users"""
    if not is_admin_logged_in():
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    if not conn:
        return render_template('admin_users.html', users=[])

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT user_id, email, username, full_name, phone, is_active, created_at FROM users ORDER BY created_at DESC")
        users = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template('admin_users.html', users=users)
    except Error as e:
        conn.close()
        return render_template('admin_users.html', users=[])


@app.route('/admin_edit_user/<int:user_id>', methods=['GET', 'POST'])
def admin_edit_user(user_id):
    """Admin edit user profile"""
    if not is_admin_logged_in():
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    if not conn:
        flash('Database connection error.', 'error')
        return redirect(url_for('admin_users'))

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE user_id = %s", (user_id,))
        user = cursor.fetchone()

        if not user:
            flash('User not found.', 'error')
            cursor.close()
            conn.close()
            return redirect(url_for('admin_users'))

        if request.method == 'POST':
            full_name = request.form.get('full_name', '').strip()
            phone = request.form.get('phone', '').strip()
            is_active = request.form.get('is_active', 'on') == 'on'

            if not full_name:
                flash('Full name is required.', 'error')
                return render_template('admin_edit_user.html', user=user)

            cursor.execute("""UPDATE users 
                            SET full_name = %s, phone = %s, is_active = %s 
                            WHERE user_id = %s""",
                          (full_name, phone if phone else None, is_active, user_id))
            conn.commit()
            cursor.close()
            conn.close()

            flash('User updated successfully!', 'success')
            return redirect(url_for('admin_users'))

        cursor.close()
        conn.close()
        return render_template('admin_edit_user.html', user=user)
    except Error as e:
        conn.close()
        flash('Database error.', 'error')
        return redirect(url_for('admin_users'))


@app.route('/admin_delete_user/<int:user_id>', methods=['POST'])
def admin_delete_user(user_id):
    """Admin delete user"""
    if not is_admin_logged_in():
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    if not conn:
        flash('Database connection error.', 'error')
        return redirect(url_for('admin_users'))

    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM users WHERE user_id = %s", (user_id,))
        conn.commit()
        cursor.close()
        conn.close()
        flash('User deleted successfully!', 'success')
    except Error as e:
        conn.close()
        flash('Error deleting user.', 'error')

    return redirect(url_for('admin_users'))


@app.route('/admin_cover_page', methods=['GET', 'POST'])
def admin_cover_page():
    """Admin manage cover page"""
    if not is_admin_logged_in():
        return redirect(url_for('admin_login'))
    # Default cover page settings
    cover_data = {
        'title': 'MMU Lost Items Tracking System',
        'subtitle': 'Help the MMU community find their lost belongings',
        'description': 'Report and track lost items at Multimedia University',
        'background_color': '#1a472a',
        'text_color': '#ffffff'
    }

    # Try to load persisted cover data from file
    try:
        if os.path.exists(COVER_PAGE_FILE):
            with open(COVER_PAGE_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, dict):
                    cover_data.update(data)
    except Exception as e:
        app.logger.warning(f"Failed to load cover page file: {e}")

    if request.method == 'POST':
        cover_data['title'] = request.form.get('title', cover_data['title']).strip()
        cover_data['subtitle'] = request.form.get('subtitle', cover_data['subtitle']).strip()
        cover_data['description'] = request.form.get('description', cover_data['description']).strip()
        cover_data['background_color'] = request.form.get('background_color', cover_data['background_color']).strip()
        cover_data['text_color'] = request.form.get('text_color', cover_data['text_color']).strip()

        # Persist to JSON file so changes survive restarts
        try:
            os.makedirs(os.path.dirname(COVER_PAGE_FILE), exist_ok=True)
            with open(COVER_PAGE_FILE, 'w', encoding='utf-8') as f:
                json.dump(cover_data, f, ensure_ascii=False, indent=2)
            flash('Cover page updated successfully!', 'success')
        except Exception as e:
            app.logger.error(f"Error saving cover page file: {e}")
            flash('Error saving cover page.', 'error')

        # Also store in session for immediate preview
        session['cover_page_data'] = cover_data
        return redirect(url_for('admin_cover_page'))

    # Merge any session preview data (not persisted) on top
    if 'cover_page_data' in session:
        cover_data.update(session['cover_page_data'])

    return render_template('admin_cover_page.html', cover=cover_data)


@app.route('/uploads/<filename>')
def uploaded_file(filename):
    """Serve uploaded files"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

