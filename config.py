from dotenv import load_dotenv
load_dotenv()
import os


LINE_CHANNEL_SECRET = os.getenv("LINE_CHANNEL_SECRET")
LINE_CHANNEL_ACCESS_TOKEN = os.getenv("LINE_CHANNEL_ACCESS_TOKEN")

DATABASE_URL = os.getenv("NEON_DATABASE_URL")
JWT_SECRET = "supersecret"


