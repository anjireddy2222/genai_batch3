from config.settings import settings
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic

class LlmClient:

    @staticmethod
    def get_llm_client():

        if settings.DEFAULT_AI_PROVIDER == "openai":
            llm_lcient = ChatOpenAI(model=settings.OPENAI_DEFAULT_MODEL, api_key=settings.OPENAI_API_KEY)
            return llm_lcient

        if settings.DEFAULT_AI_PROVIDER == "anthropic":
            llm_lcient = ChatAnthropic(model_name=settings.ANTHROPIC_DEFAULT_MODEL, api_key=settings.ANTHROPIC_API_KEY)
            return llm_lcient

