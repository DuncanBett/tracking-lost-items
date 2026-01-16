# 📊 Quick Logging Reference

## What Changed

Your Flask application now has **enhanced logging with automatic file expansion**:

### Key Features
- 📝 Logs saved to: `logs/lost_items_app.log`
- 📊 Max file size: **10 MB** (easily expandable)
- 🔄 Auto-rotation: Creates backups when log is full
- 💾 Backup count: **10 files** (100 MB total storage)
- ⏱️ Timestamp: Every log entry includes date & time
- 🔒 Security: Logs IP addresses for audit trails

---

## View Your Logs

### Quick Look (Last 50 lines)
```powershell
Get-Content -Path "logs\lost_items_app.log" -Tail 50
```

### Real-Time Monitoring
```powershell
Get-Content -Path "logs\lost_items_app.log" -Wait
```

### Search for Errors
```powershell
Select-String "ERROR" "logs\lost_items_app.log"
```

### Search for Logins
```powershell
Select-String "login" "logs\lost_items_app.log" -CaseSensitive
```

---

## What Gets Logged

### Login Events
```
✓ Successful admin logins
✓ Successful user logins  
✓ Failed login attempts
✓ Missing credentials attempts
```

### Registration Events
```
✓ New user registrations
✓ Validation failures
✓ Duplicate accounts
✓ Weak passwords
```

### System Events
```
✓ Application startup
✓ Database connections
✓ Database errors
✓ User/Admin logouts
✓ Remember me activations
```

---

## Configuration

### To Increase Log Size (Currently 10 MB)

**Edit `app.py` line 27:**
```python
# Change this:
maxBytes=10 * 1024 * 1024,  # 10MB

# To larger size:
maxBytes=50 * 1024 * 1024,  # 50MB
# or
maxBytes=100 * 1024 * 1024, # 100MB
```

### To Keep More Backups (Currently 10)

**Edit `app.py` line 28:**
```python
# Change this:
backupCount=10  # 10 backups = 100MB total

# To more backups:
backupCount=20  # 20 backups = 200MB total
```

---

## Log Entry Examples

### Successful Login
```
2025-11-22 16:45:23 - flask.app - INFO - Admin login successful - Username: admin, IP: 127.0.0.1
```

### New Registration  
```
2025-11-22 16:47:00 - flask.app - INFO - New user registered successfully - Email: jane@example.com, Username: jane_doe, IP: 127.0.0.1
```

### Failed Login
```
2025-11-22 16:46:15 - flask.app - WARNING - Failed login attempt - Username/Email: test@test.com, IP: 192.168.1.5
```

### Database Error
```
2025-11-22 16:48:30 - flask.app - ERROR - Error connecting to MySQL: Connection refused, IP: 127.0.0.1
```

---

## File Rotation Example

When logs grow:
```
1. lost_items_app.log (10 MB) ← Reaches limit
2. Renamed to lost_items_app.log.1
3. New lost_items_app.log created
4. Process repeats...
5. After 10 rotations, oldest is deleted
```

---

## Where to Find Detailed Info

📖 **Full Documentation**: See `LOGGING_GUIDE.md` for complete details
