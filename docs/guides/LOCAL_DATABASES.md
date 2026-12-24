# Local databases: Homebrew vs Docker (and how Flask picks one)

Why Docker is used for the dev database is recorded in [ADR-0012](../adr/0012-docker-for-the-development-database-only.md). This page explains how it works day to day, with interview-style answers at the end.

## The picture
Two separate PostgreSQL servers run on your Mac. They share names (`airport`) but no data.

| | Homebrew Postgres | Docker container |
|---|---|---|
| Port on the Mac | 5432 | 5433 (mapped to 5432 inside the container) |
| Data stored in | Homebrew's data folder | the `airport-data` Docker volume |
| Built from | what you loaded by hand | `create_database.sql` + `docker/init/02-sample-data.sql`, on first start only |
| Role | your own copy, keep it safe | scratch copy, reset freely |
| Real prod | neither. Prod is PostgreSQL on EC2 in Epic 5 (ADR-0006) | |

Flask is a normal process on the Mac. It never runs in Docker. Only the database does.

## Which database does Flask use?
The `DB_*` environment variables decide. `manager_app.py` falls back to Homebrew defaults when they are missing.

| Start command | Database |
|---|---|
| `python manager_app.py` | Homebrew (port 5432, user `rorybrown-bptech`) |
| `DB_HOST=localhost DB_PORT=5433 DB_USER=postgres DB_PASSWORD=devpass python manager_app.py` | Docker |

Optional alias for `~/.zshrc`:
```bash
alias airport-docker='DB_HOST=localhost DB_PORT=5433 DB_USER=postgres DB_PASSWORD=devpass python manager_app.py'
```

## Daily commands
| Task | Command | Data |
|---|---|---|
| Start the database | `docker compose up -d db` | kept |
| Stop it | `docker compose stop db` | kept |
| Start it again | `docker compose start db` | kept |
| Reset to the sample data | `docker compose down -v` then `docker compose up -d db` | **deleted, then rebuilt** |

`up -d` only creates the container if it does not exist yet. Otherwise it reuses it.

## psql into each one
```bash
psql -d airport                                                      # Homebrew
PGPASSWORD=devpass psql -h localhost -p 5433 -U postgres -d airport  # Docker
docker compose exec db psql -U postgres -d airport                   # Docker, from inside
```
Useful inside psql: `\dt airport.*` (list tables), `SHOW port;` (which server am I in), `\q` (quit).

## What changes what
| Action | Docker DB | Homebrew DB |
|---|---|---|
| Add or delete rows in the app on 5433 | changes | untouched |
| Edit `02-sample-data.sql` | nothing until a reset | untouched |
| `docker compose down -v` | wiped and rebuilt | untouched |
| Rows you added to Homebrew earlier | not in Docker | stay there |

To back up Homebrew before experimenting: `pg_dump airport > ~/airport-backup.sql`.

## Interview answers
**Why Docker for the database?** A clean, identical database in one command. The schema and sample data load themselves, so I can break it and reset in seconds, and the same setup is reused for Spring Boot and Testcontainers later.

**Why port 5433?** A container has its own network, so its port 5432 must be published to the host. My Mac's 5432 is already taken by Homebrew, and two programs cannot share a port, so I mapped the host side to 5433.

**Does the data survive restarts?** Yes. It lives in a named volume outside the container, so the container can be deleted and recreated. Only `down -v` deletes the volume.

**Why not run Flask in Docker too?** Slower edit loop, debug mode off, harder to attach a debugger. In production it would run under systemd on EC2, not in containers.

**How do you keep dev and prod apart?** The app takes every connection setting from environment variables, so the same code points at Docker, Homebrew or EC2 by changing `DB_*`.
