"""Add student button widget."""

import tkinter as tk
from tkinter import ttk
from typing import Callable


# Dimensions constantes (identiques à StudentCard)
CARD_WIDTH = 150
CARD_HEIGHT = 200
NAME_HEIGHT = 40


class AddStudentButton(ttk.Frame):
    """A large button for adding a new student."""
    
    def __init__(self, parent, on_click: Callable, **kwargs):
        super().__init__(parent, **kwargs)
        
        self.on_click = on_click
        
        self.configure(relief=tk.RAISED, borderwidth=2, padding=5)
        
        # Forcer la même taille que StudentCard
        self.configure(width=CARD_WIDTH + 10, height=CARD_HEIGHT + NAME_HEIGHT + 10)
        self.pack_propagate(False)
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Creates the button widgets."""
        # Main container avec taille totale identique à StudentCard
        container = ttk.Frame(self, width=CARD_WIDTH, height=CARD_HEIGHT + NAME_HEIGHT)
        container.pack(fill=tk.BOTH, expand=True)
        container.pack_propagate(False)
        
        # Button
        btn_frame = ttk.Frame(container)
        btn_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        
        # Plus icon (using text)
        icon_label = ttk.Label(btn_frame, text="➕", 
                              font=('Arial', 48))
        icon_label.pack()
        
        # Text label
        text_label = ttk.Label(btn_frame, text="Ajouter un\nétudiant", 
                              anchor=tk.CENTER, justify=tk.CENTER,
                              font=('Arial', 10, 'bold'))
        text_label.pack(pady=(10, 0))
        
        # Bindings
        self.bind('<Button-1>', lambda e: self.on_click())
        container.bind('<Button-1>', lambda e: self.on_click())
        icon_label.bind('<Button-1>', lambda e: self.on_click())
        text_label.bind('<Button-1>', lambda e: self.on_click())
        
        # Hover effect
        self.bind('<Enter>', self._on_enter)
        self.bind('<Leave>', self._on_leave)
    
    def _on_enter(self, event):
        """Mouse enter event."""
        self.configure(relief=tk.SUNKEN)
    
    def _on_leave(self, event):
        """Mouse leave event."""
        self.configure(relief=tk.RAISED)
