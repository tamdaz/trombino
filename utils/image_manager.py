import io
from typing import Tuple, Optional
from PIL import Image, ImageTk
from pathlib import Path

class ImageManager:
    """Handles image operations: compression, resizing, cropping, and thumbnail generation."""
    
    THUMBNAIL_SIZE = (150, 200)  # 3:4 ratio for thumbnails
    PHOTO_SIZE = (600, 800)  # 3:4 ratio for full photos
    QUALITY = 85  # JPEG quality
    
    @staticmethod
    def compress_image(image: Image.Image, max_size: Tuple[int, int], format: str = 'JPEG') -> bytes:
        """Compresses an image to the specified format and size in memory."""
        # Ensure RGB mode for JPEG
        if format == 'JPEG' and image.mode in ('RGBA', 'LA', 'P'):
            # Create a white background
            background = Image.new('RGB', image.size, (255, 255, 255))
            if image.mode == 'P':
                image = image.convert('RGBA')
            background.paste(image, mask=image.split()[-1] if image.mode in ('RGBA', 'LA') else None)
            image = background
        elif format == 'JPEG' and image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Resize maintaining aspect ratio
        image.thumbnail(max_size, Image.Resampling.LANCZOS)
        
        # Compress to bytes
        buffer = io.BytesIO()
        image.save(buffer, format=format, quality=ImageManager.QUALITY, optimize=True)
        return buffer.getvalue()
    
    @staticmethod
    def create_thumbnail(image: Image.Image) -> bytes:
        """Creates a thumbnail from an image."""
        return ImageManager.compress_image(image, ImageManager.THUMBNAIL_SIZE)
    
    @staticmethod
    def create_photo(image: Image.Image) -> bytes:
        """Creates a compressed photo from an image."""
        return ImageManager.compress_image(image, ImageManager.PHOTO_SIZE)
    
    @staticmethod
    def crop_to_ratio(image: Image.Image, ratio: Tuple[int, int] = (3, 4)) -> Image.Image:
        """Crops an image to the specified aspect ratio (centered)."""
        width, height = image.size
        target_ratio = ratio[0] / ratio[1]
        current_ratio = width / height
        
        if current_ratio > target_ratio:
            # Image is too wide
            new_width = int(height * target_ratio)
            left = (width - new_width) // 2
            image = image.crop((left, 0, left + new_width, height))
        elif current_ratio < target_ratio:
            # Image is too tall
            new_height = int(width / target_ratio)
            top = (height - new_height) // 2
            image = image.crop((0, top, width, top + new_height))
        
        return image
    
    @staticmethod
    def crop_image(image: Image.Image, crop_box: Tuple[int, int, int, int]) -> Image.Image:
        """Crops an image using the specified coordinates (left, top, right, bottom)."""
        return image.crop(crop_box)
    
    @staticmethod
    def load_image(path: str) -> Image.Image:
        """Loads an image from a file path."""
        return Image.open(path)
    
    @staticmethod
    def save_image_bytes(image_bytes: bytes, path: str) -> None:
        """Saves image bytes to a file."""
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'wb') as f:
            f.write(image_bytes)
    
    @staticmethod
    def load_image_from_bytes(image_bytes: bytes) -> Image.Image:
        """Loads an image from bytes."""
        return Image.open(io.BytesIO(image_bytes))
    
    @staticmethod
    def create_tkinter_image(image: Image.Image, size: Optional[Tuple[int, int]] = None) -> ImageTk.PhotoImage:
        """Creates a PhotoImage for Tkinter from a PIL Image."""
        if size:
            image = image.copy()
            image.thumbnail(size, Image.Resampling.LANCZOS)
        return ImageTk.PhotoImage(image)
    
    @staticmethod
    def get_image_format(path: str) -> str:
        """Determines the image format from the file extension."""
        ext = Path(path).suffix.lower()
        if ext in ['.jpg', '.jpeg']:
            return 'JPEG'
        elif ext == '.png':
            return 'PNG'
        else:
            return 'JPEG'  # Default to JPEG
