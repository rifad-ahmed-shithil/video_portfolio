import os



class Config:

    # ==========================
    # BASIC SETTINGS
    # ==========================

    SECRET_KEY = os.environ.get("SECRET_KEY") or "super_secret_key_change_this"

    BASE_DIR = os.path.abspath(os.path.dirname(__file__))

    DATABASE = os.path.join(BASE_DIR, "database.db")

    ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD") or "admin123"

    # ==========================
    # UPLOAD FOLDERS
    # ==========================

    UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")

    VIDEO_FOLDER = os.path.join(UPLOAD_FOLDER, "videos")
    VIDEO_THUMB_FOLDER = os.path.join(UPLOAD_FOLDER, "video_thumbnails")

    WEBSITE_SCREEN_FOLDER = os.path.join(
        UPLOAD_FOLDER, "websites", "screenshots"
    )

    SOFTWARE_FILE_FOLDER = os.path.join(
        UPLOAD_FOLDER, "software", "files"
    )

    SOFTWARE_PREVIEW_FOLDER = os.path.join(
        UPLOAD_FOLDER, "software", "previews"
    )

    # ==========================
    # FILE LIMITS
    # ==========================

    MAX_CONTENT_LENGTH = 500 * 1024 * 1024  # 500MB

    ALLOWED_VIDEO_EXTENSIONS = {"mp4", "mov", "avi", "mkv"}
    ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}
    ALLOWED_SOFTWARE_EXTENSIONS = {"zip", "rar", "exe", "apk", "msi"}

    # ==========================
    # SITE INFO (CV DATA)
    # ==========================

    SITE_NAME = "Rifad Ahmed"
    SITE_TITLE = "Full Stack Web Developer | Python Automation Developer"

    EMAIL = "rifadahmmed2@gmail.com"
    PHONE = "+8801745385621"

    GITHUB = "https://github.com/rifad-ahmed-shithil"
    LINKEDIN = "https://linkedin.com/in/rifad-ahmed-shithil"
    TWITTER = "https://x.com/the_rifad_ahmed"

    LOCATION = "Kushtia, Bangladesh"