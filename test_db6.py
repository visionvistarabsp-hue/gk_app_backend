import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
import ssl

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

# Try with SSL context
try:
    engine = create_engine(
        url,
        pool_pre_ping=True,
        pool_recycle=3600,
        connect_args={
            "ssl": ssl.create_default_context(ssl.Purpose.SERVER_AUTH)
        }
    )
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))
        print('Connection successful with SSL context!')
        print('Result:', result.scalar())
except Exception as e:
    print('SSL context connection error:', type(e).__name__, str(e)[:300])
    
    # Try without sslmode in URL but with options
    url_no_ssl = url.replace('?sslmode=require&channel_binding=require', '')
    try:
        engine = create_engine(url_no_ssl, pool_pre_ping=True, pool_recycle=3600)
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            print('Connection successful without sslmode in URL!')
            print('Result:', result.scalar())
    except Exception as e2:
        print('Connection without sslmode error:', type(e2).__name__, str(e2)[:300])