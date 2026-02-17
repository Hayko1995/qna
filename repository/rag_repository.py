import pandas as pd
import json
import hashlib
from typing import List, Dict, Any
from core.database import Database
from openai import OpenAI
import os
from core.constants import OPENROUTER_API_KEY, EMBEDDING_MODEL
import pypdf
import numpy as np
import docx


class RagRepository:
    def __init__(self, db: Database):
        self.db = db
        self.client = OpenAI(
            api_key=OPENROUTER_API_KEY,
            base_url="https://openrouter.ai/api/v1",
        )

    async def insert_document(
        self,
        file_path: str,
        file_hash: str,
        content: str,
        embedding: List[float],
        metadata: Dict[str, Any],
    ):
        if not self.db.conn:
            await self.db.connect()

        async with self.db.conn.execute(
            "INSERT INTO rag_documents (file_path, file_hash, content, embedding, metadata) VALUES (?, ?, ?, ?, ?)",
            (
                file_path,
                file_hash,
                content,
                json.dumps(embedding),
                json.dumps(metadata),
            ),
        ) as cursor:
            await self.db.conn.commit()

    async def get_file_hash(self, file_path: str) -> str:
        if not self.db.conn:
            await self.db.connect()
        # Get hash from the first document of this file
        async with self.db.conn.execute(
            "SELECT file_hash FROM rag_documents WHERE file_path = ? LIMIT 1",
            (file_path,),
        ) as cursor:
            row = await cursor.fetchone()
            return row["file_hash"] if row else None

    async def delete_documents_by_file(self, file_path: str):
        if not self.db.conn:
            await self.db.connect()

        async with self.db.conn.execute(
            "DELETE FROM rag_documents WHERE file_path = ?", (file_path,)
        ) as cursor:
            await self.db.conn.commit()

    def calculate_md5(self, file_path: str) -> str:
        hash_md5 = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()

    def _read_pdf(self, file_path: str) -> List[str]:
        text_chunks = []
        try:
            reader = pypdf.PdfReader(file_path)
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    text_chunks.append(text)
        except Exception as e:
            print(f"Error reading PDF {file_path}: {e}")
        return text_chunks

    def _read_docx(self, file_path: str) -> List[str]:
        text_chunks = []
        try:
            doc = docx.Document(file_path)
            full_text = []
            for para in doc.paragraphs:
                if para.text.strip():
                    full_text.append(para.text)

            # Simple chunking: Join paragraphs, then split if too large (or just return as one for now if not massive)
            # For deeper structure, we could chunk by 1000 chars or similar.
            # Let's start with a simple page-like chunking: distinct sections or just the whole text if it fits context.
            # Given RAG context window, chunking is safer.

            joined_text = "\n".join(full_text)

            # Basic chunking by character count overlap (simulated)
            chunk_size = 2000
            overlap = 200

            if len(joined_text) <= chunk_size:
                text_chunks.append(joined_text)
            else:
                start = 0
                while start < len(joined_text):
                    end = start + chunk_size
                    chunk = joined_text[start:end]
                    text_chunks.append(chunk)
                    start += chunk_size - overlap

        except Exception as e:
            print(f"Error reading DOCX {file_path}: {e}")
        return text_chunks

    def _read_txt(self, file_path: str) -> List[str]:
        text_chunks = []
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                full_text = f.read()

            # Simple chunking logic similar to DOCX
            if full_text.strip():
                chunk_size = 2000
                overlap = 200

                if len(full_text) <= chunk_size:
                    text_chunks.append(full_text)
                else:
                    start = 0
                    while start < len(full_text):
                        end = start + chunk_size
                        chunk = full_text[start:end]
                        text_chunks.append(chunk)
                        start += chunk_size - overlap

        except Exception as e:
            print(f"Error reading TXT {file_path}: {e}")
        return text_chunks

    async def build_rag(self, file_path: str, force_update: bool = False):
        # 1. Calculate Hash
        current_hash = self.calculate_md5(file_path)
        stored_hash = await self.get_file_hash(file_path)

        if stored_hash == current_hash and not force_update:
            print(f"File {file_path} has not changed. Skipping RAG build.")
            return

        print(f"File {file_path} has changed (or new). Rebuilding RAG...")

        # 3. Clean up old documents for this file
        await self.delete_documents_by_file(file_path)

        data_to_insert = []

        # 2. Read File based on extension
        if file_path.lower().endswith(".csv"):
            df = pd.read_csv(file_path)
            for index, row in df.iterrows():
                content = row.get("body", "")
                if not content:
                    continue

                metadata = row.to_dict()
                if "body" in metadata:
                    del metadata["body"]

                data_to_insert.append({"content": content, "metadata": metadata})

        elif file_path.lower().endswith(".pdf"):
            chunks = self._read_pdf(file_path)
            for i, chunk in enumerate(chunks):
                # Simple page-based chunking
                data_to_insert.append({"content": chunk, "metadata": {"page": i + 1}})

        elif file_path.lower().endswith(".docx"):
            chunks = self._read_docx(file_path)
            for i, chunk in enumerate(chunks):
                data_to_insert.append(
                    {"content": chunk, "metadata": {"chunk_index": i}}
                )
        elif file_path.lower().endswith(".txt"):
            chunks = self._read_txt(file_path)
            for i, chunk in enumerate(chunks):
                data_to_insert.append(
                    {"content": chunk, "metadata": {"chunk_index": i}}
                )
        else:
            print(f"Unsupported file type: {file_path}")
            return

        # 4. Iterate and Generate Embeddings
        for i, item in enumerate(data_to_insert):
            content = item["content"]
            metadata = item["metadata"]

            # Generate Embedding
            try:
                response = self.client.embeddings.create(
                    model=EMBEDDING_MODEL,
                    input=content,
                )
                embedding = response.data[0].embedding

                # 5. Insert into DB (with file_path and file_hash)
                await self.insert_document(
                    file_path, current_hash, content, embedding, metadata
                )
                if i % 10 == 0:
                    print(f"Inserted document {i}")

            except Exception as e:
                print(f"Error processing document {i}: {e}")

        print(f"RAG build completed for {file_path}.")

    async def search(self, query: str, limit: int = 2) -> List[Dict[str, Any]]:
        # 1. Generate Query Embedding
        try:
            response = self.client.embeddings.create(
                model=EMBEDDING_MODEL,
                input=query,
            )
            query_embedding = response.data[0].embedding
        except Exception as e:
            print(f"Error generating embedding for query: {e}")
            return []

        # 2. Fetch all documents
        if not self.db.conn:
            await self.db.connect()

        results = []
        async with self.db.conn.execute(
            "SELECT content, embedding, metadata FROM rag_documents"
        ) as cursor:
            rows = await cursor.fetchall()

            if not rows:
                return []

            # Vectorize the calculation for performance
            # Query vector
            query_vec = np.array(query_embedding)

            docs = []
            doc_vectors = []

            for row in rows:
                content = row[0]
                embedding_str = row[1]
                metadata_str = row[2]

                embedding = json.loads(embedding_str)
                metadata = json.loads(metadata_str) if metadata_str else {}

                docs.append({"content": content, "metadata": metadata})
                doc_vectors.append(embedding)

            if not doc_vectors:
                return []

            # Stack vectors to (N, D) matrix
            doc_matrix = np.array(doc_vectors)

            # Calculate Cosine Similarity
            # dot product: (N, D) @ (D,) -> (N,)
            dot_products = doc_matrix @ query_vec

            # norms
            query_norm = np.linalg.norm(query_vec)
            doc_norms = np.linalg.norm(doc_matrix, axis=1)

            # similarity = dot / (norm_a * norm_b)
            # avoid division by zero
            doc_norms[doc_norms == 0] = 1e-10

            similarities = dot_products / (doc_norms * query_norm)

            # Get top K indices
            # argsort returns indices that would sort the array (ascending), checks limits
            top_k_indices = np.argsort(similarities)[::-1][:limit]

            for idx in top_k_indices:
                score = float(similarities[idx])
                doc = docs[idx]
                doc["score"] = score
                results.append(doc)

        return results
