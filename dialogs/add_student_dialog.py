"""Dialog for adding or editing a student."""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from typing import Optional, Tuple, List
from pathlib import Path

class AddStudentDialog(tk.Toplevel):
    """Dialogue qui permet d'ajouter ou de modifier un étudiant avec l'upload d'une photo de profil."""
    
    def __init__(self, parent, title: str = "Ajouter un étudiant", 
                 first_name: str = "", last_name: str = "",
                 allow_multiple: bool = True):
        super().__init__(parent)
        
        self.title(title)
        self.resizable(False, False)
        
        self.result = None
        self.selected_images = []
        self.allow_multiple = allow_multiple
        
        self._create_widgets(first_name, last_name)
        self._center_window()
        
        # Modal
        self.transient(parent)
        self.grab_set()
    
    def _create_widgets(self, first_name: str, last_name: str):
        """Créé des widgets nécessaires pour consituer un formulaire de création de trombinoscope."""
        main_frame = ttk.Frame(self, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(main_frame, text="Prénom:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.first_name_entry = ttk.Entry(main_frame, width=30)
        self.first_name_entry.insert(0, first_name)
        self.first_name_entry.grid(row=0, column=1, pady=5, padx=(10, 0))
        self.first_name_entry.focus()
        
        ttk.Label(main_frame, text="Nom:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.last_name_entry = ttk.Entry(main_frame, width=30)
        self.last_name_entry.insert(0, last_name)
        self.last_name_entry.grid(row=1, column=1, pady=5, padx=(10, 0))
        
        ttk.Label(main_frame, text="Photo:").grid(row=2, column=0, sticky=tk.W, pady=5)
        photo_frame = ttk.Frame(main_frame)
        photo_frame.grid(row=2, column=1, pady=5, padx=(10, 0), sticky=tk.W)
        
        self.photo_button = ttk.Button(photo_frame, text="Choisir une photo", command=self._select_photo)
        self.photo_button.pack(side=tk.LEFT)
        
        self.photo_label = ttk.Label(photo_frame, text="Aucune photo sélectionnée")
        self.photo_label.pack(side=tk.LEFT, padx=(10, 0))
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=(20, 0))
        
        ttk.Button(button_frame, text="Valider", command=self._on_validate).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Annuler", command=self._on_cancel).pack(side=tk.LEFT, padx=5)
        
        # Bind Enter key
        self.bind('<Return>', lambda e: self._on_validate())
        self.bind('<Escape>', lambda e: self._on_cancel())
    
    def _center_window(self):
        """Permet de centrer le dialogue sur la fenêtre parente."""
        self.update_idletasks()
        
        dialog_width = self.winfo_width()
        dialog_height = self.winfo_height()
        
        parent = self.master
        parent_x = parent.winfo_x()
        parent_y = parent.winfo_y()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()
        
        x = parent_x + (parent_width // 2) - (dialog_width // 2)
        y = parent_y + (parent_height // 2) - (dialog_height // 2)
        
        self.geometry(f'{dialog_width}x{dialog_height}+{x}+{y}')
    
    def _select_photo(self):
        """Ouvre le fichier de dialogue pour choisir une image."""
        filetypes = (
            ('Images', '*.png *.jpg *.jpeg'),
            ('Tous les fichiers', '*.*')
        )
        
        if self.allow_multiple:
            filenames = filedialog.askopenfilenames(
                title="Sélectionner une ou plusieurs photos",
                filetypes=filetypes,
                parent=self
            )
            if filenames:
                self.selected_images = list(filenames)
                count = len(self.selected_images)
                self.photo_label.config(text=f"{count} photo{'s' if count > 1 else ''} sélectionnée{'s' if count > 1 else ''}")
        else:
            filename = filedialog.askopenfilename(
                title="Sélectionner une photo",
                filetypes=filetypes,
                parent=self
            )
            if filename:
                self.selected_images = [filename]
                self.photo_label.config(text=Path(filename).name)
    
    def _validate_input(self) -> bool:
        """Valide les champs de texte."""
        first_name = self.first_name_entry.get().strip()
        last_name = self.last_name_entry.get().strip()
        
        if not first_name:
            messagebox.showerror("Erreur", "Veuillez entrer un prénom.", parent=self)
            return False
        
        if not last_name:
            messagebox.showerror("Erreur", "Veuillez entrer un nom.", parent=self)
            return False
        
        return True
    
    def _on_validate(self):
        """Procède à la création d'un étudiant."""
        if self._validate_input():
            self.result = (
                self.first_name_entry.get().strip(),
                self.last_name_entry.get().strip(),
                self.selected_images
            )
            self.destroy()
    
    def _on_cancel(self):
        """Annule la création d'un étudiant."""
        self.result = None
        self.destroy()
    
    def get_result(self) -> Optional[Tuple[str, str, List[str]]]:
        """Retourne le résultat du dialogue (first_name, last_name, image_paths) ou None si annulé."""
        return self.result
