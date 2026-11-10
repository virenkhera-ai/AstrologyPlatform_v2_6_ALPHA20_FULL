import io
import zipfile
from app.domain.document_ingestion import extract_document_text, DocumentIngestionError

TEXT = ("This reference explains the classical principles of planetary dignity, "
        "house interpretation, nakshatra meanings, and the limits of interpretive claims. " * 3)

def test_utf8_text_import_is_normalized():
    result = extract_document_text('reference.txt', TEXT.encode('utf-8'))
    assert 'planetary dignity' in result
    assert '\r' not in result

def test_markdown_import_preserves_unicode():
    source = ('# वैदिक ज्योतिष\n\n' + TEXT).encode('utf-8')
    result = extract_document_text('notes.md', source)
    assert 'वैदिक ज्योतिष' in result

def test_docx_import_extracts_paragraph_text():
    xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
    <w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>
    <w:p><w:r><w:t>''' + TEXT + '''</w:t></w:r></w:p></w:body></w:document>'''
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w') as archive:
        archive.writestr('word/document.xml', xml)
    result = extract_document_text('source.docx', buffer.getvalue())
    assert 'planetary dignity' in result

def test_rejects_unsupported_format_and_oversize():
    try:
        extract_document_text('source.exe', b'x' * 100)
        assert False, 'expected unsupported format error'
    except DocumentIngestionError as exc:
        assert 'Supported formats' in str(exc)
    try:
        extract_document_text('source.txt', b'x' * (5 * 1024 * 1024 + 1))
        assert False, 'expected size error'
    except DocumentIngestionError as exc:
        assert '5 MB' in str(exc)

def test_rejects_short_or_non_utf8_text():
    for data in (b'too short', b'\xff\xfe\xfa'):
        try:
            extract_document_text('source.txt', data)
            assert False, 'expected validation error'
        except DocumentIngestionError:
            pass
