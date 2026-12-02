from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    OPENAI_API_KEY: str
    OPENAI_DEFAULT_MODEL: str
    ANTHROPIC_API_KEY: str
    ANTHROPIC_DEFAULT_MODEL: str
    DEFAULT_AI_PROVIDER: str

    class Config:
        env_file = ".env"


settings = Settings()




