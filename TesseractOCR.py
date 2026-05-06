import sys
import os
import cv2
import numpy as np
import pytesseract

# Set Tesseract path
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

from PyQt6.QtWidgets import (QApplication, QMainWindow, QLabel, QVBoxLayout, 
                             QWidget, QPushButton, QFileDialog, QTextEdit, 
                             QHBoxLayout, QFrame, QProgressBar, QMessageBox, QComboBox)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtPrintSupport import QPrinter

class OCRWorker(QThread):
    finished = pyqtSignal(list, str)
    error = pyqtSignal(str)
    progress_update = pyqtSignal(int)

    def __init__(self, lang, file_path):
        super().__init__()
        self.lang = lang
        self.file_path = file_path

    def run(self):
        try:
            output_lines = []
            
            # Map combo box languages to Tesseract codes
            tess_lang = 'eng'
            if self.lang == 'ur':
                tess_lang = 'urd'
            elif self.lang == 'ar':
                tess_lang = 'ara'
            
            if self.file_path.lower().endswith('.pdf'):
                import fitz
                doc = fitz.open(self.file_path)
                total_pages = len(doc)
                
                for i in range(total_pages):
                    page = doc.load_page(i)
                    pix = page.get_pixmap(matrix=fitz.Matrix(3, 3)) # Higher zoom for better Tesseract OCR
                    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.h, pix.w, pix.n)
                    
                    if pix.n == 4:
                        img = img[:, :, :3] # discard alpha
                    
                    text = pytesseract.image_to_string(img, lang=tess_lang)
                    if text.strip():
                        output_lines.append(f"--- Page {i+1} ---\n{text.strip()}\n")
                    
                    percent = int(((i + 1) / total_pages) * 100)
                    self.progress_update.emit(percent)
                
                doc.close()
            else:
                self.progress_update.emit(25)
                # For images, apply preprocessing to improve accuracy (especially for Nastaliq)
                img = cv2.imread(self.file_path)
                if img is not None:
                    # Upscale the image by 2x
                    img = cv2.resize(img, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
                    # Convert to grayscale
                    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                    
                    text = pytesseract.image_to_string(gray, lang=tess_lang)
                else:
                    text = pytesseract.image_to_string(self.file_path, lang=tess_lang)
                    
                self.progress_update.emit(75)
                if text.strip():
                    output_lines.append(text.strip())
                self.progress_update.emit(100)
            
            if output_lines:
                self.finished.emit(output_lines, "OCR Complete!")
            else:
                self.finished.emit([], "OCR Complete! No text found.")
        except Exception as e:
            self.error.emit(str(e))

class ModernOCRApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Tesseract Studio")
        self.resize(850, 650)

        # Apply Global Dark Theme (Catppuccin Macchiato inspired)
        self.setStyleSheet("""
            QMainWindow { background-color: #24273a; }
            QLabel { color: #cad3f5; }
            QTextEdit {
                background-color: #1e2030; color: #a6da95;
                border: 1px solid #363a4f; border-radius: 8px;
                padding: 15px; font-family: 'Consolas', 'Courier New', monospace; font-size: 14px;
            }
            QTextEdit:focus { border: 1px solid #8aadf4; }
            QScrollBar:vertical { border: none; background: #24273a; width: 10px; margin: 0px 0px 0px 0px; }
            QScrollBar::handle:vertical { background: #494d64; min-height: 20px; border-radius: 5px; }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { border: none; background: none; }
        """)

        # Central Widget & Layout
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(30, 30, 30, 30)
        self.main_layout.setSpacing(20)

        # Header Title
        self.title_label = QLabel("Tesseract Studio")
        self.title_label.setFont(QFont("Segoe UI", 24, QFont.Weight.Bold))
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_label.setStyleSheet("color: #8aadf4; margin-bottom: 5px;")
        self.main_layout.addWidget(self.title_label)

        # Language Selector
        self.lang_layout = QHBoxLayout()
        self.lang_layout.addStretch()
        self.lang_label = QLabel("Language:")
        self.lang_label.setFont(QFont("Segoe UI", 12))
        self.lang_label.setStyleSheet("color: #cad3f5;")
        self.lang_combo = QComboBox()
        self.lang_combo.addItem("Urdu", "ur")
        self.lang_combo.addItem("Arabic", "ar")
        self.lang_combo.addItem("English", "en")
        self.lang_combo.setStyleSheet("""
            QComboBox {
                background-color: #363a4f; color: #cad3f5;
                border: 1px solid #5b6078; border-radius: 4px; padding: 4px 8px; min-width: 100px; font-size: 12px;
            }
            QComboBox::drop-down { border: none; }
        """)
        self.lang_layout.addWidget(self.lang_label)
        self.lang_layout.addWidget(self.lang_combo)
        self.lang_layout.addStretch()
        self.main_layout.addLayout(self.lang_layout)

        # Drop Zone Frame
        self.drop_frame = QFrame()
        self.drop_frame.setObjectName("DropFrame")
        self.drop_frame.setAcceptDrops(True)
        self.drop_layout = QVBoxLayout(self.drop_frame)
        self.drop_layout.setContentsMargins(40, 40, 40, 40)
        self.drop_layout.setSpacing(15)

        self.drop_frame.setStyleSheet("""
            QFrame#DropFrame { background-color: #363a4f; border: 2px dashed #5b6078; border-radius: 12px; }
            QFrame#DropFrame:hover { border: 2px dashed #8aadf4; background-color: #3e4259; }
        """)
        
        self.drop_frame.dragEnterEvent = self.dragEnterEvent
        self.drop_frame.dragLeaveEvent = self.dragLeaveEvent
        self.drop_frame.dropEvent = self.dropEvent

        self.drop_icon = QLabel("📥")
        self.drop_icon.setFont(QFont("Segoe UI", 48))
        self.drop_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.drop_layout.addWidget(self.drop_icon)

        self.drop_text = QLabel("Drag & Drop Image or PDF Here")
        self.drop_text.setFont(QFont("Segoe UI", 16))
        self.drop_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.drop_layout.addWidget(self.drop_text)

        self.browse_btn = QPushButton("Browse Files")
        self.browse_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.browse_btn.setMinimumHeight(45)
        self.browse_btn.setMinimumWidth(150)
        self.browse_btn.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        self.browse_btn.setStyleSheet("""
            QPushButton { background-color: #8aadf4; color: #181926; border: none; border-radius: 8px; padding: 10px 20px; }
            QPushButton:hover { background-color: #b7bdf8; }
            QPushButton:pressed { background-color: #7dc4e4; }
            QPushButton:disabled { background-color: #494d64; color: #8087a2; }
        """)
        self.browse_btn.clicked.connect(self.browse_file)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_layout.addWidget(self.browse_btn)
        btn_layout.addStretch()
        self.drop_layout.addLayout(btn_layout)

        self.main_layout.addWidget(self.drop_frame)

        # Progress bar
        self.progress = QProgressBar()
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(6)
        self.progress.setStyleSheet("""
            QProgressBar { border: none; background-color: #363a4f; border-radius: 3px; }
            QProgressBar::chunk { background-color: #a6da95; border-radius: 3px; }
        """)
        self.progress.hide()
        self.main_layout.addWidget(self.progress)

        # Results area
        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        self.result_text.setPlaceholderText("OCR results will beautifully appear here...")
        self.main_layout.addWidget(self.result_text, stretch=1)

        # Bottom Bar: Status Label + Download PDF Button
        self.bottom_layout = QHBoxLayout()
        
        self.status_label = QLabel("Ready. Drop an image or PDF to start OCR.")
        self.status_label.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        self.status_label.setStyleSheet("color: #a6da95;")
        self.bottom_layout.addWidget(self.status_label, stretch=1)

        self.export_btn = QPushButton("📄 Download PDF")
        self.export_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.export_btn.setMinimumHeight(35)
        self.export_btn.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        self.export_btn.setStyleSheet("""
            QPushButton { background-color: #a6da95; color: #181926; border: none; border-radius: 6px; padding: 5px 15px; }
            QPushButton:hover { background-color: #8bd5ca; }
            QPushButton:pressed { background-color: #f5a97f; }
            QPushButton:disabled { background-color: #494d64; color: #8087a2; }
        """)
        self.export_btn.setEnabled(False) 
        self.export_btn.clicked.connect(self.save_pdf)
        self.bottom_layout.addWidget(self.export_btn)

        self.main_layout.addLayout(self.bottom_layout)
        self.setAcceptDrops(True)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.accept()
            self.drop_frame.setStyleSheet("QFrame#DropFrame { background-color: #3e4259; border: 2px solid #a6da95; border-radius: 12px; }")
        else:
            event.ignore()

    def dragLeaveEvent(self, event):
        self.drop_frame.setStyleSheet("QFrame#DropFrame { background-color: #363a4f; border: 2px dashed #5b6078; border-radius: 12px; } QFrame#DropFrame:hover { border: 2px dashed #8aadf4; background-color: #3e4259; }")

    def dropEvent(self, event):
        self.dragLeaveEvent(event)
        files = [u.toLocalFile() for u in event.mimeData().urls()]
        if files:
            self.start_ocr(files[0])

    def browse_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Image or PDF", "", "Images and PDFs (*.png *.jpg *.jpeg *.bmp *.pdf);;All Files (*)"
        )
        if file_path:
            self.start_ocr(file_path)

    def start_ocr(self, file_path):
        self.status_label.setText(f"Processing: {os.path.basename(file_path)} ... 0%")
        self.status_label.setStyleSheet("color: #eed49f;")
        self.result_text.clear()
        self.browse_btn.setEnabled(False)
        self.export_btn.setEnabled(False)
        
        self.progress.show()
        self.progress.setMinimum(0)
        self.progress.setMaximum(100)
        self.progress.setValue(0)

        # Get language
        lang = self.lang_combo.currentData()
        
        self.worker = OCRWorker(lang, file_path)
        self.worker.progress_update.connect(self.on_progress)
        self.worker.finished.connect(self.on_ocr_complete)
        self.worker.error.connect(self.on_ocr_error)
        self.worker.start()

    def on_progress(self, percent):
        self.progress.setValue(percent)
        self.status_label.setText(f"Processing... {percent}%")

    def on_ocr_complete(self, output_lines, msg):
        self.progress.setValue(100)
        self.browse_btn.setEnabled(True)
        if output_lines:
            self.result_text.setPlainText("\n".join(output_lines))
            self.status_label.setText(msg)
            self.status_label.setStyleSheet("color: #a6da95;")
            self.export_btn.setEnabled(True)
        else:
            self.result_text.setPlainText("No text detected in the file.")
            self.status_label.setText(msg)
            self.status_label.setStyleSheet("color: #f5a97f;")

    def on_ocr_error(self, err_msg):
        self.progress.hide()
        self.browse_btn.setEnabled(True)
        self.result_text.setPlainText(f"Error:\n{err_msg}")
        self.status_label.setText("An error occurred during OCR.")
        self.status_label.setStyleSheet("color: #ed8796;")

    def save_pdf(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Save OCR Results as PDF", "OCR_Results.pdf", "PDF Files (*.pdf)"
        )
        if file_path:
            try:
                from PyQt6.QtGui import QTextDocument, QFont
                doc = QTextDocument()
                doc.setPlainText(self.result_text.toPlainText())
                font = QFont("Consolas", 12)
                doc.setDefaultFont(font)
                
                printer = QPrinter(QPrinter.PrinterMode.ScreenResolution)
                printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
                printer.setOutputFileName(file_path)
                
                doc.print(printer)
                QMessageBox.information(self, "Success", f"Results successfully saved to:\n{file_path}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to save PDF:\n{str(e)}")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = ModernOCRApp()
    window.show()
    sys.exit(app.exec())
