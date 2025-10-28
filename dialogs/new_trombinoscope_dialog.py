import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Tuple
from datetime import datetime


class NewTrombinoscopeDialog(tk.Toplevel):
    """Dialog for creating a new trombinoscope with name and year range."""
    
    def __init__(self, parent):
        super().__init__(parent)
        
        self.title("Nouveau Trombinoscope")
        self.resizable(False, False)
        
        self.result = None
        
        self._create_widgets()
        self._center_window()
        
        # Modal
        self.transient(parent)
        self.grab_set()
    
    def _create_widgets(self):
        """Creates the dialog widgets."""
        main_frame = ttk.Frame(self, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Name field
        ttk.Label(main_frame, text="Nom du trombinoscope:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.name_entry = ttk.Entry(main_frame, width=30)
        self.name_entry.grid(row=0, column=1, pady=5, padx=(10, 0))
        self.name_entry.focus()
        
        # Start year field
        ttk.Label(main_frame, text="Année de début:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.start_year_var = tk.StringVar(value=str(datetime.now().year))
        self.start_year_spinbox = ttk.Spinbox(
            main_frame, 
            from_=1900, 
            to=2100, 
            textvariable=self.start_year_var,
            width=28
        )
        self.start_year_spinbox.grid(row=1, column=1, pady=5, padx=(10, 0))
        
        # End year field
        ttk.Label(main_frame, text="Année de fin:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.end_year_var = tk.StringVar(value=str(datetime.now().year + 1))
        self.end_year_spinbox = ttk.Spinbox(
            main_frame, 
            from_=1900, 
            to=2100, 
            textvariable=self.end_year_var,
            width=28
        )
        self.end_year_spinbox.grid(row=2, column=1, pady=5, padx=(10, 0))
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=(20, 0))
        
        ttk.Button(button_frame, text="Créer", command=self._on_create).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Annuler", command=self._on_cancel).pack(side=tk.LEFT, padx=5)
        
        # Bind Enter key
        self.bind('<Return>', lambda e: self._on_create())
        self.bind('<Escape>', lambda e: self._on_cancel())
    
    def _center_window(self):
        """Centre le dialogue sur la fenêtre parente."""
        self.update_idletasks()
        
        # Obtenir les dimensions du dialogue
        dialog_width = self.winfo_width()
        dialog_height = self.winfo_height()
        
        # Obtenir la position et taille de la fenêtre parent
        parent = self.master
        parent_x = parent.winfo_x()
        parent_y = parent.winfo_y()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()
        
        # Calculer la position pour centrer sur le parent
        x = parent_x + (parent_width // 2) - (dialog_width // 2)
        y = parent_y + (parent_height // 2) - (dialog_height // 2)
        
        self.geometry(f'{dialog_width}x{dialog_height}+{x}+{y}')
    
    def _validate(self) -> bool:
        """Validates the input fields."""
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showerror("Erreur", "Veuillez entrer un nom pour le trombinoscope.", parent=self)
            return False
        
        try:
            start_year = int(self.start_year_var.get())
            end_year = int(self.end_year_var.get())
        except ValueError:
            messagebox.showerror("Erreur", "Les années doivent être des nombres valides.", parent=self)
            return False
        
        if start_year > end_year:
            messagebox.showerror("Erreur", "L'année de début doit être inférieure ou égale à l'année de fin.", parent=self)
            return False
        
        return True
    
    def _on_create(self):
        """Handles the create button click."""
        if self._validate():
            self.result = (
                self.name_entry.get().strip(),
                int(self.start_year_var.get()),
                int(self.end_year_var.get())
            )
            self.destroy()
    
    def _on_cancel(self):
        """Handles the cancel button click."""
        self.result = None
        self.destroy()
    
    def get_result(self) -> Optional[Tuple[str, int, int]]:
        """Returns the dialog result (name, start_year, end_year) or None if cancelled."""
        return self.result
