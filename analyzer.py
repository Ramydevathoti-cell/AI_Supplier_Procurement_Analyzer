import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai


# ============================================================
# 1. PROJECT DIRECTORY
# ============================================================

BASE_DIR = Path(__file__).resolve().parent


# ============================================================
# 2. LOAD .ENV FILE
# ============================================================

ENV_FILE = BASE_DIR / ".env"

load_dotenv(dotenv_path=ENV_FILE)


# ============================================================
# 3. GET GEMINI API KEY
# ============================================================

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError(
        f"""
GEMINI_API_KEY was not found.

Please check this file:
{ENV_FILE}

Your .env file should contain:

GEMINI_API_KEY=YOUR_API_KEY
"""
    )


print("Gemini API key loaded successfully.")


# ============================================================
# 4. CREATE GEMINI CLIENT
# ============================================================

client = genai.Client(
    api_key=api_key
)


# ============================================================
# 5. SUPPLIER ANALYSIS FUNCTION
# ============================================================

def analyze_supplier(requirement_text, supplier_text):

    prompt = f"""
You are an AI Supplier Procurement Analyzer.

Your job is to compare a purchasing requirement
against a supplier's offer.

========================
PURCHASING REQUIREMENT
========================

{requirement_text}


========================
SUPPLIER OFFER
========================

{supplier_text}


========================
ANALYSIS REQUIRED
========================

Provide the result using the following structure:

REQUIREMENT:
- List every important requirement.

SUPPLIER OFFER:
- List every specification mentioned by the supplier.

MATCHES:
- List requirements that are satisfied.

MISMATCHES:
- List requirements that are not satisfied.

MISSING INFORMATION:
- List information that the supplier did not provide.

RISKS:
- Mention important procurement risks.

FINAL ANALYSIS:
- Clearly explain whether the supplier offer satisfies
  the purchasing requirement.
- Do not invent information.
- If information is missing, explicitly say "Not provided".
"""


    # ========================================================
    # 6. CALL GEMINI
    # ========================================================

    try:

        print("Sending request to Gemini...")

        response = client.interactions.create(
            model="gemini-3.6-flash",
            input=prompt
        )

        # ----------------------------------------------------
        # Get Gemini output
        # ----------------------------------------------------

        if response is None:
            raise Exception(
                "Gemini returned an empty response."
            )

        result = response.output_text

        if not result:
            raise Exception(
                "Gemini returned empty output."
            )

        print("Gemini analysis completed successfully.")

        return result


    # ========================================================
    # 7. ERROR HANDLING
    # ========================================================

    except Exception as e:

        error_message = str(e)

        print("\nGemini Error:")
        print(error_message)


        # ----------------------------------------------------
        # 429 = Rate limit / quota
        # ----------------------------------------------------

        if (
            "429" in error_message
            or "Too Many Requests" in error_message
            or "RESOURCE_EXHAUSTED" in error_message
        ):

            raise Exception(
                """
Gemini API returned 429 Too Many Requests.

This usually means the API quota or rate limit
has been reached.

Please check your Gemini API quota/project in
Google AI Studio and try again later.
"""
            )


        # ----------------------------------------------------
        # 404 = Model/API issue
        # ----------------------------------------------------

        if "404" in error_message or "NOT_FOUND" in error_message:

            raise Exception(
                f"""
Gemini model/API returned 404 NOT_FOUND.

Current model configured:
gemini-3.6-flash

Original error:
{error_message}
"""
            )


        # ----------------------------------------------------
        # Other errors
        # ----------------------------------------------------

        raise Exception(
            f"Gemini analysis failed: {error_message}"
        )


# ============================================================
# 8. DIRECT TEST
# ============================================================

if __name__ == "__main__":

    print("\n")
    print("=" * 60)
    print("        GEMINI SUPPLIER ANALYZER TEST")
    print("=" * 60)


    requirement = """
Need 100 laptops.

Required specifications:
- Quantity: 100
- RAM: 16GB
- Storage: 512GB SSD
- Delivery: within 30 days
"""


    supplier_offer = """
Supplier offers:

- Quantity: 100 laptops
- RAM: 16GB
- Storage: 512GB SSD
- Delivery: 25 days
"""


    try:

        result = analyze_supplier(
            requirement,
            supplier_offer
        )


        print("\n")
        print("=" * 60)
        print("              SUPPLIER ANALYSIS")
        print("=" * 60)

        print(result)

        print("=" * 60)


    except Exception as e:

        print("\n")
        print("=" * 60)
        print("                    ERROR")
        print("=" * 60)

        print(e)

        print("=" * 60)
