"""Create database and tables for Lost Items Tracking System"""
import mysql.connector
from mysql.connector import Error
import os

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Dun48130#'  # MySQL root password
}

def create_database():
    """Create the database and all tables"""
    try:
        # Connect to MySQL server (without specifying database)
        print("Connecting to MySQL server...")
        conn = mysql.connector.connect(**DB_CONFIG)
        
        if conn.is_connected():
            print("OK Connected to MySQL server!")
            cursor = conn.cursor()
            
            # Read and execute schema.sql
            schema_file = os.path.join('database', 'schema.sql')
            
            if not os.path.exists(schema_file):
                print(f"ERROR: Schema file not found: {schema_file}")
                return False
            
            print(f"\nReading schema file: {schema_file}")
            with open(schema_file, 'r', encoding='utf-8') as file:
                schema_sql = file.read()
            
            # Split SQL statements (semicolon separated)
            statements = [stmt.strip() for stmt in schema_sql.split(';') if stmt.strip() and not stmt.strip().startswith('--')]
            
            print("\nExecuting SQL statements...")
            for i, statement in enumerate(statements, 1):
                if statement:
                    try:
                        cursor.execute(statement)
                        print(f"  [{i}] OK")
                    except Error as e:
                        # Ignore "database exists" errors
                        if "database exists" in str(e).lower() or "1007" in str(e):
                            print(f"  [{i}] OK (already exists)")
                        else:
                            print(f"  [{i}] WARNING: {e}")
            
            # Commit changes
            conn.commit()
            print("\nOK Database and tables created successfully!")
            
            # Verify tables were created
            cursor.execute("USE lost_items_db")
            cursor.execute("SHOW TABLES")
            tables = cursor.fetchall()
            
            print(f"\nOK Found {len(tables)} tables:")
            for table in tables:
                print(f"  - {table[0]}")
            
            # Check admin user
            cursor.execute("SELECT COUNT(*) FROM admin_users")
            admin_count = cursor.fetchone()[0]
            print(f"\nOK Admin users: {admin_count}")
            
            cursor.close()
            conn.close()
            print("\n" + "="*50)
            print("SUCCESS! Database is ready to use!")
            print("="*50)
            print("\nDefault admin credentials:")
            print("  Username: admin")
            print("  Password: admin123")
            print("\nYou can now run: python app.py")
            
            return True
            
    except Error as e:
        print(f"\nERROR: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure MySQL service is running")
        print("2. Check database credentials in this script")
        print("3. Verify MySQL is installed and accessible")
        return False

if __name__ == "__main__":
    print("="*50)
    print("Lost Items Tracking System - Database Setup")
    print("="*50)
    print()
    
    create_database()

