# run.py
import os
from app import create_app

if __name__ == '__main__':
    # Use environment variable to select config (development/production)
    env = os.getenv('FLASK_ENV', 'development').capitalize()
    config_class = getattr(__import__('app.config', fromlist=[env]), env + 'Config') if hasattr(__import__('app.config', fromlist=[env]), env + 'Config') else __import__('app.config', fromlist=['Config']).Config
    app = create_app(config_class=config_class)
    app.run(host='0.0.0.0', port=5000, debug=app.config.get('DEBUG', False))
