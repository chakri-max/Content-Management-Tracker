# 📋 Content Management Tracker

A professional, beginner-friendly web application for managing, organizing, and tracking digital content for a company. Built with **Python Flask**, **SQLite**, **HTML**, **CSS**, and **JavaScript**.

---

## 🗂️ Project Structure

```
Chakri project 1/
│
├── app.py               ← Main Flask application (all routes & logic)
├── database.py          ← Database setup, schema, and sample data
├── requirements.txt     ← Python packages needed
├── content_tracker.db   ← SQLite database (auto-created on first run)
├── README.md            ← This file
│
├── templates/           ← HTML pages (Jinja2 templates)
│   ├── base.html        ← Shared layout: sidebar, topbar, flash messages
│   ├── dashboard.html   ← Dashboard with stats and activity log
│   ├── content.html     ← Content list with search & filters
│   ├── add_content.html ← Form to create new content
│   ├── edit_content.html← Form to edit existing content
│   └── view_content.html← Full detail view of a content item
│
└── static/
    ├── css/
    │   └── style.css    ← All styles (white & blue corporate theme)
    └── js/
        └── main.js      ← Sidebar toggle, modal, flash dismiss, clock
```

---

## 🚀 Installation Instructions

### Step 1 — Make sure Python is installed

Open a terminal and check:
```bash
python --version
```
You need **Python 3.8 or higher**. Download it from [python.org](https://www.python.org/downloads/) if needed.

### Step 2 — Open a terminal in the project folder

```bash
cd "c:\Chakri project 1"
```

### Step 3 — (Optional but recommended) Create a virtual environment

A virtual environment keeps your project's packages separate from other Python projects.

```bash
# Create virtual environment
python -m venv venv

# Activate it (Windows PowerShell)
.\venv\Scripts\Activate.ps1

# Activate it (Windows Command Prompt)
venv\Scripts\activate.bat
```

### Step 4 — Install required packages

```bash
pip install -r requirements.txt
```

This installs **Flask** (the web framework).

---

## ▶️ How to Run Locally

```bash
python app.py
```

You should see output like:
```
✅ Database seeded with 10 sample content records.
 * Running on http://127.0.0.1:5000
 * Debug mode: on
```

Open your browser and go to: **http://localhost:5000**

The application starts with **10 sample content records** automatically.

> **To stop the server**, press `Ctrl + C` in the terminal.

---

## ✨ Features

| Feature | Description |
|---|---|
| **Dashboard** | Live stats: Total, Published, Draft, Pending content |
| **Content List** | Browse all content with sortable table |
| **Search** | Search content by title in real time |
| **Filter** | Filter by category or publishing status |
| **Add Content** | Create new content records with full form |
| **Edit Content** | Update any existing record |
| **View Details** | See full content info and change history |
| **Delete** | Remove content with a confirmation dialog |
| **Activity Log** | Track every create, update, and delete action |
| **Persistent Data** | SQLite database survives app restarts |

---

## 📊 Content Statuses

| Status | Meaning |
|---|---|
| 🟡 **Draft** | Work in progress, not ready for review |
| 🟠 **Under Review** | Submitted for team review |
| 🔵 **Approved** | Reviewed and approved, not yet live |
| 🟢 **Published** | Live and publicly available |

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| **Python 3** | Programming language |
| **Flask** | Web framework (routes, templating, server) |
| **SQLite** | Lightweight database (no extra setup needed) |
| **Jinja2** | HTML templating engine (included with Flask) |
| **HTML5** | Page structure |
| **CSS3** | Styling (white & blue theme, responsive) |
| **JavaScript** | Sidebar toggle, modal, flash messages, clock |

---

## 🗄️ Database Schema

### `content` table
Stores all content records.

| Column | Type | Description |
|---|---|---|
| id | INTEGER | Primary key, auto-incremented |
| title | TEXT | Content title (required) |
| category | TEXT | Blog / News / Tutorial / Report / Policy / Other |
| description | TEXT | Detailed description |
| author | TEXT | Author's full name |
| status | TEXT | draft / under_review / approved / published |
| created_at | DATETIME | When the record was created |
| updated_at | DATETIME | When the record was last changed |

### `activity_log` table
Records all changes for audit/history purposes.

| Column | Type | Description |
|---|---|---|
| id | INTEGER | Primary key |
| content_id | INTEGER | Which content was changed |
| action | TEXT | created / updated / deleted |
| details | TEXT | Human-readable description of the change |
| timestamp | DATETIME | When the action occurred |

---

## 🎓 Beginner Explanation

If you are new to web development, here is what each technology does in this project:

**Flask** is like the "brain" of the app. It listens for requests (when you click a link or submit a form), figures out what to do, talks to the database, and sends back a web page.

**SQLite** is the "storage". It saves all your content records to a file (`content_tracker.db`) on your computer. The data stays there even after you close the app.

**HTML** is the "skeleton". It defines the structure of each page — the sidebar, tables, forms, and buttons.

**CSS** is the "clothing". It makes everything look professional with colors, spacing, fonts, and animations.

**JavaScript** adds "behaviour". It makes the sidebar slide open on mobile, shows a confirmation popup before deleting, and auto-dismisses notification messages.

**Jinja2** is the "connector" between Flask and HTML. It lets you put Python data (like a list of content items) directly into your HTML pages using `{{ variable }}` syntax.

---

## 🔧 Troubleshooting

**"Flask is not recognized"** → Make sure you ran `pip install -r requirements.txt` and your virtual environment is activated.

**"Port 5000 is already in use"** → Either close the other app using port 5000, or change the port in `app.py`:
```python
app.run(debug=True, port=5001)
```

**"TemplateNotFound error"** → Make sure you are running `python app.py` from inside the project folder (`c:\Chakri project 1`).

**Database reset** → Delete `content_tracker.db` and restart the app. It will re-create the database with fresh sample data.

---

## 📝 License

This project is for educational and demonstration purposes. Free to use and modify.
