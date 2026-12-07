# SmartLead AI - System Architecture

## Overview

SmartLead AI uses a layered architecture. The web dashboard communicates with a FastAPI backend, which coordinates business services, PostgreSQL data storage, and Groq AI integration.

## Architecture Diagram

```mermaid
flowchart TD
    U[User / Browser Dashboard] --> API[FastAPI REST API]

    API --> CRM[CRM and Lead Services]
    API --> AI[AI Qualification Service]
    API --> PIPE[Sales Pipeline Service]
    API --> ASSIGN[Lead Assignment Service]
    API --> FOLLOW[Follow-up and Approval Services]
    API --> APPT[Appointment Service]
    API --> WORK[Workflow Monitoring and Recovery]
    API --> ANALYTICS[Analytics Services]

    AI --> GROQ[Groq API - GPT-OSS 20B]

    CRM --> DB[(PostgreSQL Database)]
    AI --> DB
    PIPE --> DB
    ASSIGN --> DB
    FOLLOW --> DB
    APPT --> DB
    WORK --> DB
    ANALYTICS --> DB

    ANALYTICS --> API
    API --> U
```

## Main Components

| Component | Responsibility |
|---|---|
| Web Dashboard | Displays CRM and analytics information |
| FastAPI | Handles HTTP requests and API responses |
| CRM Services | Manages organizations, contacts, and leads |
| AI Qualification | Analyzes and scores leads using Groq AI |
| Pipeline Service | Manages sales pipeline stages |
| Assignment Service | Assigns leads to sales representatives |
| Follow-up Services | Creates and manages follow-up approvals |
| Appointment Service | Manages appointments |
| Workflow Services | Tracks and recovers workflow executions |
| Analytics Services | Calculates dashboard metrics and reports |
| PostgreSQL | Stores application data |

## External AI Integration

Groq API provides the AI model used for lead qualification and AI-assisted message generation.

## Data Storage

PostgreSQL stores CRM records, pipeline stages, assignments, activities, appointments, follow-up tasks, and workflow execution history.

## Current Scope

The architecture represents the current working prototype. External email and SMS delivery are not implemented.
