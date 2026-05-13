from google import genai
from dotenv import load_dotenv
import os

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# List available models
print("Elérhető modellek:")
print("-" * 40)
for model in client.models.list():
    print(model.name)
print("-" * 40)

# Series of tests - whatever works, we move on
models_to_try = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-2.0-flash-lite",
    "gemini-2.0-flash-001",
]

for model_name in models_to_try:
    try:
        print(f"\nPróbálom: {model_name}")
        response = client.models.generate_content(
            model=model_name,
            contents="Mondj egy rövid köszönést magyarul!"
        )
        print(f"✓ Működik: {model_name}")
        print(f"Válasz: {response.text}")
        break
    except Exception as e:
        print(f"✗ Nem működik: {model_name} → {e}")