# SmartLead AI — AI Lead Qualification

## Purpose
Automatically analyze incoming leads using an AI model.

## Technology
- Python
- Groq API
- OpenAI GPT-OSS 20B
- FastAPI
- PostgreSQL
- Pydantic / Python validation

## Qualification Results
- Score: 0–100
- High: 70–100
- Medium: 40–69
- Low: 0–39

## Processing Flow
1. Retrieve lead information from PostgreSQL.
2. Send lead information to the AI model.
3. Receive structured JSON.
4. Validate the AI response in Python.
5. Determine the lead category.
6. Save the qualification score and summary.
7. Return the result through FastAPI.

## Database Updates
- qualification_score
- ai_summary

## API Endpoint
POST /leads/{lead_id}/qualify

## Important Limitation
AI-generated qualification scores are recommendations,
not guaranteed predictions of conversion or revenue.
Human review is still important.