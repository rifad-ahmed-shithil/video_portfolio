import os
import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.utils import secure_filename
from config import Config
from moviepy import VideoFileClip

app = Flask(__name__)
app.config.from_object(Config)

SECRET_KEY = app.config["SECRET_KEY"]
DATABASE = app.config["DATABASE"]
ADMIN_PASSWORD = app.config["ADMIN_PASSWORD"]

VIDEO_FOLDER = app.config["VIDEO_FOLDER"]
VIDEO_THUMB_FOLDER = app.config["VIDEO_THUMB_FOLDER"]
WEBSITE_SCREEN_FOLDER = app.config["WEBSITE_SCREEN_FOLDER"]
SOFTWARE_FILE_FOLDER = app.config["SOFTWARE_FILE_FOLDER"]
SOFTWARE_PREVIEW_FOLDER = app.config["SOFTWARE_PREVIEW_FOLDER"]
# ==============================
# FOLDERS
# ==============================

UPLOAD_FOLDER = "static/uploads"
VIDEO_FOLDER = os.path.join(UPLOAD_FOLDER, "videos")
VIDEO_THUMB_FOLDER = os.path.join(UPLOAD_FOLDER, "video_thumbnails")
WEBSITE_SCREEN_FOLDER = os.path.join(UPLOAD_FOLDER, "websites/screenshots")
SOFTWARE_FILE_FOLDER = os.path.join(UPLOAD_FOLDER, "software/files")
SOFTWARE_PREVIEW_FOLDER = os.path.join(UPLOAD_FOLDER, "software/previews")

for folder in [
    VIDEO_FOLDER,
    VIDEO_THUMB_FOLDER,
    WEBSITE_SCREEN_FOLDER,
    SOFTWARE_FILE_FOLDER,
    SOFTWARE_PREVIEW_FOLDER,
]:
    os.makedirs(folder, exist_ok=True)

DATABASE = "database.db"
ADMIN_PASSWORD = "admin123"  # change this

# ==============================
# DATABASE INIT
# ==============================

def init_db():
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    # Videos
    c.execute("""
    CREATE TABLE IF NOT EXISTS videos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        description TEXT,
        filename TEXT,
        thumbnail TEXT,
        duration TEXT,
        views INTEGER DEFAULT 0,
        likes INTEGER DEFAULT 0,
        created_at TEXT
    )
    """)

    # Websites
    c.execute("""
    CREATE TABLE IF NOT EXISTS websites (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        description TEXT,
        live_url TEXT,
        likes INTEGER DEFAULT 0,
        created_at TEXT
    )
    """)

    # Website Images
    c.execute("""
    CREATE TABLE IF NOT EXISTS website_images (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        website_id INTEGER,
        image_name TEXT
    )
    """)

    # Software
    c.execute("""
    CREATE TABLE IF NOT EXISTS software (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        description TEXT,
        file_name TEXT,
        preview_image TEXT,
        preview_video TEXT,
        likes INTEGER DEFAULT 0,
        downloads INTEGER DEFAULT 0,
        created_at TEXT
    )
    """)

    # Hire Requests
    c.execute("""
    CREATE TABLE IF NOT EXISTS hire_requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT,
        message TEXT,
        created_at TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

# ==============================
# MAIN ONE PAGE WEBSITE
# ==============================

@app.route("/")
def index():
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    c.execute("SELECT * FROM videos ORDER BY id DESC")
    videos = c.fetchall()

    c.execute("SELECT * FROM websites ORDER BY id DESC")
    websites = c.fetchall()

    c.execute("SELECT * FROM software ORDER BY id DESC")
    software = c.fetchall()

    c.execute("SELECT * FROM website_images")
    site_images = c.fetchall()

    conn.close()

    return render_template(
        "index.html",
        videos=videos,
        websites=websites,
        software=software,
        site_images=site_images
    )

# ==============================
# HIRE ME FORM
# ==============================

@app.route("/hire", methods=["POST"])
def hire():
    name = request.form["name"]
    email = request.form["email"]
    message = request.form["message"]

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute("""
        INSERT INTO hire_requests (name, email, message, created_at)
        VALUES (?, ?, ?, ?)
    """, (name, email, message, datetime.now()))
    conn.commit()
    conn.close()

    flash("Message sent successfully!")
    return redirect(url_for("index"))

# ==============================
# LIKE SYSTEM (AJAX)
# ==============================

@app.route("/like/<string:content_type>/<int:id>", methods=["POST"])
def like(content_type, id):
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    table = None
    if content_type == "video":
        table = "videos"
    elif content_type == "website":
        table = "websites"
    elif content_type == "software":
        table = "software"

    if table:
        c.execute(f"UPDATE {table} SET likes = likes + 1 WHERE id=?", (id,))
        conn.commit()
        c.execute(f"SELECT likes FROM {table} WHERE id=?", (id,))
        likes = c.fetchone()[0]
        conn.close()
        return jsonify({"likes": likes})

    conn.close()
    return jsonify({"error": "Invalid type"})

# ==============================
# DOWNLOAD SOFTWARE
# ==============================

@app.route("/download/<int:id>")
def download(id):
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute("SELECT file_name FROM software WHERE id=?", (id,))
    file = c.fetchone()

    if file:
        c.execute("UPDATE software SET downloads = downloads + 1 WHERE id=?", (id,))
        conn.commit()
        conn.close()
        return redirect(url_for("static", filename="uploads/software/files/" + file[0]))

    conn.close()
    return redirect(url_for("index"))

# ==============================
# ADMIN LOGIN
# ==============================

@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        password = request.form["password"]
        if password == ADMIN_PASSWORD:
            session["admin"] = True
            return redirect(url_for("dashboard"))
        else:
            flash("Wrong password")

    return render_template("admin/login.html")

@app.route("/admin-logout")
def admin_logout():
    session.pop("admin", None)
    return redirect(url_for("index"))

# ==============================
# DASHBOARD
# ==============================

@app.route("/admin-dashboard")
def dashboard():
    if not session.get("admin"):
        return redirect(url_for("admin_login"))

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    c.execute("SELECT * FROM hire_requests ORDER BY id DESC")
    hire_requests = c.fetchall()

    conn.close()

    return render_template("admin/dashboard.html", hire_requests=hire_requests)



@app.route("/admin-videos")
def admin_videos():
    if not session.get("admin"):
        return redirect(url_for("admin_login"))

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute("SELECT * FROM videos ORDER BY id DESC")
    videos = c.fetchall()
    conn.close()

    return render_template("admin/manage_videos.html", videos=videos)


@app.route("/admin-websites")
def admin_websites():
    if not session.get("admin"):
        return redirect(url_for("admin_login"))

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute("SELECT * FROM websites ORDER BY id DESC")
    websites = c.fetchall()
    conn.close()

    return render_template("admin/manage_websites.html", websites=websites)

@app.route("/admin-software")
def admin_software():
    if not session.get("admin"):
        return redirect(url_for("admin_login"))

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    c.execute("SELECT * FROM software ORDER BY id DESC")
    software = c.fetchall()

    conn.close()

    return render_template(
        "admin/manage_software.html",
        software=software
    )


@app.route("/admin-hire-requests")
def admin_hire_requests():
    if not session.get("admin"):
        return redirect(url_for("admin_login"))

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute("SELECT * FROM hire_requests ORDER BY id DESC")
    messages = c.fetchall()
    conn.close()

    return render_template("admin/manage_hire_requests.html", messages=messages)




@app.route("/admin-upload-video", methods=["POST"])
def admin_upload_video():
    if not session.get("admin"):
        return redirect(url_for("admin_login"))

    title = request.form["title"]
    description = request.form["description"]

    video_file = request.files["video"]
    thumbnail_file = request.files.get("thumbnail")

    video_filename = secure_filename(video_file.filename)
    video_path = os.path.join(VIDEO_FOLDER, video_filename)
    video_file.save(video_path)

    thumbnail_filename = None

    # If thumbnail uploaded manually
    if thumbnail_file and thumbnail_file.filename != "":
        thumbnail_filename = secure_filename(thumbnail_file.filename)
        thumbnail_file.save(os.path.join(VIDEO_THUMB_FOLDER, thumbnail_filename))

    else:
        # Auto generate thumbnail from first frame
        try:
            clip = VideoFileClip(video_path)
            thumbnail_filename = video_filename.rsplit(".", 1)[0] + ".jpg"
            thumbnail_path = os.path.join(VIDEO_THUMB_FOLDER, thumbnail_filename)

            clip.save_frame(thumbnail_path, t=0.1)  # first frame
            clip.close()

        except Exception as e:
            print("Thumbnail generation error:", e)
            thumbnail_filename = None

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    c.execute("""
        INSERT INTO videos 
        (title, description, filename, thumbnail, duration, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (title, description, video_filename, thumbnail_filename, "0:00", datetime.now()))

    conn.commit()
    conn.close()

    return redirect(url_for("admin_videos"))

@app.route("/admin-delete-video/<int:id>")
def admin_delete_video(id):
    if not session.get("admin"):
        return redirect(url_for("admin_login"))

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    # Get file names first
    c.execute("SELECT filename, thumbnail FROM videos WHERE id=?", (id,))
    video = c.fetchone()

    if video:
        video_filename, thumbnail_filename = video

        # Delete video file
        if video_filename:
            video_path = os.path.join(VIDEO_FOLDER, video_filename)
            if os.path.exists(video_path):
                os.remove(video_path)

        # Delete thumbnail
        if thumbnail_filename:
            thumb_path = os.path.join(VIDEO_THUMB_FOLDER, thumbnail_filename)
            if os.path.exists(thumb_path):
                os.remove(thumb_path)

        # Delete DB row
        c.execute("DELETE FROM videos WHERE id=?", (id,))
        conn.commit()

    conn.close()

    return redirect(url_for("admin_videos"))


@app.route("/admin-edit-video/<int:id>", methods=["GET", "POST"])
def admin_edit_video(id):
    if not session.get("admin"):
        return redirect(url_for("admin_login"))

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    if request.method == "POST":
        title = request.form["title"]
        description = request.form["description"]

        thumbnail_file = request.files.get("thumbnail")
        video_file = request.files.get("video")

        # Update title & description
        c.execute("""
            UPDATE videos
            SET title=?, description=?
            WHERE id=?
        """, (title, description, id))

        # Replace thumbnail if uploaded
        if thumbnail_file and thumbnail_file.filename != "":
            thumb_name = secure_filename(thumbnail_file.filename)
            thumbnail_file.save(os.path.join(VIDEO_THUMB_FOLDER, thumb_name))

            c.execute("""
                UPDATE videos SET thumbnail=? WHERE id=?
            """, (thumb_name, id))

        # Replace video if uploaded
        if video_file and video_file.filename != "":
            video_name = secure_filename(video_file.filename)
            video_file.save(os.path.join(VIDEO_FOLDER, video_name))

            c.execute("""
                UPDATE videos SET filename=? WHERE id=?
            """, (video_name, id))

        conn.commit()
        conn.close()

        return redirect(url_for("admin_videos"))

    # GET request
    c.execute("SELECT * FROM videos WHERE id=?", (id,))
    video = c.fetchone()
    conn.close()

    return render_template("admin/edit_video.html", video=video)


@app.route("/admin-upload-website", methods=["POST"])
def admin_upload_website():
    if not session.get("admin"):
        return redirect(url_for("admin_login"))

    title = request.form["title"]
    description = request.form["description"]
    live_url = request.form["live_url"]

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    c.execute("""
        INSERT INTO websites (title, description, live_url, created_at)
        VALUES (?, ?, ?, ?)
    """, (title, description, live_url, datetime.now()))

    website_id = c.lastrowid

    screenshots = request.files.getlist("screenshots")

    for file in screenshots:
        if file and file.filename != "":
            filename = secure_filename(file.filename)
            file.save(os.path.join(WEBSITE_SCREEN_FOLDER, filename))

            c.execute("""
                INSERT INTO website_images (website_id, image_name)
                VALUES (?, ?)
            """, (website_id, filename))

    conn.commit()
    conn.close()

    return redirect(url_for("admin_websites"))

@app.route("/admin-delete-website/<int:id>")
def admin_delete_website(id):
    if not session.get("admin"):
        return redirect(url_for("admin_login"))

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    # Get all screenshot filenames
    c.execute("SELECT image_name FROM website_images WHERE website_id=?", (id,))
    images = c.fetchall()

    for img in images:
        image_path = os.path.join(WEBSITE_SCREEN_FOLDER, img[0])
        if os.path.exists(image_path):
            os.remove(image_path)

    # Delete database rows
    c.execute("DELETE FROM website_images WHERE website_id=?", (id,))
    c.execute("DELETE FROM websites WHERE id=?", (id,))

    conn.commit()
    conn.close()

    return redirect(url_for("admin_websites"))

@app.route("/admin-edit-website/<int:id>", methods=["GET", "POST"])
def admin_edit_website(id):
    if not session.get("admin"):
        return redirect(url_for("admin_login"))

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    if request.method == "POST":
        title = request.form["title"]
        description = request.form["description"]
        live_url = request.form["live_url"]

        c.execute("""
            UPDATE websites
            SET title=?, description=?, live_url=?
            WHERE id=?
        """, (title, description, live_url, id))

        # Add new screenshots
        screenshots = request.files.getlist("screenshots")
        for file in screenshots:
            if file and file.filename != "":
                filename = secure_filename(file.filename)
                file.save(os.path.join(WEBSITE_SCREEN_FOLDER, filename))

                c.execute("""
                    INSERT INTO website_images (website_id, image_name)
                    VALUES (?, ?)
                """, (id, filename))

        conn.commit()
        conn.close()

        return redirect(url_for("admin_websites"))

    # GET request
    c.execute("SELECT * FROM websites WHERE id=?", (id,))
    website = c.fetchone()

    c.execute("SELECT * FROM website_images WHERE website_id=?", (id,))
    images = c.fetchall()

    conn.close()

    return render_template(
        "admin/edit_website.html",
        website=website,
        images=images
    )

@app.route("/admin-delete-website-image/<int:image_id>/<int:website_id>")
def admin_delete_website_image(image_id, website_id):
    if not session.get("admin"):
        return redirect(url_for("admin_login"))

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    c.execute("DELETE FROM website_images WHERE id=?", (image_id,))
    conn.commit()
    conn.close()

    return redirect(url_for("admin_edit_website", id=website_id))


@app.route("/admin-upload-software", methods=["POST"])
def admin_upload_software():
    if not session.get("admin"):
        return redirect(url_for("admin_login"))

    title = request.form["title"]
    description = request.form["description"]

    file = request.files["file"]
    preview_image = request.files.get("preview_image")
    preview_video = request.files.get("preview_video")

    file_name = secure_filename(file.filename)
    file.save(os.path.join(SOFTWARE_FILE_FOLDER, file_name))

    image_name = None
    video_name = None

    if preview_image and preview_image.filename != "":
        image_name = secure_filename(preview_image.filename)
        preview_image.save(os.path.join(SOFTWARE_PREVIEW_FOLDER, image_name))

    if preview_video and preview_video.filename != "":
        video_name = secure_filename(preview_video.filename)
        preview_video.save(os.path.join(SOFTWARE_PREVIEW_FOLDER, video_name))

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    c.execute("""
        INSERT INTO software 
        (title, description, file_name, preview_image, preview_video, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (title, description, file_name, image_name, video_name, datetime.now()))

    conn.commit()
    conn.close()

    return redirect(url_for("admin_software"))


@app.route("/admin-delete-software/<int:id>")
def admin_delete_software(id):
    if not session.get("admin"):
        return redirect(url_for("admin_login"))

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    c.execute("""
        SELECT file_name, preview_image, preview_video 
        FROM software WHERE id=?
    """, (id,))
    tool = c.fetchone()

    if tool:
        file_name, preview_image, preview_video = tool

        # Delete software file
        if file_name:
            file_path = os.path.join(SOFTWARE_FILE_FOLDER, file_name)
            if os.path.exists(file_path):
                os.remove(file_path)

        # Delete preview image
        if preview_image:
            image_path = os.path.join(SOFTWARE_PREVIEW_FOLDER, preview_image)
            if os.path.exists(image_path):
                os.remove(image_path)

        # Delete preview video
        if preview_video:
            video_path = os.path.join(SOFTWARE_PREVIEW_FOLDER, preview_video)
            if os.path.exists(video_path):
                os.remove(video_path)

        # Delete DB row
        c.execute("DELETE FROM software WHERE id=?", (id,))
        conn.commit()

    conn.close()

    return redirect(url_for("admin_software"))


@app.route("/admin-edit-software/<int:id>", methods=["GET", "POST"])
def admin_edit_software(id):
    if not session.get("admin"):
        return redirect(url_for("admin_login"))

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    if request.method == "POST":
        title = request.form["title"]
        description = request.form["description"]

        c.execute("""
            UPDATE software
            SET title=?, description=?
            WHERE id=?
        """, (title, description, id))

        # Replace software file
        file = request.files.get("file")
        if file and file.filename != "":
            file_name = secure_filename(file.filename)
            file.save(os.path.join(SOFTWARE_FILE_FOLDER, file_name))
            c.execute("UPDATE software SET file_name=? WHERE id=?", (file_name, id))

        # Replace preview image
        preview_image = request.files.get("preview_image")
        if preview_image and preview_image.filename != "":
            image_name = secure_filename(preview_image.filename)
            preview_image.save(os.path.join(SOFTWARE_PREVIEW_FOLDER, image_name))
            c.execute("UPDATE software SET preview_image=? WHERE id=?", (image_name, id))

        # Replace preview video
        preview_video = request.files.get("preview_video")
        if preview_video and preview_video.filename != "":
            video_name = secure_filename(preview_video.filename)
            preview_video.save(os.path.join(SOFTWARE_PREVIEW_FOLDER, video_name))
            c.execute("UPDATE software SET preview_video=? WHERE id=?", (video_name, id))

        conn.commit()
        conn.close()

        return redirect(url_for("admin_software"))

    # GET
    c.execute("SELECT * FROM software WHERE id=?", (id,))
    software = c.fetchone()
    conn.close()

    return render_template("admin/edit_software.html", software=software)


@app.route("/admin-delete-hire/<int:id>")
def admin_delete_hire(id):
    if not session.get("admin"):
        return redirect(url_for("admin_login"))

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute("DELETE FROM hire_requests WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect(url_for("admin_hire_requests"))

@app.route("/admin-analytics")
def admin_analytics():
    if not session.get("admin"):
        return redirect(url_for("admin_login"))

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    # Totals
    c.execute("SELECT COUNT(*) FROM videos")
    total_videos = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM websites")
    total_websites = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM software")
    total_software = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM hire_requests")
    total_hire = c.fetchone()[0]

    # Sum likes
    c.execute("SELECT IFNULL(SUM(likes),0) FROM videos")
    video_likes = c.fetchone()[0]

    c.execute("SELECT IFNULL(SUM(likes),0) FROM websites")
    website_likes = c.fetchone()[0]

    c.execute("SELECT IFNULL(SUM(likes),0) FROM software")
    software_likes = c.fetchone()[0]

    total_likes = video_likes + website_likes + software_likes

    # Views & Downloads
    c.execute("SELECT IFNULL(SUM(views),0) FROM videos")
    total_views = c.fetchone()[0]

    c.execute("SELECT IFNULL(SUM(downloads),0) FROM software")
    total_downloads = c.fetchone()[0]

    conn.close()

    return render_template(
        "admin/analytics.html",
        total_videos=total_videos,
        total_websites=total_websites,
        total_software=total_software,
        total_hire=total_hire,
        total_likes=total_likes,
        total_views=total_views,
        total_downloads=total_downloads
    )

@app.route("/view-video/<int:id>", methods=["POST"])
def view_video(id):
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    c.execute("UPDATE videos SET views = views + 1 WHERE id=?", (id,))
    conn.commit()

    c.execute("SELECT views FROM videos WHERE id=?", (id,))
    views = c.fetchone()[0]

    conn.close()

    return jsonify({"views": views})


@app.route("/admin-get-videos")
def admin_get_videos():

    if not session.get("admin"):
        return jsonify([])

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    c.execute("SELECT id, title, views, likes FROM videos ORDER BY id DESC")
    videos = c.fetchall()

    conn.close()

    result = []

    for v in videos:
        result.append({
            "id": v[0],
            "title": v[1],
            "views": v[2],
            "likes": v[3]
        })

    return jsonify(result)


@app.route("/admin-get-software")
def admin_get_software():

    if not session.get("admin"):
        return jsonify([])

    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    c.execute("SELECT id, title, likes, downloads FROM software ORDER BY id DESC")
    software = c.fetchall()

    conn.close()

    result = []

    for s in software:
        result.append({
            "id": s[0],
            "title": s[1],
            "likes": s[2],
            "downloads": s[3]
        })

    return jsonify(result)



# ==============================
# RUN
# ==============================

if __name__ == "__main__":
    app.run(debug=True)