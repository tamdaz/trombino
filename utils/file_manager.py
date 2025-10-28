import json
import shutil
import zipfile
from pathlib import Path
from typing import Optional
from models.trombinoscope import Trombinoscope


class FileManager:
    """
    Gère des opérations sur les fichiers. Cette classe est responsable d'enregistrer, de charger
    et d'exporter des trombinoscopes.
    """
    
    PHOTOS_DIR = "Photos"
    THUMBNAILS_DIR = "Miniatures"
    JSON_FILE = "trombinoscope.json"
    
    @staticmethod
    def create_trombinoscope_structure(base_path: str) -> dict:
        """Crée une structure du dossier pour une trombinoscope."""
        base = Path(base_path)
        base.mkdir(parents=True, exist_ok=True)
        
        photos_dir = base / FileManager.PHOTOS_DIR
        thumbnails_dir = base / FileManager.THUMBNAILS_DIR
        
        photos_dir.mkdir(exist_ok=True)
        thumbnails_dir.mkdir(exist_ok=True)
        
        return {
            'base': str(base),
            'photos': str(photos_dir),
            'thumbnails': str(thumbnails_dir),
            'json': str(base / FileManager.JSON_FILE)
        }
    
    @staticmethod
    def save_trombinoscope(trombinoscope: Trombinoscope, base_path: str) -> None:
        """Sauvegarder une trombinoscope dans le disque."""
        paths = FileManager.create_trombinoscope_structure(base_path)
        
        # Save JSON file
        with open(paths['json'], 'w', encoding='utf-8') as f:
            json.dump(trombinoscope.to_dict(), f, ensure_ascii=False, indent=2)
        
        trombinoscope.base_path = base_path
    
    @staticmethod
    def load_trombinoscope(base_path: str) -> Optional[Trombinoscope]:
        """Charger une trombinoscope à partir du disque."""
        json_path = Path(base_path) / FileManager.JSON_FILE
        
        if not json_path.exists():
            return None
        
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        trombinoscope = Trombinoscope.from_dict(data)
        trombinoscope.base_path = base_path
        
        # Reconstruire les chemins absolus des photos
        base = Path(base_path)
        for student in trombinoscope.students:
            if student.photo_path:
                # Si le chemin est relatif ou juste un nom de fichier
                photo_file = Path(student.photo_path).name
                absolute_path = base / FileManager.PHOTOS_DIR / photo_file
                if absolute_path.exists():
                    student.photo_path = str(absolute_path)
            
            if student.thumbnail_path:
                # Si le chemin est relatif ou juste un nom de fichier
                thumb_file = Path(student.thumbnail_path).name
                absolute_path = base / FileManager.THUMBNAILS_DIR / thumb_file
                if absolute_path.exists():
                    student.thumbnail_path = str(absolute_path)
        
        return trombinoscope
    
    @staticmethod
    def export_to_zip(base_path: str, output_path: str) -> None:
        """Exporte un dossier du trombinoscope dans un fichier ZIP."""
        base = Path(base_path)
        
        with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file_path in base.rglob('*'):
                if file_path.is_file():
                    arcname = file_path.relative_to(base.parent)
                    zipf.write(file_path, arcname)
    
    @staticmethod
    def import_from_zip(zip_path: str, extract_to: str) -> str:
        """Importer un trombinoscope à partir d'un fichier ZIP"""
        with zipfile.ZipFile(zip_path, 'r') as zipf:
            zipf.extractall(extract_to)
        
        # Find the trombinoscope directory
        extract_path = Path(extract_to)
        for item in extract_path.iterdir():
            if item.is_dir() and (item / FileManager.JSON_FILE).exists():
                return str(item)
        
        return extract_to
    
    @staticmethod
    def get_photo_path(base_path: str, filename: str) -> str:
        """Retourne le chemin absolu d'une image."""
        return str(Path(base_path) / FileManager.PHOTOS_DIR / filename)
    
    @staticmethod
    def get_thumbnail_path(base_path: str, filename: str) -> str:
        """Retourne le chemin absolu d'une miniature"""
        return str(Path(base_path) / FileManager.THUMBNAILS_DIR / filename)
    
    @staticmethod
    def delete_trombinoscope(base_path: str) -> None:
        """Supprime le dossier du trombinoscope."""
        shutil.rmtree(base_path, ignore_errors=True)
