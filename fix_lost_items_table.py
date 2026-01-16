"""Fix the lost_items table by adding user_id column"""
import mysql.connector
from mysql.connector import Error

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Dun48130#',
    'database': 'lost_items_db'
}

def fix_lost_items_table():
    """Add user_id column to lost_items table if missing"""
    try:
        print("Connecting to MySQL database...")
        conn = mysql.connector.connect(**DB_CONFIG)
        
        if conn.is_connected():
            print("✓ Connected to database!")
            cursor = conn.cursor()

            print("\nChecking if user_id column exists...")
            cursor.execute("DESCRIBE lost_items")
            columns = cursor.fetchall()
            
            column_names = [col[0] for col in columns]
            
            if 'user_id' in column_names:
                print("✓ user_id column already exists")
            else:
                print("✗ user_id column missing - adding it now...")
                
                # Add user_id column
                cursor.execute("""
                    ALTER TABLE lost_items 
                    ADD COLUMN user_id INT AFTER id,
                    ADD FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL,
                    ADD INDEX idx_user_id (user_id)
                """)
                conn.commit()
                print("✓ Added user_id column successfully")
            
            # Check for other missing columns
            missing_columns = []
            if 'reward_offered' not in column_names:
                cursor.execute("ALTER TABLE lost_items ADD COLUMN reward_offered DECIMAL(10, 2) DEFAULT 0.00")
                missing_columns.append('reward_offered')
            
            if 'category' not in column_names:
                cursor.execute("ALTER TABLE lost_items ADD COLUMN category VARCHAR(100)")
                missing_columns.append('category')
            
            if missing_columns:
                conn.commit()
                print(f"✓ Added missing columns: {', '.join(missing_columns)}")
            
            # List all columns
            print("\nCurrent columns in lost_items table:")
            cursor.execute("DESCRIBE lost_items")
            columns = cursor.fetchall()
            for col in columns:
                print(f"  - {col[0]}: {col[1]}")
            
            cursor.close()
            conn.close()
            
            print("\n" + "="*50)
            print("SUCCESS! Table fixed!")
            print("="*50)
            print("\nYou can now submit lost items with user tracking.")
            print("Refresh your browser and try submitting again.")
            
            return True
            
    except Error as e:
        print(f"\n✗ ERROR: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure MySQL service is running")
        print("2. Check database credentials")
        print("3. Verify 'lost_items_db' database exists")
        return False

if __name__ == "__main__":
    print("="*50)
    print("Lost Items Table - Add Missing Columns")
    print("="*50)
    print()
    
    fix_lost_items_table()
