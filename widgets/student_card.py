"""Student card widget for displaying individual students."""

import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
from typing import Callable, Optional
from pathlib import Path


# Dimensions constantes pour uniformité
CARD_WIDTH = 150
CARD_HEIGHT = 200
NAME_HEIGHT = 40


class StudentCard(ttk.Frame):
    """A card widget displaying a student's photo and name."""
    
    def __init__(self, parent, student_id: str, photo_path: Optional[str], 
                 first_name: str, last_name: str, 
                 on_click: Optional[Callable] = None, **kwargs):
        super().__init__(parent, **kwargs)
        
        self.student_id = student_id
        self.photo_path = photo_path
        self.first_name = first_name
        self.last_name = last_name
        self.on_click = on_click
        
        self.configure(relief=tk.RAISED, borderwidth=2, padding=5)
        
        # Forcer une taille fixe pour le widget entier
        self.configure(width=CARD_WIDTH + 10, height=CARD_HEIGHT + NAME_HEIGHT + 10)
        self.pack_propagate(False)
        
        self.photo_label = None
        self.photo_image = None
        
        self._create_widgets()
        self._setup_bindings()
    
    def _create_widgets(self):
        """Creates the card widgets."""
        # Photo container avec taille fixe
        photo_frame = ttk.Frame(self, width=CARD_WIDTH, height=CARD_HEIGHT)
        photo_frame.pack(fill=tk.BOTH, expand=False)
        photo_frame.pack_propagate(False)
        
        # Photo label
        self.photo_label = ttk.Label(photo_frame, text="", anchor=tk.CENTER)
        self.photo_label.pack(fill=tk.BOTH, expand=True)
        
        # Load photo or show placeholder
        self._load_photo()
        
        # Name label avec hauteur fixe
        name_frame = ttk.Frame(self, height=NAME_HEIGHT)
        name_frame.pack(fill=tk.X, pady=(5, 0))
        name_frame.pack_propagate(False)
        
        full_name = f"{self.first_name}\n{self.last_name}"
        name_label = ttk.Label(name_frame, text=full_name, 
                               anchor=tk.CENTER, justify=tk.CENTER,
                               font=('Arial', 10, 'bold'))
        name_label.pack(fill=tk.BOTH, expand=True)
    
    def _load_photo(self):
        """Loads and displays the student photo."""
        if self.photo_path and Path(self.photo_path).exists():
            try:
                image = Image.open(self.photo_path)
                image.thumbnail((150, 200), Image.Resampling.LANCZOS)
                self.photo_image = ImageTk.PhotoImage(image)
                self.photo_label.configure(image=self.photo_image, text="")
            except Exception as e:
                self.photo_label.configure(text="Erreur de\nchargement", 
                                         background='lightgray')
        else:
            self.photo_label.configure(text="Aucune\nphoto", background='lightgray')
    
    def _setup_bindings(self):
        """Sets up mouse event bindings."""
        if self.on_click:
            self.bind('<Button-1>', lambda e: self.on_click(self.student_id))
            self.photo_label.bind('<Button-1>', lambda e: self.on_click(self.student_id))
            
            # Hover effect
            self.bind('<Enter>', self._on_enter)
            self.bind('<Leave>', self._on_leave)
    
    def _on_enter(self, event):
        """Mouse enter event."""
        self.configure(relief=tk.SUNKEN)
    
    def _on_leave(self, event):
        """Mouse leave event."""
        self.configure(relief=tk.RAISED)
    
    def update_photo(self, photo_path: str):
        """Updates the student photo."""
        self.photo_path = photo_path
        self._load_photo()
