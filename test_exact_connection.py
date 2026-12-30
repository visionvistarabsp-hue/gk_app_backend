import os
import psycopg2

# Load the exact connection string you provided
DATABASE_URL = "postgresql://neondb_owner:npg_dNxQGK2RgM0u@ep-young-mouse-b54xme96-pooler.c-7.us-east-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require"

print("Testing connection with the exact string you provided...")
print(f"URL: {DATABASE_URL[:80]}...")

try:
    conn = psycopg2.connect(DATABASE_URL)
    print("\nConnection successful!")
    cur = conn.cursor()
    cur.execute("SELECT version()")
    version = cur.fetchone()
    print(f"PostgreSQL version: {version[0]}")
    
    # Test if we can access the neon database
    cur.execute("SELECT current_database()")
    db = cur.fetchone()
    print(f"Current database: {db[0]}")
    
    cur.execute("SELECT 1")
    result = cur.fetchone()
    print(f"Test query result: {result[0]}")
    
    cur.close()
    conn.close()
    print("\nConnection test passed!")
    
except Exception as e:
    print(f"\nConnection failed: {type(e).__name__}: {str(e)[:300]}")
    
    # Try without sslmode
    try:
        clean_url = DATABASE_URL.split('?')[0]
        print(f"\nTrying without SSL parameters: {clean_url}")
        conn = psycopg2.connect(clean_url)
        print("Connection successful without SSL!")
        cur = conn.cursor()
        cur.execute("SELECT version()")
        version = cur.fetchone()
        print(f"PostgreSQL version: {version[0]}")
        cur.close()
        conn.close()
    except Exception as e2:
        print(f"\nWithout SSL also failed: {type(e2).__name__}: {str(e2)[:200]}")