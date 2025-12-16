"""
Cloudinary图片存储服务
"""
import cloudinary
import cloudinary.uploader
import cloudinary.api
from ..config import settings

# 配置Cloudinary
cloudinary.config(
    cloud_name=settings.CLOUDINARY_CLOUD_NAME,
    api_key=settings.CLOUDINARY_API_KEY,
    api_secret=settings.CLOUDINARY_API_SECRET
)

class CloudinaryService:
    """Cloudinary服务类"""
    
    @staticmethod
    def ping() -> dict:
        """
        测试Cloudinary管理API连通性
        
        Returns:
            dict: ping结果
        """
        try:
            return cloudinary.api.ping()
        except Exception as e:
            raise Exception(f"Cloudinary ping失败: {str(e)}")

    @staticmethod
    def compress_image(file_path: str, max_size: int = 1920, quality: int = 85) -> str:

        try:
            from PIL import Image
            import os
            
            # 打开原始图片
            img = Image.open(file_path)
            original_format = img.format
            
            # 获取原始尺寸
            width, height = img.size
            
            # 计算缩放比例
            if width > max_size or height > max_size:
                if width > height:
                    new_width = max_size
                    new_height = int(height * (max_size / width))
                else:
                    new_height = max_size
                    new_width = int(width * (max_size / height))
                
                # 调整尺寸
                img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # 转换为RGB（如果是RGBA或其他格式）
            if img.mode in ('RGBA', 'LA', 'P'):
                # 创建白色背景
                background = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                img = background
            elif img.mode != 'RGB':
                img = img.convert('RGB')
            
            # 生成压缩后的文件路径
            compressed_path = file_path.rsplit('.', 1)[0] + '_compressed.jpg'
            
            # 保存压缩后的图片
            img.save(compressed_path, 'JPEG', quality=quality, optimize=True)
            
            return compressed_path
        except Exception as e:
            # 如果压缩失败，返回原文件路径
            return file_path
    
    @staticmethod
    def upload_image(file_path: str, folder: str = "fashion_recommendation", compress: bool = True) -> dict:
        """
        上传图片到Cloudinary
        
        Args:
            file_path: 本地图片路径
            folder: 存储文件夹
            compress: 是否在上传前压缩图片
            
        Returns:
            dict: 包含public_id和secure_url的字典
        """
        try:
            import os
            compressed_path = file_path
            
            # 如果启用压缩，先压缩图片
            if compress:
                try:
                    compressed_path = CloudinaryService.compress_image(file_path, max_size=1920, quality=85)
                except Exception as e:
                    # 压缩失败，使用原文件
                    pass
            
            # 上传到Cloudinary
            result = cloudinary.uploader.upload(
                compressed_path,
                folder=folder,
                resource_type="image",
                quality="auto",
                fetch_format="auto"
            )
            
            # 如果创建了压缩文件，删除临时压缩文件
            if compress and compressed_path != file_path and os.path.exists(compressed_path):
                try:
                    os.unlink(compressed_path)
                except:
                    pass
            
            return {
                "public_id": result["public_id"],
                "secure_url": result["secure_url"],
                "width": result["width"],
                "height": result["height"]
            }
        except Exception as e:
            raise Exception(f"Failed to upload image: {str(e)}")
    
    @staticmethod
    def upload_image_from_url(url: str, folder: str = "fashion_recommendation") -> dict:
        """
        从URL上传图片到Cloudinary
        
        Args:
            url: 图片URL
            folder: 存储文件夹
            
        Returns:
            dict: 包含public_id和secure_url的字典
        """
        try:
            result = cloudinary.uploader.upload(
                url,
                folder=folder,
                resource_type="image",
                quality="auto",
                fetch_format="auto"
            )
            return {
                "public_id": result["public_id"],
                "secure_url": result["secure_url"],
                "width": result["width"],
                "height": result["height"]
            }
        except Exception as e:
            raise Exception(f"Failed to upload image from URL: {str(e)}")
    
    @staticmethod
    def delete_image(public_id: str) -> bool:
        """
        删除Cloudinary中的图片
        
        Args:
            public_id: 图片的public_id
            
        Returns:
            bool: 删除是否成功
        """
        try:
            result = cloudinary.uploader.destroy(public_id)
            return result["result"] == "ok"
        except Exception as e:
            raise Exception(f"Failed to delete image: {str(e)}")
    
    @staticmethod
    def transform_image(public_id: str, transformations: dict) -> str:
        """
        转换图片（调整大小、裁剪等）
        
        Args:
            public_id: 图片的public_id
            transformations: 转换参数
            
        Returns:
            str: 转换后的图片URL
        """
        try:
            url = cloudinary.CloudinaryImage(public_id).build_url(**transformations)
            return url
        except Exception as e:
            raise Exception(f"Failed to transform image: {str(e)}")
    
    @staticmethod
    def get_image_info(public_id: str) -> dict:
        """
        获取图片信息
        
        Args:
            public_id: 图片的public_id
            
        Returns:
            dict: 图片信息
        """
        try:
            result = cloudinary.api.resource(public_id)
            return {
                "public_id": result["public_id"],
                "secure_url": result["secure_url"],
                "width": result["width"],
                "height": result["height"],
                "format": result["format"],
                "bytes": result["bytes"],
                "created_at": result["created_at"]
            }
        except Exception as e:
            raise Exception(f"Failed to get image info: {str(e)}")
