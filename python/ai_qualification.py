import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from groq import (
    Groq,
    APIConnectionError,
    RateLimitError,
    InternalServerError
)


# Load environment variables from the project root.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

# Configure Groq.
client = Groq(
    api_key=os.getenv("GROQ_API_KEY"),
    max_retries=0
)

MODEL_NAME = "openai/gpt-oss-20b"

MAX_ATTEMPTS = 3


def request_ai_with_retry(messages):
    """
    Send an AI request with controlled retries.

    Only temporary API errors are retried.
    """

    for attempt in range(1, MAX_ATTEMPTS + 1):

        try:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=messages,
                temperature=0.2,
                max_completion_tokens=500
            )

            return response

        except (
            APIConnectionError,
            RateLimitError,
            InternalServerError
        ):

            if attempt == MAX_ATTEMPTS:
                raise

            wait_time = 2 ** attempt

            print(
                f"Temporary AI API error. "
                f"Retrying attempt {attempt + 1} "
                f"after {wait_time} seconds..."
            )

            time.sleep(wait_time)


def qualify_lead(lead):
    """
    Analyze a lead using AI and return validated
    qualification results.
    """

    prompt = f"""
    You are an experienced sales qualification specialist
    working for a digital marketing agency.

    Analyze the following incoming lead.

    Organization: {lead.organization_name}
    Industry: {lead.industry or "Not provided"}
    Customer: {lead.first_name} {lead.last_name}
    Service Interest: {lead.service_interest}
    Budget Minimum: {lead.budget_min}
    Budget Maximum: {lead.budget_max}
    Currency: {lead.currency}
    Urgency: {lead.urgency}
    Lead Source: {lead.lead_source}

    Evaluate the lead using:
    1. Clarity of the business requirement.
    2. Budget information and suitability.
    3. Urgency and readiness to proceed.
    4. Potential business opportunity.

    Return ONLY a valid JSON object with these keys:

    {{
        "score": 75,
        "summary": "Brief explanation of the lead.",
        "reasoning": "Why this score was assigned.",
        "recommended_action": "What the sales team should do next."
    }}

    Rules:
    - Score must be an integer from 0 to 100.
    - Do not invent information that was not provided.
    - Missing information should reduce confidence,
      not automatically make the lead low quality.
    - Keep the summary and recommendations concise.
    """

    response = request_ai_with_retry(
    messages=[
        {
            "role": "system",
            "content": (
                "You are a professional CRM lead "
                "qualification assistant. "
                "Return valid JSON only."
            )
        },
        {
            "role": "user",
            "content": prompt
        }
    ]
)

    response_text = response.choices[0].message.content

    if not response_text:
        raise ValueError("The AI returned an empty response.")

    try:
        result = json.loads(response_text)
    except json.JSONDecodeError as error:
        raise ValueError(
            "The AI returned invalid JSON."
        ) from error

    # Validate the AI response in Python.
    score = result.get("score")

    if isinstance(score, bool) or not isinstance(score, int):
        raise ValueError("AI qualification score must be an integer.")

    if not 0 <= score <= 100:
        raise ValueError("AI qualification score must be between 0 and 100.")

    required_fields = [
        "summary",
        "reasoning",
        "recommended_action"
    ]

    for field in required_fields:
        if not isinstance(result.get(field), str) or not result[field].strip():
            raise ValueError(
                f"AI response is missing a valid {field}."
            )

    # Python determines the category from the score.
    if score >= 70:
        category = "High"
    elif score >= 40:
        category = "Medium"
    else:
        category = "Low"

    return {
        "qualification_score": score,
        "category": category,
        "ai_summary": result["summary"].strip(),
        "reasoning": result["reasoning"].strip(),
        "recommended_action": result["recommended_action"].strip()
    }
