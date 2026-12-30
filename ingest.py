"""Read files in data/, split them into chunks and store their embeddings.

Run again whenever the files or the chunk settings change:  python ingest.py
"""
import chromadb
from docx import Document
from docx.oxml.ns import qn
from lxml import etree
from pptx import Presentation
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

import config


def docx_text(path):
    """All paragraphs in order, including table cells and equation text."""
    math = "{http://schemas.openxmlformats.org/officeDocument/2006/math}t"
    for paragraph in Document(path).element.body.iter(qn("w:p")):
        yield "".join(node.text or "" for node in paragraph.iter(qn("w:t"), math))


def smartart_text(slide):
    """SmartArt text is stored outside the slide's shapes, in a linked diagram part."""
    for rel in slide.part.rels.values():
        if rel.reltype.endswith("/diagramData"):
            for node in etree.fromstring(rel.target_part.blob).iter(qn("a:t")):
                yield node.text or ""


def table_text(table):
    return "\n".join(" | ".join(cell.text for cell in row.cells) for row in table.rows)


def shape_texts(shapes):
    """Text from slide shapes, including tables and grouped boxes."""
    for shape in shapes:
        if hasattr(shape, "shapes"):
            yield from shape_texts(shape.shapes)
        elif shape.has_text_frame:
            yield shape.text_frame.text
        elif shape.has_table:
            yield table_text(shape.table)


def read_pages(path):
    """Yield (location, text) pairs so answers can cite a page or slide."""
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        for number, page in enumerate(PdfReader(path).pages, 1):
            yield f"page {number}", page.extract_text() or ""
    elif suffix == ".pptx":
        for number, slide in enumerate(Presentation(path).slides, 1):
            texts = [*shape_texts(slide.shapes), *smartart_text(slide)]
            yield f"slide {number}", "\n".join(texts)
    elif suffix == ".docx":
        yield "document", "\n".join(docx_text(path))
    elif suffix in (".txt", ".md"):
        yield "text", path.read_text(encoding="utf-8", errors="ignore")


def chunk(text, size, overlap):
    words = text.split()
    for start in range(0, len(words), size - overlap):
        yield " ".join(words[start:start + size])
        if start + size >= len(words):
            break


def main():
    ids, docs, metas = [], [], []
    for path in sorted(config.DATA_DIR.rglob("*")):
        if not path.is_file():
            continue
        before = len(docs)
        name = path.relative_to(config.DATA_DIR).as_posix()
        for location, text in read_pages(path):
            for i, piece in enumerate(chunk(text, config.CHUNK_WORDS, config.CHUNK_OVERLAP)):
                ids.append(f"{name}|{location}|{i}")
                docs.append(piece)
                metas.append({"source": name, "location": location})
        print(f"{name}: {len(docs) - before} chunks")

    if not docs:
        raise SystemExit("No text found. Add PDF, PPTX, DOCX, TXT or MD files to data/.")

    model = SentenceTransformer(config.EMBED_MODEL)
    embeddings = model.encode(docs, normalize_embeddings=True, show_progress_bar=True)

    client = chromadb.PersistentClient(path=str(config.DB_DIR))
    if config.COLLECTION in [c.name for c in client.list_collections()]:
        client.delete_collection(config.COLLECTION)
    collection = client.create_collection(config.COLLECTION, metadata={"hnsw:space": "cosine"})

    for start in range(0, len(docs), 1000):
        end = start + 1000
        collection.add(
            ids=ids[start:end],
            documents=docs[start:end],
            metadatas=metas[start:end],
            embeddings=embeddings[start:end].tolist(),
        )
    print(f"Stored {len(docs)} chunks.")


if __name__ == "__main__":
    main()
