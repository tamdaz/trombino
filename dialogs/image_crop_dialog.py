import tkinter as tk
from tkinter import ttk
from typing import Optional, List
from PIL import Image, ImageTk


class ImageCropDialog(tk.Toplevel):
    """Dialogue pour recadrer une ou plusieurs images de manière individuelle ou syncronisée."""
    
    def __init__(self, parent, images: List[Image.Image], image_names: List[str]):
        super().__init__(parent)
        
        self.title("Recadrer les images")
        
        self.images = images
        self.image_names = image_names
        self.current_index = 0
        self.crop_boxes = [None] * len(images)
        self.sync_mode = tk.BooleanVar(value=False)
        
        self.start_x = None
        self.start_y = None
        self.rect_id = None
        self.current_rect = None
        
        self.result = None
        
        self._create_widgets()
        self._center_on_parent()
        self._load_current_image()
        
        self.transient(parent)
        self.grab_set()
    
    def _center_on_parent(self):
        """Centre le dialogue sur la fenêtre parente."""
        parent = self.master
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()
        
        dialog_width = min(800, int(parent_width * 0.8))
        dialog_height = min(600, int(parent_height * 0.8))
        
        parent_x = parent.winfo_x()
        parent_y = parent.winfo_y()
        
        x = parent_x + (parent_width // 2) - (dialog_width // 2)
        y = parent_y + (parent_height // 2) - (dialog_height // 2)
        
        self.geometry(f'{dialog_width}x{dialog_height}+{x}+{y}')
    
    def _create_widgets(self):
        """Creates the dialog widgets."""
        control_frame = ttk.Frame(self, padding=10)
        control_frame.pack(fill=tk.X)
        
        nav_frame = ttk.Frame(control_frame)
        nav_frame.pack(side=tk.LEFT)
        
        self.prev_btn = ttk.Button(nav_frame, text="◀ Précédent", command=self._prev_image)
        self.prev_btn.pack(side=tk.LEFT, padx=5)
        
        self.image_label = ttk.Label(nav_frame, text="")
        self.image_label.pack(side=tk.LEFT, padx=10)
        
        self.next_btn = ttk.Button(nav_frame, text="Suivant ▶", command=self._next_image)
        self.next_btn.pack(side=tk.LEFT, padx=5)
        
        # Sync mode checkbox
        sync_check = ttk.Checkbutton(control_frame, text="Recadrage synchronisé", 
                                     variable=self.sync_mode,
                                     command=self._on_sync_changed)
        sync_check.pack(side=tk.LEFT, padx=20)
        
        # Ratio 3:4 button
        ratio_btn = ttk.Button(control_frame, text="Ratio 3:4", command=self._apply_ratio_34)
        ratio_btn.pack(side=tk.LEFT, padx=5)
        
        # Canvas for image display
        canvas_frame = ttk.Frame(self)
        canvas_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.canvas = tk.Canvas(canvas_frame, bg='gray', cursor='cross')
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Bind mouse events for selection
        self.canvas.bind('<Button-1>', self._on_mouse_down)
        self.canvas.bind('<B1-Motion>', self._on_mouse_move)
        self.canvas.bind('<ButtonRelease-1>', self._on_mouse_up)
        
        # Bottom buttons
        button_frame = ttk.Frame(self, padding=10)
        button_frame.pack(fill=tk.X)
        
        ttk.Button(button_frame, text="Réinitialiser", command=self._reset_crop).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Valider", command=self._on_validate).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="Annuler", command=self._on_cancel).pack(side=tk.RIGHT, padx=5)
        
        self.bind('<Escape>', lambda e: self._on_cancel())
    
    def _load_current_image(self):
        """Loads and displays the current image."""
        self.canvas.delete('all')
        
        image = self.images[self.current_index]
        
        # Resize image to fit canvas while maintaining aspect ratio
        canvas_width = self.canvas.winfo_width() if self.canvas.winfo_width() > 1 else 780
        canvas_height = self.canvas.winfo_height() if self.canvas.winfo_height() > 1 else 450
        
        img_copy = image.copy()
        img_copy.thumbnail((canvas_width, canvas_height), Image.Resampling.LANCZOS)
        
        self.display_image = img_copy
        self.photo_image = ImageTk.PhotoImage(img_copy)
        
        # Calculate scale factor
        self.scale_x = image.width / img_copy.width
        self.scale_y = image.height / img_copy.height
        
        # Center image on canvas
        self.image_x = (canvas_width - img_copy.width) // 2
        self.image_y = (canvas_height - img_copy.height) // 2
        
        self.canvas.create_image(self.image_x, self.image_y, image=self.photo_image, anchor=tk.NW)
        
        # Update label
        self.image_label.config(text=f"Image {self.current_index + 1}/{len(self.images)}: {self.image_names[self.current_index]}")
        
        # Update navigation buttons
        self.prev_btn.config(state=tk.NORMAL if self.current_index > 0 else tk.DISABLED)
        self.next_btn.config(state=tk.NORMAL if self.current_index < len(self.images) - 1 else tk.DISABLED)
        
        # Draw existing crop box if any
        if self.crop_boxes[self.current_index]:
            self._draw_crop_box(self.crop_boxes[self.current_index])
    
    def _on_mouse_down(self, event):
        """Handles mouse button down."""
        self.start_x = event.x
        self.start_y = event.y
        
        if self.rect_id:
            self.canvas.delete(self.rect_id)
        self.rect_id = self.canvas.create_rectangle(
            self.start_x, self.start_y, self.start_x, self.start_y,
            outline='red', width=2
        )
    
    def _on_mouse_move(self, event):
        """Handles mouse movement while dragging."""
        if self.rect_id:
            self.canvas.coords(self.rect_id, self.start_x, self.start_y, event.x, event.y)
    
    def _on_mouse_up(self, event):
        """Handles mouse button release."""
        if self.rect_id:
            x1, y1, x2, y2 = self.canvas.coords(self.rect_id)
            
            # Ensure coordinates are within image bounds
            x1 = max(self.image_x, min(x1, self.image_x + self.display_image.width))
            y1 = max(self.image_y, min(y1, self.image_y + self.display_image.height))
            x2 = max(self.image_x, min(x2, self.image_x + self.display_image.width))
            y2 = max(self.image_y, min(y2, self.image_y + self.display_image.height))
            
            # Convert to image coordinates
            img_x1 = int((x1 - self.image_x) * self.scale_x)
            img_y1 = int((y1 - self.image_y) * self.scale_y)
            img_x2 = int((x2 - self.image_x) * self.scale_x)
            img_y2 = int((y2 - self.image_y) * self.scale_y)
            
            # Ensure proper ordering
            img_x1, img_x2 = min(img_x1, img_x2), max(img_x1, img_x2)
            img_y1, img_y2 = min(img_y1, img_y2), max(img_y1, img_y2)
            
            if img_x2 - img_x1 > 10 and img_y2 - img_y1 > 10:  # Minimum size
                self.crop_boxes[self.current_index] = (img_x1, img_y1, img_x2, img_y2)
                
                # Apply to all images if sync mode
                if self.sync_mode.get():
                    for i in range(len(self.images)):
                        self.crop_boxes[i] = (img_x1, img_y1, img_x2, img_y2)
    
    def _draw_crop_box(self, crop_box):
        """Draws an existing crop box on the canvas."""
        img_x1, img_y1, img_x2, img_y2 = crop_box
        
        # Convert to canvas coordinates
        x1 = int(img_x1 / self.scale_x) + self.image_x
        y1 = int(img_y1 / self.scale_y) + self.image_y
        x2 = int(img_x2 / self.scale_x) + self.image_x
        y2 = int(img_y2 / self.scale_y) + self.image_y
        
        self.rect_id = self.canvas.create_rectangle(
            x1, y1, x2, y2,
            outline='red', width=2
        )
    
    def _on_sync_changed(self):
        """Handles sync mode change."""
        if self.sync_mode.get() and self.crop_boxes[self.current_index]:
            # Apply current crop to all images
            current_crop = self.crop_boxes[self.current_index]
            for i in range(len(self.images)):
                self.crop_boxes[i] = current_crop
    
    def _apply_ratio_34(self):
        """Applies a 3:4 aspect ratio crop centered on the image."""
        image = self.images[self.current_index]
        width, height = image.size
        
        target_ratio = 3 / 4
        current_ratio = width / height
        
        if current_ratio > target_ratio:
            # Image is too wide
            new_width = int(height * target_ratio)
            x1 = (width - new_width) // 2
            y1 = 0
            x2 = x1 + new_width
            y2 = height
        else:
            # Image is too tall
            new_height = int(width / target_ratio)
            x1 = 0
            y1 = (height - new_height) // 2
            x2 = width
            y2 = y1 + new_height
        
        self.crop_boxes[self.current_index] = (x1, y1, x2, y2)
        
        # Apply to all if sync mode
        if self.sync_mode.get():
            for i in range(len(self.images)):
                img = self.images[i]
                w, h = img.size
                ratio = w / h
                if ratio > target_ratio:
                    new_w = int(h * target_ratio)
                    self.crop_boxes[i] = ((w - new_w) // 2, 0, (w - new_w) // 2 + new_w, h)
                else:
                    new_h = int(w / target_ratio)
                    self.crop_boxes[i] = (0, (h - new_h) // 2, w, (h - new_h) // 2 + new_h)
        
        self._load_current_image()
    
    def _reset_crop(self):
        """Resets the crop for the current image."""
        self.crop_boxes[self.current_index] = None
        if self.rect_id:
            self.canvas.delete(self.rect_id)
            self.rect_id = None
    
    def _prev_image(self):
        """Navigates to the previous image."""
        if self.current_index > 0:
            self.current_index -= 1
            self._load_current_image()
    
    def _next_image(self):
        """Navigates to the next image."""
        if self.current_index < len(self.images) - 1:
            self.current_index += 1
            self._load_current_image()
    
    def _on_validate(self):
        """Handles the validate button click."""
        # Apply crops to images
        cropped_images = []
        for i, image in enumerate(self.images):
            if self.crop_boxes[i]:
                cropped = image.crop(self.crop_boxes[i])
                cropped_images.append(cropped)
            else:
                cropped_images.append(image)
        
        self.result = cropped_images
        self.destroy()
    
    def _on_cancel(self):
        """Handles the cancel button click."""
        self.result = None
        self.destroy()
    
    def get_result(self) -> Optional[List[Image.Image]]:
        """Returns the cropped images or None if cancelled."""
        return self.result
