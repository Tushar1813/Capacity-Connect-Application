# Capacity Connect — Digital Capacity Building & Adaptive LMS Portal

**Capacity Connect** is a full-stack Learning Management System (LMS), Skill-Gap Diagnostics Portal, and DevOps-ready web platform built with **Python 3.11** and **Django 5.x**. It combines structured multi-module training, auto-graded quizzes, hands-on scenario labs, verifiable completion certificates, and a predictive career-readiness advisor with an end-to-end DevOps toolchain covering **Docker & Docker Compose**, **GitHub Actions CI**, **Render (PostgreSQL)**, **HashiCorp Terraform (AWS)**, and **Puppet Master-Agent** configuration management.

---

## Table of Contents

- [Key Features](#key-features)
- [Tech Stack](#tech-stack)
- [Architecture Overview](#architecture-overview)
- [Repository Structure](#repository-structure)
- [Data Model Summary](#data-model-summary)
- [Quick Start & Deployment](#quick-start--deployment)
  - [1. Local Development (SQLite3)](#1-local-development-sqlite3)
  - [2. Containerized Setup (Docker Compose + MySQL 8.0)](#2-containerized-setup-docker-compose--mysql-80)
  - [3. Render Cloud Deployment (PostgreSQL Blueprint)](#3-render-cloud-deployment-postgresql-blueprint)
  - [4. AWS Provisioning & Configuration Management (Terraform + Puppet)](#4-aws-provisioning--configuration-management-terraform--puppet)
- [Environment Variables](#environment-variables)
- [Seeded Demo Data & Accounts](#seeded-demo-data--accounts)
- [URL Routes Reference](#url-routes-reference)
- [Testing, Linting & CI/CD Pipeline](#testing-linting--cicd-pipeline)
- [Security & Operational Notes](#security--operational-notes)
- [Author & Academic Context](#author--academic-context)

---

## Key Features

### Learner Experience & Adaptive Diagnostics
- **Predictive Career Readiness & Skill-Gap Advisor (`core_lms/services.py`):** Evaluates each learner across 5 organizational competency dimensions (`cloud_devops`, `software_eng`, `agile_delivery`, `data_literacy`, `cybersecurity`) against a target `CareerTrack`, calculates a **Role Readiness Index**, ranks next-best courses by gap priority, matches top mentors, and forecasts a mastery ETA based on `weekly_goal_modules`.
- **Interactive Course Player:** Sequential module navigation with per-module completion tracking (`ModuleProgress`), automated progress calculation, peer study notes (`ModuleNote`, `+10 XP`), and automatic **XP** and **CompetencyScore** boosts.
- **Multi-Question Graded Quizzes:** Supports configurable `passing_score` thresholds, immediate per-question feedback with explanations, historical `QuizAttempt` tracking, `+50 XP`, and `+6.0` competency uplift on first pass.
- **Scenario Lab Challenges & Automated Verification:** Evaluates technical/architecture lab responses (`LabSubmission`) against configurable `validation_keywords` and minimum length thresholds (`>= 40` characters and `>= 60%` keyword coverage to verify), awarding challenge XP and `+7.5` competency uplift.
- **Verifiable Digital Certificates:** Automatically issues a unique `Certificate` (`CC-2026-<TOKEN>`) with a shareable verification route (`/certificates/<cert_code>/`) when a course reaches 100% completion (`+120 XP` and `+8.0` competency boost).

### Social Benchmarking & Knowledge Hub
- **Cohort Peer Network & Leaderboard (`/network/`):** Ranks public `LearnerProfile` members by average competency and XP, suggests gap-matched peers/mentors, and supports `PeerFollow` relationships and activity feeds.
- **3-Way Competency Radar & Bar Charts (`/competency/`):** Built with **Chart.js** to overlay learner scores against target career benchmarks and either the Cohort Average or any followed peer (`/competency/?compare=<username>`).
- **Learner Tiers & Preferences (`/profile/settings/`):** Tracks streaks, weekly study goals, public visibility, target career tracks, and XP tier progression:
  - *Rising Learner* (`< 300 XP`)
  - *Systems Builder* (`>= 300 XP`)
  - *Senior Practitioner* (`>= 700 XP`)
  - *Principal Architect* (`>= 1200 XP`)
- **Knowledge Hub (`/hub/`):** Internal technical publication catalog supporting category filtering (`playbook`, `architecture`, `best_practice`, `case_study`), tag filtering, full-text search, featured articles, and member publishing (`/hub/new/`).

### Instructor Authoring Studio & Administration
- **In-Portal Course & Module Creation:** Staff/superusers can publish new courses (`/courses/new/`) and add ordered modules directly from `/courses/<course_id>/`.
- **Quiz & Lab Builders:** Course instructors and staff can configure quiz passing thresholds and add/delete multiple-choice questions (`/quiz/builder/`) or attach/edit scenario lab challenges (`/lab/builder/`).
- **Staff Competency Evaluation:** Staff/superusers can submit formal `CompetencyScore` assessments with mandatory corrective feedback for scores below `60%`.
- **Customized Django Admin (`/admin/`):** Registers all 17 `core_lms` models with search fields, filters, and inline `ModuleInline`, `QuizQuestionInline`, and `QuizChoiceInline` editors.

---

## Tech Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Backend Framework** | Python 3.11, Django (`>=5.0.0,<5.2.0`) | MVT application logic, ORM, authentication, forms, admin portal |
| **Frontend & Visualization** | Django Templates, Tailwind CSS (CDN), Chart.js (CDN) | Responsive UI across 18 HTML templates + Radar/Bar analytics |
| **Databases** | SQLite3, MySQL 8.0 (`PyMySQL`), PostgreSQL (`psycopg[binary]`, `dj-database-url`) | Automatic backend switching via `DATABASE_URL` or `USE_MYSQL` |
| **App Server & Static Files** | Gunicorn (`>=22.0.0`), WhiteNoise (`>=6.6.0`), `python-dotenv` | Multi-worker WSGI serving and compressed static asset delivery |
| **Containerization** | Docker (`python:3.11-slim`), Docker Compose (`3.8`) | Local/CI multi-tier orchestration (`web` + `mysql:8.0` `db`) |
| **CI/CD & Code Quality** | GitHub Actions, Flake8 (`>=7.0.0`), Django Test Runner | Linting, system security checks, 29 unit tests, Docker build validation |
| **Cloud & IaC** | Render (`render.yaml`), AWS (VPC, EC2), Terraform (`>=1.5.0`), Puppet, Nginx | Automated cloud provisioning, reverse proxy, and systemd convergence |

---

## Architecture Overview

```text
+--------------------------------------------------------------------------+
|                         DEVELOPER & CI WORKFLOW                          |
|  Codebase (capacity_connect + core_lms + Dockerfile + Terraform + Puppet)|
|                                    |                                     |
|                        git push / pull_request                           |
|                                    v                                     |
|  GitHub Actions (.github/workflows/main.yml):                            |
|    1. lint-and-test: Flake8 -> manage.py check -> manage.py test (29)    |
|    2. docker-build-verification: Buildx Dockerfile + docker compose cfg  |
+--------------------------------------------------------------------------+
           |                               |                       |
           v                               v                       v
+---------------------+      +--------------------------+   +------------------+
|   DOCKER COMPOSE    |      |      RENDER CLOUD        |   |   AWS + PUPPET   |
|  web (Gunicorn:8000)|      |  build.sh + Gunicorn     |   | Terraform VPC &  |
|          |          |      |  Health probe: /health/  |   | 2x Ubuntu 22.04  |
|  db (MySQL 8.0:3306)|      |  Managed PostgreSQL      |   | EC2 (t3.micro):  |
|  Volume: mysql_data |      |  via DATABASE_URL        |   | Master (:8140) ->|
+---------------------+      +--------------------------+   | Agent (Nginx:80  |
                                                            | -> Gunicorn:8000)|
                                                            +------------------+
```

---

## Repository Structure

```text
.
├── .github/
│   └── workflows/
│       └── main.yml                 # 2-stage GitHub Actions CI pipeline
├── capacity_connect/                # Django project configuration package
│   ├── asgi.py
│   ├── settings.py                  # Multi-DB (PostgreSQL / MySQL / SQLite3), WhiteNoise, proxy headers
│   ├── urls.py                      # Root routing (/admin/ and core_lms) + custom admin branding
│   └── wsgi.py                      # WSGI entrypoint for Gunicorn
├── core_lms/                        # Main LMS application
│   ├── migrations/                  # Schema migrations (0001_initial, 0002_careertrack_...)
│   ├── admin.py                     # Customized ModelAdmin & inline registrations for 17 models
│   ├── apps.py
│   ├── forms.py                     # 11 Form/ModelForm classes with custom clean() validations
│   ├── models.py                    # 17 relational models + User post_save profile signal
│   ├── services.py                  # Gap diagnostics, recommendations, quiz/lab grading, progress
│   ├── tests.py                     # 29 automated unit tests across 6 TestCase classes
│   ├── urls.py                      # 27 application URL patterns
│   └── views.py                     # MVT views, JSON /health/ check, and Instructor Studio handlers
├── puppet/
│   ├── manifests/
│   │   └── site.pp                  # Declarative Ubuntu setup, repo deploy, systemd Gunicorn & Nginx
│   └── site.pp                      # Top-level Puppet manifest copy
├── templates/
│   ├── base.html                    # Shared header, mobile nav, flash banners, Tailwind & Chart.js CDNs
│   ├── core_lms/                    # 15 feature templates (dashboard, catalog, player, builders, etc.)
│   └── registration/                # login.html and register.html
├── terraform/
│   ├── main.tf                      # AWS VPC, IGW, public subnet, route table, SG, 2 EC2 instances
│   ├── outputs.tf                   # Public/private IPs, SSH commands, and portal URL outputs
│   └── variables.tf                 # aws_region, key_name, master_instance_type, agent_instance_type
├── .dockerignore
├── .flake8                          # Max line length 127, max complexity 10, ignores E501 & W503
├── .gitignore
├── build.sh                         # Render build script (pip install, collectstatic, migrate, seed)
├── docker-compose.yml               # Multi-container Django + MySQL 8.0 stack
├── Dockerfile                       # python:3.11-slim + MySQL client libs + collectstatic + Gunicorn
├── manage.py
├── render.yaml                      # Render PostgreSQL + Web Service IaC blueprint
├── requirements.txt                 # Core Python dependencies
└── seed_data.py                     # Idempotent database seeder (tracks, users, courses, quizzes, labs)
```

---

## Data Model Summary

All domain entities are defined in [core_lms/models.py](core_lms/models.py) (17 models):

| Category | Models | Key Relationships & Behavior |
| :--- | :--- | :--- |
| **Curriculum** | `Course`, `Module` | Ordered modules (`unique_together: course, order`) with category & difficulty levels |
| **Assessments & Labs** | `Quiz`, `QuizQuestion`, `QuizChoice`, `QuizAttempt`, `LabChallenge`, `LabSubmission` | 1:1 `Quiz` and `LabChallenge` per `Module`; keyword-verified labs & historical quiz attempts |
| **Progress & Credentials** | `Enrollment`, `ModuleProgress`, `Certificate`, `ModuleNote` | Auto-calculates course percentage from `ModuleProgress`; issues `Certificate` at 100% |
| **Competency & Career** | `CareerTrack`, `CompetencyScore` | 5-axis skill targets vs. assessed scores (`0.00–100.00`) |
| **Profiles & Social** | `LearnerProfile`, `PeerFollow` | Auto-created on `User` `post_save` signal; XP, streaks, tier labels, and self-follow validation |
| **Knowledge Base** | `KnowledgeArticle` | Auto-slugified technical playbooks, architecture blueprints, and case studies |

---

## Quick Start & Deployment

### 1. Local Development (SQLite3)

Prerequisites: **Python 3.11+** and **Git**.

```bash
# Clone the repository
git clone https://github.com/Tushar1813/Capacity-Connect-Application.git
cd Capacity-Connect-Application
```

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
python seed_data.py
python manage.py runserver
```

**macOS / Linux (Bash):**
```bash
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
python seed_data.py
python manage.py runserver
```

Visit `http://127.0.0.1:8000/` in your browser (or `http://127.0.0.1:8000/admin/` for Django Admin).

---

### 2. Containerized Setup (Docker Compose + MySQL 8.0)

`docker-compose.yml` runs two networked containers on bridge network `capacity_net`:
- **`db` (`mysql:8.0`)** on port `3306` backed by named volume `mysql_data` with a `mysqladmin ping` healthcheck.
- **`web` (built from `Dockerfile`)** on port `8000`, which waits for MySQL readiness, executes `manage.py migrate` and `seed_data.py`, and starts Gunicorn (`--workers 3 --timeout 120`).

```bash
docker compose up --build
```

Access the application at `http://localhost:8000/` (and health probe at `http://localhost:8000/health/`).

To stop and remove containers (keeping `mysql_data` volume):
```bash
docker compose down
```

---

### 3. Render Cloud Deployment (PostgreSQL Blueprint)

The repository includes `render.yaml` and `build.sh` for one-click Infrastructure-as-Code deployment on Render:

1. Connect your GitHub repository in the Render Dashboard as a **Blueprint** (`render.yaml`).
2. Render provisions:
   - Free PostgreSQL database `capacity-connect-db` (`capacity_connect`) injected via `DATABASE_URL`.
   - Python `3.11.11` web service `capacity-connect-lms` running `bash build.sh` (`pip install`, `collectstatic`, `migrate`, `seed_data.py`).
   - Gunicorn web server (`--workers 2 --timeout 120`) with `/health/` liveness checks and `RENDER_EXTERNAL_HOSTNAME` CSRF/allowed-host auto-configuration.

---

### 4. AWS Provisioning & Configuration Management (Terraform + Puppet)

#### A. Provision AWS Infrastructure with Terraform (`terraform/`)

Prerequisites: **Terraform `>= 1.5.0`**, configured **AWS CLI credentials**, and an existing AWS EC2 Key Pair matching `var.key_name` (default: `capacity_connect_key`).

```bash
cd terraform
terraform init
terraform plan
terraform apply
```

What Terraform provisions in `us-east-1` (`us-east-1a`):
- **VPC** `10.0.0.0/16` (`capacity-connect-vpc`) with Internet Gateway and public route table (`0.0.0.0/0`)
- **Public Subnet** `10.0.1.0/24` (`capacity-connect-public-subnet`)
- **Security Group** (`capacity-connect-devops-sg`) permitting TCP ports:
  - `22` (SSH)
  - `80` (Nginx HTTP)
  - `8000` (Gunicorn direct testing)
  - `8140` (Puppet Master)
- **Two Ubuntu 22.04 LTS EC2 Instances** (default `t3.micro`):
  - `puppet_master` (`puppetmaster.capacityconnect.internal`)
  - `puppet_agent` (`puppetagent.capacityconnect.internal`)

Terraform outputs (`terraform output`) display `puppet_master_public_ip`, `puppet_master_private_ip`, `puppet_agent_public_ip`, ready-to-run SSH commands, and `web_portal_url`.

#### B. Converge Production Node with Puppet (`puppet/manifests/site.pp`)

The Puppet manifest declaratively enforces the full production stack on the Ubuntu target node:
1. Synchronizes `apt-get update` and installs `python3`, `python3-pip`, `python3-venv`, `git`, and `nginx`.
2. Creates `/var/www/capacity_connect` (`www-data:www-data`), clones the repository if not present, builds a Python `venv`, installs `requirements.txt`, and runs `migrate`, `collectstatic`, and `seed_data.py`.
3. Writes `/etc/systemd/system/capacity_connect.service` to supervise Gunicorn (`--workers 3 --bind 127.0.0.1:8000`) with `Restart=always`.
4. Configures Nginx (`/etc/nginx/sites-available/capacity_connect` symlinked to `sites-enabled`) on port `80` to serve `/static/` directly and reverse-proxy dynamic requests to `127.0.0.1:8000`.

To clean up AWS resources after testing:
```bash
cd terraform
terraform destroy
```

---

## Environment Variables

`capacity_connect/settings.py` automatically loads `.env` via `python-dotenv`. Database resolution order is: **`DATABASE_URL` (PostgreSQL) -> `USE_MYSQL=True` (MySQL) -> SQLite3 (`db.sqlite3`)**.

| Variable | Default | Description |
| :--- | :--- | :--- |
| `DJANGO_SECRET_KEY` (or `SECRET_KEY`) | Dev fallback key | Django cryptographic secret key (**must be overridden in production**) |
| `DEBUG` | `True` (`False` if `RENDER=true`) | Enables Django debug mode and non-compressed static storage |
| `ALLOWED_HOSTS` | `*` | Comma-separated hostnames; auto-appends `RENDER_EXTERNAL_HOSTNAME` |
| `CSRF_TRUSTED_ORIGINS` | `""` | Comma-separated trusted HTTPS/HTTP origins; auto-appends Render hostname |
| `RENDER` | `""` | Set to `true`/`1`/`yes` on Render to require DB SSL and default `DEBUG=False` |
| `RENDER_EXTERNAL_HOSTNAME` | `""` | Render-provided external hostname for host & CSRF allowlisting |
| `DATABASE_URL` | `None` | PostgreSQL connection string parsed by `dj-database-url` |
| `USE_MYSQL` | `False` | Set to `True` to enable MySQL via `PyMySQL` |
| `MYSQL_DATABASE` | `capacity_connect_db` | MySQL schema name (when `USE_MYSQL=True`) |
| `MYSQL_USER` | `root` | MySQL username (Docker Compose overrides to `cc_user`) |
| `MYSQL_PASSWORD` | `rootpassword` | MySQL password |
| `MYSQL_HOST` | `127.0.0.1` | MySQL host (Docker Compose sets `db`) |
| `MYSQL_PORT` | `3306` | MySQL port |

---

## Seeded Demo Data & Accounts

Running `python seed_data.py` is **idempotent** (`get_or_create` checks prevent overwriting live learner progress) and seeds:
- **4 Career Track Benchmarks:** *Cloud & DevOps Architect*, *Full-Stack Django Engineer*, *DevSecOps & Site Reliability Lead*, *Platform & Telemetry Data Analyst*.
- **5 Multi-Module Courses:** `CC-DEVOPS-401`, `CC-PUPPET-301`, `CC-PY-201`, `CC-SEC-101`, `CC-DATA-201` (with pre-built quizzes, scenario labs, peer notes, and certificates).
- **4 Knowledge Hub Articles:** Featured DevOps/AWS/Docker playbooks and case studies.

### Demo Login Credentials

| Role | Username | Password | Privileges |
| :--- | :--- | :--- | :--- |
| **Demo Student** | `tushar` | `learner123` | Standard learner (`Tushar Thakur`, Cloud & Django Systems Builder) |
| **Instructor / Staff** | `instructor1` | `instructor123` | `is_staff=True` (Course/Quiz/Lab Studio + Competency Evaluator + Admin) |
| **Administrator** | `admin` | `admin123` | `is_staff=True`, `is_superuser=True` (Full Admin Portal & LMS access) |
| **Cohort Peers / Mentors** | `aria_cloud`, `kavya_sec`, `rohan_devops`, `meera_data` | `peerpass123` | Pre-seeded public cohort peers & mentors for benchmarking |

> **Important:** Demo credentials and fallback secret keys are intended solely for local/academic evaluation. Rotate all passwords and set a strong `DJANGO_SECRET_KEY` before exposing any deployment publicly.

---

## URL Routes Reference

Root routes in [capacity_connect/urls.py](capacity_connect/urls.py) mount `/admin/` and include [core_lms/urls.py](core_lms/urls.py):

| Route | Name | Auth | Purpose |
| :--- | :--- | :--- | :--- |
| `/` | `dashboard` | Login | Learner KPIs, readiness index, recommended courses, peer signals, Radar chart |
| `/health/` | `health_check` | Public | JSON liveness endpoint (`{"status": "ok", "service": "capacity-connect"}`) |
| `/catalog/` | `catalog` | Public | Filterable & searchable published course catalog |
| `/courses/new/` | `course_create` | Staff | Author a new course |
| `/courses/<id>/` | `course_detail` | Public | Course syllabus, progress badges, and staff module creation form |
| `/courses/<id>/enroll/` | `enroll_course` | Login | Enroll in course and launch player |
| `/courses/<id>/player/` | `course_player` | Login | Interactive module viewer, quiz runner, scenario lab workspace, and notes |
| `/courses/<id>/modules/new/` | `module_create` | Staff/Instructor | Append a new module to a course |
| `/courses/<id>/modules/<mid>/complete/` | `complete_module` | Login | Mark module complete, award XP, and issue certificate at 100% |
| `/courses/<id>/modules/<mid>/quiz/` | `submit_quiz` | Login | Grade multi-question quiz attempt |
| `/courses/<id>/modules/<mid>/quiz/builder/` | `quiz_builder` | Staff/Instructor | Configure quiz passing marks and manage questions/choices |
| `/courses/<id>/modules/<mid>/quiz/questions/<qid>/delete/` | `delete_quiz_question` | Staff/Instructor | Delete a quiz question |
| `/courses/<id>/modules/<mid>/lab/` | `submit_lab` | Login | Submit and auto-verify scenario lab response |
| `/courses/<id>/modules/<mid>/lab/builder/` | `lab_builder` | Staff/Instructor | Create or update module scenario lab challenge |
| `/courses/<id>/modules/<mid>/note/` | `add_module_note` | Login | Post peer study note on module |
| `/competency/` | `competency_matrix` | Login | 3-way Radar & Bar comparisons + staff score evaluation form |
| `/certificates/<cert_code>/` | `certificate_detail` | Public | Verifiable completion certificate view |
| `/network/` | `peer_network` | Login | Cohort leaderboard, domain filter, and smart mentor suggestions |
| `/peers/<username>/` | `peer_profile` | Login | Peer skill overlay, enrollments, articles, and certificates |
| `/peers/<username>/follow/` | `toggle_follow` | Login | Follow/unfollow peer (`POST`) |
| `/profile/settings/` | `profile_settings` | Login | Update headline, bio, target track, weekly goal, and visibility |
| `/hub/` | `knowledge_hub` | Public | Search and filter technical playbooks & case studies |
| `/hub/new/` | `article_create` | Login | Publish a Knowledge Hub article |
| `/hub/<slug>/` | `article_detail` | Public | Article reader with related posts |
| `/register/`, `/login/`, `/logout/` | `register`, `login`, `logout` | Public | Authentication & automatic `LearnerProfile` initialization |

---

## Testing, Linting & CI/CD Pipeline

### Run Checks Locally

```bash
# 1. Flake8 critical syntax/undefined-name check (matches CI gate)
flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics

# 2. Flake8 style & complexity check (config in .flake8: max-line-length=127, max-complexity=10)
flake8 . --count --exit-zero --max-complexity=10 --max-line-length=127 --statistics

# 3. Django system & security check
python manage.py check

# 4. Run full automated unit test suite (29 tests in core_lms/tests.py)
python manage.py test
```

The test suite in [core_lms/tests.py](core_lms/tests.py) covers:
- `ModelArchitectureTests` (6 tests)
- `FormValidationTests` (7 tests)
- `ViewAndRoutingTests` (6 tests)
- `PredictiveAdvisorAndPeerTests` (5 tests)
- `InteractiveQuizLabAndCertificateTests` (2 tests)
- `InstructorAuthoringStudioTests` (3 tests)

### GitHub Actions Workflow (`.github/workflows/main.yml`)

Triggered on pushes to `main`, `master`, and `develop`, and pull requests to `main` and `master`:
1. **`lint-and-test`:** Sets up Python 3.11 with pip cache, runs Flake8 checks, runs `python manage.py check`, and executes `python manage.py test`.
2. **`docker-build-verification`** (runs only if `lint-and-test` succeeds): Validates `Dockerfile` build reproducibility with Docker Buildx (`push: false`) and validates `docker compose config`.

---

## Security & Operational Notes

- **Terraform & AWS Security Scope:** `terraform/main.tf` currently defaults both nodes to Free-Tier `t3.micro` (note `PuppetServer` JVM typically benefits from `>= 2 GB` RAM in sustained workloads), exposes ports `22`, `80`, `8000`, and `8140` with `0.0.0.0/0` CIDR rules for academic evaluation, serves HTTP on port `80` (no TLS certificate configured in Nginx), and uses local Terraform state (`*.tfstate` is gitignored). Before production use, restrict SSH/Puppet ingress to trusted CIDRs, configure HTTPS/TLS termination, and use an encrypted remote Terraform state backend (e.g., S3 + DynamoDB locking).
- **Proxy & CSRF Configuration:** `settings.py` trusts `HTTP_X_FORWARDED_PROTO: https` via `SECURE_PROXY_SSL_HEADER` and supports `CSRF_TRUSTED_ORIGINS` for reverse proxies and Render deployments.
- **Secrets Hygiene:** Never commit `.env`, `*.pem` SSH private keys, or `*.tfstate` files to version control.

---

## Author & Academic Context

- **Developer:** Tushar Thakur (Registration No: `12321168`)
- **Institution:** School of AI and Emerging Technologies, Lovely Professional University
- **Course Context:** `INT333` — DevOps Advance Configuration Management
- **Repository:** [Tushar1813/Capacity-Connect-Application](https://github.com/Tushar1813/Capacity-Connect-Application.git)
