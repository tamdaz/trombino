"""Student grid widget for displaying all students in a grid layout."""

import tkinter as tk
from tkinter import ttk
from typing import List, Callable, Optional
from models.student import Student
from .student_card import StudentCard
from .add_student_button import AddStudentButton
from .empty_card import EmptyCard


class StudentGrid(ttk.Frame):
    """A scrollable grid displaying students in 5 columns."""
    
    COLUMNS = 5
    
    def __init__(self, parent, students: List[Student], 
                 on_student_click: Optional[Callable] = None,
                 on_add_click: Optional[Callable] = None, **kwargs):
        super().__init__(parent, **kwargs)
        
        self.students = students
        self.on_student_click = on_student_click
        self.on_add_click = on_add_click
        
        self._create_widgets()
        self.refresh()
    
    def _create_widgets(self):
        """Creates the grid widgets with scrolling."""
        # Create canvas and scrollbar (no padding on canvas)
        self.canvas = tk.Canvas(self, highlightthickness=0, bd=0)
        scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.canvas.yview)
        
        self.scrollable_frame = ttk.Frame(self.canvas)
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        # Position window at (0,0) with no additional padding
        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack widgets (no padding)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind canvas resize
        self.canvas.bind('<Configure>', self._on_canvas_configure)
        
        # Mouse wheel scrolling
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        self.canvas.bind_all("<Button-4>", self._on_mousewheel)
        self.canvas.bind_all("<Button-5>", self._on_mousewheel)
    
    def _on_canvas_configure(self, event):
        """Handles canvas resize."""
        self.canvas.itemconfig(self.canvas_window, width=event.width)
    
    def _on_mousewheel(self, event):
        """Handles mouse wheel scrolling."""
        if event.num == 4 or event.delta > 0:
            self.canvas.yview_scroll(-1, "units")
        elif event.num == 5 or event.delta < 0:
            self.canvas.yview_scroll(1, "units")
    
    def refresh(self):
        """Refreshes the grid with current students."""
        # Clear existing widgets
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        # Calculate rows needed (only for actual content, no minimum)
        total_items = len(self.students) + 1  # +1 for add button
        rows = (total_items + self.COLUMNS - 1) // self.COLUMNS
        
        # Create grid
        for row in range(rows):
            row_frame = ttk.Frame(self.scrollable_frame)
            row_frame.pack(fill=tk.X, pady=5, padx=10)
            
            for col in range(self.COLUMNS):
                index = row * self.COLUMNS + col
                
                # Student cards
                if index < len(self.students):
                    student = self.students[index]
                    card = StudentCard(
                        row_frame,
                        student_id=student.student_id,
                        photo_path=student.thumbnail_path,
                        first_name=student.first_name,
                        last_name=student.last_name,
                        on_click=self.on_student_click
                    )
                    card.pack(side=tk.LEFT, padx=5)
                
                # Add button
                elif index == len(self.students) and self.on_add_click:
                    add_btn = AddStudentButton(row_frame, on_click=self.on_add_click)
                    add_btn.pack(side=tk.LEFT, padx=5)
                
                # Empty cards only to complete the current row
                elif index < (row + 1) * self.COLUMNS and index > len(self.students):
                    empty_card = EmptyCard(row_frame)
                    empty_card.pack(side=tk.LEFT, padx=5)
    
    def update_students(self, students: List[Student]):
        """Updates the student list and refreshes the grid."""
        self.students = students
        self.refresh()
    
    def scroll_to_top(self):
        """Scrolls the grid to the top."""
        self.canvas.yview_moveto(0)
