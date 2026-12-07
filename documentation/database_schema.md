# SmartLead AI — Database Schema

## Database Overview

SmartLead AI uses PostgreSQL to store CRM data, sales pipeline information, appointments, follow-up tasks, and workflow execution history.

- Database name: `smartlead_ai`
- Database engine: PostgreSQL
- Python database driver: Psycopg
- Schema export: `database/schema.sql`

## Database Tables

The database contains 10 tables:

| Table | Purpose |
|---|---|
| `organizations` | Stores business organization information |
| `contacts` | Stores contacts associated with organizations |
| `leads` | Stores potential customers and sales opportunities |
| `pipeline_stages` | Defines the seven sales pipeline stages |
| `sales_users` | Stores sales team members |
| `assignment_counters` | Tracks automatic round-robin assignment |
| `activities` | Records lead interactions and activity history |
| `follow_up_tasks` | Stores scheduled follow-up tasks |
| `appointments` | Manages appointment information and status |
| `workflow_runs` | Tracks automation execution history |

## Main Relationships

- One organization can have multiple contacts.
- One organization can have multiple leads.
- One contact can have multiple leads.
- One pipeline stage can contain multiple leads.
- One sales user can be assigned multiple leads.
- One lead can have multiple activities.
- One lead can have multiple follow-up tasks.
- One lead can have multiple appointments.

## Data Integrity

The database uses primary keys, foreign keys, unique constraints, indexes, and other database constraints to maintain data integrity.

Python database operations use parameterized SQL queries.

## Database Setup

1. Create a PostgreSQL database named `smartlead_ai`.
2. Open pgAdmin Query Tool for that database.
3. Open `database/schema.sql`.
4. Execute the SQL script.
5. Configure the required database credentials in your local `.env` file.

The schema file contains database definitions, not the project's actual customer records.

## Security

Database credentials are loaded from environment variables using `python-dotenv`.

The `.env` file must never be committed to GitHub. Use `.env.example` as a configuration template.