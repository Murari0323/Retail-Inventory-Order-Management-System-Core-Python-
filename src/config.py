import os
from dotenv import load_dotenv
from supabase import create_client, Client

class AppConfig:
    """
    Manages application configuration and shared resources like the database client.
    """
    _supabase_client: Client = None

    def __init__(self):  # FIXED
        """
        Loads environment variables.
        """
        load_dotenv()  # loads .env from project root

    def get_supabase_client(self) -> Client:
        """
        Initializes and returns a singleton Supabase client instance.
        Raises RuntimeError if configuration is missing.
        """
        if self._supabase_client is None:
            supabase_url = os.getenv("SUPABASE_URL")
            supabase_key = os.getenv("SUPABASE_KEY")

            if not supabase_url or not supabase_key:
                raise RuntimeError("SUPABASE_URL and SUPABASE_KEY must be set in environment (.env)")
            
            self._supabase_client = create_client(supabase_url, supabase_key)
        
        return self._supabase_client

# Global instance for easy access
config = AppConfig()
