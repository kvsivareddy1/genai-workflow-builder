import os
import fitz
from typing import List, Tuple
import hashlib

class KnowledgeBaseService:
    def __init__(self):
        self.documents = {}
    
    def extract_text_from_pdf(self, file_path: str) -> str:
        try:
            doc = fitz.open(file_path)
            text = ""
            for page in doc:
                text += page.get_text()
            doc.close()
            return text
        except Exception as e:
            raise Exception(f"Error extracting text from PDF: {str(e)}")
    
    def chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), chunk_size - overlap):
            chunk = " ".join(words[i:i + chunk_size])
            if chunk:
                chunks.append(chunk)
        
        return chunks
    
    def process_document(self, file_path: str, filename: str) -> Tuple[str, int]:
        try:
            text = self.extract_text_from_pdf(file_path)
            chunks = self.chunk_text(text)
            doc_id = hashlib.md5(filename.encode()).hexdigest()
            
            self.documents[doc_id] = {
                "filename": filename,
                "chunks": chunks,
                "full_text": text
            }
            
            return doc_id, len(chunks)
        except Exception as e:
            raise Exception(f"Error processing document: {str(e)}")
    
    def query(self, query_text: str, top_k: int = 3, doc_id: str = None) -> List[str]:
        try:
            all_chunks = []
            
            if doc_id and doc_id in self.documents:
                all_chunks = self.documents[doc_id]["chunks"]
            else:
                for doc in self.documents.values():
                    all_chunks.extend(doc["chunks"])
            
            if not all_chunks:
                return []
            
            query_words = set(query_text.lower().split())
            scored_chunks = []
            
            for chunk in all_chunks:
                chunk_words = set(chunk.lower().split())
                overlap = len(query_words.intersection(chunk_words))
                if overlap > 0:
                    scored_chunks.append((chunk, overlap))
            
            scored_chunks.sort(key=lambda x: x[1], reverse=True)
            return [chunk for chunk, score in scored_chunks[:top_k]]
        except Exception as e:
            return []
    
    def list_documents(self) -> List[dict]:
        return [
            {"doc_id": doc_id, "filename": doc["filename"]}
            for doc_id, doc in self.documents.items()
        ]
    
    def delete_document(self, doc_id: str):
        if doc_id in self.documents:
            del self.documents[doc_id]