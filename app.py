from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "change_this_in_production"
DB_NAME = "sqli_lab.db"

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    if 'user' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db()
        cursor = conn.cursor()
        
        # ⚠️ VULNERABLE CODE: String Concatenation
        query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
        
        print(f"--- LOGIN QUERY ---\n{query}\n-------------------")
        
        try:
            cursor.execute(query)
            user = cursor.fetchone()
            conn.close()
            
            if user:
                session['user'] = user['username']
                session['role'] = user['role']
                return redirect(url_for('dashboard'))
            else:
                flash("Invalid credentials")
        except Exception as e:
            flash(f"Error: {e}")
            conn.close()

    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    search_query = request.args.get('search', '')
    
    # ⚠️ VULNERABLE CODE: Search Function
    query = f"SELECT * FROM users WHERE username LIKE '%{search_query}%'"
    
    print(f"--- SEARCH QUERY ---\n{query}\n-------------------")
    
    cursor.execute(query)
    users = cursor.fetchall()
    conn.close()
    
    # Pass the query to the template so users can see it
    return render_template('dashboard.html', users=users, search=search_query, last_query=query)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))
@app.route('/blind')
def blind_injection():
    if 'user' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    user_input = request.args.get('check', '')
    
    # Vulnerable Logic
    query = f"SELECT 1 FROM users WHERE username = '{user_input}'"
    
    print(f"--- BLIND QUERY ---\n{query}\n-------------------")
    
    try:
        cursor.execute(query)
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return "User Exists! (True)"
        else:
            return "User Not Found! (False)"
    except Exception as e:
        return f"Error: {e}"
    if 'user' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    user_input = request.args.get('check', '')
    
    # Vulnerable Logic
    query = f"SELECT 1 FROM users WHERE username = '{user_input}'"
    
    print(f"--- BLIND QUERY ---\n{query}\n-------------------")
    
    try:
        cursor.execute(query)
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return "User Exists! (True)"
        else:
            return "User Not Found! (False)"
    except Exception as e:
        return f"Error: {e}"

@app.route('/time')
def time_injection():
    if 'user' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    user_input = request.args.get('check', '')
    
    # Vulnerable Logic with SLEEP
    query = f"SELECT 1 FROM users WHERE username = '{user_input}'"
    
    print(f"--- TIME QUERY ---\n{query}\n-------------------")
    
    try:
        cursor.execute(query)
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return "User Exists! (True)"
        else:
            return "User Not Found! (False)"
    except Exception as e:
        return f"Error: {e}"
    
if __name__ == '__main__':
    if not os.path.exists(DB_NAME):
        print("Database not found. Running init_db.py...")
        import init_db
        init_db.init_db()
    
    # Run on localhost only for safety
    app.run(debug=True, host='127.0.0.1', port=5000)
    
