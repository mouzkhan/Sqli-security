"""Database initialization for the secure application."""

from secure_app import create_app, db
from secure_app.models import User, Module, Lesson, Exercise, QuizQuestion, QuizAttempt, Progress


def init_db(app):
    """Initialize database with default data."""
    with app.app_context():
        # Drop all tables and recreate
        db.drop_all()
        db.create_all()

        # Create admin user (for testing)
        admin = User(
            username='admin',
            email='admin@sqli-training.local',
            role='admin',
            is_active=True
        )
        admin.password = 'admin123'
        db.session.add(admin)

        # Create test users
        users = [
            {'username': 'alice', 'email': 'alice@sqli-training.local', 'password': 'alice123', 'role': 'user'},
            {'username': 'bob', 'email': 'bob@sqli-training.local', 'password': 'bob123', 'role': 'user'},
        ]

        for u in users:
            user = User(
                username=u['username'],
                email=u['email'],
                role=u['role'],
                is_active=True
            )
            user.password = u['password']
            db.session.add(user)

        db.session.commit()
        print('Users created successfully.')

        # Create modules
        modules_data = [
            {
                'title': 'SQL Injection Fundamentals',
                'description': 'Learn the basics of SQL injection vulnerabilities and how to identify them.',
                'order': 1,
                'is_public': True
            },
            {
                'title': 'Authentication Bypass',
                'description': 'Understand how SQL injection can be used to bypass authentication mechanisms.',
                'order': 2,
                'is_public': True
            },
            {
                'title': 'Union-Based Injection',
                'description': 'Learn to extract data using UNION SELECT statements.',
                'order': 3,
                'is_public': True
            },
            {
                'title': 'Blind SQL Injection',
                'description': 'Extract data without visible database responses.',
                'order': 4,
                'is_public': True
            },
            {
                'title': 'Advanced Injection Techniques',
                'description': 'Time-based injection, error-based extraction, and more.',
                'order': 5,
                'is_public': True
            },
            {
                'title': 'Secure Coding Practices',
                'description': 'Learn how to prevent SQL injection in your applications.',
                'order': 6,
                'is_public': True
            }
        ]

        for mod_data in modules_data:
            module = Module(**mod_data)
            db.session.add(module)

        db.session.commit()
        print('Modules created successfully.')

        # Get modules
        modules = Module.query.order_by(Module.order).all()

        # Create lessons for each module
        lessons_data = {
            0: [  # SQL Injection Fundamentals
                {
                    'title': 'What is SQL Injection?',
                    'content': '''SQL Injection (SQLi) is a web security vulnerability that allows an attacker to interfere with the queries that an application makes to its database. It generally allows an attacker to view, modify, or delete data that they should not be able to access.

SQL Injection occurs when user input is treated as SQL code instead of data. This typically happens when:
- User input is concatenated directly into SQL queries
- Input is not properly validated or sanitized
- Special characters like single quotes are not escaped''',
                    'order': 1,
                    'estimated_time': 15
                },
                {
                    'title': 'Types of SQL Injection',
                    'content': '''There are several types of SQL injection vulnerabilities:

1. **In-band SQLi**: The attacker uses the same communication channel to launch the attack and gather results
   - Error-based injection
   - Union-based injection

2. **Inferential (Blind) SQLi**: The attacker sends data and infers the result based on the application's behavior
   - Boolean-based blind injection
   - Time-based blind injection

3. **Out-of-band SQLi**: The attacker uses a different channel to gather results (less common, requires special server config)''',
                    'order': 2,
                    'estimated_time': 20
                }
            ],
            1: [  # Authentication Bypass
                {
                    'title': 'Auth Bypass via SQLi',
                    'content': '''One of the most dangerous SQL injection attacks is authentication bypass. Attackers can bypass login forms by injecting SQL code that always evaluates to true.

Example vulnerable code:
```python
query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
```

Example bypass payload:
```
Username: admin'--
Password: anything
```

This changes the query to:
```sql
SELECT * FROM users WHERE username = 'admin'--' AND password = 'anything'
```

The `--` comments out the password check, allowing login as admin.''',
                    'order': 1,
                    'estimated_time': 25
                },
                {
                    'title': 'Common Bypass Payloads',
                    'content': '''Useful authentication bypass payloads:

- `admin'--`
- `admin'/*`
- `' OR '1'='1` -- OR clause always true
- `' OR '1'='1'--` -- Comment after payload
- `' OR 1=1--` -- Simple always-true condition
- `' OR 'a'='a` -- String comparison
- `' UNION SELECT 1, 'password'--` -- UNION-based

Remember: Always use parameterized queries to prevent these attacks!''',
                    'order': 2,
                    'estimated_time': 15
                }
            ],
            2: [  # Union-Based Injection
                {
                    'title': 'Union-Based SQLi',
                    'content': '''The UNION SQL operator allows you to combine results from multiple SELECT queries. Attackers use this to extract data from other tables.

Basic syntax:
```sql
SELECT column1, column2 FROM table1
UNION
SELECT column1, column2 FROM table2
```

For UNION to work:
1. Both SELECT statements must have the same number of columns
2. Columns must have compatible data types
3. Columns should be in the same order''',
                    'order': 1,
                    'estimated_time': 30
                },
                {
                    'title': 'Finding Column Count',
                    'content': '''To use UNION injection, you need to determine how many columns the original query returns.

Methods to find column count:
1. **ORDER BY**: Incrementally increase the number until error
   ```
   ?id=1 ORDER BY 1--
   ?id=1 ORDER BY 2--
   ?id=1 ORDER BY 3-- (Error! Last valid was 2)
   ```

2. **UNION SELECT with NULLs**:
   ```
   ?id=1 UNION SELECT NULL--
   ?id=1 UNION SELECT NULL, NULL--
   ?id=1 UNION SELECT NULL, NULL, NULL-- (Error!)
   ```

Once you know the column count, you can extract specific data!''',
                    'order': 2,
                    'estimated_time': 30
                }
            ],
            3: [  # Blind SQL Injection
                {
                    'title': 'Boolean-Based Blind SQLi',
                    'content': '''In blind SQL injection, the application doesn't show database errors or data directly. You must infer information based on the application's behavior (True/False responses).

Example scenario:
```python
# Vulnerable query
query = f"SELECT 1 FROM users WHERE id = {user_id}"
# If user exists: page loads normally
# If user doesn't exist: error or different response
```

Technique:
1. Send query that should return TRUE
2. Observe response
3. Send query that should return FALSE
4. Compare responses
5. Extract data one bit at a time''',
                    'order': 1,
                    'estimated_time': 35
                },
                {
                    'title': 'Extracting Data with Boolean Logic',
                    'content': '''Extract data character by character using boolean conditions:

1. **Length extraction**:
   ```
   ?id=1 AND LENGTH((SELECT username FROM users WHERE id=1))=5--
   ```

2. **Character extraction**:
   ```
   ?id=1 AND SUBSTRING((SELECT username FROM users WHERE id=1),1,1)='a'--
   ?id=1 AND ASCII(SUBSTRING((SELECT username FROM users WHERE id=1),1,1))=97--
   ```

3. **Database enumeration**:
   ```
   ?id=1 AND (SELECT COUNT(*) FROM users)>0--
   ?id=1 AND (SELECT COUNT(*) FROM information_schema.tables)>0--
   ```

This is slow but effective!''',
                    'order': 2,
                    'estimated_time': 40
                }
            ],
            4: [  # Advanced Injection
                {
                    'title': 'Time-Based Blind SQLi',
                    'content': '''Time-based SQL injection is a type of blind injection where you infer information based on response time delays.

Database-specific delay functions:
- **MySQL**: `SLEEP(5)`
- **PostgreSQL**: `pg_sleep(5)`
- **SQL Server**: `WAITFOR DELAY '0:0:5'`
- **SQLite**: No native delay, use complex queries

Example:
```sql
?id=1; SLEEP(5)--
```

If the page takes 5+ seconds to load, the injection worked!''',
                    'order': 1,
                    'estimated_time': 30
                },
                {
                    'title': 'Error-Based Injection',
                    'content': '''Some databases return detailed error messages that can reveal database structure.

**MySQL example**:
```sql
?id=1 AND (SELECT * FROM users WHERE id=1) = 1
```

This may reveal table/column names in the error message.

**PostgreSQL example**:
```sql
?id=1 AND 1::int = (SELECT username FROM users LIMIT 1)
```

Error might show: `ERROR: operator does not exist: integer = character varying`

Always check error messages - they can be goldmines for attackers!''',
                    'order': 2,
                    'estimated_time': 25
                }
            ],
            5: [  # Secure Coding
                {
                    'title': 'Parameterized Queries',
                    'content': '''The most effective defense against SQL injection is using parameterized queries (prepared statements).

**Vulnerable code**:
```python
query = f"SELECT * FROM users WHERE username = '{username}'"
```

**Secure code (Python/SQLite)**:
```python
query = "SELECT * FROM users WHERE username = ?"
cursor.execute(query, (username,))
```

**Secure code (Python/SQLAlchemy)**:
```python
user = User.query.filter_by(username=username).first()
```

With parameterized queries, user input is always treated as data, never as SQL code!''',
                    'order': 1,
                    'estimated_time': 30
                },
                {
                    'title': 'Additional Security Measures',
                    'content': '''Beyond parameterized queries, implement these additional defenses:

1. **Input Validation**
   - Whitelist allowed characters
   - Validate data types
   - Set maximum lengths

2. **Principle of Least Privilege**
   - Database user should have minimal permissions
   - No DROP/ALTER permissions for application accounts
   - Separate accounts for read/write operations

3. **ORM Usage**
   - Use SQLAlchemy, Hibernate, etc.
   - Avoid raw SQL when possible
   - When using raw SQL, always parameterize

4. **Web Application Firewall (WAF)**
   - Block common SQLi patterns
   - Monitor for suspicious requests
   - Not a replacement for proper coding!''',
                    'order': 2,
                    'estimated_time': 35
                }
            ]
        }

        for module_idx, lessons in lessons_data.items():
            for lesson_data in lessons:
                lesson = Lesson(
                    module_id=modules[module_idx].id,
                    **lesson_data
                )
                db.session.add(lesson)

        db.session.commit()
        print('Lessons created successfully.')

        # Create exercises and quiz questions
        # Map exercises to specific lesson IDs
        exercise_lesson_map = {
            1: 1,   # Lesson ID 1 = "What is SQL Injection?"
            2: 2,   # Lesson ID 2 = "Types of SQL Injection"
            3: 3,   # Lesson ID 3 = "Auth Bypass via SQLi"
            4: 4,   # Lesson ID 4 = "Common Bypass Payloads"
            5: 5,   # Lesson ID 5 = "Union-Based SQLi"
            6: 6,   # Lesson ID 6 = "Finding Column Count"
            7: 7,   # Lesson ID 7 = "Boolean-Based Blind SQLi"
            8: 8,   # Lesson ID 8 = "Extracting Data with Boolean Logic"
            9: 9,   # Lesson ID 9 = "Time-Based Blind SQLi"
            10: 10, # Lesson ID 10 = "Error-Based Injection"
            11: 11, # Lesson ID 11 = "Parameterized Queries"
            12: 12  # Lesson ID 12 = "Additional Security Measures"
        }

        exercises_data = {
            1: {  # What is SQL Injection
                'title': 'SQL Injection Definition',
                'description': 'Test your understanding of SQL injection concepts.',
                'type': 'quiz',
                'order': 1
            },
            2: {  # Types of SQL Injection
                'title': 'SQLi Types Quiz',
                'description': 'Test your knowledge of different SQL injection types.',
                'type': 'quiz',
                'order': 1
            },
            3: {  # Auth Bypass
                'title': 'Authentication Bypass',
                'description': 'Understand how auth bypass works and how to prevent it.',
                'type': 'quiz',
                'order': 1
            },
            4: {  # Common Bypass Payloads
                'title': 'Common Payloads',
                'description': 'Learn common authentication bypass payloads.',
                'type': 'quiz',
                'order': 1
            },
            5: {  # Union-Based
                'title': 'Union Injection Basics',
                'description': 'Test your understanding of UNION-based SQL injection.',
                'type': 'quiz',
                'order': 1
            },
            6: {  # Finding Column Count
                'title': 'Column Count',
                'description': 'Learn how to determine the number of columns.',
                'type': 'quiz',
                'order': 1
            },
            7: {  # Boolean-Based
                'title': 'Boolean-Based Injection',
                'description': 'Test your understanding of boolean-based blind injection.',
                'type': 'quiz',
                'order': 1
            },
            8: {  # Data Extraction
                'title': 'Data Extraction',
                'description': 'Learn how to extract data using boolean conditions.',
                'type': 'quiz',
                'order': 1
            },
            9: {  # Time-Based
                'title': 'Time-Based Injection',
                'description': 'Test your understanding of time-based blind injection.',
                'type': 'quiz',
                'order': 1
            },
            10: {  # Error-Based
                'title': 'Error-Based Injection',
                'description': 'Learn about error-based extraction techniques.',
                'type': 'quiz',
                'order': 1
            },
            11: {  # Parameterized Queries
                'title': 'Parameterized Queries',
                'description': 'Test your understanding of secure coding practices.',
                'type': 'quiz',
                'order': 1
            },
            12: {  # Security Best Practices
                'title': 'Security Best Practices',
                'description': 'Review security best practices for preventing SQL injection.',
                'type': 'quiz',
                'order': 1
            }
        }

        quiz_questions = {
            1: [  # SQL Injection Definition
                {
                    'question': 'What is SQL Injection?',
                    'options': [
                        'A database optimization technique',
                        'A web vulnerability where user input is treated as SQL code',
                        'A method to encrypt database passwords',
                        'A database backup procedure'
                    ],
                    'correct_answer': 1,
                    'explanation': 'SQL Injection occurs when user input is treated as SQL code instead of data.'
                },
                {
                    'question': 'Which of these makes an application vulnerable to SQL injection?',
                    'options': [
                        'Using parameterized queries',
                        'Concatenating user input into SQL strings',
                        'Using an ORM framework',
                        'Validating input on the server'
                    ],
                    'correct_answer': 1,
                    'explanation': 'String concatenation allows user input to become part of the SQL command.'
                }
            ],
            2: [  # SQLi Types Quiz
                {
                    'question': 'Which type of SQLi shows database errors directly?',
                    'options': [
                        'Blind SQLi',
                        'In-band SQLi (Error-based)',
                        'Time-based SQLi',
                        'Out-of-band SQLi'
                    ],
                    'correct_answer': 1,
                    'explanation': 'In-band SQLi with error-based extraction displays database errors.'
                },
                {
                    'question': 'What characterizes blind SQL injection?',
                    'options': [
                        'Immediate data display',
                        'Database error messages',
                        'Inference based on application behavior',
                        'Direct database connection'
                    ],
                    'correct_answer': 2,
                    'explanation': 'Blind SQLi requires inferring results based on application responses.'
                }
            ],
            3: [  # Auth Bypass
                {
                    'question': 'Which payload would bypass a login with OR condition?',
                    'options': [
                        "admin'--",
                        "' OR '1'='1",
                        "admin' AND '1'='1",
                        "' UNION SELECT 1--"
                    ],
                    'correct_answer': 1,
                    'explanation': "' OR '1'='1' makes the WHERE clause always true."
                },
                {
                    'question': 'What does the -- sequence do in SQL?',
                    'options': [
                        'Starts a comment',
                        'Concatenates strings',
                        'Ends a query',
                        'Creates a subquery'
                    ],
                    'correct_answer': 0,
                    'explanation': '-- comments out the rest of the SQL line.'
                }
            ],
            4: [  # Common Payloads
                {
                    'question': 'Which of these is NOT a common SQLi bypass payload?',
                    'options': [
                        "admin'--",
                        "' OR '1'='1",
                        "' AND '1'='2",
                        "' UNION SELECT NULL--"
                    ],
                    'correct_answer': 2,
                    'explanation': "' AND '1'='2' evaluates to false and won't bypass auth."
                }
            ],
            5: [  # Union-Based
                {
                    'question': 'What is required for a UNION query to work?',
                    'options': [
                        'Same number of columns and compatible types',
                        'Same table names',
                        'Same database engine',
                        'Same column names'
                    ],
                    'correct_answer': 0,
                    'explanation': 'UNION requires matching column count and compatible data types.'
                },
                {
                    'question': 'Which method can be used to find column count?',
                    'options': [
                        'ORDER BY clause',
                        'COUNT(*) function',
                        'DESCRIBE table',
                        'SHOW COLUMNS'
                    ],
                    'correct_answer': 0,
                    'explanation': 'ORDER BY increments the column number until an error occurs.'
                }
            ],
            6: [  # Finding Column Count
                {
                    'question': 'What happens when you use ORDER BY with a high column count?',
                    'options': [
                        'Returns all rows',
                        'Causes an error (column out of range)',
                        'Sorts by the last column',
                        'Returns only that column'
                    ],
                    'correct_answer': 1,
                    'explanation': 'Using ORDER BY with a column number higher than available causes an error.'
                }
            ],
            7: [  # Boolean-Based
                {
                    'question': 'How does boolean-based blind SQLi work?',
                    'options': [
                        'Measures response time',
                        'Shows database errors',
                        'Infers data from True/False responses',
                        'Uses UNION SELECT'
                    ],
                    'correct_answer': 2,
                    'explanation': 'Boolean-based injection infers data based on application behavior for True/False conditions.'
                },
                {
                    'question': 'Which function extracts a substring in SQL?',
                    'options': [
                        'SUBSTRING()',
                        'LEFT()',
                        'RIGHT()',
                        'MID()'
                    ],
                    'correct_answer': 0,
                    'explanation': 'SUBSTRING() extracts a portion of a string for character-by-character extraction.'
                }
            ],
            8: [  # Data Extraction
                {
                    'question': 'What does LENGTH() do in SQL?',
                    'options': [
                        'Returns the number of characters in a string',
                        'Returns the number of rows',
                        'Returns the maximum length of a column',
                        'Returns the database size'
                    ],
                    'correct_answer': 0,
                    'explanation': 'LENGTH() returns the character count of a string value.'
                }
            ],
            9: [  # Time-Based
                {
                    'question': 'What does SLEEP(5) do in MySQL?',
                    'options': [
                        'Pauses execution for 5 seconds',
                        'Returns data after 5 seconds',
                        'Deletes data after 5 seconds',
                        'Blocks the database for 5 seconds'
                    ],
                    'correct_answer': 0,
                    'explanation': 'SLEEP() causes the database to pause execution for the specified time.'
                },
                {
                    'question': 'Which is the time-based delay function for PostgreSQL?',
                    'options': [
                        'SLEEP(5)',
                        'WAITFOR DELAY',
                        'pg_sleep(5)',
                        'DELAY(5)'
                    ],
                    'correct_answer': 2,
                    'explanation': 'PostgreSQL uses pg_sleep() for time-based injection.'
                }
            ],
            10: [  # Error-Based
                {
                    'question': 'How can error-based injection help attackers?',
                    'options': [
                        'It shows the database structure in error messages',
                        'It creates time delays',
                        'It bypasses authentication',
                        'It encrypts the database'
                    ],
                    'correct_answer': 0,
                    'explanation': 'Error messages often reveal table and column names.'
                }
            ],
            11: [  # Parameterized Queries
                {
                    'question': 'What is the primary defense against SQL injection?',
                    'options': [
                        'Input validation',
                        'Parameterized queries',
                        'Web application firewall',
                        'Database encryption'
                    ],
                    'correct_answer': 1,
                    'explanation': 'Parameterized queries (prepared statements) are the primary defense.'
                },
                {
                    'question': 'How does SQLAlchemy prevent SQL injection?',
                    'options': [
                        'By default, it uses parameterized queries',
                        'It escapes all special characters',
                        'It blocks SQL keywords',
                        'It runs in a sandbox'
                    ],
                    'correct_answer': 0,
                    'explanation': 'SQLAlchemy uses parameterized queries by default when using proper methods.'
                }
            ],
            12: [  # Security Best Practices
                {
                    'question': 'Beyond parameterized queries, what else should you do?',
                    'options': [
                        'Validate and sanitize all inputs',
                        'Use least privilege for database accounts',
                        'Implement Web Application Firewall',
                        'All of the above'
                    ],
                    'correct_answer': 3,
                    'explanation': 'Defense in depth with multiple security measures is essential.'
                }
            ]
        }

        for exercise_id, exercise_data in exercise_lesson_map.items():
            if exercise_id in exercises_data:
                exercise = Exercise(
                    lesson_id=exercise_data,
                    **exercises_data[exercise_id]
                )
                db.session.add(exercise)

        db.session.commit()
        print('Exercises created successfully.')

        # Add quiz questions to exercises
        for exercise_id, questions in quiz_questions.items():
            for q in questions:
                question = QuizQuestion(
                    exercise_id=exercise_id,
                    **q
                )
                db.session.add(question)

        db.session.commit()
        print('Quiz questions created successfully.')

        print('\nDatabase initialization complete!')
        print(f'Created {User.query.count()} users')
        print(f'Created {Module.query.count()} modules')
        print(f'Created {Lesson.query.count()} lessons')
        print(f'Created {Exercise.query.count()} exercises')
        print(f'Created {QuizQuestion.query.count()} quiz questions')


if __name__ == '__main__':
    app = create_app()
    init_db(app)
