import os
from dotenv import load_dotenv

load_dotenv()  # reads the .env file into environment variables

DATABASE_URL = os.getenv("DATABASE_URL")
JWT_SECRET = os.getenv("JWT_SECRET")
FERNET_KEY = os.getenv("FERNET_KEY")
SERVER_IP = os.getenv("SERVER_IP", "unknown")
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"

LAB_SUBNET_PREFIX = int(os.getenv("LAB_SUBNET_PREFIX", "24"))
TRUSTED_PROXY_IP = os.getenv("TRUSTED_PROXY_IP", "").strip()
