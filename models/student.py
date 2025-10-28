from dataclasses import dataclass, field
from typing import Optional
import uuid


@dataclass
class Student:
    """Represents a student in the trombinoscope."""
    
    first_name: str
    last_name: str
    photo_path: Optional[str] = None
    thumbnail_path: Optional[str] = None
    student_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    numeric_id: Optional[int] = None  # ID numérique auto-incrémenté
    
    @property
    def full_name(self) -> str:
        """Returns the full name of the student."""
        return f"{self.first_name} {self.last_name}"
    
    @property
    def sort_key(self) -> tuple:
        """Returns a tuple for sorting students alphabetically by last name, then first name."""
        return (self.last_name.lower(), self.first_name.lower())
    
    def to_dict(self) -> dict:
        """Converts the student to a dictionary for JSON serialization."""
        return {
            'id': self.student_id,
            'numeric_id': self.numeric_id,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'photo_path': self.photo_path,
            'thumbnail_path': self.thumbnail_path
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Student':
        """Creates a Student instance from a dictionary."""
        return cls(
            first_name=data['first_name'],
            last_name=data['last_name'],
            photo_path=data.get('photo_path'),
            thumbnail_path=data.get('thumbnail_path'),
            student_id=data.get('id', str(uuid.uuid4())),
            numeric_id=data.get('numeric_id')
        )
