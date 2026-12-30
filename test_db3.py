import os
from dotenv import load_dotenv

dotenv_path = r'C:\Users\User\OneDrive\Desktop\gk_crm_apk\.env'
with open(dotenv_path, 'r') as f:
    for line in f:
        line = line.strip()
        if line and not line.startswith('#') and '=' in line:
            key, value = line.split('=', 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            os.environ[key] = value

import psycopg2

url = os.environ.get('DATABASE_URL')
print('Connecting to database...')
try:
    conn = psycopg2.connect(url, sslmode='require')
    print('Connection successful!')
    cur = conn.cursor()
    # List tables
    cur.execute("SELECT tablename FROM pg_tables WHERE schemaname='public'")
    tables = cur.fetchall()
    print('Tables:', tables)
    cur.close()
    conn.close()
except Exception as e:
    print('Error:', e)