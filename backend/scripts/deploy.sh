#!/bin/bash
# FactoryOS v2 Deployment Script
# Deploys on port 8080 without touching the original site
set -e

COMPOSE_FILE="docker-compose.yml"
PROJECT="factoryos-v2"

echo "=== FactoryOS v2 Deployment ==="
echo "Target: http://87.107.146.212:9090"

# 1. Build images
echo "Building Docker images..."
docker compose -f "$COMPOSE_FILE" -p "$PROJECT" build --no-cache

# 2. Start database and redis
echo "Starting database and redis..."
docker compose -f "$COMPOSE_FILE" -p "$PROJECT" up -d db redis

# 3. Wait for database
echo "Waiting for database to be ready..."
for i in $(seq 1 30); do
  if docker compose -f "$COMPOSE_FILE" -p "$PROJECT" exec db pg_isready -U factoryos > /dev/null 2>&1; then
    echo "Database is ready!"
    break
  fi
  sleep 2
done

# 4. Run migrations
echo "Running database migrations..."
docker compose -f "$COMPOSE_FILE" -p "$PROJECT" run --rm api python manage.py migrate --noinput

# 5. Collect static files
echo "Collecting static files..."
docker compose -f "$COMPOSE_FILE" -p "$PROJECT" run --rm api python manage.py collectstatic --noinput --clear

# 6. Start all services
echo "Starting all services..."
docker compose -f "$COMPOSE_FILE" -p "$PROJECT" up -d

# 7. Check status
echo ""
echo "=== Deployment complete! ==="
echo "Frontend: http://87.107.146.212:9090/"
echo "API:      http://87.107.146.212:9090/api/"
echo "Admin:    http://87.107.146.212:9090/admin/"
echo ""

echo "Running services:"
docker compose -f "$COMPOSE_FILE" -p "$PROJECT" ps

echo ""
echo "NOTE: Original site on port 80/443 is NOT affected."
