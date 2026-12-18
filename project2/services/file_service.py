from fastapi import UploadFile
from constants.constanats import RAG_FILES_ALLOWED_FILES, RAG_FILES_UPLOAD_FOLDER
import os



class FilesService:

    def upload_file(self, file_data: UploadFile):

        file_ext = os.path.splitext(file_data.filename)[1].lower()
        print(file_ext)
        if file_ext not in RAG_FILES_ALLOWED_FILES:
            return "file not allowed"
        # else:
        #     return "file accepted"
        
        return "service response"
