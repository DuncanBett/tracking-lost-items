"""Test database connection"""
import mysql.connector
from mysql.connector import Error

try:
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password='Dun48130#',
        database='lost_items_db'
    )
    
    if conn.is_connected():
        print("OK Database connection successful!")
        
        cursor = conn.cursor()
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        print(f"OK Found {len(tables)} tables:")
        for table in tables:
            print(f"  - {table[0]}")
        
        # Check if admin user exists
        cursor.execute("SELECT COUNT(*) FROM admin_users")
        admin_count = cursor.fetchone()[0]
        print(f"OK Admin users: {admin_count}")
        
        cursor.close()
        conn.close()
        print("\nOK Database is ready to use!")
        
except Error as e:
        print(f"X Database connection error: {e}")
        print("\nPlease check:")
        print("1. MySQL service is running")
        print("2. Database 'lost_items_db' exists")
        print("3. Database credentials in app.py are correct")

