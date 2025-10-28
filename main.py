"""Main application file for Trombinoscope."""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from typing import Optional
from pathlib import Path

from models import Trombinoscope, Student
from utils import ImageManager, FileManager, ExportManager
from widgets import StudentGrid
from dialogs import (NewTrombinoscopeDialog, AddStudentDialog, 
                     AboutDialog, ImageCropDialog)


class TrombinoscopeApp:
    """Main application class for the Trombinoscope application."""
    
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Trombinoscope")
        # Taille fixe de la fenêtre (5 colonnes + scrollbar)
        self.root.geometry("950x800")
        self.root.resizable(False, False)
        
        self.current_trombinoscope: Optional[Trombinoscope] = None
        self.is_modified = False
        
        self._create_menu()
        self._create_widgets()
        self._show_welcome()
        
        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self._on_closing)
    
    def _create_menu(self):
        """Creates the application menu bar."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # Fichier menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Fichier", menu=file_menu)
        file_menu.add_command(label="Nouveau trombinoscope", command=self._new_trombinoscope)
        file_menu.add_command(label="Ouvrir un trombinoscope", command=self._open_trombinoscope)
        file_menu.add_separator()
        file_menu.add_command(label="Enregistrer", command=self._save_trombinoscope, 
                            state=tk.DISABLED)
        file_menu.add_command(label="Enregistrer sous...", command=self._save_as_trombinoscope,
                            state=tk.DISABLED)
        file_menu.add_separator()
        file_menu.add_command(label="Importer depuis ZIP", command=self._import_from_zip)
        file_menu.add_command(label="Exporter vers ZIP", command=self._export_to_zip,
                            state=tk.DISABLED)
        file_menu.add_separator()
        file_menu.add_command(label="Quitter", command=self._on_closing)
        
        self.file_menu = file_menu
        
        # Édition menu
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Édition", menu=edit_menu)
        edit_menu.add_command(label="Ajouter un étudiant", command=self._add_student,
                            state=tk.DISABLED)
        
        self.edit_menu = edit_menu
        
        # Exporter menu
        export_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Exporter", menu=export_menu)
        export_menu.add_command(label="Exporter en Excel (XLS)", command=self._export_to_excel,
                              state=tk.DISABLED)
        export_menu.add_command(label="Exporter en Word (DOCX)", command=self._export_to_word,
                              state=tk.DISABLED)
        
        self.export_menu = export_menu
        
        # Aide menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Aide", menu=help_menu)
        help_menu.add_command(label="À propos", command=self._show_about)
    
    def _create_widgets(self):
        """Creates the main application widgets."""
        # Main container
        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Welcome label (will be replaced by grid)
        self.welcome_label = ttk.Label(self.main_frame, 
                                      text="Bienvenue dans Trombino\n\n"
                                           "Créez un nouveau trombinoscope ou ouvrez-en un existant",
                                      font=('Arial', 14),
                                      justify=tk.CENTER)
        self.welcome_label.pack(expand=True)
        
        # Status bar
        self.status_bar = ttk.Label(self.root, text="Prêt", relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.student_grid = None
    
    def _show_welcome(self):
        """Shows the welcome screen."""
        if self.student_grid:
            self.student_grid.pack_forget()
        self.welcome_label.pack(expand=True)
    
    def _hide_welcome(self):
        """Hides the welcome screen."""
        self.welcome_label.pack_forget()
    
    def _update_title(self):
        """Updates the window title."""
        if self.current_trombinoscope:
            modified = " *" if self.is_modified else ""
            self.root.title(f"Trombinoscope - {self.current_trombinoscope.name}{modified}")
        else:
            self.root.title("Trombinoscope")
    
    def _update_status(self, message: str):
        """Updates the status bar."""
        self.status_bar.config(text=message)
    
    def _enable_menus(self):
        """Enables menu items when a trombinoscope is loaded."""
        self.file_menu.entryconfig("Enregistrer", state=tk.NORMAL)
        self.file_menu.entryconfig("Enregistrer sous...", state=tk.NORMAL)
        self.file_menu.entryconfig("Exporter vers ZIP", state=tk.NORMAL)
        self.edit_menu.entryconfig("Ajouter un étudiant", state=tk.NORMAL)
        self.export_menu.entryconfig("Exporter en Excel (XLS)", state=tk.NORMAL)
        self.export_menu.entryconfig("Exporter en Word (DOCX)", state=tk.NORMAL)
    
    def _disable_menus(self):
        """Disables menu items when no trombinoscope is loaded."""
        self.file_menu.entryconfig("Enregistrer", state=tk.DISABLED)
        self.file_menu.entryconfig("Enregistrer sous...", state=tk.DISABLED)
        self.file_menu.entryconfig("Exporter vers ZIP", state=tk.DISABLED)
        self.edit_menu.entryconfig("Ajouter un étudiant", state=tk.DISABLED)
        self.export_menu.entryconfig("Exporter en Excel (XLS)", state=tk.DISABLED)
        self.export_menu.entryconfig("Exporter en Word (DOCX)", state=tk.DISABLED)
    
    def _new_trombinoscope(self):
        """Creates a new trombinoscope."""
        if not self._check_save_changes():
            return
        
        dialog = NewTrombinoscopeDialog(self.root)
        self.root.wait_window(dialog)
        
        result = dialog.get_result()
        if result:
            name, start_year, end_year = result
            self.current_trombinoscope = Trombinoscope(
                name=name,
                start_year=start_year,
                end_year=end_year
            )
            self.is_modified = True
            self._load_trombinoscope()
            self._update_status(f"Nouveau trombinoscope créé: {name}")
    
    def _open_trombinoscope(self):
        """Opens an existing trombinoscope."""
        if not self._check_save_changes():
            return
        
        directory = filedialog.askdirectory(title="Sélectionner un dossier de trombinoscope")
        if directory:
            trombinoscope = FileManager.load_trombinoscope(directory)
            if trombinoscope:
                self.current_trombinoscope = trombinoscope
                self.is_modified = False
                self._load_trombinoscope()
                self._update_status(f"Trombinoscope ouvert: {trombinoscope.name}")
            else:
                messagebox.showerror("Erreur", 
                                   "Impossible de charger le trombinoscope depuis ce dossier.")
    
    def _save_trombinoscope(self):
        """Saves the current trombinoscope."""
        if not self.current_trombinoscope:
            return
        
        if not self.current_trombinoscope.base_path:
            self._save_as_trombinoscope()
        else:
            FileManager.save_trombinoscope(self.current_trombinoscope, 
                                          self.current_trombinoscope.base_path)
            self.is_modified = False
            self._update_title()
            self._update_status("Trombinoscope enregistré")
    
    def _save_as_trombinoscope(self):
        """Saves the current trombinoscope to a new location."""
        if not self.current_trombinoscope:
            return
        
        directory = filedialog.askdirectory(title="Choisir l'emplacement de sauvegarde")
        if directory:
            base_path = Path(directory) / self.current_trombinoscope.name
            FileManager.save_trombinoscope(self.current_trombinoscope, str(base_path))
            self.is_modified = False
            self._update_title()
            self._update_status(f"Trombinoscope enregistré dans: {base_path}")
    
    def _export_to_zip(self):
        """Exports the current trombinoscope to a ZIP file."""
        if not self.current_trombinoscope or not self.current_trombinoscope.base_path:
            messagebox.showwarning("Attention", 
                                 "Veuillez d'abord enregistrer le trombinoscope.")
            return
        
        filename = filedialog.asksaveasfilename(
            title="Exporter en ZIP",
            defaultextension=".zip",
            filetypes=[("Fichiers ZIP", "*.zip")]
        )
        
        if filename:
            try:
                FileManager.export_to_zip(self.current_trombinoscope.base_path, filename)
                self._update_status(f"Exporté en ZIP: {filename}")
                messagebox.showinfo("Succès", "Trombinoscope exporté avec succès!")
            except Exception as e:
                messagebox.showerror("Erreur", f"Erreur lors de l'export: {str(e)}")
    
    def _import_from_zip(self):
        """Imports a trombinoscope from a ZIP file."""
        if not self._check_save_changes():
            return
        
        filename = filedialog.askopenfilename(
            title="Importer depuis ZIP",
            filetypes=[("Fichiers ZIP", "*.zip")]
        )
        
        if filename:
            directory = filedialog.askdirectory(title="Choisir l'emplacement d'extraction")
            if directory:
                try:
                    extracted_path = FileManager.import_from_zip(filename, directory)
                    trombinoscope = FileManager.load_trombinoscope(extracted_path)
                    if trombinoscope:
                        self.current_trombinoscope = trombinoscope
                        self.is_modified = False
                        self._load_trombinoscope()
                        self._update_status(f"Trombinoscope importé: {trombinoscope.name}")
                    else:
                        messagebox.showerror("Erreur", "Impossible de charger le trombinoscope importé.")
                except Exception as e:
                    messagebox.showerror("Erreur", f"Erreur lors de l'import: {str(e)}")
    
    def _export_to_excel(self):
        """Exports the current trombinoscope to Excel."""
        if not self.current_trombinoscope:
            return
        
        filename = filedialog.asksaveasfilename(
            title="Exporter en Excel",
            defaultextension=".xlsx",
            filetypes=[("Fichiers Excel", "*.xlsx")]
        )
        
        if filename:
            try:
                ExportManager.export_to_excel(self.current_trombinoscope, filename)
                self._update_status(f"Exporté en Excel: {filename}")
                messagebox.showinfo("Succès", "Trombinoscope exporté en Excel avec succès!")
            except Exception as e:
                messagebox.showerror("Erreur", f"Erreur lors de l'export: {str(e)}")
    
    def _export_to_word(self):
        """Exports the current trombinoscope to Word."""
        if not self.current_trombinoscope:
            return
        
        filename = filedialog.asksaveasfilename(
            title="Exporter en Word",
            defaultextension=".docx",
            filetypes=[("Fichiers Word", "*.docx")]
        )
        
        if filename:
            try:
                ExportManager.export_to_word(self.current_trombinoscope, filename)
                self._update_status(f"Exporté en Word: {filename}")
                messagebox.showinfo("Succès", "Trombinoscope exporté en Word avec succès!")
            except Exception as e:
                messagebox.showerror("Erreur", f"Erreur lors de l'export: {str(e)}")
    
    def _add_student(self):
        """Adds a new student to the trombinoscope."""
        if not self.current_trombinoscope:
            return
        
        dialog = AddStudentDialog(self.root)
        self.root.wait_window(dialog)
        
        result = dialog.get_result()
        if result:
            first_name, last_name, image_paths = result
            
            if image_paths:
                # Load images
                images = []
                for path in image_paths:
                    try:
                        img = ImageManager.load_image(path)
                        images.append(img)
                    except Exception as e:
                        messagebox.showerror("Erreur", 
                                           f"Impossible de charger l'image {path}: {str(e)}")
                        return
                
                # Show crop dialog
                crop_dialog = ImageCropDialog(self.root, images, 
                                             [Path(p).name for p in image_paths])
                self.root.wait_window(crop_dialog)
                
                cropped_images = crop_dialog.get_result()
                if cropped_images:
                    # Process and save images
                    self._save_student_images(first_name, last_name, cropped_images)
            else:
                # Add student without photo
                student = Student(first_name=first_name, last_name=last_name)
                self.current_trombinoscope.add_student(student)
                self.is_modified = True
                self._refresh_grid()
                self._update_title()
                self._update_status(f"Étudiant ajouté: {student.full_name}")
    
    def _save_student_images(self, first_name: str, last_name: str, images: list):
        """Saves student images and creates student entries."""
        if not self.current_trombinoscope.base_path:
            messagebox.showwarning("Attention", 
                                 "Veuillez d'abord enregistrer le trombinoscope.")
            self._save_as_trombinoscope()
            if not self.current_trombinoscope.base_path:
                return
        
        for idx, image in enumerate(images):
            # Create student
            student = Student(first_name=first_name, last_name=last_name)
            
            # Generate filenames
            suffix = f"_{idx+1}" if len(images) > 1 else ""
            photo_filename = f"{student.student_id}{suffix}.jpg"
            thumbnail_filename = f"{student.student_id}{suffix}_thumb.jpg"
            
            # Get paths
            photo_path = FileManager.get_photo_path(
                self.current_trombinoscope.base_path, photo_filename
            )
            thumbnail_path = FileManager.get_thumbnail_path(
                self.current_trombinoscope.base_path, thumbnail_filename
            )
            
            # Compress and save images
            try:
                photo_bytes = ImageManager.create_photo(image)
                thumbnail_bytes = ImageManager.create_thumbnail(image)
                
                ImageManager.save_image_bytes(photo_bytes, photo_path)
                ImageManager.save_image_bytes(thumbnail_bytes, thumbnail_path)
                
                student.photo_path = photo_path
                student.thumbnail_path = thumbnail_path
                
                self.current_trombinoscope.add_student(student)
            except Exception as e:
                messagebox.showerror("Erreur", 
                                   f"Erreur lors de la sauvegarde de l'image: {str(e)}")
        
        self.is_modified = True
        self._refresh_grid()
        self._update_title()
        self._update_status(f"{len(images)} étudiant(s) ajouté(s)")
    
    def _on_student_click(self, student_id: str):
        """Handles student card click."""
        student = self.current_trombinoscope.get_student(student_id)
        if student:
            response = messagebox.askyesno(
                "Étudiant",
                f"{student.full_name}\n\nVoulez-vous supprimer cet étudiant?"
            )
            if response:
                self.current_trombinoscope.remove_student(student_id)
                self.is_modified = True
                self._refresh_grid()
                self._update_title()
                self._update_status(f"Étudiant supprimé: {student.full_name}")
    
    def _load_trombinoscope(self):
        """Loads the current trombinoscope into the UI."""
        self._hide_welcome()
        self._enable_menus()
        self._update_title()
        
        # Create or update grid
        if self.student_grid:
            self.student_grid.pack_forget()
        
        self.student_grid = StudentGrid(
            self.main_frame,
            students=self.current_trombinoscope.students,
            on_student_click=self._on_student_click,
            on_add_click=self._add_student
        )
        self.student_grid.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    def _refresh_grid(self):
        """Refreshes the student grid."""
        if self.student_grid and self.current_trombinoscope:
            self.student_grid.update_students(self.current_trombinoscope.students)
    
    def _check_save_changes(self) -> bool:
        """Checks if there are unsaved changes and prompts to save."""
        if self.is_modified:
            response = messagebox.askyesnocancel(
                "Modifications non enregistrées",
                "Voulez-vous enregistrer les modifications?"
            )
            if response is None:  # Cancel
                return False
            elif response:  # Yes
                self._save_trombinoscope()
        return True
    
    def _show_about(self):
        """Shows the about dialog."""
        AboutDialog(self.root)
    
    def _on_closing(self):
        """Handles window close event."""
        if self._check_save_changes():
            self.root.destroy()


def main():
    """Main entry point for the application."""
    root = tk.Tk()
    TrombinoscopeApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
