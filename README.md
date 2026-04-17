# Price Sentinel 

A service for tracking product prices with notifications via Telegram.

## Technology Stack
- **Backend:** Python (FastAPI)
- **Task Scheduling:** Celery + Redis
- **Database:** PostgreSQL + SQLAlchemy (Async)
- **Containerization:** Docker + Docker Compose

## How to Run
1. Clone the repository.
2. Create a `.env` file based on `.env.example` and insert your bot token.
3. Run the project:
   ```bash
   docker-compose up --build