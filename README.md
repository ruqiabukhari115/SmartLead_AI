# SmartLead AI — AI-Powered CRM & Lead Management Automation

SmartLead AI is an AI-powered CRM and lead management automation prototype designed for agencies and sales teams. It combines lead management, AI-based qualification, sales pipeline tracking, automated assignment, follow-up management, appointment handling, workflow monitoring and analytics in one application.

The project uses Python, FastAPI, PostgreSQL, Groq AI and a lightweight web dashboard.

## Key Features

### 1. CRM and Lead Management

- Create and manage business leads.
- Organize organizations and contacts.
- Prevent duplicate lead creation through existing-record checks.
- Maintain lead activity history.

### 2. AI Lead Qualification

- Analyze incoming leads using Groq AI.
- Generate qualification scores from 0–100.
- Categorize leads as High, Medium, or Low.
- Save AI-generated summaries and qualification results.
- Retry selected temporary AI API failures with a maximum of three attempts.

AI-generated scores are recommendations not guaranteed predictions of sales conversion.

### 3. Sales Pipeline Management

Seven pipeline stages:

- New
- Qualified
- Contacted
- Appointment Booked
- Proposal Sent
- Won
- Lost

### 4. Sales Team Assignment

- Assign leads to sales representatives.
- Support automatic round-robin lead distribution.
- Validate active sales users.
- Record ownership changes in activity history.

### 5. Follow-up Management

- Create scheduled follow-up tasks.
- Generate AI-assisted message drafts.
- Review and approve or reject follow-up drafts.

Note: Approval does not mean that an email or SMS has actually been delivered. External message delivery is not currently implemented.

### 6. Appointment Management

- Create and list appointments.
- Update appointment status.
- Reschedule appointments.

### 7. Workflow Monitoring and Recovery

- Track workflow execution history.
- Monitor successful and failed executions.
- View workflow statistics.
- Recover eligible interrupted workflows.
- Prevent duplicate concurrent AI qualification workflows for the same lead.

### 8. Analytics Dashboard

A browser-based dashboard provides:

- Lead overview and KPI metrics.
- Pipeline distribution.
- AI qualification reports.
- Sales assignment reports.
- Follow-up task reports.
- Appointment reports.
- Workflow execution statistics.

## Technology Stack

| Technology            | Purpose                                      |
| --------------------- | -------------------------------------------- |
| Python                | Backend application and business logic       |
| FastAPI               | REST API                                     |
| PostgreSQL            | Relational database                          |
| Psycopg               | PostgreSQL connectivity                      |
| Groq API              | AI lead qualification and message assistance |
| OpenAI GPT-OSS 20B    | AI model used for qualification              |
| HTML, CSS, JavaScript | Web dashboard                                |
| Pydantic              | Request validation                           |
| Git                   | Version control                              |

## System Architecture

```text
User / Dashboard
       |
       v
   FastAPI API
       |
       v
 Business Logic Services
       |
       +----------> Groq AI API
       |
       v
   PostgreSQL
       |
       v
 Analytics Services
       |
       v
  Web Dashboard
```

## Project Structure

```text
SmartLead_AI/
│
├── database/
│   └── schema.sql
│
├── documentation/
│   ├── ai_lead_qualification.md
│   ├── database_schema.md
│   ├── lead_assignment.md
│   └── sales_pipeline.md
│
├── frontend/
│   └── index.html
│
├── python/
│   ├── api.py
│   ├── db.py
│   ├── ai_qualification.py
│   ├── analytics_service.py
│   ├── lead_service.py
│   ├── pipeline_service.py
│   ├── assignment_service.py
│   ├── distribution_service.py
│   ├── followup_service.py
│   ├── appointment_service.py
│   ├── approval_service.py
│   ├── workflow_service.py
│   ├── workflow_monitoring.py
│   ├── workflow_recovery.py
│   └── ...
│
├── tests/
│   ├── test_ai_retry.py
│   └── test_analytics_service.py
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

Additional service and test modules are located inside the `python/` directory.

## Installation and Setup

### Prerequisites

- Python
- PostgreSQL
- Git
- A Groq API key

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd SmartLead_AI
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Create the PostgreSQL database

Create a PostgreSQL database named:

```text
smartlead_ai
```

Execute the SQL script in `database/schema.sql` using pgAdmin Query Tool or another PostgreSQL client.

### 5. Configure environment variables

Create a local `.env` file using `.env.example` as a template.

Provide your own PostgreSQL connection settings and Groq API key.

Never commit `.env` or expose API credentials.

### 6. Start the application

From the project root:

```powershell
python -m uvicorn api:app --app-dir python --reload
```

### 7. Open the application

API documentation:

[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

Web dashboard:

[http://127.0.0.1:8000/dashboard/](http://127.0.0.1:8000/dashboard/)

Health check:

[http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

## Testing

The project includes standalone test modules for CRM services, lead qualification, appointments, assignments, follow-ups, workflow reliability, recovery, and analytics.

Examples:

```powershell
python -m tests.test_ai_retry
```

```powershell
python -m tests.test_analytics_service
```

Additional service tests are available in the `python/` directory.

Run the relevant tests after configuring the PostgreSQL database and application environment.

## Current Project Scope and Limitations

SmartLead AI is a working CRM and marketing automation prototype inspired by platforms such as GoHighLevel.

It currently focuses on CRM operations, AI lead qualification, pipeline management, assignments, follow-ups, appointments, workflow reliability and analytics.

It is not a complete GoHighLevel replacement. Features such as actual email/SMS delivery, a visual workflow builder, landing page and website builders, unified conversations inbox, campaign management and SaaS white-label management are outside the current implementation.

## Project Goal

The goal is to demonstrate practical AI integration, backend development, database design, business process automation, API development, workflow reliability and analytics through a unified CRM application.

**Status:** Working prototype with API and web dashboard.
