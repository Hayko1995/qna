from repository.rag_repository import RagRepository
import os


class RagService:
    def __init__(self, rag_repository: RagRepository):
        self.rag_repository = rag_repository

    async def build_rag(self, file_path: str = None):
        # If a specific path is provided, use it
        if file_path:
            files_to_index = [file_path]
        else:
            # Auto-discover files in knowlagebase
            base_dir = "knowlagebase"
            files_to_index = []
            if os.path.exists(base_dir):
                for f in os.listdir(base_dir):
                    if f.lower().endswith((".csv", ".pdf", ".docx", ".txt")):
                        files_to_index.append(os.path.join(base_dir, f))
            else:
                print(f"Directory {base_dir} not found.")

        print("Starting RAG build...")
        for file_path in files_to_index:
            if os.path.exists(file_path):
                await self.rag_repository.build_rag(file_path)
            else:
                print(f"File to index not found: {file_path}")
        print("RAG build completed.")

    async def search(self, query: str, limit: int = 2):
        return await self.rag_repository.search(query, limit)
