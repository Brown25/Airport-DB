# 6. Software Engineering Operations

Current state: runs on a single developer machine (Flask dev server with `debug=True` on port 5001, Homebrew PostgreSQL). Everything below is **[Planned]** for Epic 5, unless marked otherwise.

## 6.1 Environments
| Env | Purpose | Notes |
|---|---|---|
| local | Development | Homebrew PostgreSQL, Spring Boot, Flask side service and `yarn dev` on the Mac |
| prod | Demo/live | One EC2 instance. Deployed by hand at first, then from GitHub Actions |

A separate dev server is not needed yet. If one is wanted later, it is a second copy of the same instance setup.

## 6.2 Build and deploy pipeline (GitHub Actions)
```mermaid
flowchart LR
  PR[Pull request] --> L[Lint + format] --> T[Tests<br/>JUnit, pytest, Vitest] --> B[Build<br/>yarn build + mvn package]
  B --> J[airport.jar<br/>with React inside] --> D[Copy to EC2] --> R[Restart systemd services] --> SM[Smoke test /api/health]
```
- One deployable jar: Maven copies the React build into Spring Boot's static folder, so `java -jar airport.jar` serves the pages and the API.
- The Flask side service is copied as source and runs under gunicorn in a venv.
- Deploy starts manual (`scp` the jar, `systemctl restart`). Later a workflow does the same over SSH with a deploy key kept in GitHub secrets.
- DB changes through Flyway, which runs when Spring Boot starts. Migrations stay backward compatible for one release.
- Rollback: keep the previous jar on the instance and restart with it.

## 6.3 EC2 setup
| Part | Use |
|---|---|
| EC2 instance (Amazon Linux, small size) | Runs everything |
| Java 21 (Amazon Corretto) | Spring Boot API, systemd service `airport-api` |
| Python 3 + gunicorn | Flask side service, systemd service `airport-pyservice`, bound to 127.0.0.1 |
| PostgreSQL | Database `airport` on the same instance, listening on localhost only |
| nginx + Let's Encrypt (certbot) | HTTPS on 443, proxies to Spring Boot |
| Security group | 443 (and 80 for the certificate redirect) open to the world, 22 open to the owner's IP only |
| Elastic IP + DNS name | Stable address for the certificate |

No ECS, load balancer, RDS, S3, queues or Terraform. Setup steps are written down in `deploy/README.md` and the config files (`deploy/*.service`, `deploy/nginx.conf`) live in the repo, so the instance can be rebuilt.

## 6.4 Configuration management
Environment variables from a root-owned environment file per service (`/etc/airport/api.env`, `/etc/airport/pyservice.env`), loaded by systemd. Holds the DB password, JWT signing key and the side service URL. No config or secrets in the jar or the repo.

## 6.5 Monitoring and alerting
| Signal | How |
|---|---|
| API up | `/api/health` checked by an external uptime monitor (free tier) |
| Service crashed | systemd `Restart=on-failure`, visible in `systemctl status` |
| Errors | `journalctl -u airport-api` and `-u airport-pyservice` |
| Disk, CPU | CloudWatch basic EC2 metrics, alarm on high CPU or status check failure |
| Certificate | certbot renews automatically, check with `certbot renew --dry-run` |

Logs have a request id and no PII.

## 6.6 Backup and recovery
Nightly `pg_dump` from a cron job or systemd timer, keeping 7 days on the instance and a copy downloaded off the instance regularly. Restore test once per quarter on a local machine. Target RPO 24 hours, RTO a few hours (rebuild the instance from `deploy/README.md`, restore the dump).

## 6.7 Security operations
Dependabot for Maven, pip and Yarn dependencies. `dnf update` on the instance monthly. Rotate the DB password and JWT key yearly. Only nginx is public. PostgreSQL and the side service listen on localhost. SSH by key only.

## 6.8 Release process
Tag a semantic version at the end of each epic, write a short changelog from Conventional Commits, deploy, run the smoke test, then click through the UAT checklist.

## 6.9 Runbook
**Site returns 502 or 5xx**
1. `systemctl status airport-api airport-pyservice nginx`.
2. Read the last errors with `journalctl -u airport-api -n 200`.
3. If a deploy just happened, roll back: restart with the previous jar.
4. If PostgreSQL is the cause, check `systemctl status postgresql` and connections in `pg_stat_activity`.

**ATC or reports page fails but the rest works**
The side service is down or slow. Check `systemctl status airport-pyservice` and its logs, then restart it.

**Database full or slow**
Check `pg_stat_activity` for long queries and `df -h` for disk, then grow the EBS volume or add the missing index. Never delete test history to free space.

**Incident process:** mitigate first, note what happened, then write a short blameless postmortem.

## 6.10 Cost control
One small instance, no managed services. Stop the instance when not demoing. Set an AWS budget alarm at a fixed monthly amount.
