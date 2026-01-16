"""Setup MySQL stored procedure with cursor for processing found items"""
import mysql.connector
from mysql.connector import Error
import os

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Dun48130#',
    'database': 'lost_items_db'
}

def setup_cursor_procedure():
    """Create the stored procedure with cursor"""
    try:
        print("Connecting to MySQL database...")
        conn = mysql.connector.connect(**DB_CONFIG)
        
        if conn.is_connected():
            print("OK Connected to database!")
            cursor = conn.cursor()
            
            # Read the stored procedure SQL file
            procedure_file = os.path.join('database', 'cursor_procedure.sql')
            
            if not os.path.exists(procedure_file):
                print(f"ERROR: Procedure file not found: {procedure_file}")
                return False
            
            print(f"\nReading procedure file: {procedure_file}")
            with open(procedure_file, 'r', encoding='utf-8') as file:
                procedure_sql = file.read()
            
            # Execute the procedure creation
            print("\nCreating stored procedure...")
            for statement in procedure_sql.split('DELIMITER'):
                if statement.strip() and not statement.strip().startswith('--'):
                    # Remove DELIMITER commands and execute
                    clean_statement = statement.replace('$$', '').strip()
                    if clean_statement and 'CREATE PROCEDURE' in clean_statement.upper():
                        try:
                            cursor.execute(clean_statement)
                            print("OK Stored procedure 'notify_owners' created successfully!")
                        except Error as e:
                            if "already exists" in str(e).lower():
                                print("OK Stored procedure already exists (dropped and recreated)")
                                # Drop and recreate
                                cursor.execute("DROP PROCEDURE IF EXISTS notify_owners")
                                cursor.execute(clean_statement)
                                print("OK Stored procedure recreated successfully!")
                            else:
                                print(f"WARNING: {e}")
            
            conn.commit()
            cursor.close()
            conn.close()
            
            print("\n" + "="*50)
            print("SUCCESS! Stored procedure is ready to use!")
            print("="*50)
            print("\nYou can now:")
            print("1. Go to Admin Dashboard")
            print("2. Click 'Process Found Items' button")
            print("3. The cursor will process all found items")
            
            return True
            
    except Error as e:
        print(f"\nERROR: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure MySQL service is running")
        print("2. Check database credentials")
        print("3. Verify database 'lost_items_db' exists")
        return False

if __name__ == "__main__":
    print("="*50)
    print("MySQL Cursor Stored Procedure Setup")
    print("="*50)
    print()
    setup_cursor_procedure()
