import os
from PIL import Image, ImageOps
import hashlib
from datetime import datetime


class ImageProcessor:
    """
    图片处理器类，用于处理上传的图片
    包括裁剪、缩放、格式转换和压缩等功能
    """
    
    def __init__(self, upload_folder):
        """
        初始化图片处理器
        
        Args:
            upload_folder (str): 上传文件夹路径
        """
        self.upload_folder = upload_folder
        self._counter = {}  # 用于跟踪同一秒内上传的文件数量
    
    def process_image(self, input_path, output_filename=None):
        """
        处理图片的主要方法，包括裁剪为4:3比例、调整大小到800*600、转换为JPEG格式并压缩
        
        Args:
            input_path (str): 输入图片路径
            output_filename (str, optional): 输出文件名，如果为None则自动生成
            
        Returns:
            str: 处理后的图片路径
        """
        # 打开图片
        with Image.open(input_path) as img:
            # 转换为RGB模式（如果需要）
            if img.mode in ('RGBA', 'LA', 'P'):
                img = img.convert('RGB')
            
            # 裁剪为4:3比例
            img_cropped = self._crop_to_4_3(img)
            
            # 调整大小到800*600
            img_resized = self._resize_image(img_cropped, (800, 600))
            
            # 生成输出文件路径
            if output_filename is None:
                # 生成基于时间戳的文件名
                output_filename = self._generate_timestamp_filename()
            
            output_path = os.path.join(self.upload_folder, output_filename)
            
            # 保存为JPEG格式并压缩
            img_resized.save(output_path, 'JPEG', quality=85, optimize=True)
            
            return output_path
    
    def _crop_to_4_3(self, img):
        """
        将图片裁剪为4:3比例，保持居中
        
        Args:
            img (PIL.Image): 原始图片对象
            
        Returns:
            PIL.Image: 裁剪后的图片
        """
        width, height = img.size
        
        # 计算目标4:3尺寸
        target_ratio = 4 / 3
        
        # 根据当前图片比例决定裁剪方式
        current_ratio = width / height
        
        if current_ratio > target_ratio:
            # 图片太宽，裁剪宽度
            new_width = int(height * target_ratio)
            new_height = height
            left = (width - new_width) // 2
            top = 0
        else:
            # 图片太高，裁剪高度
            new_width = width
            new_height = int(width / target_ratio)
            left = 0
            top = (height - new_height) // 2
            
        right = left + new_width
        bottom = top + new_height
        
        # 裁剪图片
        cropped_img = img.crop((left, top, right, bottom))
        return cropped_img
    
    def _resize_image(self, img, size):
        """
        调整图片大小
        
        Args:
            img (PIL.Image): 图片对象
            size (tuple): 目标尺寸 (width, height)
            
        Returns:
            PIL.Image: 调整大小后的图片
        """
        # 使用高质量的重采样算法
        resized_img = img.resize(size, Image.Resampling.LANCZOS)
        return resized_img
    
    def _generate_timestamp_filename(self):
        """
        生成基于时间戳的文件名，格式为YYYYMMDD_HHMMSS[_序号].jpg
        
        Returns:
            str: 生成的文件名
        """
        # 获取当前时间戳（精确到秒）
        now = datetime.now()
        timestamp = now.strftime("%Y%m%d_%H%M%S")
        
        # 检查当前秒内是否已有文件，如果有则增加计数器
        if timestamp in self._counter:
            self._counter[timestamp] += 1
            counter = self._counter[timestamp]
        else:
            # 重置计数器
            # 清理旧的时间戳（清理10秒前的记录）
            current_time = now.timestamp()
            keys_to_remove = []
            for key in self._counter:
                key_time = datetime.strptime(key, "%Y%m%d_%H%M%S").timestamp()
                if current_time - key_time > 10:
                    keys_to_remove.append(key)
            
            for key in keys_to_remove:
                del self._counter[key]
            
            self._counter[timestamp] = 0
            counter = 0
        
        # 生成文件名
        if counter == 0:
            return f"{timestamp}.jpg"
        else:
            return f"{timestamp}_{counter}.jpg"
    
    def get_image_hash(self, image_path):
        """
        计算图片文件的哈希值
        
        Args:
            image_path (str): 图片文件路径
            
        Returns:
            str: 图片文件的MD5哈希值
        """
        with open(image_path, 'rb') as f:
            content = f.read()
            return hashlib.md5(content).hexdigest()