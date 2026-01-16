"""Update database schema to add user accounts"""
import mysql.connector
from mysql.connector import Error

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Dun48130#',
    'database': 'lost_items_db'
}

def update_database():
    """Update database schema"""
    try:
        print("Connecting to MySQL database...")
        conn = mysql.connector.connect(**DB_CONFIG)
        
        if conn.is_connected():
            print("✓ Connected to database!")
            cursor = conn.cursor()

            sql_statements = [
                # Create users table
                """CREATE TABLE IF NOT EXISTS users (
                    user_id INT AUTO_INCREMENT PRIMARY KEY,
                    email VARCHAR(255) UNIQUE NOT NULL,
                    username VARCHAR(100) UNIQUE NOT NULL,
                    password VARCHAR(255) NOT NULL,
                    full_name VARCHAR(150) NOT NULL,
                    phone VARCHAR(20),
                    profile_picture VARCHAR(255) DEFAULT NULL,
                    bio TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    is_active BOOLEAN DEFAULT TRUE,
                    INDEX idx_email (email),
                    INDEX idx_username (username)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",

                # Add user_id to lost_items if not exists
                """ALTER TABLE lost_items ADD COLUMN IF NOT EXISTS user_id INT,
                   ADD CONSTRAINT IF NOT EXISTS fk_lost_items_user 
                   FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL,
                   ADD INDEX IF NOT EXISTS idx_user_id (user_id)""",

                # Add columns to lost_items
                """ALTER TABLE lost_items ADD COLUMN IF NOT EXISTS reward_offered DECIMAL(10, 2) DEFAULT 0.00""",
                """ALTER TABLE lost_items ADD COLUMN IF NOT EXISTS category VARCHAR(100)""",

                # Add columns to found_notifications
                """ALTER TABLE found_notifications ADD COLUMN IF NOT EXISTS finder_user_id INT""",
                """ALTER TABLE found_notifications ADD CONSTRAINT IF NOT EXISTS fk_found_notif_user 
                   FOREIGN KEY (finder_user_id) REFERENCES users(user_id) ON DELETE SET NULL""",
                """ALTER TABLE found_notifications ADD COLUMN IF NOT EXISTS status ENUM('Pending', 'Contacted', 'Resolved') DEFAULT 'Pending'""",
            ]

            print("\nExecuting SQL statements...")
            for i, statement in enumerate(sql_statements, 1):
                try:
                    cursor.execute(statement)
                    print(f"  [{i}] ✓ OK")
                except Error as e:
                    if "already exists" in str(e).lower() or "duplicate" in str(e).lower():
                        print(f"  [{i}] ✓ OK (already exists)")
                    else:
                        print(f"  [{i}] ✗ WARNING: {e}")

            conn.commit()
            cursor.close()
            conn.close()
            
            print("\n" + "="*50)
            print("SUCCESS! Database schema updated!")
            print("="*50)
            print("\nNew Features Available:")
            print("  ✓ User registration and login")
            print("  ✓ User profiles and dashboard")
            print("  ✓ Track lost items by user")
            print("  ✓ Better item categorization")
            print("  ✓ Reward tracking for items")
            print("\nYou can now run: python app.py")
            
            return True
            
    except Error as e:
        print(f"\n✗ ERROR: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure MySQL service is running")
        print("2. Check database credentials")
        print("3. Verify 'lost_items_db' exists")
        return False

if __name__ == "__main__":
    print("="*50)
    print("Lost Items Tracking - Database Schema Update")
    print("="*50)
    print()
    
    update_database()
