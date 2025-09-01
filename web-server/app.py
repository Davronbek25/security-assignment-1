from flask import Flask, request, render_template, jsonify
from flask_sqlalchemy import SQLAlchemy
import os
import sqlite3
import subprocess

# Ensure instance directory exists before app initialization
instance_path = os.path.join(os.getcwd(), 'instance')
if not os.path.exists(instance_path):
    os.makedirs(instance_path, exist_ok=True)
    print(f"Created instance directory at {instance_path}")
# Set permissions to ensure it's writable
os.chmod(instance_path, 0o777)
print(f"Set permissions for instance directory at {instance_path}")

# Define the absolute database path to be used consistently
DB_PATH = os.path.join(instance_path, 'users.db')
print(f"Database path set to: {DB_PATH}")

app = Flask(__name__)
# Use absolute path in SQLAlchemy URI with three slashes for absolute path
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{DB_PATH}'

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# User model
class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)

# Create database and tables
@app.before_first_request
def create_tables():
    # Ensure instance directory exists again at runtime
    instance_path = os.path.join(os.getcwd(), 'instance')
    if not os.path.exists(instance_path):
        os.makedirs(instance_path, exist_ok=True)
        print(f"Created instance directory at {instance_path}")
    
    db.create_all()
    
    # Use absolute path for SQLite database
    db_path = os.path.join(instance_path, 'users.db')
    print(f"Using database at: {db_path}")
    
    # Insert some sample data
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO users (username, password, email) VALUES ('admin', 'admin123', 'admin@example.com')")
    cursor.execute("INSERT OR IGNORE INTO users (username, password, email) VALUES ('user1', 'password123', 'user1@example.com')")
    cursor.execute("INSERT OR IGNORE INTO users (username, password, email) VALUES ('user2', 'letmein', 'user2@example.com')")
    conn.commit()
    conn.close()

# Routes
@app.route('/')
def index():
    return render_template('index.html')

# VULNERABILITY 1: SQL Injection
@app.route('/users', methods=['GET'])
def get_user():
    username = request.args.get('username', '')
    
    # Vulnerable SQL query - direct string concatenation
    query = f"SELECT * FROM users WHERE username = '{username}'"
    
    try:
        # Use absolute path for SQLite database
        db_path = os.path.join(os.getcwd(), 'instance', 'users.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute(query)
        users = cursor.fetchall()  # Get all results instead of just one
        conn.close()
        
        if users:
            result = []
            for user in users:
                result.append({
                    'id': user[0],
                    'username': user[1],
                    'password': user[2],
                    'email': user[3]
                })
            return jsonify(result)  # Return array of all users
        else:
            return jsonify({'error': 'User not found'}), 404
    except sqlite3.Error as e:
        return jsonify({'error': str(e)}), 500

# VULNERABILITY 2: Cross-Site Scripting (XSS)
@app.route('/comments', methods=['GET', 'POST'])
def comments():
    if request.method == 'POST':
        comment = request.form.get('comment', '')
        # Store comment without sanitization
        comments_path = os.path.join(os.getcwd(), 'comments.txt')
        with open(comments_path, 'a') as f:
            f.write(comment + '\n')
        return render_template('comments.html', comments=get_comments())
    return render_template('comments.html', comments=get_comments())

def get_comments():
    comments_path = os.path.join(os.getcwd(), 'comments.txt')
    if os.path.exists(comments_path):
        with open(comments_path, 'r') as f:
            return f.read().splitlines()
    return []

# VULNERABILITY 3: Command Injection
@app.route('/ping', methods=['GET', 'POST'])
def ping():
    output = ""
    if request.method == 'POST':
        hostname = request.form.get('hostname', '')
        # Vulnerable command execution
        try:
            # Dangerous: directly using user input in a shell command
            cmd = f"ping -c 1 {hostname}"
            output = subprocess.check_output(cmd, shell=True, text=True)
        except subprocess.CalledProcessError as e:
            output = f"Error: {str(e)}"
    return render_template('ping.html', output=output)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
