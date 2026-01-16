**Admin Guide**

- **Purpose:** How to use the admin interface to manage the site: change cover page, upload logo, manage users and items, and control site content.

- **Admin Login:**
  - URL: `http://localhost:5000/login`
  - Use the admin username (default `admin`). If you haven't set a password, run `scripts/reset_admin_password.py` to set the password to `admin123`.

- **Dashboard Access:**
  - After logging in you will be redirected to the admin dashboard: `http://localhost:5000/admin_dashboard`.
  - The top navigation provides links to: `Cover Page`, `Upload Logo`, `Manage Items`, `Users`, `Notifications`, and `Logout`.

- **Change Cover Page (persistent):**
  - Page: `http://localhost:5000/admin_cover_page`
  - Fields: `Main Title`, `Subtitle`, `Description`, `Background Color`, `Text Color`.
  - Preview: Right-hand column shows a live-preview.
  - Persistence: Cover page settings are saved to `database/cover_page.json`. Changes persist across server restarts.
  - Notes: The cover page editor now writes to a JSON file and uses that file at runtime. If the file is missing, defaults are used.

- **Upload Logo:**
  - Page: `http://localhost:5000/admin_upload_logo`
  - Supported image types: `png`, `jpg`, `jpeg`, `gif`.
  - Upload saves the file as `uploads/site_logo.<ext>` and the templates will display it automatically when present.

- **Manage Items:**
  - Page: `http://localhost:5000/admin_manage_items`
  - Actions: Edit an item (including image upload and status change) or delete an item.
  - Add new lost items via `Report New Item`.

- **Manage Users:**
  - Page: `http://localhost:5000/admin_users`
  - Actions: Edit user profile, enable/disable account, delete user.

- **Other admin controls:**
  - Notifications: `http://localhost:5000/notifications` (shows found notifications and related actions)
  - Uploads: Uploaded images are stored in the `uploads/` folder and served at `/uploads/<filename>`.

- **Security & persistence recommendations:**
  - Replace `app.secret_key` in `app.py` with a strong random value in production.
  - Move cover page storage to the database for multi-instance setups (the current JSON file works for single-instance deployments).
  - Ensure MySQL service is running and `DB_CONFIG` in `app.py` contains correct credentials.
  - Run the server with a production WSGI server (Gunicorn/Waitress) behind a reverse proxy for public deployments.

- **Quick commands (PowerShell):**
  - Start server (development):
    ```powershell
    Start-Process 'c:\Users\hi\OneDrive\Desktop\MMU\LOST ITEMS TRACK\run_flask.bat'
    ```
  - Open admin dashboard in browser:
    ```powershell
    Start-Process 'http://localhost:5000/admin_dashboard'
    ```

- **Files added/changed by this guide:**
  - `ADMIN_GUIDE.md` (this file)
  - `app.py` updated: cover page now persists to `database/cover_page.json` and still supports session preview.

- **Public Access (what site visitors can do):**
  - View all reported lost items: `http://localhost:5000/view_lost_items`
    - Search, filter by `status` (Pending/Found/Returned) and `location` using the form on that page.
    - Each item includes a link `Report Found` which opens a reporting form for that item.
  - Report a lost item (public form): `http://localhost:5000/` (home page)
    - Fill in `Item Name`, `Description`, `Location Lost`, `Date Lost`, `Your Name`, `Contact`, and optionally upload an image.
    - Submissions create records in `lost_items` and show a success message.
  - Report found items (public):
    - For any listed item, click the `Report Found` / `I Found This` button which opens `http://localhost:5000/found_item_form/<item_id>`.
    - The found-item form posts to `/submit_found` and notifies the owner (recorded in `found_notifications`).

These public pages are already implemented in the app; this guide points to where they live and how to use them.

If you want, I can:
- Add a small admin-only settings page for site-wide config (contact email, items per page, etc.) and persist them to a single JSON or DB table.
- Move the cover page storage to a database table and add an interface to edit/save versions.
- Harden admin authentication (2FA, rate-limiting).

Which of these would you like next?