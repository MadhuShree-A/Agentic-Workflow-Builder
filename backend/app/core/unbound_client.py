import httpx
from typing import Optional
from .config import settings

class UnboundClient:
    def __init__(self):
        self.api_url = settings.UNBOUND_API_URL
        self.api_key = settings.UNBOUND_API_KEY
        self.timeout = 120.0

    async def chat_completion(
        self, 
        model: str, 
        prompt: str, 
        max_tokens: int = 2048
    ) -> dict:
        """Call Unbound API for chat completion."""
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        payload = {
            "model": model,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "max_tokens": max_tokens
        }
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                self.api_url,
                headers=headers,
                json=payload
            )
            
            if response.status_code != 200:
                raise Exception(f"API Error: {response.status_code} - {response.text}")
            
            data = response.json()
            return {
                "content": data["choices"][0]["message"]["content"],
                "model": model,
                "usage": data.get("usage", {})
            }

unbound_client = UnboundClient()
