from services.embed_service import get_embed_generator
from langchain_chroma import Chroma
from constants.constanats import CHROMA_DB_COLLECTION_NAME, CHROMA_DB_FOLDER

def get_vector_db():
    embedings = get_embed_generator()
    vector_db = Chroma(collection_name=CHROMA_DB_COLLECTION_NAME, persist_directory=CHROMA_DB_FOLDER, embedding_function=embedings)
    return vector_db


