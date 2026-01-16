# MySQL Cursor Implementation Guide - Lost Items Tracking System

## Overview

This system uses a **MySQL stored procedure with cursor** to process all "Found" items and prepare notifications for owners. This is a practical, real-world implementation perfect for school projects.

---

## 📋 What is a MySQL Cursor?

A **cursor** is a database object that allows you to process rows one-by-one from a result set. In MySQL, cursors must be used inside **stored procedures**.

**Why use cursors?**
- Process large datasets row-by-row
- Perform complex operations on each row
- Prepare notifications, emails, or reports
- Update multiple records based on conditions

---

## 🗄️ Database Structure

### Stored Procedure: `notify_owners()`

**Location**: `database/cursor_procedure.sql`

**What it does:**
1. Declares a cursor to select all items with status = 'Found'
2. Loops through each found item
3. Creates notification messages for each owner
4. Returns all notifications as a result set

**Key Components:**
- `DECLARE CURSOR` - Defines the cursor query
- `OPEN cur` - Opens the cursor
- `FETCH` - Gets the next row
- `LOOP` - Processes each row
- `CLOSE cur` - Closes the cursor

---

## 🚀 Setup Instructions

### Step 1: Create the Stored Procedure

Run the setup script:
```bash
python setup_cursor_procedure.py
```

Or manually in MySQL:
```sql
-- Open database/cursor_procedure.sql and execute it in MySQL Workbench
```

### Step 2: Verify the Procedure

Test in MySQL:
```sql
USE lost_items_db;
CALL notify_owners();
```

You should see a list of notifications for all found items.

---

## 💻 Flask Integration

### Route: `/process_found_items`

**File**: `app.py` (lines 351-387)

**How it works:**
1. Admin clicks "Process Found Items" button
2. Flask calls the stored procedure using `cursor.callproc('notify_owners')`
3. Gets results from `cursor.stored_results()`
4. Displays notifications on dashboard

**Code:**
```python
@app.route('/process_found_items', methods=['POST'])
def process_found_items():
    cursor = conn.cursor(dictionary=True)
    
    # Call the stored procedure
    cursor.callproc('notify_owners')
    
    # Get results
    notifications = []
    for result in cursor.stored_results():
        notifications = result.fetchall()
    
    # Store in session and display
    session['processed_notifications'] = notifications
    return redirect(url_for('admin_dashboard'))
```

---

## 🎯 How to Use

### For Admins:

1. **Login to Admin Dashboard**
   - Go to: `http://localhost:5000/admin_login`
   - Username: `admin`
   - Password: `admin123`

2. **View Found Items**
   - Dashboard shows count of "Found" items
   - If there are found items, a button appears

3. **Process Found Items**
   - Click **"Process Found Items"** button
   - System calls the MySQL cursor procedure
   - All found items are processed row-by-row
   - Notifications are displayed in a table

4. **View Results**
   - See all processed notifications
   - Each notification shows:
     - Item ID
     - Item Name
     - Owner Name
     - Owner Contact
     - Location Lost
     - Notification Message

---

## 📊 Example Workflow

### Scenario:
1. Student reports lost iPhone (status: Pending)
2. Someone finds it and reports (status: Found)
3. Admin clicks "Process Found Items"
4. Cursor processes the item:
   - Creates notification message
   - Prepares owner contact info
   - Returns notification data
5. Admin sees notification ready to send

### Database Flow:
```
lost_items table:
id: 1, item_name: "iPhone 13", status: "Found"
    ↓
Cursor fetches this row
    ↓
Creates notification: "Your lost item 'iPhone 13' has been found!"
    ↓
Returns notification to Flask
    ↓
Displays on admin dashboard
```

---

## 🔧 Advanced Features

### Option 1: Auto-Update Status

Uncomment this line in `cursor_procedure.sql`:
```sql
UPDATE lost_items SET status = 'Returned' WHERE id = v_item_id;
```

This automatically marks items as "Returned" after processing.

### Option 2: Add Email Integration

Modify the stored procedure to log notifications:
```sql
INSERT INTO notification_log (item_id, owner_contact, message, sent_at)
VALUES (v_item_id, v_owner_contact, notification_message, NOW());
```

### Option 3: Filter by Date

Only process items found in the last 7 days:
```sql
DECLARE cur CURSOR FOR
    SELECT id, item_name, owner_contact
    FROM lost_items
    WHERE status = 'Found'
    AND date_reported >= DATE_SUB(NOW(), INTERVAL 7 DAY);
```

---

## 🐛 Troubleshooting

### Error: "Procedure doesn't exist"
**Solution**: Run `python setup_cursor_procedure.py`

### Error: "No results returned"
**Solution**: Make sure you have items with status = 'Found'

### Error: "Cursor already open"
**Solution**: The procedure handles this automatically with error handlers

### No button appears
**Solution**: You need items with status = 'Found' for the button to show

---

## 📝 Key SQL Concepts

### 1. Cursor Declaration
```sql
DECLARE cur CURSOR FOR
    SELECT id, item_name FROM lost_items WHERE status = 'Found';
```

### 2. Cursor Loop
```sql
OPEN cur;
notification_loop: LOOP
    FETCH cur INTO v_item_id, v_item_name;
    IF done THEN LEAVE notification_loop; END IF;
    -- Process row here
END LOOP;
CLOSE cur;
```

### 3. Error Handling
```sql
DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = TRUE;
```

---

## ✅ Testing Checklist

- [ ] Stored procedure created successfully
- [ ] Can call procedure in MySQL: `CALL notify_owners();`
- [ ] Admin dashboard shows "Process Found Items" button
- [ ] Button processes found items correctly
- [ ] Notifications display in table
- [ ] No errors in Flask console

---

## 🎓 Learning Points

1. **Cursors** process data row-by-row
2. **Stored procedures** encapsulate complex logic
3. **Flask** can call stored procedures easily
4. **Real-world** applications use this pattern for:
   - Batch processing
   - Email notifications
   - Report generation
   - Data migration

---

## 📚 Files Reference

- **Stored Procedure**: `database/cursor_procedure.sql`
- **Setup Script**: `setup_cursor_procedure.py`
- **Flask Route**: `app.py` (line 351)
- **Admin Template**: `templates/admin_dashboard.html` (line 41)

---

**Ready to use!** The cursor implementation is fully integrated and ready for your school project! 🎉
