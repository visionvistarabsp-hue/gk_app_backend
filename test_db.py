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
print("DATABASE_URL:", url[:60] if url and len(url) > 60 else url)

if url:
    from sqlalchemy import create_engine, text
    engine = create_engine(url)
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))
        print("Connection successful:", result.scalar())
else:
    print("DATABASE_URL not found")