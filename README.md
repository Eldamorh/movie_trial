# Movie App — Django Trial Project

A REST API backend for managing Movies, Genres, and Persons.


---

## Quick Start

```bash
# 1. Clone / unzip the project
cd movie_app

# 2. Copy env file
cp .env.example .env

# 3. Start all services (db, redis, web)
docker compose up -d
```

The API will be available at **http://localhost:8000/api/**  
The Admin panel will be available at **http://localhost:8000/admin/**

### Create a superuser (for Admin panel)

```bash
docker compose exec web python manage.py createsuperuser
```

---

## Running Tests

```bash
# Inside Docker
docker compose exec web python manage.py test movies.tests

# Locally (with a running PostgreSQL / env vars set)
python manage.py test movies.tests
```


