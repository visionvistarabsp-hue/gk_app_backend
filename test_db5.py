import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

dotenv_path = r'C:\Users\User\OneDrive\Desktop\gk_crm_apk\.env'
with open(dotenv_path, 'r') as f:
    for line in f:
        line = line.strip()
        if line and not line.startswith('#') and '=' in line:
            key, value = line.split('=', 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            os.environ[key] = value

url = os.environ.get('DATABASE_URL')
print('DATABASE_URL:', url[:80] if url else 'NOT SET')

# Try SQLAlchemy engine connection
try:
    engine = create_engine(url, pool_pre_ping=True, pool_recycle=3600)
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))
        print('SQLAlchemy connection successful!')
        print('Result:', result.scalar())
    
    # Try with echo to see the SQL
    print('\nTrying with echo...')
    engine = create_engine(url, echo=True, pool_pre_ping=True, pool_recycle=3600)
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))
        print('Result with echo:', result.scalar())
except Exception as e:
    print('SQLAlchemy connection error:', type(e).__name__, str(e)[:200])