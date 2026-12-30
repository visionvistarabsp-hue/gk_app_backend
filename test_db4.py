import os
import socket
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
print('DATABASE_URL:', url[:80] if url else 'NOT SET')

# Parse the URL to extract components
# Format: postgresql://user:pass@host:port/db?sslmode=require&channel_binding=require
from urllib.parse import urlparse, urlencode, parse_qs

parsed = urlparse(url)
print('Parsed scheme:', parsed.scheme)
print('Parsed hostname:', parsed.hostname)
print('Parsed port:', parsed.port)
print('Parsed username:', parsed.username)
print('Parsed password:', parsed.password)
print('Parsed path:', parsed.path)
print('Parsed query:', parsed.query)

# Try connecting with explicit parameters
try:
    # Extract sslmode and channel_binding from query
    query_params = parse_qs(parsed.query)
    print('Query params:', query_params)
    
    sslmode = query_params.get('sslmode', [''])[0]
    channel_binding = query_params.get('channel_binding', [''])[0]
    print(f'sslmode: {sslmode}')
    print(f'channel_binding: {channel_binding}')
    
    # Try connecting with sslmode and channel_binding
    conn = psycopg2.connect(
        host=parsed.hostname,
        port=parsed.port or 5432,
        dbname=parsed.path[1:],  # Remove leading /
        user=parsed.username,
        password=parsed.password,
        sslmode=sslmode,
        channel_binding=channel_binding if channel_binding else None,
    )
    print('Connection successful with explicit parameters!')
    cur = conn.cursor()
    cur.execute("SELECT version()")
    version = cur.fetchone()
    print('PostgreSQL version:', version[0])
    cur.close()
    conn.close()
except Exception as e:
    print('Connection failed with explicit params:', e)
    
    # Try without sslmode first
    try:
        conn = psycopg2.connect(
            host=parsed.hostname,
            port=parsed.port or 5432,
            dbname=parsed.path[1:],
            user=parsed.username,
            password=parsed.password,
        )
        print('Connection successful without SSL!')
        cur = conn.cursor()
        cur.execute("SELECT version()")
        version = cur.fetchone()
        print('PostgreSQL version:', version[0])
        cur.close()
        conn.close()
    except Exception as e2:
        print('Connection failed without SSL too:', e2)
        
        # Try forcing IPv4 by resolving hostname
        try:
            # Get IPv4 address
            addr_info = socket.getaddrinfo(parsed.hostname, None, socket.AF_INET)
            ipv4 = addr_info[0][4]
            print(f'IPv4 address: {ipv4}')
            
            conn = psycopg2.connect(
                host=ipv4,
                port=parsed.port or 5432,
                dbname=parsed.path[1:],
                user=parsed.username,
                password=parsed.password,
                sslmode=sslmode,
                channel_binding=channel_binding if channel_binding else None,
            )
            print('Connection successful with IPv4!')
            cur = conn.cursor()
            cur.execute("SELECT version()")
            version = cur.fetchone()
            print('PostgreSQL version:', version[0])
            cur.close()
            conn.close()
        except Exception as e3:
            print('Connection failed with IPv4:', e3)