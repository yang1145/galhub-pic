import os
import sqlite3
import hashlib
from datetime import datetime
from flask import Flask, request, redirect, url_for, render_template, flash, session, jsonify, make_response
from config import Config
from image_processor import ImageProcessor
from werkzeug.utils import secure_filename
from functools import wraps

app = Flask(__name__, static_folder='public', static_url_path='/static')
app.config.from_object(Config)
app.secret_key = app.config['SECRET_KEY']

# 数据库文件路径
DATABASE = app.config['DATABASE']
UPLOAD_FOLDER = app.config['UPLOAD_FOLDER']

# 允许的文件扩展名
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'}

# 创建图片处理器实例
image_processor = ImageProcessor(UPLOAD_FOLDER)

# 确保上传目录存在
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def no_cache(view):
    """装饰器：为响应添加无缓存头"""
    @wraps(view)
    def no_cache_view(*args, **kwargs):
        response = make_response(view(*args, **kwargs))
        response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
        return response
    return no_cache_view

def cache_static(view):
    """装饰器：为静态资源添加缓存头"""
    @wraps(view)
    def cache_static_view(*args, **kwargs):
        response = make_response(view(*args, **kwargs))
        # 静态资源缓存1小时
        response.headers['Cache-Control'] = 'public, max-age=3600'
        return response
    return cache_static_view

def allowed_file(filename):
    """检查文件扩展名是否允许"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def init_db():
    """初始化数据库"""
    with sqlite3.connect(DATABASE) as conn:
        cursor = conn.cursor()
        # 创建管理员表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS admins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        ''')
        
        # 创建图片表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS images (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                alias TEXT,
                upload_date TEXT NOT NULL,
                file_hash TEXT UNIQUE NOT NULL
            )
        ''')
        
        # 创建默认管理员账户
        cursor.execute('''
            INSERT OR IGNORE INTO admins (username, password) 
            VALUES (?, ?)
        ''', ('admin', 'admin123'))
        
        conn.commit()

def get_db_connection():
    """获取数据库连接"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def hash_file(file):
    """计算文件哈希值"""
    file.seek(0)
    content = file.read()
    file.seek(0)
    return hashlib.md5(content).hexdigest()

@app.route('/')
@cache_static
def index():
    """主页"""
    return render_template('index.html')

@app.route('/admin/login', methods=['GET', 'POST'])
@no_cache
def admin_login():
    """管理员登录"""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        admin = conn.execute('SELECT * FROM admins WHERE username = ?', (username,)).fetchone()
        conn.close()
        
        # 简化验证逻辑，实际应用中应该使用安全的密码哈希比较
        if admin and password == 'admin123':  # 简化示例，实际应该用哈希比较
            session['admin_logged_in'] = True
            session['username'] = username
            return redirect(url_for('admin_panel'))
        else:
            flash('用户名或密码错误')
    
    return render_template('admin/login.html')

@app.route('/admin/logout')
def admin_logout():
    """管理员登出"""
    session.pop('admin_logged_in', None)
    session.pop('username', None)
    return redirect(url_for('index'))

@app.route('/admin')
@no_cache
def admin_panel():
    """管理员面板"""
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    
    conn = get_db_connection()
    images = conn.execute('SELECT * FROM images ORDER BY upload_date DESC').fetchall()
    conn.close()
    
    return render_template('admin/index.html', images=images)

@app.route('/admin/upload', methods=['POST'])
def admin_upload():
    """管理员上传图片"""
    if not session.get('admin_logged_in'):
        return jsonify({'error': '未授权'}), 401
    
    if 'image' not in request.files:
        return jsonify({'error': '没有文件'}), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': '没有选择文件'}), 400
    
    # 检查文件类型
    if file and not allowed_file(file.filename):
        return jsonify({'error': '不支持的文件类型，请上传图片文件（png, jpg, jpeg, gif, bmp, webp）'}), 400
    
    if file:
        try:
            # 确保文件名安全
            filename = secure_filename(file.filename)
            if not filename:
                filename = 'upload_' + datetime.now().strftime('%Y%m%d_%H%M%S') + '.jpg'
            
            # 保存原始文件
            temp_path = os.path.join(UPLOAD_FOLDER, filename)
            file.save(temp_path)
            
            # 检查文件大小
            file_size = os.path.getsize(temp_path)
            max_size = app.config.get('MAX_CONTENT_LENGTH', 16 * 1024 * 1024)
            if file_size > max_size:
                os.remove(temp_path)
                return jsonify({'error': f'文件过大，最大允许{max_size/(1024*1024):.1f}MB'}), 400
            
            # 处理图片（裁剪、调整大小、转换格式、压缩）
            processed_path = image_processor.process_image(temp_path)
            
            # 删除原始文件
            if os.path.exists(temp_path):
                os.remove(temp_path)
            
            # 获取处理后文件的信息
            processed_filename = os.path.basename(processed_path)
            
            # 计算文件哈希
            file_hash = image_processor.get_image_hash(processed_path)
            
            # 保存到数据库
            try:
                conn = get_db_connection()
                conn.execute('''
                    INSERT INTO images (filename, alias, upload_date, file_hash)
                    VALUES (?, ?, ?, ?)
                ''', (processed_filename, processed_filename, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), file_hash))
                conn.commit()
                conn.close()
                
                return jsonify({'success': True, 'filename': processed_filename})
            except sqlite3.IntegrityError:
                # 如果文件已存在则删除刚处理的文件
                if os.path.exists(processed_path):
                    os.remove(processed_path)
                return jsonify({'error': '文件已存在'}), 400
                
        except Exception as e:
            # 如果处理过程中出错，清理临时文件
            if 'temp_path' in locals() and os.path.exists(temp_path):
                os.remove(temp_path)
            if 'processed_path' in locals() and os.path.exists(processed_path):
                os.remove(processed_path)
            return jsonify({'error': f'图片处理失败: {str(e)}'}), 500
    
    return jsonify({'error': '上传失败'}), 500

@app.route('/admin/update_alias', methods=['POST'])
def update_alias():
    """更新图片别名"""
    if not session.get('admin_logged_in'):
        return jsonify({'error': '未授权'}), 401
    
    image_id = request.form['id']
    new_alias = request.form['alias']
    
    conn = get_db_connection()
    conn.execute('UPDATE images SET alias = ? WHERE id = ?', (new_alias, image_id))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})

@app.route('/admin/delete_image', methods=['POST'])
def delete_image():
    """删除图片"""
    if not session.get('admin_logged_in'):
        return jsonify({'error': '未授权'}), 401
    
    image_id = request.form['id']
    
    # 获取图片信息
    conn = get_db_connection()
    image = conn.execute('SELECT filename FROM images WHERE id = ?', (image_id,)).fetchone()
    
    if not image:
        conn.close()
        return jsonify({'error': '图片不存在'}), 404
    
    # 删除文件
    file_path = os.path.join(UPLOAD_FOLDER, image['filename'])
    if os.path.exists(file_path):
        os.remove(file_path)
    
    # 删除数据库记录
    conn.execute('DELETE FROM images WHERE id = ?', (image_id,))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})

if __name__ == '__main__':
    init_db()
    app.run(debug=True)