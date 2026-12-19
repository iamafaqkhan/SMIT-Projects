
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url=os.getenv("GEMINI_BASE_URL")
)

MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

print("Gemini Base URL:", client.base_url)
print("Gemini Model:", MODEL)
print("API Key Loaded:", bool(os.getenv("GEMINI_API_KEY")))