# 📊 Logging Configuration Guide

## Overview

The Lost Items Tracking System now includes a comprehensive logging system with configurable file size limits to allow logs to expand as needed.

---

## ✨ Logging Features Implemented

### 1. **Rotating File Handler**
- **Max File Size**: 10 MB per log file
- **Backup Files**: 10 backup files (total: 100 MB of logs)
- **Auto-Rotation**: Automatically creates new log files when size limit reached
- **Log Location**: `logs/lost_items_app.log`

### 2. **What Gets Logged**

#### Authentication Events
- ✅ Successful admin logins (username, IP address)
- ✅ Successful user logins (username, email, IP address)
- ✅ Failed login attempts (username/email, IP address)
- ✅ User registrations (email, username, IP address)
- ✅ Registration validation failures
- ✅ Admin & user logouts (username, IP address)

#### System Events
- ✅ Application startup
- ✅ Database connections (success/failure)
- ✅ Database errors with details
- ✅ Remember me session activations

#### Log Levels
- **INFO**: Normal operations, logins, registrations, logouts
- **WARNING**: Validation failures, missing data, duplicate accounts
- **ERROR**: Database errors, connection failures

---

## 📂 Log File Structure

### Location
```
/logs/
├── lost_items_app.log          # Current active log
├── lost_items_app.log.1        # Previous log (rotated)
├── lost_items_app.log.2        # Older log
├── lost_items_app.log.3
└── ... (up to 10 backups)
```

### Log Entry Format
```
2025-11-22 16:45:23 - flask.app - INFO - User login successful - Username: john_doe, Email: john@example.com, IP: 127.0.0.1
2025-11-22 16:46:45 - flask.app - ERROR - Database error during login: Lost connection to MySQL server, IP: 192.168.1.100
```

---

## 🎯 Log Rotation Details

| Setting | Value |
|---------|-------|
| Max File Size | 10 MB |
| Backup Count | 10 files |
| Total Log Space | ~100 MB |
| Rotation Trigger | When current log reaches 10 MB |
| Auto-Naming | `.1`, `.2`, `.3`, etc. |

### Example Rotation Timeline
```
1. lost_items_app.log reaches 10 MB
   ↓
2. System renames to lost_items_app.log.1
   ↓
3. New lost_items_app.log file created
   ↓
4. Process repeats until 10 backups exist
   ↓
5. Oldest backup (lost_items_app.log.10) is deleted
```

---

## 🔍 How to View Logs

### Windows PowerShell
```powershell
# View latest logs (last 50 lines)
Get-Content -Path "logs\lost_items_app.log" -Tail 50

# Watch logs in real-time
Get-Content -Path "logs\lost_items_app.log" -Wait
```

### Command Line
```bash
# View last 50 lines
type logs\lost_items_app.log | findstr /S "" | tail -50

# Search for specific errors
findstr /I "ERROR" logs\lost_items_app.log

# Search for user logins
findstr /I "User login successful" logs\lost_items_app.log
```

### Text Editor
- Open `logs/lost_items_app.log` with any text editor (Notepad, VS Code, etc.)
- File grows as application runs
- Automatically rotates when full

---

## 📋 Sample Log Entries

### Successful Login
```
2025-11-22 16:45:23 - flask.app - INFO - Admin login successful - Username: admin, IP: 127.0.0.1
```

### Failed Login
```
2025-11-22 16:46:15 - flask.app - WARNING - Failed login attempt - Username/Email: john@example.com, IP: 192.168.1.5
```

### New Registration
```
2025-11-22 16:47:00 - flask.app - INFO - New user registered successfully - Email: jane@example.com, Username: jane_doe, IP: 127.0.0.1
```

### Database Error
```
2025-11-22 16:48:30 - flask.app - ERROR - Error connecting to MySQL: 2003 (HY000): Can't connect to MySQL server, IP: 127.0.0.1
```

### Logout
```
2025-11-22 16:50:45 - flask.app - INFO - User logout - Username: john_doe, IP: 127.0.0.1
```

---

## 🔧 Configuration Options

To modify logging behavior, edit `app.py`:

### Change Max File Size (Currently 10 MB)
```python
# In app.py, find this line:
maxBytes=10 * 1024 * 1024,  # 10MB per log file

# Change to different size (example: 50 MB):
maxBytes=50 * 1024 * 1024,  # 50MB per log file
```

### Change Number of Backups (Currently 10)
```python
# In app.py, find this line:
backupCount=10  # Keep 10 backup files

# Change to different number (example: 20):
backupCount=20  # Keep 20 backup files
```

### Change Log Level (Currently INFO)
```python
# In app.py, find these lines:
file_handler.setLevel(logging.INFO)      # File logs INFO and above
console_handler.setLevel(logging.WARNING)  # Console logs WARNING and above
app.logger.setLevel(logging.INFO)         # App logs INFO and above

# Change to DEBUG for more detailed logs:
file_handler.setLevel(logging.DEBUG)
app.logger.setLevel(logging.DEBUG)
```

---

## 📊 Log File Growth Estimation

Based on typical usage:

| Scenario | Log Growth | Rotation Frequency |
|----------|-----------|-------------------|
| Light (10 logins/day) | ~100 KB/day | Every 100 days |
| Medium (100 logins/day) | ~1 MB/day | Every 10 days |
| Heavy (1000 logins/day) | ~10 MB/day | Every 1 day |

---

## 🛡️ Security & Privacy

### Logged Data
- ✅ Usernames and emails (encrypted in database)
- ✅ IP addresses (for security auditing)
- ✅ Action timestamps
- ✅ Event types

### NOT Logged
- ❌ Passwords (never logged in any form)
- ❌ Personal phone numbers
- ❌ Profile pictures or uploads
- ❌ Session tokens

### Recommendations
- ✅ Regularly review logs for suspicious activity
- ✅ Archive old logs periodically
- ✅ Restrict access to log files on production server
- ✅ Monitor for multiple failed login attempts from same IP

---

## 🚀 Getting Started

1. **Run the application** - Logs directory creates automatically
2. **Open `logs/lost_items_app.log`** - Start recording events immediately
3. **Monitor logins** - Track user and admin access
4. **Check errors** - Find database or system issues
5. **Audit trails** - Review IP addresses and timestamps

---

## ✅ Checklist: Logging is Active

- [x] Logging system initialized in app.py
- [x] Rotating file handler configured
- [x] File size limit set to 10 MB
- [x] 10 backup files maintained (100 MB total)
- [x] Login/registration events logged
- [x] Logout events logged
- [x] Database errors logged
- [x] IP addresses captured for security
- [x] Log file created automatically
- [x] Logs auto-rotate when full

---

## 📞 Summary

Your Lost Items Tracking System now has **production-ready logging** with:
- ✅ Automatic log rotation
- ✅ Configurable file size (10 MB default, expandable to 100 MB per file)
- ✅ Security audit trails
- ✅ Easy monitoring and debugging
- ✅ Zero code changes needed to use it

**The logs will expand automatically as your application grows!**

View logs at: `logs/lost_items_app.log`
