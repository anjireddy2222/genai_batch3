from config.llm_client import LlmClient
from prompts.resume_prompt import resume_prompt
import json
from config.logs import logger

class ResumeService:

    def ai_chat(self, req):
        prompt_with_data = f"{resume_prompt} \nCurrent profile data and user reply:\n{req}"
        logger.info("prompt: %s", prompt_with_data)
        llm_client = LlmClient.get_llm_client()
        llm_response = llm_client.invoke(input=prompt_with_data)
        llm_response = json.loads(llm_response.content)


        return llm_response

    