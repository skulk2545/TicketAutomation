import httpx
import json
from app.core.config import settings

class AIService:
    @staticmethod
    async def analyze_ticket(title: str, description: str) -> dict:
        """
        Calls OpenRouter Gemini 2.5 Flash to predict category, priority, sentiment, and structural summary.
        If OpenRouter API key is missing, defaults to structured dummy predictions.
        """
        if not settings.OPENROUTER_API_KEY:
            # Safe Fallback logic
            return {
                "category": "Software",
                "priority": "Medium",
                "sentiment": "Neutral",
                "confidence": 0.85,
                "root_cause": "Configuration parameter mismatch or standard software error.",
                "suggested_resolution": "Verify latest application patch levels and clear client cache."
            }

        prompt = f"""
        Analyze this IT Support ticket and respond with a structured JSON object containing:
        - category (choose from: Network, Hardware, Software, Database, Security, HR, Finance, Cloud, Infrastructure)
        - priority (choose from: Low, Medium, High, Critical)
        - sentiment (choose from: Pleased, Neutral, Frustrated, Angry)
        - confidence (float between 0.0 and 1.0)
        - root_cause (short description of likely root cause)
        - suggested_resolution (short troubleshooting step summary)

        Ticket Title: {title}
        Ticket Description: {description}
        """

        headers = {
            "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": settings.OPENROUTER_MODEL,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": "You are a professional enterprise IT support AI analyst. Respond ONLY with valid JSON structure matching requirements."},
                {"role": "user", "content": prompt}
            ]
        }

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload)
                if response.status_code == 200:
                    data = response.json()
                    content = data["choices"][0]["message"]["content"]
                    return json.loads(content)
        except Exception:
            pass
        
        # Fallback in case of failure
        return {
            "category": "Software",
            "priority": "Low",
            "sentiment": "Neutral",
            "confidence": 0.50,
            "root_cause": "System connection failure during AI analysis.",
            "suggested_resolution": "Assign to human engineer for manual review."
        }

    @staticmethod
    async def chat_troubleshoot(user_message: str, history: list) -> str:
        """
        Chat assistant for troubleshooting common IT queries.
        """
        if not settings.OPENROUTER_API_KEY:
            return "Mock Assistant Response: I suggest resetting your password or checking your local network connection. Please enter an OpenRouter key in configuration to enable intelligent troubleshooting."
        
        messages = [{"role": "system", "content": "You are an intelligent IT virtual agent. Help users solve VPN, network, password, and computer problems. Keep answers concise."}]
        for msg in history:
            messages.append(msg)
        messages.append({"role": "user", "content": user_message})

        headers = {
            "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": settings.OPENROUTER_MODEL,
            "messages": messages
        }

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload)
                if response.status_code == 200:
                    data = response.json()
                    return data["choices"][0]["message"]["content"]
        except Exception as e:
            return f"Error connecting to virtual assistant: {str(e)}"
        
        return "Assistant unavailable."
