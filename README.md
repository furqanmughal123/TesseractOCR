# Tesseract Studio

Tesseract Studio is a modern, feature-rich desktop application built with PyQt6 that provides an intuitive Graphical User Interface (GUI) for Optical Character Recognition (OCR). It utilizes the powerful Tesseract-OCR engine to extract text from images and PDF documents.

## Features

- **Modern GUI:** A beautifully designed interface with a dark theme inspired by Catppuccin Macchiato.
- **Multi-language Support:** Perform OCR on documents in English, Urdu, and Arabic.
- **Format Support:** Extract text from various image formats (PNG, JPG, JPEG, BMP) as well as multi-page PDF documents.
- **Drag-and-Drop:** Easily drag and drop your files into the application to start processing instantly.
- **Real-time Progress:** Visual feedback through a progress bar during document processing.
- **Export Results:** Export the extracted OCR text directly to a styled PDF file.
- **Image Preprocessing:** Built-in image upscaling and grayscale conversion to improve OCR accuracy, especially for complex scripts like Nastaliq.

## Requirements

The application depends on the following Python packages:
- `PyQt6` - For the Graphical User Interface.
- `opencv-python` (`cv2`) - For image preprocessing (upscaling, grayscale).
- `numpy` - For array manipulation during image and PDF processing.
- `pytesseract` - Python wrapper for the Tesseract-OCR Engine.
- `pymupdf` (`fitz`) - For reading and rendering PDF pages as images.

## Installation

### 1. Install Tesseract-OCR
The application requires the Tesseract-OCR engine to be installed on your system.
1. Download the Windows installer from [UB-Mannheim/tesseract/wiki](https://github.com/UB-Mannheim/tesseract/wiki).
2. Install it on your system. **Ensure you select the required language data files (e.g., Urdu, Arabic) during installation.**
3. By default, the app expects Tesseract to be installed at:
   `C:\Program Files\Tesseract-OCR\tesseract.exe`
   *(If you install it elsewhere, you must update the path in `TesseractOCR.py`)*

### 2. Install Python Dependencies
It is recommended to use a virtual environment. Install the required packages using pip:

```bash
pip install -r requirements.txt
```

## Usage

1. Run the application:
   ```bash
   python TesseractOCR.py
   ```
2. Select the target language from the dropdown menu (Urdu, Arabic, or English).
3. Drag and drop an image or a PDF file onto the central drop zone, or click the **"Browse Files"** button to select a file manually.
4. Wait for the OCR process to complete. The extracted text will be displayed in the central text area.
5. Click **"📄 Download PDF"** to save the extracted text as a PDF document.

## License

This project is open-source and available for use and modification.
