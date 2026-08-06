import os
import sqlite3
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(__file__), 'portfolio.db')

def init_db():
    """Initialize SQLite database table for contact form messages."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS contact_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

# Ensure database is ready at startup
init_db()

# Sample Skills & Projects Data
SKILLS_DATA = [
    {"name": "Python", "category": "Backend", "level": "Intermediate", "icon": "🐍"},
    {"name": "SQLite", "category": "Database", "level": "Intermediate", "icon": "🗄️"},
    {"name": "Tkinter", "category": "GUI", "level": "Intermediate", "icon": "💻"},
    {"name": "HTML5", "category": "Frontend", "level": "Advanced", "icon": "🌐"},
    {"name": "CSS3 & Flex/Grid", "category": "Frontend", "level": "Advanced", "icon": "🎨"},
    {"name": "JavaScript (ES6+)", "category": "Frontend", "level": "Intermediate", "icon": "⚡"},
    {"name": "Flask", "category": "Backend", "level": "Intermediate", "icon": "🧪"},
    {"name": "Git & GitHub", "category": "Tools", "level": "Intermediate", "icon": "📦"}
]

PROJECTS_DATA = [
    {
        "id": 1,
        "title": "Student Management System",
        "icon": "🎓",
        "description": "Console CRUD app to add, update, delete and search student records, saved to a JSON file.",
        "tags": ["Python", "JSON", "CLI"],
        "github": "https://github.com/saikiruba/student-management",
        "category": "python"
    },
    {
        "id": 2,
        "title": "Library Management System",
        "icon": "📚",
        "description": "Issue/return system with SQLite database, due dates, and automatic late-fee calculation.",
        "tags": ["Python", "SQLite", "Database"],
        "github": "https://github.com/saikiruba/library-management",
        "category": "sqlite"
    },
    {
        "id": 3,
        "title": "Smart Calculator",
        "icon": "🧮",
        "description": "Console and Tkinter GUI calculator supporting basic arithmetic with error handling.",
        "tags": ["Python", "Tkinter", "GUI"],
        "github": "https://github.com/saikiruba/calculator",
        "category": "python"
    },
    {
        "id": 4,
        "title": "Inventory Management System",
        "icon": "📦",
        "description": "Tracks stock in/out with low-stock alerts and a total stock value report using SQLite.",
        "tags": ["Python", "SQLite", "Flask"],
        "github": "https://github.com/saikiruba/inventory-management",
        "category": "sqlite"
    }
]

@app.route('/')
def home():
    """Render main portfolio homepage."""
    return render_template('index.html', skills=SKILLS_DATA, projects=PROJECTS_DATA)

@app.route('/api/contact', methods=['POST'])
def handle_contact():
    """API endpoint to receive and store contact form submissions in SQLite DB."""
    try:
        data = request.get_json() if request.is_json else request.form
        name = data.get('name', '').strip()
        email = data.get('email', '').strip()
        message = data.get('message', '').strip()

        if not name or not email or not message:
            return jsonify({"status": "error", "message": "All fields (Name, Email, Message) are required."}), 400

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO contact_messages (name, email, message) VALUES (?, ?, ?)',
            (name, email, message)
        )
        conn.commit()
        msg_id = cursor.lastrowid
        conn.close()

        return jsonify({
            "status": "success",
            "message": f"Thank you {name}! Your message has been stored in our SQLite database.",
            "id": msg_id
        }), 201

    except Exception as e:
        return jsonify({"status": "error", "message": f"Server error: {str(e)}"}), 500

@app.route('/api/messages', methods=['GET'])
def get_messages():
    """Retrieve all contact messages stored in SQLite (for admin modal view)."""
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('SELECT id, name, email, message, created_at FROM contact_messages ORDER BY created_at DESC')
        rows = cursor.fetchall()
        conn.close()

        messages = [dict(row) for row in rows]
        return jsonify({"status": "success", "count": len(messages), "messages": messages})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/messages/delete/<int:msg_id>', methods=['DELETE', 'POST'])
def delete_message(msg_id):
    """Delete a contact message by ID."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM contact_messages WHERE id = ?', (msg_id,))
        conn.commit()
        conn.close()
        return jsonify({"status": "success", "message": "Message deleted."})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    print("🚀 Starting Portfolio Flask App on http://127.0.0.1:5000")
    app.run(debug=True, port=5000)
