import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    PROJECT_NAME: str = "Agentic Workflow Builder"
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./workflows.db")
    UNBOUND_API_URL: str = "https://api.getunbound.ai/v1/chat/completions"
    UNBOUND_API_KEY: str = os.getenv(
        "UNBOUND_API_KEY", 
        "c87829d8a0dd941e60fa2a2e265728f039534d4061b36f6a572159678eab3bca8829550ada87bc4f496d150dc4d0420a"
    )
    AVAILABLE_MODELS: list = ["kimi-k2p5", "kimi-k2-instruct-0905"]

settings = Settings()
