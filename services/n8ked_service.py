import aiohttp
import asyncio
from typing import Optional, Dict, Any

class N8kedService:
    def __init__(self, base_url: str, api_token: str):
        self.base_url = base_url.rstrip('/')
        self.api_token = api_token
        self.headers = {
            "Authorization": f"Bearer {self.api_token}",
            "Accept": "application/json",
            "Content-Type": "application/json"
        }

    async def process_image(self, image_base64: str, endpoint: str = "free") -> Dict[str, Any]:
        """
        Sends image to n8ked API for processing.
        endpoint: "free" or "paid" (maps to /deepnude/free or /deepnude)
        """
        url = f"{self.base_url}/deepnude"
        if endpoint == "free":
            url += "/free"
            payload = {
                "image": image_base64,
                "watermark_uuid": 0
            }
        else:
            payload = {
                "image": image_base64
            }

        async with aiohttp.ClientSession() as session:
            try:
                # Initial request
                async with session.post(url, json=payload, headers=self.headers, timeout=60) as response:
                    if response.status == 200:
                        initial_response = await response.json()
                        
                        if endpoint == "free":
                            return initial_response
                        else:
                            # Paid flow: Polling
                            # API returns "task_id" or "id"
                            task_id = initial_response.get("task_id") or initial_response.get("id")
                            
                            if not task_id:
                                print(f"DEBUG: Failed to get task ID. Response keys: {initial_response.keys()}")
                                raise Exception("No task ID returned from paid API")
                            
                            return await self._poll_result(session, task_id)

                    elif response.status == 429:
                        raise Exception("Rate limit exceeded. Please try again later.")
                    else:
                        error_text = await response.text()
                        raise Exception(f"API Error {response.status}: {error_text}")
            except asyncio.TimeoutError:
                raise Exception("Request timed out")
            except aiohttp.ClientError as e:
                raise Exception(f"Network error: {str(e)}")

    async def _poll_result(self, session: aiohttp.ClientSession, task_id: str) -> Dict[str, Any]:
        """
        Polls for the result of a paid API task.
        """
        url = f"{self.base_url}/deepnude/{task_id}"
        max_retries = 30  # 60 seconds total
        
        for _ in range(max_retries):
            await asyncio.sleep(2)
            async with session.get(url, headers=self.headers) as response:
                if response.status == 200:
                    data = await response.json()
                    status = data.get("status")
                    
                    if status == "completed":
                        output = data.get("output")
                        if output and output.startswith("data:image"):
                            # Strip prefix: data:image/webp;base64,
                            output = output.split(",", 1)[1]
                        return {"image": output}
                    elif status == "failed":
                        raise Exception(f"Task failed: {data.get('error')}")
                    # If "processing" or "queued", continue loop
                else:
                    raise Exception(f"Polling Error {response.status}")
        
        raise Exception("Processing timed out")

    async def check_status(self, task_id: str) -> Dict[str, Any]:
        """
        Checks status of a task (placeholder for future use).
        """
        url = f"{self.base_url}/deepnude/{task_id}"
        async with aiohttp.ClientSession() as session:
             async with session.get(url, headers=self.headers) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    raise Exception(f"API Error {response.status}")
