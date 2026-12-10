import re
from langchain_core.documents import Document

VERSE_END = re.compile(r"\(\d+\.\d+\)")

def split_text(text):
    chunks = []
    start = 0
    for match in VERSE_END.finditer(text):
        verse = text[start:match.end()].strip()
        if len(verse) > 30:  
            chunks.append(Document(page_content=verse))
        start = match.end()
    return chunks