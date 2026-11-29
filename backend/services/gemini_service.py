from google import genai
import os
from dotenv import load_dotenv
import time

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def ask_gemini(prompt):
    max_attempts = 3

    for attempt in range(max_attempts):
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash",
                contents=prompt
            )

            return response.text

        except Exception as e:
            print("========== GEMINI ERROR ==========")
            print(e)
            print("=================================")

            error_message = str(e).upper()
            error_code = getattr(e, "code", None)

            # Retry only temporary server/rate-limit errors
            retryable = (
                error_code in [429, 500, 502, 503, 504]
                or any(
                    code in error_message
                    for code in [
                        "429",
                        "500",
                        "502",
                        "503",
                        "504",
                        "UNAVAILABLE",
                        "RESOURCE_EXHAUSTED"
                    ]
                )
            )

            if not retryable:
                raise RuntimeError(
                    "Gemini API failed. Please try again later."
                ) from e

            if attempt < max_attempts - 1:
                wait_time = 2 ** (attempt + 1)

                print(
                    f"Gemini temporarily unavailable. "
                    f"Retrying in {wait_time} seconds..."
                )

                time.sleep(wait_time)

            else:
                raise RuntimeError(
                    "Gemini is currently experiencing high demand. "
                    "Please try again in a few minutes."
                ) from e
