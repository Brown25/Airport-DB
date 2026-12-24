# Docker Walkthrough: Install, Set Up, and Use Containers

A hands-on guide using the Airport-DB project as the example. Read this first, then work through
`DOCKER_GUIDED_LEARNING.html`, where you explain each concept back in your own words.

Time: about 2 hours. Machine: macOS (Apple silicon or Intel).

---

## 1. Why Docker? (the problem it solves)

Today, running Airport-DB means installing PostgreSQL 14, unixODBC, the psqlodbc driver, Python 3.10+,
Flask and pyodbc, registering the ODBC driver by hand, then creating the schema. On another machine,
every one of those steps can go differently ("works on my machine").

Docker packages an app **and everything it needs** into a unit that runs the same way anywhere.
The goal for this project: `docker compose up` starts the database and the app together.

## 2. Core vocabulary

| Term | Plain meaning | Analogy |
|---|---|---|
| **Image** | A read-only package: OS files, libraries, your code, start command | A recipe plus pre-measured ingredients |
| **Container** | A running instance of an image | A meal cooked from the recipe |
| **Dockerfile** | A text file of steps that builds an image | The recipe card |
| **Registry** (Docker Hub) | A store where images are published and downloaded | An app store for images |
| **Volume** | Storage that lives outside the container so data survives | An external hard drive |
| **Port mapping** | `-p 2000:2000` connects a port on your machine to one in the container | A door cut into the wall |
| **Network** | A private virtual LAN containers use to find each other by name | An office intranet |
| **Compose** | A YAML file that defines several containers and starts them together | A conductor for the orchestra |

Containers are **not** virtual machines. They share your computer's kernel (through a small Linux VM
that Docker Desktop manages on a Mac), so they start in seconds and use far less memory.

## 3. Install Docker Desktop (macOS)

Option A, Homebrew:

```bash
brew install --cask docker
```

Option B, download from docker.com/products/docker-desktop and drag it to Applications.

Then:

1. Open **Docker Desktop** once. Accept the terms and wait for the whale icon to say it is running.
2. Verify in a terminal:

```bash
docker --version
docker compose version
docker run hello-world
```

If `hello-world` prints "Hello from Docker!", you are set up. What just happened: Docker looked for
the `hello-world` image locally, did not find it, **pulled** it from Docker Hub, created a container,
ran it, and the container exited.

## 4. The core commands (do these as you read)

```bash
docker images              # images stored on your machine
docker ps                  # running containers
docker ps -a               # all containers, including stopped ones
docker pull postgres:14    # download an image without running it
docker rm <name>           # delete a stopped container
docker rmi <image>         # delete an image
```

## 5. Exercise A: run PostgreSQL in a container

```bash
docker run -d --name airport-pg \
  -e POSTGRES_PASSWORD=devpass \
  -p 5433:5432 \
  postgres:14
```

Breaking it down:

- `-d` runs in the background (detached).
- `--name airport-pg` gives it a name so you do not have to use the random ID.
- `-e` sets an environment variable. The Postgres image reads `POSTGRES_PASSWORD` on first start.
- `-p 5433:5432` is `HOST:CONTAINER`. We use 5433 on your Mac so it does not clash with a local
  Postgres on 5432.
- `postgres:14` is `image:tag`. The tag pins the version.

Look inside and use it:

```bash
docker logs airport-pg                          # the container's output
docker exec -it airport-pg psql -U postgres     # open psql inside the container
```

In psql, try `\l` to list databases, then `\q` to quit.

Load the project schema into it from your Mac:

```bash
psql -h localhost -p 5433 -U postgres -c "CREATE DATABASE airport"
psql -h localhost -p 5433 -U postgres -d airport -c "CREATE SCHEMA airport"
PGOPTIONS="-c search_path=airport" psql -h localhost -p 5433 -U postgres -d airport -f create_database.sql
```

(When prompted for a password, enter `devpass`.)

### The data-loss experiment

```bash
docker rm -f airport-pg      # remove the container
```

Start it again with the same `docker run` command and check: your `airport` database is gone.
**Containers are disposable. Their filesystem dies with them.** That is why volumes exist.

## 6. Exercise B: keep the data with a volume

```bash
docker volume create airport-data
docker run -d --name airport-pg \
  -e POSTGRES_PASSWORD=devpass \
  -p 5433:5432 \
  -v airport-data:/var/lib/postgresql/data \
  postgres:14
```

Create some data, then `docker rm -f airport-pg` and run the same command again. This time the data
is still there, because it lives in the volume, not the container. Clean up later with
`docker volume rm airport-data`.

## 7. Reading a Dockerfile

A Dockerfile for the Flask manager app would look like this (we write the real one in the project):

```dockerfile
# Base image: Python on a small Debian
FROM python:3.12-slim

# System packages the ODBC connection needs
RUN apt-get update && apt-get install -y unixodbc odbc-postgresql && rm -rf /var/lib/apt/lists/*

# All later paths are relative to /app
WORKDIR /app

# Install dependencies first (layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Then copy the source code
COPY . .

# Documents the port the app uses
EXPOSE 2000

# The command that runs when the container starts
CMD ["python", "manager_app.py"]
```

> **Dockerfile comment rule:** a `#` only works as a comment at the **start of a line**. Never put a
> comment after an instruction on the same line, because Docker treats it as part of the instruction.

To try it, create the two files in the repo root (temporary, for this exercise):

```bash
printf 'flask\npyodbc\n' > requirements.txt
```

Then save the Dockerfile above as `Dockerfile` in the same folder. Note that `manager_app.py` binds to
`127.0.0.1`, so inside a container the page will **not** be reachable from your browser even with
`-p 2000:2000`. The build and start still work, which is the point of the exercise. The project plan
changes the host to `0.0.0.0` in a later step.

Key idea, **layers**: each instruction creates a cached layer. Copying `requirements.txt` and
installing *before* copying the source means that editing your code does not re-download every
dependency.

Build and run it:

```bash
docker build -t airport-app .
docker run --rm -p 2000:2000 airport-app
```

## 8. Compose: more than one container

The app container needs to talk to the database container. Compose describes both:

```yaml
services:
  db:
    image: postgres:14
    environment:
      POSTGRES_PASSWORD: devpass
      POSTGRES_DB: airport
    volumes:
      - airport-data:/var/lib/postgresql/data
      - ./docker/init:/docker-entrypoint-initdb.d   # *.sql / *.sh files run on first start
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]

  app:
    build: .
    ports:
      - "2000:2000"
    environment:
      DB_HOST: db            # the service name works as a hostname on the private network
    depends_on:
      db:
        condition: service_healthy

volumes:
  airport-data:
```

Things to notice:

- The app reaches the database at host `db`, **not** `localhost`. Inside a container, `localhost`
  means the container itself.
- `depends_on` with a healthcheck makes the app wait until Postgres is actually ready.
- Files in `/docker-entrypoint-initdb.d` run **only the first time**, when the data volume is empty.
  Re-running them means deleting the volume (`docker compose down -v`).
- Configuration comes in through environment variables. That is why the plan makes `DSN`
  configurable instead of hardcoding it.

Compose commands:

```bash
docker compose up --build      # build images and start everything
docker compose up -d           # start in the background
docker compose logs -f app     # follow the app's logs
docker compose ps              # status of the services
docker compose exec db psql -U postgres -d airport
docker compose down            # stop and remove containers (keeps volumes)
docker compose down -v         # also delete volumes, which wipes the data
```

## 9. Cheat sheet

| I want to... | Command |
|---|---|
| See running containers | `docker ps` |
| See why a container crashed | `docker logs <name>` |
| Get a shell inside one | `docker exec -it <name> sh` |
| Stop / start / remove | `docker stop <name>` / `docker start <name>` / `docker rm <name>` |
| Free disk space | `docker system prune` (asks first) |
| Rebuild after changing the Dockerfile | `docker compose up --build` |
| Start completely fresh | `docker compose down -v && docker compose up --build` |

## 10. Troubleshooting

| Symptom | Likely cause and fix |
|---|---|
| `Cannot connect to the Docker daemon` | Docker Desktop is not running. Open it and wait for the whale icon. |
| `port is already allocated` | Something else uses that port. Change the left side of `-p` (for example `5433:5432`). |
| App cannot connect to the DB (`connection refused`) | You used `localhost` instead of the service name `db`, or the DB is not ready yet. |
| Init SQL did not run | The volume already had data. Run `docker compose down -v` and start again. |
| Changed code but nothing changed | You need `--build`, or you need a bind mount for live code. |
| `no matching manifest for linux/arm64` | The image has no Apple-silicon build. Add `--platform linux/amd64`. |

## 11. What you will have learned

After this walkthrough you can explain what an image and a container are, install and verify Docker,
run and inspect a container, keep data with volumes, read a Dockerfile, and read a compose file.
Next, open `DOCKER_GUIDED_LEARNING.html` and explain each of them back as if teaching someone.
