from google import genai
from src.config import GEMINI_API_KEY, GEMINI_MODEL


class GeminiClient:
    def __init__(self):
        self.client = genai.Client(api_key=GEMINI_API_KEY)
        print(f"[Gemini] Modell betöltve: {GEMINI_MODEL}")

    def chat(self,
             user_input: str,
             short_term_context: str,
             long_term_context: str) -> str:
        prompt = self._build_prompt(
            user_input=user_input,
            short_term_context=short_term_context,
            long_term_context=long_term_context
        )
        try:
            response = self.client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt
            )
            return response.text.strip()

        except Exception as e:
            print(f"[Gemini] Hiba: {e}")
            return "Sajnálom, hiba történt a válasz generálása során."

    def _build_prompt(self,
                      user_input: str,
                      short_term_context: str,
                      long_term_context: str) -> str:
        parts = []
        parts.append("""Te egy segítőkész asszisztens vagy.
Felhasználod a korábbi beszélgetések kontextusát, hogy pontosabb válaszokat adj.
Ha a kontextusban releváns információ van, hivatkozz rá természetesen.
Ha nincs releváns kontextus, csak a jelenlegi kérdésre válaszolj.""")

        if long_term_context:
            parts.append(f"""
--- KORÁBBI BESZÉLGETÉSEKBŐL ---
{long_term_context}
--- VÉGE ---""")

        if short_term_context:
            parts.append(f"""
--- JELENLEGI BESZÉLGETÉS ---
{short_term_context}
--- VÉGE ---""")

        parts.append(f"\nFelhasználó: {user_input}\nAsszisztens:")
        return "\n".join(parts)