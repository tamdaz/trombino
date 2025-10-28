"""Export utilities for the Trombinoscope application."""

from pathlib import Path
from typing import List
from models.trombinoscope import Trombinoscope
from models.student import Student
import openpyxl
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Font, Alignment
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

class ExportManager:
    """Handles exporting trombinoscopes to Excel and Word formats."""
    
    @staticmethod
    def export_to_excel(trombinoscope: Trombinoscope, output_path: str) -> None:
        """Exports a trombinoscope to an Excel file in grid format."""
        from openpyxl.styles import Border, Side
        
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Trombinoscope"
        
        # Title
        ws.merge_cells('A1:E1')
        ws['A1'] = f"Trombinoscope: {trombinoscope.name}"
        ws['A1'].font = Font(size=16, bold=True)
        ws['A1'].alignment = Alignment(horizontal='center')
        
        ws.merge_cells('A2:E2')
        ws['A2'] = f"Année: {trombinoscope.year_range}"
        ws['A2'].font = Font(size=12, italic=True)
        ws['A2'].alignment = Alignment(horizontal='center')
        
        # Grid layout (4 columns)
        COLS = 4
        students = trombinoscope.students
        num_rows = (len(students) + COLS - 1) // COLS
        
        start_row = 4
        col_width = 18
        
        # Set column widths
        for col_idx in range(COLS):
            col_letter = chr(65 + col_idx)  # A, B, C, D
            ws.column_dimensions[col_letter].width = col_width
        
        for row_idx in range(num_rows):
            excel_row = start_row + row_idx * 10  # 10 rows per student (image + name)
            
            for col_idx in range(COLS):
                student_idx = row_idx * COLS + col_idx
                
                if student_idx >= len(students):
                    break
                
                student = students[student_idx]
                col_letter = chr(65 + col_idx)  # A, B, C, D
                
                # Cell for ID
                id_cell = f'{col_letter}{excel_row}'
                ws[id_cell] = f"#{student.numeric_id}" if student.numeric_id else ""
                ws[id_cell].font = Font(size=9, italic=True, color="666666")
                ws[id_cell].alignment = Alignment(horizontal='center')
                ws.row_dimensions[excel_row].height = 15
                
                # Cell for image
                img_row = excel_row + 1
                if student.thumbnail_path and Path(student.thumbnail_path).exists():
                    try:
                        img = XLImage(student.thumbnail_path)
                        img.width = 90
                        img.height = 120
                        ws.add_image(img, f'{col_letter}{img_row}')
                        # Set row heights for image
                        for i in range(8):
                            ws.row_dimensions[img_row + i].height = 15
                    except Exception:
                        ws[f'{col_letter}{img_row}'] = "Photo non disponible"
                        ws[f'{col_letter}{img_row}'].alignment = Alignment(horizontal='center', vertical='center')
                else:
                    ws[f'{col_letter}{img_row}'] = "Aucune photo"
                    ws[f'{col_letter}{img_row}'].alignment = Alignment(horizontal='center', vertical='center')
                
                # Cell for name
                name_row = excel_row + 9
                ws[f'{col_letter}{name_row}'] = f"{student.first_name}\n{student.last_name}"
                ws[f'{col_letter}{name_row}'].font = Font(size=10, bold=True)
                ws[f'{col_letter}{name_row}'].alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                ws.row_dimensions[name_row].height = 30
        
        wb.save(output_path)
    
    @staticmethod
    def export_to_word(trombinoscope: Trombinoscope, output_path: str) -> None:
        """Exports a trombinoscope to a Word document."""
        from docx.shared import RGBColor
        from docx.oxml.ns import qn
        from docx.oxml import OxmlElement
        
        doc = Document()
        
        # Title
        title = doc.add_heading(f"Trombinoscope: {trombinoscope.name}", level=1)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Year range
        subtitle = doc.add_paragraph(f"Année: {trombinoscope.year_range}")
        subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
        subtitle.runs[0].font.size = Pt(14)
        subtitle.runs[0].italic = True
        
        doc.add_paragraph()  # Spacing
        
        # Create ONE table with all rows (4 columns for Word export)
        COLS = 4
        students = trombinoscope.students
        num_rows = (len(students) + COLS - 1) // COLS
        
        if num_rows > 0:
            # Créer UN SEUL tableau avec toutes les lignes nécessaires
            table = doc.add_table(rows=num_rows, cols=COLS)
            
            # Supprimer les bordures du tableau
            tbl = table._element
            tblPr = tbl.tblPr
            if tblPr is None:
                tblPr = OxmlElement('w:tblPr')
                tbl.insert(0, tblPr)
            
            tblBorders = OxmlElement('w:tblBorders')
            for border_name in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']:
                border = OxmlElement(f'w:{border_name}')
                border.set(qn('w:val'), 'none')
                border.set(qn('w:sz'), '0')
                border.set(qn('w:space'), '0')
                border.set(qn('w:color'), 'auto')
                tblBorders.append(border)
            tblPr.append(tblBorders)
            
            # Configurer toutes les cellules
            for row_idx in range(num_rows):
                # Définir la hauteur de la ligne
                table.rows[row_idx].height = Inches(2.5)
                
                for col_idx in range(COLS):
                    student_idx = row_idx * COLS + col_idx
                    cell = table.rows[row_idx].cells[col_idx]
                    
                    # Définir la largeur de la colonne
                    cell.width = Inches(1.5)
                    
                    # Supprimer les marges intérieures de la cellule
                    tc = cell._element
                    tcPr = tc.get_or_add_tcPr()
                    tcMar = OxmlElement('w:tcMar')
                    for margin_name in ['top', 'left', 'bottom', 'right']:
                        margin = OxmlElement(f'w:{margin_name}')
                        margin.set(qn('w:w'), '0')
                        margin.set(qn('w:type'), 'dxa')
                        tcMar.append(margin)
                    tcPr.append(tcMar)
                    
                    if student_idx >= len(students):
                        # Cellule vide
                        continue
                    
                    student = students[student_idx]
                    
                    # Alignement vertical centré
                    tcVAlign = OxmlElement('w:vAlign')
                    tcVAlign.set(qn('w:val'), 'center')
                    tcPr.append(tcVAlign)
                    
                    # Ajouter l'ID
                    if student.numeric_id:
                        id_paragraph = cell.paragraphs[0]
                        id_paragraph.text = f"#{student.numeric_id}"
                        id_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        id_paragraph.runs[0].font.size = Pt(8)
                        id_paragraph.runs[0].font.color.rgb = RGBColor(128, 128, 128)
                        id_paragraph.runs[0].italic = True
                    
                    # Ajouter la photo
                    if student.photo_path and Path(student.photo_path).exists():
                        try:
                            paragraph = cell.add_paragraph()
                            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                            run = paragraph.add_run()
                            run.add_picture(student.photo_path, width=Inches(1.3), height=Inches(1.73))
                        except Exception:
                            cell.add_paragraph("[Photo non disponible]").alignment = WD_ALIGN_PARAGRAPH.CENTER
                    else:
                        cell.add_paragraph("[Aucune photo]").alignment = WD_ALIGN_PARAGRAPH.CENTER
                    
                    # Ajouter le nom
                    name_paragraph = cell.add_paragraph()
                    name_paragraph.text = f"{student.first_name}\n{student.last_name}"
                    name_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    name_paragraph.runs[0].font.size = Pt(10)
                    name_paragraph.runs[0].font.bold = True
        
        doc.save(output_path)
    
    @staticmethod
    def export_student_list_to_excel(students: List[Student], output_path: str) -> None:
        """Exports a simple list of students to Excel (no photos)."""
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Liste des étudiants"
        
        # Headers
        ws['A1'] = "Nom"
        ws['B1'] = "Prénom"
        
        for cell in [ws['A1'], ws['B1']]:
            cell.font = Font(bold=True)
            cell.alignment = Alignment(horizontal='center')
        
        # Students data
        for idx, student in enumerate(students, start=2):
            ws[f'A{idx}'] = student.last_name
            ws[f'B{idx}'] = student.first_name
        
        # Column widths
        ws.column_dimensions['A'].width = 20
        ws.column_dimensions['B'].width = 20
        
        wb.save(output_path)
