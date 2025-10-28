from dataclasses import dataclass, field
from typing import List, Optional
from .student import Student


@dataclass
class Trombinoscope:
    """Represents a trombinoscope (yearbook) with students."""
    
    name: str
    start_year: int
    end_year: int
    students: List[Student] = field(default_factory=list)
    base_path: Optional[str] = None
    _next_id: int = field(default=1, init=False)
    
    def add_student(self, student: Student) -> None:
        """Adds a student to the trombinoscope."""
        # Assigner un ID numérique auto-incrémenté si nécessaire
        if not hasattr(student, 'numeric_id') or student.numeric_id is None:
            student.numeric_id = self._next_id
            self._next_id += 1
        else:
            # Mettre à jour _next_id si l'ID existe déjà
            if student.numeric_id >= self._next_id:
                self._next_id = student.numeric_id + 1
        
        self.students.append(student)
        self.sort_students()
    
    def remove_student(self, student_id: str) -> bool:
        """Removes a student from the trombinoscope by ID."""
        for i, student in enumerate(self.students):
            if student.student_id == student_id:
                self.students.pop(i)
                return True
        return False
    
    def get_student(self, student_id: str) -> Optional[Student]:
        """Gets a student by ID."""
        for student in self.students:
            if student.student_id == student_id:
                return student
        return None
    
    def sort_students(self) -> None:
        """Sorts students alphabetically by last name, then first name."""
        self.students.sort(key=lambda s: s.sort_key)
    
    def to_dict(self) -> dict:
        """Converts the trombinoscope to a dictionary for JSON serialization."""
        return {
            'name': self.name,
            'start_year': self.start_year,
            'end_year': self.end_year,
            'students': [student.to_dict() for student in self.students],
            'next_id': self._next_id
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Trombinoscope':
        """Creates a Trombinoscope instance from a dictionary."""
        trombinoscope = cls(
            name=data['name'],
            start_year=data['start_year'],
            end_year=data['end_year']
        )
        trombinoscope.students = [Student.from_dict(s) for s in data.get('students', [])]
        trombinoscope._next_id = data.get('next_id', len(trombinoscope.students) + 1)
        return trombinoscope
    
    @property
    def year_range(self) -> str:
        """Returns the year range as a formatted string."""
        return f"{self.start_year}-{self.end_year}"
