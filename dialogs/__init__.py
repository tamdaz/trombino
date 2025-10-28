"""
Ensenble de classes à exporter pour l'application Trombino.
"""

from .new_trombinoscope_dialog import NewTrombinoscopeDialog
from .add_student_dialog import AddStudentDialog
from .about_dialog import AboutDialog
from .image_crop_dialog import ImageCropDialog

__all__ = [
  'NewTrombinoscopeDialog', 'AddStudentDialog', 'AboutDialog', 'ImageCropDialog'
]
