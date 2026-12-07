"""Main application entry point for the secure SQL Injection Training Platform."""

import os
from secure_app import create_app, db
from secure_app.models import User, Module, Lesson

# Determine configuration based on environment
config_name = os.environ.get('FLASK_ENV', 'development')
if config_name == 'production':
    config_class = 'secure_app.config.ProductionConfig'
elif config_name == 'testing':
    config_class = 'secure_app.config.TestingConfig'
else:
    config_class = 'secure_app.config.DevelopmentConfig'

app = create_app()
app.config.from_object(config_class)

# Create database tables if they don't exist
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(
        host='127.0.0.1',
        port=5000,
        debug=app.config.get('DEBUG', True)
    )
