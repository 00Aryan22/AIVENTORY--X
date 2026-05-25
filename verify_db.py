import os
from sqlalchemy import create_engine, inspect

# Load environment variables from .env
from dotenv import load_dotenv
load_dotenv()

url = os.getenv('DATABASE_URL')
if not url:
    raise RuntimeError('DATABASE_URL not set')

engine = create_engine(url)
inspector = inspect(engine)
print('Tables in database:', inspector.get_table_names())
