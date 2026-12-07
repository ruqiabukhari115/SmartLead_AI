# SmartLead AI — Lead Assignment & Ownership

## Feature Overview

SmartLead AI supports assigning incoming leads to active sales team members.

## Database Changes

- Created the `sales_users` table.
- Added the `assigned_to` foreign key to the `leads` table.
- Connected leads with their responsible sales representatives.

## Assignment Rules

1. A lead must exist before assignment.
2. The sales user must exist and be active.
3. Duplicate assignments to the current owner are rejected.
4. Successful assignments are recorded in the `activities` table.

## Python Implementation

The `assignment_service.py` module handles lead ownership and activity logging.

## API Endpoint

`POST /leads/{lead_id}/assign`

Example request:

```json
{
  "user_id": 1
}
```

## Business Value

This feature helps sales teams distribute responsibilities, identify lead owners, and maintain a history of ownership changes.

## Testing

Tested successful assignments, duplicate assignments, invalid users, and invalid leads.