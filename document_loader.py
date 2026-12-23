from pypdf import PdfReader
import os

def load_pdf(file_path):
    documents = []
    if file_path.endswith(".pdf"):
        reader = PdfReader(file_path)
        for page_number,page in enumerate(reader.pages,start =1):
            documents.append({"page_number": page_number, "text": page.extract_text(), "file_path": file_path})
        return documents
def load_pdfs_from_directory(directory_path):
    pdf_documents = []
    for filename in os.listdir(directory_path):
        if filename.endswith(".pdf"):
            file_path  = os.path.join(directory_path, filename)
            pdf_documents.extend(load_pdf(file_path))
    return pdf_documents

