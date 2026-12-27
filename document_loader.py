from pathlib import Path

from pypdf import PdfReader


def load_pdf(file_path):
    path = Path(file_path)
    if path.suffix.lower() != ".pdf":
        raise ValueError(f"Not a PDF file: {path}")

    documents = []
    reader = PdfReader(path)
    for page_number, page in enumerate(reader.pages, start=1):
        documents.append({
            "page_number": page_number,
            "text": page.extract_text() or "",
            "file_path": str(path),
        })
    return documents


def load_pdfs_from_directory(directory_path):
    directory = Path(directory_path)
    if not directory.exists():
        raise FileNotFoundError(f"PDF directory does not exist: {directory}")
    if not directory.is_dir():
        raise NotADirectoryError(f"Not a directory: {directory}")

    pdf_documents = []
    for path in sorted(directory.iterdir()):
        if path.is_file() and path.suffix.lower() == ".pdf":
            pdf_documents.extend(load_pdf(path))

    return pdf_documents

