# db/supabase_client.py

from supabase import create_client, Client
import os
from dotenv import load_dotenv
from pathlib import Path

# Resolve the root directory where .env is located
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

