"""
Vulnerable SQL Injection Lab - Educational Demonstration Only

WARNING: This application contains intentional SQL injection vulnerabilities.
It is designed for local educational use only. Do not deploy to production.

DO NOT use for testing systems you do not own or have explicit authorization.
"""

import sqlite3
from flask import Flask, request, render_template, redirect, url_for, session, flash
import os

app = Flask(__name__)
app.secret_key = 'vulnerable-lab-secret-key-change-in-production'
DB_NAME = os.environ.get('VULNERABLE_DB', 'vulnerable_lab.db')


def get_db():
    """Get database connection."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


@app.route('/')
def index():
    """Home page with exercise selection."""
    return render_template('index.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Vulnerable login form - Authentication Bypass exercise."""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db()
        cursor = conn.cursor()
        
        # ⚠️ VULNERABLE: String concatenation allows SQL injection
        query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
        
        print(f"--- LOGIN QUERY (VULNERABLE) ---\n{query}\n-------------------")
        
        try:
            cursor.execute(query)
            user = cursor.fetchone()
            conn.close()
            
            if user:
                session['user'] = user['username']
                session['role'] = user['role']
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid credentials', 'danger')
        except Exception as e:
            flash(f'Database error: {e}', 'danger')
            conn.close()

    return render_template('vulnerable/login.html')


@app.route('/dashboard')
def dashboard():
    """Dashboard with vulnerable search - UNION Injection exercise."""
    if 'user' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    search_query = request.args.get('search', '')
    
    # ⚠️ VULNERABLE: String concatenation allows UNION injection
    query = f"SELECT id, username, password, role FROM users WHERE username LIKE '%{search_query}%'"
    
    print(f"--- SEARCH QUERY (VULNERABLE) ---\n{query}\n-------------------")
    
    try:
        cursor.execute(query)
        users = cursor.fetchall()
        conn.close()
        
        return render_template('vulnerable/dashboard.html', 
                             users=users, 
                             search=search_query,
                             last_query=query)
    except Exception as e:
        flash(f'Database error: {e}', 'danger')
        conn.close()
    
    return render_template('vulnerable/dashboard.html', users=[], search=search_query, last_query='')


@app.route('/union-demo')
def union_demo():
    """UNION-based injection demonstration."""
    if 'user' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    user_input = request.args.get('search', '')
    
    # ⚠️ VULNERABLE: UNION injection possible
    query = f"SELECT id, username, password, role FROM users WHERE username LIKE '%{user_input}%'"
    
    print(f"--- UNION DEMO QUERY ---\n{query}\n-------------------")
    
    try:
        cursor.execute(query)
        users = cursor.fetchall()
        conn.close()
        
        return render_template('vulnerable/union_demo.html',
                             users=users,
                             search=user_input,
                             last_query=query)
    except Exception as e:
        error_msg = str(e)
        conn.close()
        return render_template('vulnerable/union_demo.html',
                             users=[],
                             search=user_input,
                             last_query=query,
                             error=error_msg)


@app.route('/error-demo')
def error_demo():
    """Error-based injection demonstration."""
    if 'user' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    user_input = request.args.get('id', '1')
    
    # ⚠️ VULNERABLE: Error-based injection possible
    query = f"SELECT * FROM users WHERE id = {user_input}"
    
    print(f"--- ERROR DEMO QUERY ---\n{query}\n-------------------")
    
    try:
        cursor.execute(query)
        user = cursor.fetchone()
        conn.close()
        
        if user:
            return render_template('vulnerable/error_demo.html',
                                 user=user,
                                 id=user_input,
                                 last_query=query)
        else:
            return render_template('vulnerable/error_demo.html',
                                 user=None,
                                 id=user_input,
                                 last_query=query,
                                 message='User not found')
    except Exception as e:
        error_msg = str(e)
        conn.close()
        return render_template('vulnerable/error_demo.html',
                             user=None,
                             id=user_input,
                             last_query=query,
                             error=error_msg)


@app.route('/blind-demo')
def blind_demo():
    """Boolean-based blind injection demonstration."""
    if 'user' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    user_input = request.args.get('check', '')
    
    # ⚠️ VULNERABLE: Boolean-based injection possible
    query = f"SELECT 1 FROM users WHERE username = '{user_input}'"
    
    print(f"--- BLIND DEMO QUERY ---\n{query}\n-------------------")
    
    try:
        cursor.execute(query)
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return render_template('vulnerable/blind_demo.html',
                                 result='User Exists (True)',
                                 check=user_input,
                                 last_query=query)
        else:
            return render_template('vulnerable/blind_demo.html',
                                 result='User Not Found (False)',
                                 check=user_input,
                                 last_query=query)
    except Exception as e:
        error_msg = str(e)
        conn.close()
        return render_template('vulnerable/blind_demo.html',
                             result=f'Error: {error_msg}',
                             check=user_input,
                             last_query=query)


@app.route('/time-demo')
def time_demo():
    """Time-based blind injection demonstration."""
    if 'user' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    user_input = request.args.get('check', '')
    
    # ⚠️ VULNERABLE: Time-based injection possible
    # SQLite doesn't have SLEEP(), so we'll simulate delay with a complex query
    query = f"SELECT 1 FROM users WHERE username = '{user_input}'"
    
    print(f"--- TIME DEMO QUERY ---\n{query}\n-------------------")
    
    import time
    start_time = time.time()
    
    try:
        cursor.execute(query)
        result = cursor.fetchone()
        conn.close()
        
        elapsed = time.time() - start_time
        
        if result:
            return render_template('vulnerable/time_demo.html',
                                 result='User Exists (True)',
                                 elapsed=elapsed,
                                 check=user_input,
                                 last_query=query)
        else:
            return render_template('vulnerable/time_demo.html',
                                 result='User Not Found (False)',
                                 elapsed=elapsed,
                                 check=user_input,
                                 last_query=query)
    except Exception as e:
        elapsed = time.time() - start_time
        error_msg = str(e)
        conn.close()
        return render_template('vulnerable/time_demo.html',
                             result=f'Error: {error_msg}',
                             elapsed=elapsed,
                             check=user_input,
                             last_query=query)


@app.route('/logout')
def logout():
    """Logout user."""
    session.clear()
    return redirect(url_for('index'))


if __name__ == '__main__':
    # Don't use debug mode in production (Docker)
    debug_mode = os.environ.get('FLASK_DEBUG', '0').lower() == '1'
    app.run(host='127.0.0.1', port=5001, debug=debug_mode)
