import logging

logger = logging.getLogger("uvicorn.error")
file_handler = logging.FileHandler("logs/app.log")
logger.addHandler(file_handler)
