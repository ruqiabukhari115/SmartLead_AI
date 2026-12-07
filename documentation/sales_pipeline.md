# SmartLead AI — Sales Pipeline Management

## Overview

SmartLead AI provides a seven-stage sales pipeline to help agencies organize leads and track their progress through the sales process.

## Pipeline Stages

| Order | Stage | Description |
|---|---|---|
| 1 | New | Newly created leads |
| 2 | Qualified | Leads that have been evaluated |
| 3 | Contacted | Leads that have been contacted |
| 4 | Appointment Booked | Leads with a booked appointment |
| 5 | Proposal Sent | Leads that have received a proposal |
| 6 | Won | Successfully converted leads |
| 7 | Lost | Leads that did not convert |

## Pipeline Management

The pipeline service supports:

- Retrieving and updating lead stages.
- Validating requested stage changes.
- Maintaining lead ownership and activity history.
- Tracking progress across the sales pipeline.

## Lead Assignment Integration

SmartLead AI supports manual assignment and automatic round-robin distribution through its sales assignment services.

Lead ownership changes are recorded in the activity history.

## API Endpoints

- `PATCH /leads/{lead_id}/stage` — Update a lead's pipeline stage.
- `POST /leads/{lead_id}/assign` — Assign a lead to a sales representative.
- `POST /leads/auto-assigned` — Create a lead using automatic assignment.

## Database Integration

Pipeline information is stored in PostgreSQL using:

- `leads`
- `pipeline_stages`
- `sales_users`
- `assignment_counters`
- `activities`

## Business Value

The pipeline helps agencies organize sales opportunities, monitor lead progress, distribute responsibilities and maintain a history of sales activities.