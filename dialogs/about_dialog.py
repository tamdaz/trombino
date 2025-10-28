import tkinter as tk
from tkinter import ttk


class AboutDialog(tk.Toplevel):
    """Dialogue qui affiche des informations sur l'application ainsi que les crédits."""
    
    def __init__(self, parent):
        super().__init__(parent)
        
        self.title("À propos")
        self.resizable(False, False)
        
        self._create_widgets()
        self._center_window()
        
        self.transient(parent)
    
    def _create_widgets(self):
        """Créé des widgets pour ce dialogue."""
        main_frame = ttk.Frame(self, padding=30)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        title_label = ttk.Label(main_frame, text="Trombino", font=('Arial', 16, 'bold'))
        title_label.pack(pady=(0, 10))
        
        description = "Application de gestion de trombinoscope\n"
        description_label = ttk.Label(main_frame, text=description, justify=tk.CENTER)
        description_label.pack(pady=10)
        
        ttk.Separator(main_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        copyright_label = ttk.Label(main_frame, text="© 2025 - tamdaz", font=('Arial', 9))
        copyright_label.pack(pady=5)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=(20, 0))
        ttk.Button(button_frame, text="Fermer", command=self.destroy).pack()
        
        self.bind('<Escape>', lambda e: self.destroy())
    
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
