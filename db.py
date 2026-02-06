import psycopg2

def get_db_connection():
    conn = psycopg2.connect(
        host="localhost",
        database="db_name",
        user="db_user",
        password="db_password" 
    )
    return conn