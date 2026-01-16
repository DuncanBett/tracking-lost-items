# Lost Items Tracking System

A simple and functional web-based system for tracking lost and found items on campus. Built with PHP, MySQL, and Bootstrap.

## Features

- **Report Lost Items**: Students can report lost items with details, location, and optional images
- **View Lost Items**: Public view of all lost items with filtering and search
- **Found Item Reporting**: Anyone can report finding an item
- **Admin Dashboard**: Admin panel to manage all lost items and view statistics
- **Status Management**: Track items as Pending, Found, or Returned
- **Notifications**: View all found item notifications

## Requirements

- PHP 7.4 or higher
- MySQL 5.7 or higher (or MariaDB)
- Web server (Apache/Nginx) or PHP built-in server
- PHP extensions: mysqli, fileinfo, gd (for image handling)

## Installation

### 1. Database Setup

1. Open phpMyAdmin or MySQL command line
2. Import the database schema:
   ```sql
   mysql -u root -p < database/schema.sql
   ```
   Or manually run the SQL file in `database/schema.sql`

### 2. Configuration

1. Open `config.php` and update database credentials:
   ```php
   define('DB_HOST', 'localhost');
   define('DB_USER', 'root');
   define('DB_PASS', '');
   define('DB_NAME', 'lost_items_db');
   ```

### 3. File Permissions

Create the uploads directory and set permissions:
```bash
mkdir uploads
chmod 755 uploads
```

### 4. Run the Application

**Option A: PHP Built-in Server**
```bash
php -S localhost:8000
```
Then open `http://localhost:8000` in your browser.

**Option B: Apache/Nginx**
- Place the project in your web server's document root
- Configure virtual host if needed
- Access via your configured domain/URL

## Default Admin Credentials

- **Username**: `admin`
- **Password**: `admin123`

**⚠️ IMPORTANT**: Change the default admin password after first login!

To change password, update the database:
```sql
UPDATE admin_users 
SET password = '$2y$10$YOUR_HASHED_PASSWORD' 
WHERE username = 'admin';
```

Or use PHP's `password_hash()` function:
```php
echo password_hash('your_new_password', PASSWORD_DEFAULT);
```

## Project Structure

```
lost-items-track/
├── assets/
│   └── css/
│       └── style.css          # Custom styles
├── database/
│   └── schema.sql             # Database schema
├── uploads/                   # Image uploads directory
├── config.php                 # Database configuration
├── index.php                  # Report lost item form
├── submit_lost_item.php       # Process lost item submission
├── view_lost_items.php        # View all lost items
├── found_item_form.php        # Report found item form
├── submit_found.php           # Process found item submission
├── admin_login.php            # Admin login page
├── admin_dashboard.php        # Admin dashboard
├── update_status.php          # Update item status
├── notifications.php          # View found notifications
├── admin_logout.php           # Admin logout
└── README.md                  # This file
```

## Usage

### For Students

1. **Report Lost Item**: Go to the homepage and fill out the form
2. **View Lost Items**: Browse all lost items and filter by status/location
3. **Report Found Item**: Click "I Found This Item" on any lost item

### For Admins

1. **Login**: Use admin credentials at `/admin_login.php`
2. **Dashboard**: View statistics and manage all lost items
3. **Update Status**: Change item status directly from the dashboard
4. **Notifications**: View all found item reports

## Database Tables

### lost_items
Stores all reported lost items with details, location, owner info, and status.

### found_notifications
Stores notifications when someone reports finding an item.

### admin_users
Stores admin login credentials.

## Security Notes

- Passwords are hashed using PHP's `password_hash()`
- SQL injection protection using prepared statements
- File upload validation (type and size)
- Session-based admin authentication
- Input sanitization on output

## Optional Enhancements

You can extend this system with:

- **Email Notifications**: Send emails to owners when items are found
- **SMS Notifications**: Integrate SMS API for instant notifications
- **Search Functionality**: Advanced search with multiple filters
- **Export Reports**: Generate CSV/PDF reports
- **Image Gallery**: Better image management
- **User Accounts**: Student login system
- **Mobile App**: React Native or Flutter app

## Troubleshooting

### Database Connection Error
- Check database credentials in `config.php`
- Ensure MySQL service is running
- Verify database exists

### Image Upload Not Working
- Check `uploads/` directory exists and has write permissions
- Verify PHP `upload_max_filesize` and `post_max_size` settings
- Check file type restrictions

### Session Issues
- Ensure PHP sessions are enabled
- Check session directory permissions

## License

This project is open source and available for educational purposes.

## Support

For issues or questions, please contact your system administrator.

---

**Developed for MMU (Multimedia University) Lost Items Tracking System**

