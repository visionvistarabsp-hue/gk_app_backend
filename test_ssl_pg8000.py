import os
from dotenv import load_dotenv
from urllib.parse import urlparse
import ssl
import pg8000

dotenv_path = r"C:\Users\User\OneDrive\Desktop\gk_crm_apk\.env"
with open(dotenv_path, "r") as f:
    for line in f:
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            os.environ[key] = value

url = os.environ.get("DATABASE_URL")
parsed = urlparse(url)
host = parsed.hostname
port = 5432  # Neon PostgreSQL default port
dbname = parsed.path[1:]
user = parsed.username
password = parsed.password

print(f"Connecting to: {host}:{port}/{dbname} as {user}")

# Try with SSL context
print("\nTrying pg8000 with SSL context...")
try:
    ssl_ctx = ssl.create_default_context()
    conn = pg8000.connect(
        host=host,
        port=port,
        database=dbname,
        user=user,
        password=password,
        ssl_context=ssl_ctx,
    )
    print("Connection successful with pg8000 and SSL context!")
    cur = conn.cursor()
    cur.execute("SELECT version()")
    version = cur.fetchone()
    print("PostgreSQL version:", version[0])
    cur.close()
    conn.close()
except Exception as e:
    print(f"Failed: {type(e).__name__}: {str(e)[:300]}")