# transitops-hackathon_Kavita
# TransitOps - Smart Transport Operations Platform

Built for the Odoo Hackathon 2026.

## What this does

TransitOps helps a logistics team manage their vehicles, drivers and trips
from one place instead of spreadsheets. You can register vehicles and
drivers, create trips between them, and the system automatically checks
things like cargo weight limits, driver license validity, and vehicle/driver
availability before letting a trip go through.

Once a trip is dispatched, both the vehicle and driver are marked "On Trip"
automatically. When the trip is completed, they go back to "Available" -
no manual status updates needed.

## Tech stack

- Frontend: HTML, CSS, JavaScript (vanilla, no framework)
- Backend: Python (Flask)
- Database: Microsoft SQL Server
- Auth: simple email/password login and signup

## Features implemented

- Login / Signup
- Add and view vehicles
- Add and view drivers
- Create trips with validation:
  - cargo weight can't exceed vehicle's max load capacity
  - driver's license must not be expired
  - vehicle and driver must both be available
- Dispatch a trip (auto-updates vehicle + driver status to "On Trip")
- Complete a trip (auto-updates vehicle + driver status back to "Available")
- Dashboard with live KPIs (active vehicles, active trips, drivers available)
- Vehicle registry and driver directory tables

## What I'd add with more time

- Maintenance workflow
- Fuel and expense tracking
- Role-based access control (Fleet Manager / Driver / Safety Officer / Financial Analyst)
- Charts and analytics
- PDF export for reports

## How to run this locally

1. Install Python, Flask, and pyodbc
2. Set up the database using the schema in `schema.sql`
3. Run `python app.py`
4. Open `login.html` (via Live Server or similar)

## Notes

This was built solo in one 8-hour hackathon sprint, so a few things are
rough around the edges (basic styling, no automated tests) - the focus was
on getting the core trip validation and status logic working correctly end
to end.