import psycopg2
import os

# Load .env manually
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
print("DATABASE_URL:", url[:80] if url else "NOT SET")

if url:
    try:
        conn = psycopg2.connect(url)
        print("Connection successful!")
        cur = conn.cursor()
        cur.execute("SELECT version()")
        version = cur.fetchone()
        print("PostgreSQL version:", version[0])
        cur.close()
        conn.close()
    except Exception as e:
        print("Connection failed:", e)