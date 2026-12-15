from fastapi import FastAPI
from controller.auth import auth_router
from controller.resme_controller import resume_router
from config.llm_client import LlmClient
from config.logs import logger

app = FastAPI()

app.include_router(auth_router)
app.include_router(resume_router)

# logger = logging.getLogger("uvicorn.error")
# file_handler = logging.FileHandler("app.log")
# logger.addHandler(file_handler)


# llm_client = LlmClient()
# llm_client = llm_client.get_llm_client()

# llm_client = LlmClient.get_llm_client()

@app.get("/")
def index():
    # print(llm_client)
    
    logger.info("index api called")
    logger.warning("ttis is just warning data")
    logger.error("api failed")
    logger.critical("unable to start application")

    return { "status": "ok", "message": "AI Resume Server Running...." }

