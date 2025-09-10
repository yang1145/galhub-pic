# GalHub图传

一个基于Python Flask的简单图床程序，支持管理员上传和管理图片。

## 功能特性

- 管理员系统：仅允许授权管理员上传图片
- 图片管理：支持修改图片别名和删除图片
- 响应式设计：适配桌面端和移动端
- 数据库存储：使用SQLite存储图片信息和管理员账户
- 安全机制：会话管理和权限验证
- 图片处理：自动裁剪为4:3比例、调整大小到800*600、转换为JPEG格式并压缩
- 链接复制：一键复制图片链接功能

## 技术栈

- 后端：Python + Flask
- 数据库：SQLite
- 前端：HTML + CSS + JavaScript

## 安装与运行

### 环境要求

- Python 3.6+
- pip

### 安装依赖

```bash
pip install flask
pip install Pillow
```

### 运行应用

```bash
python main.py
```

应用将在 `http://localhost:5000` 上运行。

### 编译为可执行文件

项目提供了编译脚本，可以将应用打包为独立的可执行文件：

#### Windows系统：

双击运行 `build.bat` 文件，或在命令行中执行：
```cmd
build.bat build
```

#### 其他系统：

在终端中执行：
```bash
python build.py
```

编译后的可执行文件将位于 `dist/` 目录中，Windows系统中文件名为 `galhub-pic.exe`。

## 使用说明

### 访问主页

访问 `http://localhost:5000` 查看主页。

### 管理员登录

点击主页上的管理员登录链接，或直接访问 `http://localhost:5000/admin/login`。

默认管理员账户：
- 用户名：`admin`
- 密码：`admin123`

### 上传图片

登录后进入管理员面板，在上传区域选择图片文件并点击上传按钮。
上传的图片将自动处理为：
- 裁剪为4:3比例
- 调整大小到800*600
- 转换为JPEG格式并压缩

### 管理图片

在管理员面板的图片列表中，可以：
- 查看已上传的图片
- 修改图片别名
- 删除不需要的图片
- 点击"复制链接"按钮快速获取图片链接
- 点击"查看"链接在新窗口中查看原图

### 登出

点击管理员面板右上角的"登出"按钮退出管理员账户。

## 目录结构

```
galhub-pic/
├── main.py              # Flask应用主文件
├── config.py            # 配置文件
├── README.md            # 说明文档
├── build.py             # 编译脚本
├── build.bat            # Windows编译批处理文件
├── galhub.spec          # PyInstaller打包配置文件
├── galhub.db            # SQLite数据库文件（运行时创建）
├── public/              # 图片存储目录
├── image_processor.py   # 图片处理模块
└── templates/           # HTML模板目录
    ├── index.html       # 主页模板
    └── admin/           # 管理员页面模板
        ├── login.html   # 登录页面
        └── index.html   # 管理员面板
```

## 数据库设计

### 管理员表 (admins)

| 字段名   | 类型         | 说明       |
|----------|--------------|------------|
| id       | INTEGER      | 自增主键   |
| username | TEXT         | 用户名     |
| password | TEXT         | 密码       |

### 图片表 (images)

| 字段名       | 类型         | 说明             |
|--------------|--------------|------------------|
| id           | INTEGER      | 自增主键         |
| filename     | TEXT         | 文件名           |
| alias        | TEXT         | 文件别名         |
| upload_date  | TEXT         | 上传日期         |
| file_hash    | TEXT         | 文件哈希值(唯一) |

## 安全说明

- 默认管理员密码为 `admin123`，在生产环境中应立即修改
- 会话管理使用Flask内置session机制
- 文件上传有大小限制（默认16MB）
- 通过文件哈希值防止重复文件上传
- 上传文件会自动处理为统一格式，防止恶意文件执行

## 许可证

[查看LICENSE文件](LICENSE)