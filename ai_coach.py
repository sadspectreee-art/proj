import os

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

try:
    from google import genai
except ImportError:
    genai = None

if load_dotenv is not None:
    load_dotenv()


class AICoach:
    def __init__(self, model_name: str = "gemini-3.5-flash"):
        self.model_name = model_name
        self.api_key = (os.getenv("GEMINI_API_KEY") or "").strip()
        self.client = None

        if genai is not None and self.api_key:
            try:
                self.client = genai.Client(api_key=self.api_key)
            except Exception as exc:
                print(f"Не удалось инициализировать клиента Gemini: {exc}")
                self.client = None

    def ask(self, question: str) -> str:
        clean_question = question.strip()
        if not clean_question:
            return "Вопрос не должен быть пустым."

        if self.client is None:
            return self._fallback_answer(clean_question)

        prompt = (
            "Ты дружелюбный фитнес-тренер. Отвечай кратко, по делу и с заботой о безопасности "
            "на русском языке. Уточняй, что при боли или противопоказаниях лучше посоветоваться "
            f"с врачом.\n\nВопрос клиента: {clean_question}"
        )

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
            )
            if response and response.text:
                return response.text.strip()
            return self._fallback_answer(clean_question)
        except Exception as exc:
            return (
                f"Не удалось получить ответ от нейросети ({exc}).\n"
                f"Запасной совет: {self._fallback_answer(clean_question)}"
            )

    def _fallback_answer(self, question: str) -> str:
        lowered = question.lower()
        if "отжимани" in lowered and ("50" in lowered or "вес" in lowered):
            return (
                "При весе около 50 кг отжимания идут с весом тела и зависят от уровня подготовки. "
                "Начните с 2–3 подходов по 6–10 повторений (или отжиманий с колен), отдыхайте "
                "1–2 минуты между подходами и держите корпус ровным."
            )
        return (
            "Начинайте тренировку с 5–7 минут разминки, держите ровное дыхание и повышайте "
            "нагрузку постепенно. При боли или головокружении упражнение лучше прекратить."
        )
