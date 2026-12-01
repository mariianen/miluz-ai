import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai

load_dotenv(Path(__file__).with_name(".env"))

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

print("MODELOS DISPONÍVEIS")
print("=" * 45)

for modelo in client.models.list():
    if "generateContent" in (modelo.supported_actions or []):
        print(modelo.name)
