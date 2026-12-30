import os
from dotenv import load_dotenv

dotenv_path = r"C:\Users\User\OneDrive\Desktop\gk_crm_apk\.env"
with open(dotenv_path, 'r') as f:
    for line in f:
        line = line.strip()
        if line and not line.startswith('#') and '=' in line:
            key, value = line.split('=', 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            os.environ[key] = value

import psycopg2
import ssl

url = os.environ.get('DATABASE_URL')
print('DATABASE_URL:', url[:80] if url else 'NOT SET')

# Method 1: Try with sslmode=require but without channel_binding
try:
    clean_url = url.replace('?sslmode=require&channel_binding=require', '?sslmode=require')
    print('\n--- Method 1: sslmode=require only ---')
    conn = psycopg2.connect(clean_url)
    print('Connection successful!')
    cur = conn.cursor()
    cur.execute("SELECT version()")
    version = cur.fetchone()
    print('PostgreSQL version:', version[0])
    cur.close()
    conn.close()
except Exception as e:
    print(f'\nMethod 1 failed: {type(e).__name__}: {str(e)[:100]}')

# Method 2: Try with sslmode=verify-full or verify-ca
try:
    import ssl
    # Extract host and port
    from urllib.parse import urlparse
    parsed = urlparse(url)
    host = parsed.hostname
    port = parsed.port or 5432
    dbname = parsed.path[1:]
    user = parsed.username
    password = parsed.password
    
    # Try with SSL context
    ssl_ctx = ssl.create_default_context()
    conn = psycopg2.connect(
        host=host, port=port, dbname=dbname, user=user, password=password,
        sslmode='verify-full', ssl_context=ssl_ctx
    )
    print('\n--- Method 2: sslmode=verify-full with SSL context ---')
    print('Connection successful!')
    cur = conn.cursor()
    cur.execute("SELECT version()")
    version = cur.fetchone()
    print('PostgreSQL version:', version[0])
    cur.close()
    conn.close()
except Exception as e:
    print(f'\nMethod 2 failed: {type(e).__name__}: {str(e)[:100]}')

# Method 3: Try pg8000 if available
try:
    import pg8000
    print('\n--- Method 3: pg8000 ---')
    # pg8000 handles SSL differently
    conn = pg8000.connect(
        host=parsed.hostname,
        port=parsed.port or 5432,
        database=parsed.path[1:],
        user=parsed.username,
        password=parsed.password,
        ssl_option=pg8000.SSLRequired
    )
    print('Connection successful with pg8000!')
    cur = conn.cursor()
    cur.execute("SELECT version()")
    version = cur.fetchone()
    print('PostgreSQL version:', version[0])
    cur.close()
    conn.close()
except ImportError:
    print('\n--- Method 3: pg8000 not installed ---')
except Exception as e:
    print(f'\nMethod 3 failed: {type(e).__name__}: {str(e)[:100]}')

# Method 4: Try without SSL at all (local network only)
try:
    conn = psycopg2.connect(
        host=os.environ.get('DATABASE_HOST', 'localhost'),
        port=5432,
        dbname='postgres',
        user='postgres',
    )
    print('\n--- Method 4: Local connection without SSL ---')
    print('Connection successful!')
    cur = conn.cursor()
    cur.execute("SELECT version()")
    version = cur.fetchone()
    print('PostgreSQL version:', version[0])
    cur.close()
    conn.close()
except Exception as e:
    print(f'\nMethod 4 failed: {type(e).__name__}: {str(e)[:100]}')