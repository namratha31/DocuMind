from pypdf import PdfReader

def load_pdf(path):
    reader = PdfReader(path)
    pages = []
    for i, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        pages.append({"page": i, "text": text})
    return pages

if __name__ == "__main__":
    pages = load_pdf("sample.pdf")
    print("Pages:", len(pages))
    print(pages[0]["text"][:500])