import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    DATABASE = 'galhub.db'
    UPLOAD_FOLDER = 'public'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 最大上传文件大小16MB