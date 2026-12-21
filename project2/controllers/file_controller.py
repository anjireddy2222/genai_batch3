from fastapi import APIRouter
from fastapi import UploadFile, File
from services.file_service import FilesService

file_router = APIRouter(prefix="/api/files")

files_service = FilesService()


@file_router.post("/upload")
async def upload( file : UploadFile = File(...) ):
    
    file_service_response = await files_service.upload_file(file)

    return { "message": "upload completed", "status": "success", "file": file, "file_service_response": file_service_response }


@file_router.post("/delete")
def delete():

    return { "message": "file deleted", "status": "success" }

@file_router.get("/list")
def get_files_list():

    return { "message": "files list", "status": "success", "files": [] }


