import os
from dotenv import load_dotenv
from urllib.parse import urlparse

dotenv_path = r"C:\Users\User\OneDrive\Desktop\gk_crm_apk\.env"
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

parsed = urlparse(url)
host = parsed.hostname
port = parsed.port
dbname = parsed.path[1:]
user = parsed.username
password = parsed.password

# Method 1: pg8000 with SSLRequired
try:
    import pg8000
    print('\n--- Method 1: pg8000 with SSLRequired ---')
    conn = pg8000.connect(
        host=host,
        port=port,
        database=dbname,
        user=user,
        password=password,
        ssl_option=pg8000.SSLRequired
    )
    print('Connection successful with pg8000!')
    cur = conn.cursor()
    cur.execute("SELECT version()")
    version = cur.fetchone()
    print('PostgreSQL version:', version[0])
    cur.close()
    conn.close()
except Exception as e:
    print(f'\nMethod 1 failed: {type(e).__name__}: {str(e)[:200]}')

# Method 2: pg8000 with ssl_option=require
try:
    import pg8000
    print('\n--- Method 2: pg8000 with ssl_option=require ---')
    conn = pg8000.connect(
        host=host,
        port=port,
        database=dbname,
        user=user,
        password=password,
        ssl_option=pg8000.SSLRequired
    )
    print('Connection successful with pg8000!')
    cur = conn.cursor()
    cur.execute("SELECT version()")
    version = cur.fetchone()
    print('PostgreSQL version:', version[0])
    cur.close()
    conn.close()
except Exception as e:
    print(f'\nMethod 2 failed: {type(e).__name__}: {str(e)[:200]}')

# Method 3: pg8000 with ssl_option=verify_ca
try:
    import pg8000
    print('\n--- Method 3: pg8000 with ssl_option=verify_ca ---')
    conn = pg8000.connect(
        host=host,
        port=port,
        database=dbname,
        user=user,
        password=password,
        ssl_option=pg8000.SSLVerifyFull
    )
    print('Connection successful with pg8000!')
    cur = conn.cursor()
    cur.execute("SELECT version()")
    version = cur.fetchone()
    print('PostgreSQL version:', version[0])
    cur.close()
    conn.close()
except Exception as e:
    print(f'\nMethod 3 failed: {type(e).__name__}: {str(e)[:200]}')

# Method 4: pg8000 with ssl_option=verify_identity
try:
    import pg8000
    print('\n--- Method 4: pg8000 with ssl_option=verify_identity ---')
    conn = pg8000.connect(
        host=host,
        port=port,
        database=dbname,
        user=user,
        password=password,
        ssl_option=pg8000.SSLVerifyIdent
    )
    print('Connection successful with pg8000!')
    cur = conn.cursor()
    cur.execute("SELECT version()")
    version = cur.fetchone()
    print('PostgreSQL version:', version[0])
    cur.close()
    conn.close()
except Exception as e:
    print(f'\nMethod 4 failed: {type(e).__name__}: {str(e)[:200]}')