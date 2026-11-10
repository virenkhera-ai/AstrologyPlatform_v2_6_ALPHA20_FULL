from __future__ import annotations
import io
import re
import zipfile
from pathlib import PurePosixPath
from xml.etree import ElementTree

MAX_UPLOAD_BYTES = 5 * 1024 * 1024
SUPPORTED_EXTENSIONS = {'.txt', '.md', '.pdf', '.docx'}

class DocumentIngestionError(ValueError):
    pass

def _clean_text(text: str) -> str:
    text = text.replace('\x00', '')
    text = re.sub(r'\r\n?', '\n', text)
    text = re.sub(r'[ \t]+\n', '\n', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()

def extract_document_text(filename: str, data: bytes) -> str:
    if not filename or len(filename) > 240:
        raise DocumentIngestionError('Invalid filename')
    if not data:
        raise DocumentIngestionError('Uploaded document is empty')
    if len(data) > MAX_UPLOAD_BYTES:
        raise DocumentIngestionError('Document exceeds 5 MB limit')
    suffix = PurePosixPath(filename.replace('\\', '/')).suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise DocumentIngestionError('Supported formats: TXT, MD, PDF, DOCX')
    if suffix in {'.txt', '.md'}:
        try:
            text = data.decode('utf-8-sig')
        except UnicodeDecodeError as exc:
            raise DocumentIngestionError('Text documents must use UTF-8 encoding') from exc
    elif suffix == '.pdf':
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise DocumentIngestionError('PDF extraction dependency is not installed; install pypdf') from exc
        try:
            reader = PdfReader(io.BytesIO(data), strict=True)
            if reader.is_encrypted:
                raise DocumentIngestionError('Encrypted PDFs are not supported')
            if len(reader.pages) > 100:
                raise DocumentIngestionError('PDF exceeds 100 page limit')
            text = '\n\n'.join(page.extract_text() or '' for page in reader.pages)
        except DocumentIngestionError:
            raise
        except Exception as exc:
            raise DocumentIngestionError('Unable to parse PDF; scanned PDFs require OCR and are not supported') from exc
    else:
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                xml = archive.read('word/document.xml')
            root = ElementTree.fromstring(xml)
            ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
            paragraphs = []
            for paragraph in root.findall('.//w:p', ns):
                paragraphs.append(''.join(node.text or '' for node in paragraph.findall('.//w:t', ns)))
            text = '\n\n'.join(paragraphs)
        except Exception as exc:
            raise DocumentIngestionError('Unable to parse DOCX document') from exc
    cleaned = _clean_text(text)
    if len(cleaned) < 80:
        raise DocumentIngestionError('Extracted text is too short (minimum 80 characters); scanned/image-only files need OCR')
    if len(cleaned) > 50000:
        raise DocumentIngestionError('Extracted text exceeds 50,000 characters; split the source document')
    return cleaned
