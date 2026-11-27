"""
app.py
------
Main Flask application for the Content Management Tracker.
Defines all routes for the dashboard, content CRUD, search/filter, and activity log.
"""

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from database import get_db, init_db
from datetime import datetime
import os

# ── App Configuration ────────────────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = 'cmt_secret_key_2026'   # Required for flash messages (session)

# Initialize the database when the app starts
with app.app_context():
    init_db()


# ── Helper: Status label mapping ─────────────────────────────────────────────
STATUS_LABELS = {
    'draft':        'Draft',
    'under_review': 'Under Review',
    'approved':     'Approved',
    'published':    'Published',
}

CATEGORY_OPTIONS = ['Blog', 'News', 'Tutorial', 'Report', 'Policy', 'Other']


# ── ROUTES ───────────────────────────────────────────────────────────────────

@app.route('/')
def dashboard():
    """
    Dashboard page — shows summary statistics and recent activity.
    """
    db = get_db()

    # ── Stat counts ──────────────────────────────────────────────────────────
    total      = db.execute("SELECT COUNT(*) FROM content").fetchone()[0]
    published  = db.execute("SELECT COUNT(*) FROM content WHERE status='published'").fetchone()[0]
    draft      = db.execute("SELECT COUNT(*) FROM content WHERE status='draft'").fetchone()[0]
    # 'Pending' = under_review + approved (not yet published)
    pending    = db.execute(
        "SELECT COUNT(*) FROM content WHERE status IN ('under_review','approved')"
    ).fetchone()[0]

    # ── Recently updated content (last 5) ────────────────────────────────────
    recent_content = db.execute("""
        SELECT * FROM content
        ORDER BY updated_at DESC
        LIMIT 5
    """).fetchall()

    # ── Recent activity log (last 10 entries) ────────────────────────────────
    activity = db.execute("""
        SELECT al.*, c.title AS content_title
        FROM activity_log al
        LEFT JOIN content c ON al.content_id = c.id
        ORDER BY al.timestamp DESC
        LIMIT 10
    """).fetchall()

    db.close()

    return render_template('dashboard.html',
        total=total,
        published=published,
        draft=draft,
        pending=pending,
        recent_content=recent_content,
        activity=activity,
        status_labels=STATUS_LABELS,
    )


@app.route('/content')
def content_list():
    """
    Content listing page with search and filter support.
    Query params: q (search), category, status
    """
    db    = get_db()
    query = request.args.get('q', '').strip()
    cat   = request.args.get('category', '').strip()
    stat  = request.args.get('status', '').strip()

    # Build dynamic SQL based on active filters
    sql    = "SELECT * FROM content WHERE 1=1"
    params = []

    if query:
        sql    += " AND title LIKE ?"
        params.append(f"%{query}%")

    if cat:
        sql    += " AND category = ?"
        params.append(cat)

    if stat:
        sql    += " AND status = ?"
        params.append(stat)

    sql += " ORDER BY updated_at DESC"

    items = db.execute(sql, params).fetchall()

    # Fetch distinct categories for the filter dropdown
    categories = [row[0] for row in db.execute(
        "SELECT DISTINCT category FROM content ORDER BY category"
    ).fetchall()]

    db.close()

    return render_template('content.html',
        items=items,
        categories=categories,
        status_labels=STATUS_LABELS,
        q=query,
        selected_cat=cat,
        selected_status=stat,
    )


@app.route('/content/add', methods=['GET', 'POST'])
def add_content():
    """
    Add new content.
    GET  — renders the add form.
    POST — validates and saves the new content, then logs the activity.
    """
    if request.method == 'POST':
        title       = request.form.get('title', '').strip()
        category    = request.form.get('category', '').strip()
        description = request.form.get('description', '').strip()
        author      = request.form.get('author', '').strip()
        status      = request.form.get('status', 'draft').strip()

        # Basic server-side validation
        errors = []
        if not title:
            errors.append("Title is required.")
        if not category:
            errors.append("Category is required.")
        if not author:
            errors.append("Author name is required.")
        if status not in STATUS_LABELS:
            errors.append("Invalid status selected.")

        if errors:
            for err in errors:
                flash(err, 'error')
            return render_template('add_content.html',
                categories=CATEGORY_OPTIONS,
                status_labels=STATUS_LABELS,
                form_data=request.form,
            )

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        db  = get_db()

        # Insert new content record
        cursor = db.execute("""
            INSERT INTO content (title, category, description, author, status, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (title, category, description, author, status, now, now))

        content_id = cursor.lastrowid

        # Log the creation in activity_log
        db.execute("""
            INSERT INTO activity_log (content_id, action, details, timestamp)
            VALUES (?, 'created', ?, ?)
        """, (content_id, f'Content "{title}" was created by {author}.', now))

        db.commit()
        db.close()

        flash(f'Content "{title}" has been added successfully!', 'success')
        return redirect(url_for('content_list'))

    # GET — render empty form
    return render_template('add_content.html',
        categories=CATEGORY_OPTIONS,
        status_labels=STATUS_LABELS,
        form_data={},
    )


@app.route('/content/<int:content_id>/edit', methods=['GET', 'POST'])
def edit_content(content_id):
    """
    Edit existing content.
    GET  — renders pre-filled edit form.
    POST — saves changes and logs the activity.
    """
    db   = get_db()
    item = db.execute("SELECT * FROM content WHERE id = ?", (content_id,)).fetchone()

    if not item:
        db.close()
        flash('Content not found.', 'error')
        return redirect(url_for('content_list'))

    if request.method == 'POST':
        title       = request.form.get('title', '').strip()
        category    = request.form.get('category', '').strip()
        description = request.form.get('description', '').strip()
        author      = request.form.get('author', '').strip()
        status      = request.form.get('status', 'draft').strip()

        # Basic validation
        errors = []
        if not title:
            errors.append("Title is required.")
        if not category:
            errors.append("Category is required.")
        if not author:
            errors.append("Author name is required.")
        if status not in STATUS_LABELS:
            errors.append("Invalid status selected.")

        if errors:
            for err in errors:
                flash(err, 'error')
            db.close()
            return render_template('edit_content.html',
                item=item,
                categories=CATEGORY_OPTIONS,
                status_labels=STATUS_LABELS,
            )

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Detect what changed for the activity log
        changes = []
        if item['title']  != title:    changes.append(f'title changed')
        if item['status'] != status:   changes.append(f'status → "{STATUS_LABELS.get(status, status)}"')
        if item['author'] != author:   changes.append(f'author changed')
        if item['category'] != category: changes.append(f'category → "{category}"')

        details = f'"{title}" updated: {", ".join(changes)}.' if changes else f'"{title}" was edited.'

        db.execute("""
            UPDATE content
            SET title=?, category=?, description=?, author=?, status=?, updated_at=?
            WHERE id=?
        """, (title, category, description, author, status, now, content_id))

        db.execute("""
            INSERT INTO activity_log (content_id, action, details, timestamp)
            VALUES (?, 'updated', ?, ?)
        """, (content_id, details, now))

        db.commit()
        db.close()

        flash(f'Content "{title}" has been updated successfully!', 'success')
        return redirect(url_for('content_list'))

    # GET — render pre-filled form
    db.close()
    return render_template('edit_content.html',
        item=item,
        categories=CATEGORY_OPTIONS,
        status_labels=STATUS_LABELS,
    )


@app.route('/content/<int:content_id>/delete', methods=['POST'])
def delete_content(content_id):
    """
    Deletes a content record and logs the deletion.
    Only accepts POST requests (form submission or AJAX).
    """
    db   = get_db()
    item = db.execute("SELECT * FROM content WHERE id = ?", (content_id,)).fetchone()

    if not item:
        db.close()
        flash('Content not found.', 'error')
        return redirect(url_for('content_list'))

    title = item['title']
    now   = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Log the deletion before removing the record
    db.execute("""
        INSERT INTO activity_log (content_id, action, details, timestamp)
        VALUES (?, 'deleted', ?, ?)
    """, (content_id, f'Content "{title}" was permanently deleted.', now))

    db.execute("DELETE FROM content WHERE id = ?", (content_id,))
    db.commit()
    db.close()

    flash(f'Content "{title}" has been deleted.', 'warning')
    return redirect(url_for('content_list'))


@app.route('/content/<int:content_id>')
def view_content(content_id):
    """
    View full details of a single content item.
    """
    db   = get_db()
    item = db.execute("SELECT * FROM content WHERE id = ?", (content_id,)).fetchone()

    if not item:
        db.close()
        flash('Content not found.', 'error')
        return redirect(url_for('content_list'))

    # Get activity history for this specific content item
    history = db.execute("""
        SELECT * FROM activity_log
        WHERE content_id = ?
        ORDER BY timestamp DESC
        LIMIT 10
    """, (content_id,)).fetchall()

    db.close()

    return render_template('view_content.html',
        item=item,
        history=history,
        status_labels=STATUS_LABELS,
    )


@app.route('/api/stats')
def api_stats():
    """
    JSON API endpoint — returns current dashboard statistics.
    Used for dynamic updates without full page reload.
    """
    db = get_db()

    total     = db.execute("SELECT COUNT(*) FROM content").fetchone()[0]
    published = db.execute("SELECT COUNT(*) FROM content WHERE status='published'").fetchone()[0]
    draft     = db.execute("SELECT COUNT(*) FROM content WHERE status='draft'").fetchone()[0]
    pending   = db.execute(
        "SELECT COUNT(*) FROM content WHERE status IN ('under_review','approved')"
    ).fetchone()[0]

    db.close()

    return jsonify({
        'total': total,
        'published': published,
        'draft': draft,
        'pending': pending,
    })


# ── Template Filters ─────────────────────────────────────────────────────────

@app.template_filter('format_datetime')
def format_datetime(value):
    """
    Jinja2 filter: formats a datetime string from the DB into a readable format.
    Example: '2026-11-27 10:30:00' → 'Nov 27, 2026 10:30 AM'
    """
    if not value:
        return '—'
    try:
        dt = datetime.strptime(str(value), "%Y-%m-%d %H:%M:%S")
        return dt.strftime("%b %d, %Y %I:%M %p")
    except Exception:
        return str(value)


@app.template_filter('time_ago')
def time_ago(value):
    """
    Jinja2 filter: returns a human-readable 'time ago' string.
    Example: '2026-11-26 10:30:00' → '1 day ago'
    """
    if not value:
        return '—'
    try:
        dt   = datetime.strptime(str(value), "%Y-%m-%d %H:%M:%S")
        diff = datetime.now() - dt
        secs = int(diff.total_seconds())

        if secs < 60:
            return 'just now'
        elif secs < 3600:
            m = secs // 60
            return f'{m} minute{"s" if m != 1 else ""} ago'
        elif secs < 86400:
            h = secs // 3600
            return f'{h} hour{"s" if h != 1 else ""} ago'
        elif secs < 2592000:
            d = secs // 86400
            return f'{d} day{"s" if d != 1 else ""} ago'
        else:
            return dt.strftime("%b %d, %Y")
    except Exception:
        return str(value)


# ── Entry Point ──────────────────────────────────────────────────────────────
if __name__ == '__main__':
    # debug=True enables auto-reload on code changes (great for development)
    app.run(debug=True, port=5000)
