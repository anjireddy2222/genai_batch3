from fastapi import UploadFile
from constants.constanats import RAG_FILES_ALLOWED_FILES, RAG_FILES_UPLOAD_FOLDER, CHROMA_DB_COLLECTION_NAME, CHROMA_DB_FOLDER
import os
import uuid
from langchain_community.document_loaders import TextLoader, PyPDFLoader, Docx2txtLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from services.embed_service import get_embed_generator
from langchain_chroma import Chroma

class FilesService:

    async def upload_file(self, file_data: UploadFile):

        file_ext = os.path.splitext(file_data.filename)[1].lower()
        print(file_ext)
        if file_ext not in RAG_FILES_ALLOWED_FILES:
            return "file not allowed"
        # else:
        #     return "file accepted"

        unique_file_name = f"{uuid.uuid4()}{file_ext}"
        complete_file_path = os.path.join(RAG_FILES_UPLOAD_FOLDER, unique_file_name)
        with open( complete_file_path, "wb" ) as f:
            f.write(await file_data.read())

        loader = ""
        if file_ext == ".txt":
            loader = TextLoader(complete_file_path)
        if file_ext == ".docx":
            loader = Docx2txtLoader(complete_file_path)
        if file_ext == ".pdf":
            loader = PyPDFLoader(complete_file_path)

        documents = loader.load()

        splitter = RecursiveCharacterTextSplitter(chunk_size=200, chunk_overlap=75)
        chunks = splitter.split_documents(documents)

        embed_generator = get_embed_generator()

        chroma_db = Chroma(  persist_directory=CHROMA_DB_FOLDER, collection_name=CHROMA_DB_COLLECTION_NAME, embedding_function=embed_generator)
        await chroma_db.aadd_documents(chunks)

        return chunks



