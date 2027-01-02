import os
from dotenv import load_dotenv
from app import create_app

load_dotenv()

environment = os.environ.get("FLASK_ENV", "production")
app = create_app(environment if environment in {"development", "production", "testing"} else "production")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "8080")), debug=app.config["DEBUG"])