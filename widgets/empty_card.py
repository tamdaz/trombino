"""Empty card widget to fill incomplete rows in the grid."""

import tkinter as tk
from tkinter import ttk
from constants import CARD_TOTAL_WIDTH, CARD_TOTAL_HEIGHT


class EmptyCard(ttk.Frame):
    """A placeholder card to fill empty grid positions."""
    
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        
        # Set fixed dimensions
        self.configure(width=CARD_TOTAL_WIDTH, height=CARD_TOTAL_HEIGHT)
        self.pack_propagate(False)
        
        # Create a simple dashed border container
        container = tk.Frame(
            self,
            width=CARD_TOTAL_WIDTH,
            height=CARD_TOTAL_HEIGHT,
            bg='white',
            relief=tk.FLAT,
            bd=2
        )
        container.pack(fill=tk.BOTH, expand=True)
        container.pack_propagate(False)
        
        # Create dashed border effect with canvas
        canvas = tk.Canvas(
            container,
            width=CARD_TOTAL_WIDTH - 4,
            height=CARD_TOTAL_HEIGHT - 4,
            bg='white',
            highlightthickness=0
        )
        canvas.pack(padx=2, pady=2)
        
        # Draw dashed rectangle
        self._draw_dashed_rect(canvas)
    
    def _draw_dashed_rect(self, canvas):
        """Draws a dashed rectangle on the canvas."""
        width = CARD_TOTAL_WIDTH - 8
        height = CARD_TOTAL_HEIGHT - 8
        dash_length = 5
        gap_length = 5
        color = '#cccccc'
        
        # Top line
        x = 0
        while x < width:
            canvas.create_line(x, 0, min(x + dash_length, width), 0, fill=color, width=2)
            x += dash_length + gap_length
        
        # Right line
        y = 0
        while y < height:
            canvas.create_line(width, y, width, min(y + dash_length, height), fill=color, width=2)
            y += dash_length + gap_length
        
        # Bottom line
        x = width
        while x > 0:
            canvas.create_line(x, height, max(x - dash_length, 0), height, fill=color, width=2)
            x -= dash_length + gap_length
        
        # Left line
        y = height
        while y > 0:
            canvas.create_line(0, y, 0, max(y - dash_length, 0), fill=color, width=2)
            y -= dash_length + gap_length

