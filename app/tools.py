from pypdf import PdfReader
import zipfile
import xml.etree.ElementTree as ET
from PIL import Image
import pytesseract
from pathlib import Path

import logger as log



# PDF to text
def pdf_to_text(file_path:str) -> str:
    """Extract text from PDF file"""

    reader = PdfReader(file_path)
    extracted_text = []

    for page in reader.pages:
        text = page.extract_text()
        if text:
            extracted_text.append(text)

    return "\n".join(extracted_text)


# Docx to text
def doc_to_text(file_path:str) -> str:
    """Extract text from a DOCX file."""

    with zipfile.ZipFile(file_path, 'r') as docx:
        xml_content = docx.read('word/document.xml')

    root = ET.fromstring(xml_content)

    namespace = {
        'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
    }

    paragraphs = []

    for paragraph in root.findall('.//w:p', namespace):
        texts = []

        for text in paragraph.findall('.//w:t', namespace):
            texts.append(text.text or '')

        paragraphs.append(''.join(texts))

    return '\n'.join(paragraphs)


# ODT to text
def odt_to_text(file_path: str) -> str:
    """Extract text from an ODT file."""

    with zipfile.ZipFile(file_path, 'r') as odt:
        xml_content = odt.read('content.xml')

    root = ET.fromstring(xml_content)

    namespace = {
        'text': 'urn:oasis:names:tc:opendocument:xmlns:text:1.0'
    }

    paragraphs = []

    for paragraph in root.findall('.//text:p', namespace):
        paragraphs.append(''.join(paragraph.itertext()))

    return '\n'.join(paragraphs)

# Image to text (OCR)
def image_to_text(file_path:str) -> str:
    """Extract and return the content of an image as text"""
    image = Image.open(file_path)

    # Use French only if its language pack is installed
    available = pytesseract.get_languages(config="")
    lang = "eng+fra" if "fra" in available else "eng"

    return pytesseract.image_to_string(
        image,
        lang=lang
    ).strip()


# decide which tool to call
def parse_file(file_path: str):
    """Determine which extraction function should process the file."""

    extension = Path(file_path).suffix.lower()

    tools = {
        '.pdf': pdf_to_text,
        '.docx': doc_to_text,
        '.odt': odt_to_text,
        '.png': image_to_text,
        '.jpg': image_to_text,
        '.jpeg': image_to_text
    }

    if extension not in tools:
        raise ValueError(f"Unsupported file extension: {extension}")

    tool = tools[extension]
    log.tool(f"parse_file: '{extension}' → {tool.__name__}()")
    return tool