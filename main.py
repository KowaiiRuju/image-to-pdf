import sys
import os
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QListWidget, QFileDialog, QMessageBox, QAbstractItemView
)
from PyQt6.QtCore import Qt
from PIL import Image

class DragDropListWidget(QListWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        # Allow internal move for reordering
        self.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
        self.setStyleSheet("""
            QListWidget {
                background-color: #2b2b2b;
                color: #ffffff;
                border: 2px dashed #5c5c5c;
                border-radius: 8px;
                padding: 10px;
                font-size: 14px;
            }
            QListWidget::item {
                padding: 8px;
                border-bottom: 1px solid #3c3c3c;
            }
            QListWidget::item:selected {
                background-color: #3d5a80;
                border-radius: 4px;
            }
        """)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.accept()
        else:
            super().dragEnterEvent(event)

    def dragMoveEvent(self, event):
        if event.mimeData().hasUrls():
            event.setDropAction(Qt.DropAction.CopyAction)
            event.accept()
        else:
            super().dragMoveEvent(event)

    def dropEvent(self, event):
        if event.mimeData().hasUrls():
            event.setDropAction(Qt.DropAction.CopyAction)
            event.accept()
            
            for url in event.mimeData().urls():
                if url.isLocalFile():
                    file_path = url.toLocalFile()
                    # Check if it's an image
                    if file_path.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif', '.tiff', '.webp')):
                        self.addItem(file_path)
        else:
            super().dropEvent(event)

class ImageToPdfApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Image to PDF Converter")
        self.setMinimumSize(650, 500)
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1e1e1e;
            }
            QLabel {
                color: #ffffff;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton {
                background-color: #3d5a80;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 12px 20px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #98c1d9;
                color: #1e1e1e;
            }
            QPushButton:pressed {
                background-color: #e0fbfc;
            }
            QPushButton#clearBtn {
                background-color: #ee6c4d;
            }
            QPushButton#clearBtn:hover {
                background-color: #ff8fab;
            }
        """)

        # Main Widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layouts
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(25, 25, 25, 25)
        main_layout.setSpacing(15)
        
        # Title
        title_label = QLabel("Drag & Drop Images Below")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title_label)
        
        # List Widget
        self.list_widget = DragDropListWidget()
        main_layout.addWidget(self.list_widget)
        
        # Helper text
        help_label = QLabel("Tip: You can drag items inside the list to reorder them before converting.")
        help_label.setStyleSheet("color: #aaaaaa; font-size: 12px; font-weight: normal;")
        help_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(help_label)
        
        # Buttons Layout
        btn_layout = QHBoxLayout()
        
        self.clear_btn = QPushButton("Clear List")
        self.clear_btn.setObjectName("clearBtn")
        self.clear_btn.clicked.connect(self.clear_list)
        
        self.convert_btn = QPushButton("Convert to PDF")
        self.convert_btn.clicked.connect(self.convert_to_pdf)
        
        btn_layout.addWidget(self.clear_btn)
        btn_layout.addWidget(self.convert_btn)
        
        main_layout.addLayout(btn_layout)
        
    def clear_list(self):
        self.list_widget.clear()
        
    def convert_to_pdf(self):
        count = self.list_widget.count()
        if count == 0:
            QMessageBox.warning(self, "No Images", "Please drag and drop some images first.")
            return
            
        # Get save location
        save_path, _ = QFileDialog.getSaveFileName(
            self, "Save PDF", "", "PDF Files (*.pdf)"
        )
        
        if not save_path:
            return
            
        try:
            image_list = []
            first_image = None
            
            # Temporary label update
            self.convert_btn.setText("Converting...")
            self.convert_btn.setEnabled(False)
            QApplication.processEvents()
            
            for i in range(count):
                img_path = self.list_widget.item(i).text()
                # Open and convert to RGB (required by Pillow to save as PDF)
                img = Image.open(img_path).convert('RGB')
                
                if i == 0:
                    first_image = img
                else:
                    image_list.append(img)
                    
            if first_image:
                first_image.save(
                    save_path, 
                    "PDF", 
                    resolution=100.0, 
                    save_all=True, 
                    append_images=image_list
                )
                QMessageBox.information(self, "Success", f"PDF successfully saved to:\n{save_path}")
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"An error occurred while creating PDF:\n{str(e)}")
            
        finally:
            self.convert_btn.setText("Convert to PDF")
            self.convert_btn.setEnabled(True)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ImageToPdfApp()
    window.show()
    sys.exit(app.exec())
