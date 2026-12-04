
# TheBench

A relationship analytics web application developed for a
Data Center Scale Computing course.

## Project Overview

TheBench is a web service that allows users to enter
information about their friendships and receive an
analytical overview of their social network. Users rate
their friendships across five relational pillars:

- Emotional support
- Trust
- Reliability
- Reciprocity
- Quality time

The application calculates individual friendship scores,
aggregate network statistics, the highest-rated friends
for each pillar, and potential areas for growth.

The primary goal of this project is to explore datacenter
software components, their interactions, asynchronous
processing, and software engineering principles through
the development of a functional service.

## Datacenter Software Components

This project implements six datacenter software components:

| Component | Implementation |
|---|---|
| Message marshalling / encoding | JSON |
| RPC / API interfaces | Flask REST API |
| Message queues | RabbitMQ |
| Databases | PostgreSQL |
| Key-value stores | Redis |
| Virtual machines / containers | Google Cloud Shell and Docker |

## System Architecture
<img width="1002" height="906" alt="Screenshot 2026-12-04 125251" src="https://github.com/user-attachments/assets/6430d4df-2ab8-4809-bbdb-d133e441d53e" />

The application was developed and tested using Google
Cloud Shell. PostgreSQL, RabbitMQ, and Redis run in
separate Docker containers, while Flask and the analytics
worker run as independent Python processes.

The components interact as follows:

1. The user interacts with the frontend, implemented
   using HTML and JavaScript.
2. The frontend communicates with Flask through HTTP
   requests containing JSON.
3. Flask validates and stores friendship data in
   PostgreSQL.
4. The Observer pattern triggers the publication of
   an analytics job to RabbitMQ.
5. The analytics worker consumes the job, retrieves
   friendship data from PostgreSQL, and recalculates
   network statistics.
6. The worker stores the analytics results in PostgreSQL
   and invalidates the Redis cache.
7. The frontend periodically requests updated analytics
   through the Flask REST API.
8. Flask retrieves cached results from Redis when
   available, otherwise querying PostgreSQL.

PostgreSQL serves as the persistent source of truth.
Redis improves retrieval performance without being
required for the application to function.

## Software Engineering

The application was developed using object-oriented
design and test-driven development (TDD).

The red-green-refactor workflow was used throughout
development. Software components were tested individually
before being integrated into the larger system.

Design patterns and principles implemented include:

- Repository Pattern: abstracts data storage and allows
  interchangeable in-memory and PostgreSQL repositories.
- Observer Pattern: triggers analytics jobs whenever
  friendship data is modified.
- Dependency Injection: allows components to be tested
  independently using mock dependencies.
- Factory Pattern: creates and configures Flask
  application instances.
- Cache-Aside Pattern: retrieves cached analytics when
  available and falls back to PostgreSQL.
- Separation of Concerns: separates application logic,
  data storage, messaging, analytics, and presentation.

## Repository Structure

```text
TheBench/
├── app/
│   ├── caching/
│   ├── messaging/
│   ├── models/
│   ├── observers/
│   ├── repositories/
│   ├── routes/
│   ├── services/
│   ├── static/
│   ├── templates/
│   └── __init__.py
├── infrastructure/
│   ├── database/
│   │   └── schema.sql
│   └── docker-compose.yml
├── tests/
├── worker/
│   ├── analytics.py
│   ├── consumer.py
│   └── main.py
├── .env.example
├── .gitignore
├── pytest.ini
├── requirements.txt
└── README.md
```

## Installation and Setup

### Prerequisites

- Python 3.12 (tested version)
- pip
- Git
- Docker
- Docker Compose

The application was developed in Google Cloud Shell,
which provides the required development environment.

### 1. Clone the Repository

```bash
git clone https://github.com/ChloeCircenis/TheBench.git
cd TheBench
```

### 2. Install Python Dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a local environment configuration file:

```bash
cp .env.example .env
```

Update `.env` with the following configuration,
replacing the example passwords with your own:

```env
POSTGRES_DB=thebench
POSTGRES_USER=thebench_user
POSTGRES_PASSWORD=your_database_password
POSTGRES_HOST=localhost
POSTGRES_PORT=5432

STORAGE_BACKEND=postgres

RABBITMQ_HOST=localhost
RABBITMQ_PORT=5672
RABBITMQ_USER=thebench_user
RABBITMQ_PASSWORD=your_rabbitmq_password

MESSAGING_ENABLED=true

REDIS_HOST=localhost
REDIS_PORT=6379
CACHE_ENABLED=true
```

The `.env` file is excluded from version control to
prevent credentials from being uploaded to GitHub.

### 4. Start the Docker Containers

From the repository root, run:

```bash
docker compose --env-file .env \
  -f infrastructure/docker-compose.yml up -d
```

Verify that all three containers are running:

```bash
docker ps
```

The following containers should be running:

- thebench-postgres
- thebench-rabbitmq
- thebench-redis

Wait until the containers are healthy before proceeding.

### 5. Initialize the Application Database

PostgreSQL automatically initializes the database schema
when a new persistent volume is created.

The schema can also be applied manually:

```bash
docker exec -i thebench-postgres \
  psql -U thebench_user -d thebench \
  -v ON_ERROR_STOP=1 \
  < infrastructure/database/schema.sql
```

### 6. Start the Analytics Worker

Open a terminal in the repository root and run:

```bash
python -m worker.main
```

The worker will continuously listen for analytics jobs
published to RabbitMQ.

Leave this terminal running.

### 7. Start the Flask Application

Open a second terminal in the repository root and run:

```bash
python -m flask --app app run --port 8080
```

For local development, open:

http://localhost:8080

For Google Cloud Shell, select Web Preview and preview
the application on port 8080.

If port 8080 is already occupied, use another available
port and update the preview accordingly.

## Using TheBench

1. Enter a unique nickname for a friend.
2. Assign ratings from 1 to 5 across the five pillars.
3. Select Add Friend.
4. View the individual friendship score and network
   analytics.
5. Use the Edit and Delete buttons to modify entries.

Analytics are recalculated asynchronously following
changes to friendship data. The dashboard polls the
analytics API every three seconds to retrieve updated
results.

## REST API

| Method | Endpoint | Description |
|---|---|---|
| POST | /api/friends | Create a friend |
| GET | /api/friends | Retrieve all friends |
| GET | /api/friends/<nickname> | Retrieve a friend |
| PUT | /api/friends/<nickname> | Update a friend |
| DELETE | /api/friends/<nickname> | Delete a friend |
| GET | /api/analytics | Retrieve network analytics |

Example friendship data:

```json
{
    "nickname": "Friend A",
    "emotional_support": 4,
    "trust": 5,
    "reliability": 3,
    "reciprocity": 4,
    "quality_time": 5
}
```

## Testing

The project contains 80 automated tests implemented
using pytest. These include unit tests, API tests,
database integration tests, and mocked infrastructure
tests.

### Run Tests Without PostgreSQL Integration

```bash
python -m pytest tests/ -v
```

PostgreSQL integration tests are skipped unless
explicitly enabled.

### Run the Complete Test Suite

Ensure the Docker containers are running.

Create a separate test database if it does not
already exist:

```bash
docker exec thebench-postgres \
  createdb -U thebench_user thebench_test
```

Apply the database schema:

```bash
docker exec -i thebench-postgres \
  psql -U thebench_user -d thebench_test \
  -v ON_ERROR_STOP=1 \
  < infrastructure/database/schema.sql
```

Run the complete test suite:

```bash
RUN_POSTGRES_TESTS=1 python -m pytest tests/ -v
```

Expected result:

```text
80 passed
```

The test database is separate from the application
database because integration tests clear test records
between executions.

### Test Coverage by Component

| Component | Number of Tests |
|---|---:|
| Friend model | 3 |
| Friend service | 8 |
| Friend REST API | 13 |
| In-memory repository | 5 |
| PostgreSQL repository | 5 |
| Application factory | 2 |
| Flask/PostgreSQL integration | 1 |
| Frontend routes | 2 |
| RabbitMQ publisher | 3 |
| Analytics engine | 8 |
| Analytics consumer | 4 |
| Analytics repository | 4 |
| Worker entry point | 2 |
| Observer pattern and integration | 10 |
| Redis cache | 4 |
| Analytics service | 4 |
| Analytics API | 2 |
| **Total** | **80** |

## Demonstrating the Datacenter Components

### PostgreSQL Persistence

Add a friend through the website and inspect the
database:

```bash
docker exec thebench-postgres \
  psql -U thebench_user -d thebench \
  -c "SELECT * FROM friends;"
```

Inspect calculated analytics:

```bash
docker exec thebench-postgres \
  psql -U thebench_user -d thebench \
  -c "SELECT jsonb_pretty(results), updated_at FROM analytics_results;"
```

### RabbitMQ Asynchronous Processing

Inspect the analytics message queue:

```bash
docker exec thebench-rabbitmq \
  rabbitmqctl list_queues name messages_ready messages_unacknowledged
```

To demonstrate asynchronous processing:

1. Stop the analytics worker using Ctrl+C.
2. Add or modify a friend through the website.
3. Inspect the RabbitMQ queue to observe pending jobs.
4. Restart the analytics worker.
5. Observe the queue being processed and the analytics
   dashboard updating.

This demonstrates that friendship data can be stored
without waiting for analytics processing to complete.

### Redis Caching

Verify that Redis is running:

```bash
docker exec thebench-redis redis-cli ping
```

After loading the analytics dashboard, inspect the
cached results:

```bash
docker exec thebench-redis redis-cli GET analytics
```

Inspect the remaining cache expiration time:

```bash
docker exec thebench-redis redis-cli TTL analytics
```

### Redis Failure Recovery

Stop Redis:

```bash
docker stop thebench-redis
```

The analytics dashboard should continue functioning
by retrieving results directly from PostgreSQL.

Restart Redis:

```bash
docker start thebench-redis
```

Caching should resume automatically.

This demonstrates graceful degradation and recovery
following a component failure.

## Debugging

Application errors can be investigated through the
Flask and analytics worker terminal output.

Docker container logs can be inspected using:

```bash
docker logs thebench-postgres
docker logs thebench-rabbitmq
docker logs thebench-redis
```

Automated tests are used to isolate failures within
individual software components and identify regressions
following code changes.

## Shutting Down the Application

Stop Flask and the analytics worker using Ctrl+C in
their respective terminals.

Stop the infrastructure containers:

```bash
docker compose --env-file .env \
  -f infrastructure/docker-compose.yml stop
```

PostgreSQL and RabbitMQ use persistent Docker volumes.
These volumes retain data when containers are stopped
or restarted on the same Docker host.

Google Cloud Shell environments are temporary, so
Docker containers and volumes may need to be recreated
if the underlying environment is recycled.

## Current Limitations and Future Work

The current implementation is a functional proof of
concept designed to demonstrate datacenter software
components and their interactions.

Future development may include:

- User authentication and authorization
- Multi-user data isolation
- Full containerization of Flask and the analytics worker
- Dedicated Google Cloud Compute Engine deployment
- Automated CI/CD using GitHub Actions
- Improved dashboard visualizations
- More complex friendship scoring algorithms
- Natural language processing of relationship descriptions
- Romance Mode
- Mobile application development
- Improved message retry and delivery guarantees

The current application is intended for private
demonstration using synthetic data. It should not be
publicly deployed or used to store sensitive personal
information without additional security measures.
