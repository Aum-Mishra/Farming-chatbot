import os
from typing import List, Tuple
from pathlib import Path
import PyPDF2
import logging

logger = logging.getLogger(__name__)


class PDFLoader:
    def __init__(self, crop_folder: Path):
        self.crop_folder = crop_folder
        self.crop_folder.mkdir(parents=True, exist_ok=True)

    def load_pdfs(self) -> List[Tuple[str, str]]:
        """
        Load all PDFs from crop folder
        Returns list of (filename, text) tuples
        """
        documents = []

        # Get all PDF files in crop folder
        pdf_files = list(self.crop_folder.glob("*.pdf"))
        logger.info(f"Found {len(pdf_files)} PDF files in {self.crop_folder}")

        for pdf_file in pdf_files:
            try:
                logger.debug(f"Extracting text from: {pdf_file.name}")
                text = self._extract_text_from_pdf(pdf_file)
                
                if text.strip():  # Only add if non-empty
                    documents.append((pdf_file.name, text))
                    logger.info(f"✓ {pdf_file.name}: {len(text)} chars extracted")
                else:
                    logger.warning(f"✗ {pdf_file.name}: Empty PDF (no text)")
                    
            except Exception as e:
                logger.error(f"Error loading PDF {pdf_file.name}: {e}")

        logger.info(f"Successfully loaded {len(documents)} documents with text")
        return documents

    def _extract_text_from_pdf(self, pdf_path: Path) -> str:
        """Extract text from PDF file with multiple fallback methods including OCR for image-based PDFs"""
        text = ""

        try:
            # Method 1: Try PyPDF2 with strict=False to handle corrupt PDFs
            logger.debug(f"Trying PyPDF2.PdfReader for {pdf_path.name}...")
            with open(pdf_path, 'rb') as file:
                # Try with strict=False first (handles corrupt PDFs better)
                try:
                    pdf_reader = PyPDF2.PdfReader(file, strict=False)
                except Exception as e:
                    logger.warning(f"PyPDF2.PdfReader failed: {e}, trying with pages only...")
                    file.seek(0)
                    pdf_reader = PyPDF2.PdfReader(file)

                num_pages = len(pdf_reader.pages)
                logger.debug(f"PDF has {num_pages} pages")

                for page_num in range(num_pages):
                    try:
                        page = pdf_reader.pages[page_num]
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"
                            logger.debug(f"Page {page_num + 1}: {len(page_text)} chars")
                    except Exception as page_err:
                        logger.warning(f"Could not extract page {page_num + 1}: {page_err}")
                        continue

        except Exception as e:
            logger.error(f"Failed to extract text from {pdf_path.name}: {type(e).__name__}: {e}")

        # If PyPDF2 failed, try pdfplumber if available
        if not text.strip():
            logger.debug("PyPDF2 extraction empty, trying pdfplumber...")
            try:
                import pdfplumber
                with pdfplumber.open(pdf_path) as pdf:
                    for page in pdf.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"
                            logger.debug(f"pdfplumber extracted {len(page_text)} chars")
                logger.info(f"pdfplumber successfully extracted {len(text)} chars")
            except ImportError:
                logger.debug("pdfplumber not installed, skipping")
            except Exception as e:
                logger.error(f"pdfplumber also failed: {type(e).__name__}: {e}")

        # If still empty, try OCR with pytesseract for image-based PDFs (scanned documents)
        if not text.strip():
            logger.debug("Text extraction unsuccessful, attempting OCR for scanned PDF...")
            try:
                import pdf2image
                import pytesseract
                from PIL import Image
                import io
                
                logger.debug("Converting PDF pages to images for OCR...")
                images = pdf2image.convert_from_path(str(pdf_path), first_page=1, last_page=10)  # Limit to first 10 pages for large files
                
                for idx, image in enumerate(images):
                    try:
                        logger.debug(f"OCR processing page {idx + 1}...")
                        page_text = pytesseract.image_to_string(image)
                        if page_text.strip():
                            text += page_text + "\n"
                            logger.debug(f"OCR Page {idx + 1}: {len(page_text)} chars")
                    except Exception as ocr_err:
                        logger.warning(f"OCR failed on page {idx + 1}: {ocr_err}")
                        continue
                
                if text.strip():
                    logger.info(f"OCR successfully extracted {len(text)} chars from {len(images)} pages")
                else:
                    logger.warning(f"OCR extracted no text from {pdf_path.name}")
                    
            except ImportError as ie:
                logger.debug(f"OCR libraries not installed (pdf2image/pytesseract): {ie}")
            except Exception as ocr_error:
                logger.error(f"OCR extraction failed: {type(ocr_error).__name__}: {ocr_error}")

        return text

    def save_pdf(self, file_path: str, filename: str) -> bool:
        """
        Save uploaded PDF to crop folder
        """
        try:
            destination = self.crop_folder / filename

            # Copy file to destination
            with open(file_path, 'rb') as source_file:
                with open(destination, 'wb') as dest_file:
                    dest_file.write(source_file.read())

            logger.info(f"PDF saved: {destination}")
            return True
        except Exception as e:
            logger.error(f"Error saving PDF: {e}")
            return False

    def get_available_pdfs(self) -> List[str]:
        """Get list of available PDF files"""
        pdf_files = list(self.crop_folder.glob("*.pdf"))
        return [pdf_file.name for pdf_file in pdf_files]

