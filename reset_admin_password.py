"""Reset admin password to admin123"""
import mysql.connector
from mysql.connector import Error
from werkzeug.security import generate_password_hash

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Dun48130#',
    'database': 'lost_items_db'
}

def reset_admin_password():
    """Reset admin password"""
    try:
        print("Connecting to MySQL database...")
        conn = mysql.connector.connect(**DB_CONFIG)
        
        if conn.is_connected():
            print("✓ Connected to database!")
            cursor = conn.cursor()
            
            # Generate new password hash
            password = 'Dunbett2003#'
            hashed_password = generate_password_hash(password)
            
            print(f"\nResetting admin password to: {password}")
            print(f"Hash: {hashed_password}")
            
            # Update the admin user password
            cursor.execute(
                "UPDATE admin_users SET password = %s WHERE username = 'admin'",
                (hashed_password,)
            )
            
            conn.commit()
            
            if cursor.rowcount > 0:
                print(f"\n✓ Successfully updated {cursor.rowcount} admin user(s)")
            else:
                # If no rows updated, insert the admin user
                print("\n! Admin user doesn't exist, creating it...")
                cursor.execute(
                    "INSERT INTO admin_users (username, password) VALUES (%s, %s)",
                    ('admin', hashed_password)
                )
                conn.commit()
                print(f"✓ Created admin user")
            
            cursor.close()
            conn.close()
            
            print("\n" + "="*50)
            print("SUCCESS! Admin password reset!")
            print("="*50)
            print("\nLogin Credentials:")
            print("  Username: admin")
            print("  Password: Dunbett2003#")
            print("\nAccess admin dashboard at:")
            print("  http://127.0.0.1:5000/admin_login")
            
            return True
            
    except Error as e:
        print(f"\n✗ ERROR: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure MySQL service is running")
        print("2. Check database credentials in this script")
        print("3. Make sure the database 'lost_items_db' exists")
        return False

if __name__ == "__main__":
    print("="*50)
    print("Admin Password Reset Tool")
    print("="*50)
    print()
    
    reset_admin_password()
