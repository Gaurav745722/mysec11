from flask import Flask, request, jsonify, send_from_directory, send_file, session, redirect, url_for
from flask_cors import CORS
from pymongo import MongoClient
from datetime import datetime
import os
import re
from dotenv import load_dotenv
from functools import wraps
import bcrypt
import logging

# Load environment variables from .env file
load_dotenv()

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')

# Get the directory where app.py is located
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__, static_folder=None)
app.secret_key = os.getenv('SECRET_KEY', 'your-secret-key-change-this-in-production')
CORS(app)  # Enable CORS for frontend requests

@app.before_request
def _log_request():
    logging.info("REQ %s %s CT=%s", request.method, request.path, request.headers.get('Content-Type'))

@app.after_request
def _log_response(resp):
    logging.info("RES %s %s %s", request.method, request.path, resp.status)
    return resp

@app.errorhandler(Exception)
def _handle_error(e):
    logging.exception("Unhandled exception")
    return jsonify({'success': False, 'message': 'Internal server error'}), 500

# MongoDB connection configuration
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
DB_NAME = os.getenv('DB_NAME', 'tour_db')  # Default database name
COLLECTION_NAME = 'contact'
USERS_COLLECTION = 'users'

# Connect to MongoDB
try:
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    collection = db[COLLECTION_NAME]
    users_collection = db[USERS_COLLECTION]
    logging.info("Connected to MongoDB: %s", DB_NAME)
except Exception as e:
    logging.exception("Error connecting to MongoDB")
    collection = None
    users_collection = None


def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_phone(phone):
    """Validate phone number (basic validation)"""
    # Remove spaces, dashes, and parentheses
    phone_clean = re.sub(r'[\s\-\(\)]', '', phone)
    # Check if it contains only digits and optional + at start
    return re.match(r'^\+?[0-9]{10,15}$', phone_clean) is not None


def sanitize_input(text):
    """Basic input sanitization to prevent XSS"""
    if not text:
        return ""
    # Remove potentially harmful characters
    text = text.strip()
    # Replace HTML special characters
    text = text.replace('<', '&lt;').replace('>', '&gt;')
    return text


def login_required(f):
    """Decorator to require login for protected routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login_page'))
        return f(*args, **kwargs)
    return decorated_function


@app.route('/contact', methods=['POST'])
def contact():
    """Handle contact form submission"""
    try:
        print(f"\n📥 Contact form submission received")
        print(f"Request method: {request.method}")
        print(f"Content-Type: {request.content_type}")
        print(f"Form data: {dict(request.form)}")
        
        # Get form data
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        subject = request.form.get('subject', '').strip()
        message = request.form.get('message', '').strip()
        
        print(f"Extracted data - Name: {name}, Email: {email}, Phone: {phone}, Subject: {subject}")
        
        # Validate required fields
        if not name or not email or not phone or not subject or not message:
            return jsonify({
                'success': False,
                'message': 'All fields are required'
            }), 400
        
        # Validate email format
        if not validate_email(email):
            return jsonify({
                'success': False,
                'message': 'Invalid email format'
            }), 400
        
        # Validate phone number
        if not validate_phone(phone):
            return jsonify({
                'success': False,
                'message': 'Invalid phone number format'
            }), 400
        
        # Sanitize inputs
        name = sanitize_input(name)
        subject = sanitize_input(subject)
        message = sanitize_input(message)
        
        # Create document for MongoDB
        contact_data = {
            'name': name,
            'email': email,
            'phone': phone,
            'subject': subject,
            'message': message,
            'created_at': datetime.now(),
            'ip_address': request.remote_addr
        }
        
        # Insert into MongoDB
        if collection is not None:
            try:
                result = collection.insert_one(contact_data)
                print(f"✅ Contact form data saved to database. ID: {result.inserted_id}")
                return jsonify({
                    'success': True,
                    'message': 'We will contact you soon!',
                    'id': str(result.inserted_id)
                }), 200
            except Exception as db_error:
                print(f"❌ Database insertion error: {db_error}")
                return jsonify({
                    'success': False,
                    'message': f'Database error: {str(db_error)}'
                }), 500
        else:
            print("❌ Collection is None - Database not connected")
            return jsonify({
                'success': False,
                'message': 'Database connection error. Please try again later.'
            }), 500
            
    except Exception as e:
        print(f"❌ Error processing contact form: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'message': 'An error occurred. Please try again later.'
        }), 500


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    try:
        if collection is not None:
            # Test MongoDB connection
            client.admin.command('ping')
            return jsonify({
                'status': 'healthy',
                'database': 'connected'
            }), 200
        else:
            return jsonify({
                'status': 'unhealthy',
                'database': 'disconnected'
            }), 503
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'error': str(e)
        }), 503


# Serve static files
@app.route('/css/<path:filename>')
def serve_css(filename):
    """Serve CSS files"""
    return send_from_directory(os.path.join(BASE_DIR, 'css'), filename)


@app.route('/js/<path:filename>')
def serve_js(filename):
    """Serve JavaScript files"""
    return send_from_directory(os.path.join(BASE_DIR, 'js'), filename)


@app.route('/images/<path:filename>')
def serve_images(filename):
    """Serve image files"""
    return send_from_directory(os.path.join(BASE_DIR, 'images'), filename)


@app.route('/login')
def login_page():
    """Serve the login page"""
    if 'user_id' in session:
        return redirect(url_for('index'))
    return send_file(os.path.join(BASE_DIR, 'login.html'))


@app.route('/signup')
def signup_page():
    """Serve the signup page"""
    if 'user_id' in session:
        return redirect(url_for('index'))
    return send_file(os.path.join(BASE_DIR, 'signup.html'))


@app.route('/api/signup', methods=['POST'])
def signup():
    """Handle user signup"""
    try:
        print(f"\n📥 Signup request received")
        print(f"Request method: {request.method}")
        print(f"Content-Type: {request.content_type}")
        print(f"Form data: {dict(request.form)}")
        
        if users_collection is None:
            print("❌ users_collection is None - Database not connected")
            return jsonify({
                'success': False,
                'message': 'Database connection error. Please try again later.'
            }), 500

        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        phone = request.form.get('phone', '').strip()
        password = request.form.get('password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()
        
        print(f"Extracted data - Name: {name}, Email: {email}, Phone: {phone}, Password length: {len(password)}, Confirm password length: {len(confirm_password)}")

        # Validate required fields
        if not name or not email or not phone or not password:
            return jsonify({
                'success': False,
                'message': 'All fields are required'
            }), 400

        # Validate email format
        if not validate_email(email):
            return jsonify({
                'success': False,
                'message': 'Invalid email format'
            }), 400

        # Validate phone number
        if not validate_phone(phone):
            return jsonify({
                'success': False,
                'message': 'Invalid phone number format'
            }), 400

        # Check password length
        if len(password) < 6:
            return jsonify({
                'success': False,
                'message': 'Password must be at least 6 characters long'
            }), 400

        # Check password match
        if password != confirm_password:
            return jsonify({
                'success': False,
                'message': 'Passwords do not match'
            }), 400

        # Check if user already exists
        existing_user = users_collection.find_one({'email': email})
        if existing_user:
            return jsonify({
                'success': False,
                'message': 'Email already registered. Please login instead.'
            }), 400

        # Hash password
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

        # Create user document
        user_data = {
            'name': sanitize_input(name),
            'email': email,
            'phone': phone,
            'password': hashed_password,
            'created_at': datetime.now()
        }

        # Insert user into MongoDB
        try:
            print(f"Attempting to insert user into database...")
            print(f"User data (without password): name={user_data['name']}, email={user_data['email']}, phone={user_data['phone']}")
            result = users_collection.insert_one(user_data)
            print(f"✅ User registered successfully. ID: {result.inserted_id}, Email: {email}")
            
            # Verify the user was inserted
            inserted_user = users_collection.find_one({'_id': result.inserted_id})
            if inserted_user:
                print(f"✅ Verified: User found in database with email: {inserted_user.get('email')}")
            else:
                print(f"⚠️ Warning: User inserted but not found when verifying")
            
            return jsonify({
                'success': True,
                'message': 'Account created successfully! Redirecting to login...'
            }), 200
        except Exception as db_error:
            print(f"❌ Database insertion error during signup: {db_error}")
            import traceback
            traceback.print_exc()
            return jsonify({
                'success': False,
                'message': f'Database error: {str(db_error)}'
            }), 500

    except Exception as e:
        print(f"❌ Error processing signup: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'message': 'An error occurred. Please try again later.'
        }), 500


@app.route('/api/login', methods=['POST'])
def login():
    """Handle user login"""
    try:
        if users_collection is None:
            return jsonify({
                'success': False,
                'message': 'Database connection error. Please try again later.'
            }), 500

        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '').strip()

        # Validate required fields
        if not email or not password:
            return jsonify({
                'success': False,
                'message': 'Email and password are required'
            }), 400

        # Validate email format
        if not validate_email(email):
            return jsonify({
                'success': False,
                'message': 'Invalid email format'
            }), 400

        # Find user by email
        user = users_collection.find_one({'email': email})
        if not user:
            return jsonify({
                'success': False,
                'message': 'Invalid email or password'
            }), 401

        # Verify password
        if not bcrypt.checkpw(password.encode('utf-8'), user['password']):
            return jsonify({
                'success': False,
                'message': 'Invalid email or password'
            }), 401

        # Set session
        session['user_id'] = str(user['_id'])
        session['user_email'] = user['email']
        session['user_name'] = user['name']

        return jsonify({
            'success': True,
            'message': 'Login successful!',
            'user': {
                'name': user['name'],
                'email': user['email']
            }
        }), 200

    except Exception as e:
        print(f"Error processing login: {e}")
        return jsonify({
            'success': False,
            'message': 'An error occurred. Please try again later.'
        }), 500


@app.route('/api/logout', methods=['POST'])
def logout():
    """Handle user logout"""
    session.clear()
    return jsonify({
        'success': True,
        'message': 'Logged out successfully'
    }), 200


@app.route('/api/debug/db-status', methods=['GET'])
def debug_db_status():
    """Debug endpoint to check database status and data"""
    try:
        if collection is None or users_collection is None:
            return jsonify({
                'error': 'Database not connected',
                'collection': collection is None,
                'users_collection': users_collection is None
            }), 500
        
        # Count documents in collections
        contact_count = collection.count_documents({})
        users_count = users_collection.count_documents({})
        
        # Get recent contacts (last 5)
        recent_contacts = list(collection.find().sort('created_at', -1).limit(5))
        # Remove ObjectId and datetime for JSON serialization
        for contact in recent_contacts:
            contact['_id'] = str(contact['_id'])
            if 'created_at' in contact:
                contact['created_at'] = contact['created_at'].isoformat()
        
        return jsonify({
            'database': DB_NAME,
            'status': 'connected',
            'collections': {
                'contact': {
                    'count': contact_count,
                    'recent': recent_contacts
                },
                'users': {
                    'count': users_count
                }
            }
        }), 200
    except Exception as e:
        return jsonify({
            'error': str(e),
            'database': DB_NAME
        }), 500


@app.route('/')
@login_required
def index():
    """Serve the main HTML file (protected route)"""
    return send_file(os.path.join(BASE_DIR, 'index.html'))


if __name__ == '__main__':
    print("=" * 50)
    print("Tour & Travel Project Server Starting...")
    print("=" * 50)
    print(f"Frontend: http://localhost:5000")
    print(f"API: http://localhost:5000/contact")
    print(f"Health Check: http://localhost:5000/health")
    print("=" * 50)
    CORS(app,
     supports_credentials=True,
     resources={r"/*": {"origins": [
         "http://localhost:5000",
         "http://127.0.0.1:5000",
         "http://localhost:5500",
         "http://127.0.0.1:5500",
         "http://localhost:5173",
         "null"
     ]}},
     allow_headers=["Content-Type"],
     methods=["GET", "POST", "OPTIONS"])  # Enable credentialed CORS for common local dev origins and file://5000/health")
    app.run(debug=True, host='0.0.0.0', port=5000)
