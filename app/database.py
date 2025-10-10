import os
import psycopg2

def get_db():
    """Get database connection"""
    database_url = os.environ.get(
        'DATABASE_URL', 
        'postgresql://cis_user:cis_password@postgres:5432/cis_database'
    )
    
    try:
        conn = psycopg2.connect(database_url)
        return conn
    except Exception as e:
        print(f"❌ Database connection error: {e}")
        return None