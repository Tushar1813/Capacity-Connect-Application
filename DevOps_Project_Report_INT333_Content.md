# INT333: DEVOPS ADVANCE CONFIGURATION MANAGEMENT — PROJECT REPORT CONTENT

**Project Title:** Automated Infrastructure Provisioning, Containerization, and Declarative Configuration Management of Capacity Connect Portal Using AWS, Terraform, Docker, GitHub Actions, and Puppet  
**Course:** DevOps Advance Configuration Management (`INT333`)  
**Student Name:** Tushar Thakur  
**Registration No.:** 12321168 | **Roll No.:** 48 | **Section:** K402314  
**Department / School:** School of AI and Emerging Technologies, Lovely Professional University, Phagwara, Punjab  

*(Formatting Note for Microsoft Word / Google Docs: Paper Size: A4 | Font: Times New Roman | Main Headings: 16 pt Bold | Subheadings: 14 pt Bold | Body Text: 12 pt | Line Spacing: 1.5 | Alignment: Justified | Margins: 1 inch | Page Numbering: Bottom Centre)*

---

## 1. Acknowledgement

I express my sincere gratitude to `[Faculty Name]`, School of AI and Emerging Technologies, Lovely Professional University, Phagwara, for their continuous guidance, constructive technical reviews, and academic mentorship throughout the completion of this project under the course **INT333: DevOps Advance Configuration Management**. Their structured evaluation checkpoints helped bridge conceptual DevOps principles with practical cloud and configuration management execution.

I am also grateful to the university administration and departmental faculty for providing the academic framework and technical foundation that enabled hands-on experimentation with cloud provisioning, container orchestration, and automated server configuration. Finally, I extend my appreciation to my peers and family for their encouragement and thoughtful feedback during debugging, validation, and report compilation.

---

## 2. Abstract

Modern web application delivery often suffers from environment inconsistencies, manual server configuration errors, and progressive configuration drift across development, testing, and production hosts. This project presents the automated provisioning, containerization, continuous integration, and declarative configuration management of **Capacity Connect**, a Django-based Digital Capacity Building and Learning Management Portal, developed for course INT333 (DevOps Advance Configuration Management). The primary objectives were to eliminate manual infrastructure setup, enforce strict code quality gates, achieve runtime parity, and guarantee idempotent server state convergence. The implementation integrates **Git** and **GitHub** for source control, **GitHub Actions** for automated CI pipelines (Flake8 linting, Django system checks, 19 unit tests, and Docker build validation), **Docker** and **Docker Compose** for multi-container Django and MySQL 8.0 orchestration, **Terraform** for provisioning an isolated Amazon Web Services (AWS) Virtual Private Cloud, security group, and two Ubuntu 22.04 LTS EC2 instances, and **Puppet** (Master-Agent architecture) for automated server configuration. Through Puppet manifest `site.pp`, the production agent node autonomously provisions Python virtual environments, deploys the Django application, manages a systemd-supervised Gunicorn WSGI daemon (3 workers), and configures an Nginx reverse proxy on port 80. Experimental execution verified all 19 unit tests passing with zero Flake8 syntax errors, automated container composition, and full Puppet catalog convergence in 53.76 seconds, establishing a reproducible, auditable DevOps pipeline.

---

## 3. Introduction

In contemporary software engineering, writing functional application code represents only part of delivering a dependable digital system. Equal engineering discipline is required to provision host servers, configure runtime libraries, verify code quality prior to integration, and keep production environments predictable over time. **DevOps** addresses this requirement by uniting software development (Dev) and IT operations (Ops) through automation, version-controlled infrastructure, continuous integration, and collaborative delivery pipelines.

A central pillar of mature DevOps operations is **Automated Configuration Management** paired with **Infrastructure as Code (IaC)**. Historically, system administrators configured servers manually via interactive SSH sessions—installing packages, editing web server rules, and adjusting service scripts by hand. While manageable for a single prototype host, manual administration quickly breaks down as systems evolve: small untracked modifications introduce **configuration drift**, making staging and production servers behave differently from developer machines ("it works on my machine" failures). Declarative tools such as **Terraform** and **Puppet** eliminate this fragility by expressing cloud resources and operating-system states as versioned, testable code files that converge machines to an identical baseline automatically.

The selected project, **Capacity Connect**, is a full-stack Digital Capacity Building and Learning Management Portal built with Python 3.11 and Django 5.1.15. At the application layer, Capacity Connect manages course curricula, sequential learning modules, module quizzes, user enrollments, multi-dimensional organizational competency scores (visualized with Chart.js radar and bar charts), and a technical Knowledge Hub. To transition this application from local development to reliable cloud hosting without manual intervention, this project constructs an end-to-end DevOps workflow encompassing source code versioning (Git/GitHub), automated quality verification (GitHub Actions), multi-container runtime packaging (Docker and Docker Compose), programmatic AWS cloud provisioning (Terraform), and Master-Agent node convergence (Puppet orchestrating Nginx and Gunicorn on Ubuntu 22.04 LTS).

---

## 4. Problem Statement

Deploying and maintaining multi-tier web applications such as a Learning Management System across cloud environments introduces several critical operational bottlenecks when handled through traditional manual workflows:

1. **Environment Mismatch and Dependency Conflicts:** Applications relying on specific Python interpreters, database drivers (`PyMySQL`, `cryptography`), and static file handlers (`WhiteNoise`) frequently fail when moved from a Windows developer workstation to a Linux cloud host unless runtime dependencies are isolated or declaratively provisioned.
2. **Configuration Drift Across Servers:** Ad-hoc SSH commands executed during maintenance leave undocumented changes in system packages, directory ownership (`www-data`), systemd unit definitions, or Nginx virtual host files, causing unpredictable failures and difficult rollbacks.
3. **Lack of Automated Quality Verification:** Without an automated Continuous Integration pipeline, syntax errors, broken imports, or regressions in form validation and database logic can enter the primary branch undetected.
4. **Slow, Error-Prone Cloud Provisioning:** Manually clicking through cloud consoles to build Virtual Private Clouds (VPCs), subnets, route tables, and firewall ports is slow, non-repeatable, and prone to human misconfiguration—such as forgotten ingress ports or orphaned cloud resources that incur unnecessary billing.

Automation is therefore essential to guarantee **repeatability, speed, and idempotency**. By codifying infrastructure in Terraform, runtime containers in Docker, verification gates in GitHub Actions, and OS-level server convergence in Puppet, every deployment step becomes self-documenting, auditable, and resilient against manual error.

### Limitations of the Existing (Manual) Approach
- Zero version history or peer-review visibility for server and firewall changes.
- High mean time to recovery (MTTR) when rebuilding a corrupted or terminated host.
- Difficulty replicating an identical MySQL-backed environment on new team machines.
- Inability to verify test suites and container builds automatically on every Git commit.

---

## 5. Objectives

The specific, measurable objectives established for this project are:

1. **Automate Cloud Infrastructure Provisioning:** Codify a complete AWS networking and compute topology—comprising a dedicated VPC (`10.0.0.0/16`), public subnet (`10.0.1.0/24`), security group (ports 22, 80, 8000, and 8140), and two Ubuntu 22.04 LTS EC2 instances—using HashiCorp Terraform with zero manual console provisioning.
2. **Enforce Idempotent Configuration Management:** Implement a Puppet Master-Agent architecture over SSL (port 8140) to declaratively install system packages, deploy the application repository, manage a systemd Gunicorn service (3 workers), and configure an Nginx reverse proxy on port 80 with zero configuration drift.
3. **Establish Automated Continuous Integration Gates:** Build a two-stage GitHub Actions pipeline that blocks defective commits by enforcing Flake8 static code checks, Django security checks, 100% pass rates across all 19 automated unit tests, and reproducible Docker image build verification.
4. **Guarantee Runtime Parity via Containerization:** Encapsulate the Django 5.1.15 application (`python:3.11-slim`) and relational MySQL 8.0 database using `Dockerfile` and `docker-compose.yml` with automated health checks (`mysqladmin ping`) and persistent storage volumes.
5. **Validate Operational Reliability and Document System Boundaries:** Verify end-to-end deployment functionality across local, containerized, and AWS EC2 environments while explicitly documenting system constraints, security trade-offs, and resource limits (`t3.micro` compute profile, HTTP-only exposure, and local state boundaries).

---

## 6. Tools and Technologies Used

Only tools and platforms directly implemented and verified in the project codebase are documented below.

| Tool / Technology | Purpose | Role in This Project |
| :--- | :--- | :--- |
| **Git & GitHub** | Distributed version control and remote source code hosting | Tracks atomic commits on branch `main` and hosts the project repository (`Tushar1813/Capacity-Connect-Application.git`), serving as the single source of truth for CI runners and Puppet deployment. |
| **GitHub Actions** | Cloud-hosted CI/CD workflow automation engine | Executes `.github/workflows/main.yml` on `push` and `pull_request`, running Job 1 (Flake8 linting, `manage.py check`, 19 unit tests) and Job 2 (Docker Buildx image build check and Compose config validation). |
| **Docker & Docker Compose** | Application containerization and multi-container orchestration | `Dockerfile` builds a `python:3.11-slim` image running Gunicorn on port 8000; `docker-compose.yml` orchestrates `web` and `db` (`mysql:8.0`) services over bridge network `capacity_net` with `mysql_data` volume persistence. |
| **HashiCorp Terraform (`>= 1.5.0`)** | Declarative Infrastructure as Code (IaC) provisioning | `terraform/main.tf`, `variables.tf`, and `outputs.tf` automate AWS VPC, subnet, Internet Gateway, route table, security group, and two EC2 instances (`puppet_master` and `puppet_agent`). |
| **Amazon Web Services (AWS)** | On-demand public cloud compute and networking platform | Hosts the isolated VPC (`10.0.0.0/16`) in `us-east-1` and runs two Ubuntu 22.04 LTS `t3.micro` EC2 instances for Puppet Master and Puppet Agent production hosting. |
| **Puppet (Master-Agent)** | Declarative configuration management and state enforcement | Puppet Master serves compiled catalogs from `puppet/site.pp` over port 8140; Puppet Agent enforces package state, clones the app, creates the `venv`, and supervises Gunicorn and Nginx services. |
| **Linux (Ubuntu 22.04 LTS) & Systemd** | Production server operating system and daemon manager | Provides the cloud host environment (`ubuntu-jammy-22.04-amd64-server-*`) and supervises `capacity_connect.service` with automatic restart (`Restart=always`, `RestartSec=3`). |
| **Nginx** | High-performance HTTP reverse proxy and static file server | Listens on public port 80, serves static files from `/var/www/capacity_connect/staticfiles/`, and proxies dynamic traffic to Gunicorn on `127.0.0.1:8000`. |
| **Python 3.11, Django 5.1.15, Gunicorn & WhiteNoise** | Application runtime, web framework, WSGI server, and static handler | Powers the Capacity Connect LMS portal (`core_lms`), serves WSGI worker processes (`--workers 3`), and compresses/serves static assets cleanly without external CDN storage. |
| **MySQL 8.0 & SQLite3** | Relational database management systems | SQLite3 (`db.sqlite3`) provides zero-config storage for local development, CI unit tests, and initial EC2 convergence; MySQL 8.0 (`PyMySQL`) serves containerized multi-tier deployments (`USE_MYSQL=True`). |
| **Flake8 (`>= 7.0.0`)** | Static Python code quality and syntax linter | Enforces syntax correctness (`E9,F63,F7,F82`) and complexity limits (`max-complexity=10`, `max-line-length=127`) during CI checks via `.flake8`. |

### Detailed Functional Role of Core Tools

- **Git and GitHub:** Maintain complete traceability across application code, Terraform HCL manifests, Dockerfiles, and Puppet configurations. Branch `main` triggers automated validation workflows and acts as the pull source for production EC2 deployment.
- **GitHub Actions:** Operates on `ubuntu-latest` runners with Python 3.11 and pip caching. By separating `lint-and-test` from `docker-build-verification` via `needs: [lint-and-test]`, broken code never proceeds to container packaging.
- **Docker and Docker Compose:** Eliminate platform divergence between Windows development machines and Linux production servers. The `db` container exposes a health probe (`mysqladmin ping`) so the Django `web` container waits until MySQL is fully initialized before running `migrate` and `seed_data.py`.
- **Terraform & AWS:** Provision deterministic networking and compute infrastructure using `hashicorp/aws ~> 5.0`. Terraform queries Canonical's official owner ID (`099720109477`) for the newest Ubuntu 22.04 LTS AMI and prints direct SSH and HTTP outputs upon completion.
- **Puppet Master-Agent:** Separates centralized policy definition (`puppetserver` on the Master node) from autonomous execution (`puppet-agent` on the Agent node). Mutual trust is established via SSL certificates on TCP port 8140, ensuring idempotent convergence so repeated runs never break an already compliant server.

### System Specifications & Operational Scope Summary

| Specification Parameter | Implemented Value / Limit |
| :--- | :--- |
| **Application Stack** | Python 3.11, Django 5.1.15 (`>=5.0.0,<5.2.0`), Gunicorn (`--workers 3`, `--timeout 120`), WhiteNoise |
| **Automated Test Coverage** | 19 unit tests in `core_lms/tests.py` (6 Model, 7 Form, 6 View/Auth tests) |
| **CI Pipeline Scope** | Flake8 + Django `check` + 19 tests + Docker Buildx build (`push: false`) + `docker compose config` |
| **AWS Region & Network** | `us-east-1` (`us-east-1a`), VPC `10.0.0.0/16`, Public Subnet `10.0.1.0/24` |
| **EC2 Compute Profile** | `t3.micro` for both Puppet Master and Puppet Agent (AWS Free Tier constrained) |
| **Exposed Security Ports** | TCP `22` (SSH), `80` (Nginx HTTP), `8000` (Gunicorn WSGI), `8140` (Puppet Master) |
| **Database Switching** | SQLite3 default (`USE_MYSQL=False`); MySQL 8.0 in Docker Compose (`USE_MYSQL=True`) |
| **Known System Limits** | HTTP-only (no SSL/TLS on port 80), permissive `0.0.0.0/0` SG rules, local `.tfstate`, no Nagios/alerting daemon installed, single-node architecture without load balancing |

---

## 7. System Architecture / Workflow

### Architectural Interaction Diagram

```text
+-----------------------------------------------------------------------------+
|                         1. DEVELOPER WORKSTATION                            |
|   Codebase: Django 5.1.15 (core_lms), Dockerfile, Terraform HCL, site.pp    |
+--------------------------------------+--------------------------------------+
                                       |  git push origin main
                                       v
+-----------------------------------------------------------------------------+
|                    2. SOURCE CONTROL & CI PIPELINE (GITHUB)                 |
|  Repo: Tushar1813/Capacity-Connect-Application.git                          |
|  GitHub Actions (.github/workflows/main.yml):                               |
|   [Job 1: lint-and-test] --> Flake8 + manage.py check + 19 Unit Tests       |
|   [Job 2: docker-build-verification] --> Docker Build + Compose Config      |
+-------------------+------------------------------------+--------------------+
                    |                                    |
     (Containerized Path)                       (Cloud IaC + CM Path)
                    v                                    v
+-----------------------------------+   +-------------------------------------+
|   3A. DOCKER COMPOSE STACK        |   |   3B. TERRAFORM (AWS IaC)           |
|   Network: capacity_net (bridge)  |   |   Region: us-east-1                 |
|   +------------+   +------------+ |   |   VPC: 10.0.0.0/16 + IGW + Subnet   |
|   | web (8000) |-->| db (3306)  | |   |   SG Ports: 22, 80, 8000, 8140      |
|   | Gunicorn   |   | MySQL 8.0  | |   +------------------+------------------+
|   +------------+   +------------+ |                      | Provisions 2 EC2s
+-----------------------------------+                      v
                                        +-------------------------------------+
                                        |   4. PUPPET MASTER-AGENT (AWS EC2)  |
                                        |                                     |
                                        |   [Puppet Master EC2 (t3.micro)]    |
                                        |   Host: puppetmaster...internal     |
                                        |   Manifest: puppet/site.pp          |
                                        |            |                        |
                                        |            | SSL Catalog (Port 8140)|
                                        |            v                        |
                                        |   [Puppet Agent EC2 (t3.micro)]     |
                                        |   Host: puppetagent...internal      |
                                        |   1. apt-get update & git clone     |
                                        |   2. venv + pip + migrate + seed    |
                                        |   3. systemd: capacity_connect:8000 |
                                        |   4. Nginx Reverse Proxy (Port 80)  |
                                        +------------------+------------------+
                                                           | HTTP Traffic (:80)
                                                           v
                                        +-------------------------------------+
                                        |         5. END-USER BROWSER         |
                                        |   http://<PUPPET_AGENT_PUBLIC_IP>/  |
                                        +-------------------------------------+
```

### Step-by-Step Project Workflow

1. **Application Development & Verification:** The Capacity Connect web application is developed locally in Python 3.11 inside an isolated virtual environment (`venv`), following Django's Model-View-Template pattern with `core_lms` housing models, custom `clean()` form validations, admin classes, and 19 automated unit tests.
2. **Version Control & CI Quality Gate:** Code commits are pushed to the `main` branch on GitHub. GitHub Actions automatically launches an `ubuntu-latest` runner, installs `requirements.txt`, enforces Flake8 rules via `.flake8`, executes `python manage.py check`, runs `python manage.py test`, builds the Docker image to verify container packaging, and validates `docker compose config`.
3. **Containerized Multi-Tier Execution (Local / Staging):** Using `docker compose up --build`, Docker initializes the `mysql:8.0` container (`capacity_connect_db`) with a persistent `mysql_data` volume. Once its `mysqladmin ping` healthcheck succeeds, the Django container (`capacity_connect_web`) connects via `PyMySQL`, runs migrations and seeding, and starts Gunicorn on port 8000.
4. **Cloud Infrastructure Provisioning (Terraform):** Running `terraform init`, `terraform plan`, and `terraform apply` inside `terraform/` creates an isolated AWS VPC (`10.0.0.0/16`), Internet Gateway, public subnet (`10.0.1.0/24`), route table, security group (`capacity-connect-devops-sg`), and two Ubuntu 22.04 LTS EC2 nodes (`CapacityConnect-Puppet-Master` and `CapacityConnect-Puppet-Agent-Production`).
5. **Puppet Trust Handshake:** `puppetserver` is installed and started on the Puppet Master node with `puppet/site.pp` placed in the production manifests path. The Puppet Agent node installs `puppet-agent`, points its `puppet.conf` server setting to the Master, and initiates an SSL certificate signing request (`puppet agent -t`), which the Master approves via `puppetserver ca sign`.
6. **Declarative Node Convergence & Service Exposure:** Upon certificate approval, `puppet agent -t` pulls the compiled catalog from port 8140 and executes six declarative stages: updating APT, installing Python/Git/Nginx, cloning the GitHub repository into `/var/www/capacity_connect`, building the Python virtualenv and migrating SQLite, registering `capacity_connect.service` under systemd (Gunicorn on `127.0.0.1:8000`), and configuring Nginx on public port 80 to proxy user requests seamlessly.

---

## 8. Implementation

### 8.1 Application Configuration and Dependency Packaging

All Python runtime, WSGI, static asset, database, and linting packages are pinned in `requirements.txt`:

```text
# Capacity Connect - Core Dependencies
asgiref>=3.8.1
Django>=5.0.0,<5.2.0
gunicorn>=22.0.0
whitenoise>=6.6.0
PyMySQL>=1.1.0
cryptography>=42.0.0
python-dotenv>=1.0.1
flake8>=7.0.0
```

In `capacity_connect/settings.py`, database connectivity adapts dynamically using environment variables so the exact same codebase runs on SQLite3 during CI unit testing and local execution, and switches seamlessly to MySQL 8.0 inside Docker Compose:

```python
USE_MYSQL = os.environ.get('USE_MYSQL', 'False').lower() in ('true', '1', 'yes')

if USE_MYSQL:
    import pymysql
    pymysql.install_as_MySQLdb()

    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.mysql',
            'NAME': os.environ.get('MYSQL_DATABASE', 'capacity_connect_db'),
            'USER': os.environ.get('MYSQL_USER', 'root'),
            'PASSWORD': os.environ.get('MYSQL_PASSWORD', 'rootpassword'),
            'HOST': os.environ.get('MYSQL_HOST', '127.0.0.1'),
            'PORT': os.environ.get('MYSQL_PORT', '3306'),
            'OPTIONS': {'charset': 'utf8mb4'},
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }
```

Local setup and verification commands executed:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py makemigrations core_lms
python manage.py migrate
python seed_data.py
python manage.py test
```

### 8.2 Docker Containerization & Multi-Container Orchestration

The `Dockerfile` creates a lean Debian-based Python 3.11 runtime image, installs native MySQL build headers (`default-libmysqlclient-dev`), aggregates WhiteNoise static assets, and launches Gunicorn with 3 workers on port 8000:

```dockerfile
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DEBIAN_FRONTEND=noninteractive

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    default-libmysqlclient-dev \
    pkg-config \
    netcat-traditional \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /app/
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

COPY . /app/
RUN python manage.py collectstatic --noinput || true

EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "3", "--timeout", "120", "capacity_connect.wsgi:application"]
```

To orchestrate the web tier alongside a persistent MySQL 8.0 database, `docker-compose.yml` links `web` and `db` on an isolated `capacity_net` bridge network:

```yaml
version: '3.8'

services:
  db:
    image: mysql:8.0
    container_name: capacity_connect_db
    restart: always
    environment:
      MYSQL_DATABASE: capacity_connect_db
      MYSQL_USER: cc_user
      MYSQL_PASSWORD: cc_secure_password_2026
      MYSQL_ROOT_PASSWORD: cc_root_secure_password_2026
    ports:
      - "3306:3306"
    volumes:
      - mysql_data:/var/lib/mysql
    networks:
      - capacity_net
    healthcheck:
      test: ["CMD", "mysqladmin", "ping", "-h", "localhost", "-u", "root", "-pcc_root_secure_password_2026"]
      interval: 5s
      timeout: 5s
      retries: 12

  web:
    build: .
    container_name: capacity_connect_web
    restart: unless-stopped
    command: >
      sh -c "while ! nc -z db 3306; do sleep 2; done;
             python manage.py migrate;
             python seed_data.py;
             gunicorn --bind 0.0.0.0:8000 --workers 3 --timeout 120 capacity_connect.wsgi:application"
    ports:
      - "8000:8000"
    environment:
      - USE_MYSQL=True
      - MYSQL_DATABASE=capacity_connect_db
      - MYSQL_USER=cc_user
      - MYSQL_PASSWORD=cc_secure_password_2026
      - MYSQL_HOST=db
      - MYSQL_PORT=3306
    depends_on:
      db:
        condition: service_healthy
    networks:
      - capacity_net
```

A `.dockerignore` file excludes `venv/`, `db.sqlite3`, `.git/`, `terraform/`, `puppet/`, and documentation artifacts so container build contexts remain minimal.

### 8.3 Source Control & GitHub Actions CI Pipeline

Code quality and test verification are automated in `.github/workflows/main.yml` using two sequential jobs:

```yaml
name: Capacity Connect CI/CD Pipeline

on:
  push:
    branches: [ main, master, develop ]
  pull_request:
    branches: [ main, master ]

jobs:
  lint-and-test:
    name: Code Linting & Automated Django Unit Tests
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
          cache: 'pip'
      - run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt
      - run: |
          flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
          flake8 . --count --exit-zero --max-complexity=10 --max-line-length=127 --statistics
      - run: python manage.py check
      - run: python manage.py test

  docker-build-verification:
    name: Container Build & Compose Orchestration Check
    needs: [lint-and-test]
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: docker/setup-buildx-action@v3
      - uses: docker/build-push-action@v5
        with:
          context: .
          file: ./Dockerfile
          push: false
          tags: capacity-connect:latest
      - run: docker compose config
```

To prevent Flake8 from scanning third-party packages or auto-generated migration files, `.flake8` defines explicit exclusions:

```ini
[flake8]
exclude =
    .git,
    __pycache__,
    venv,
    env,
    core_lms/migrations,
    staticfiles
max-line-length = 127
max-complexity = 10
ignore = E501, W503
```

### 8.4 AWS Infrastructure Provisioning with Terraform

Terraform configuration is modularized across `terraform/main.tf`, `terraform/variables.tf`, and `terraform/outputs.tf`.

- **`terraform/variables.tf`:** Defines `aws_region` (`us-east-1`), `key_name` (`capacity_connect_key`), and instance sizes `master_instance_type` and `agent_instance_type` (both set to `t3.micro` to remain within AWS Free Tier constraints).
- **`terraform/main.tf`:** Queries the latest Canonical Ubuntu 22.04 LTS AMI (`099720109477`), provisions VPC `10.0.0.0/16`, Internet Gateway, public subnet `10.0.1.0/24`, route table, security group `capacity-connect-devops-sg` opening TCP ports `22`, `80`, `8000`, and `8140`, and deploys two EC2 instances with `user_data` setting internal hostnames (`puppetmaster.capacityconnect.internal` and `puppetagent.capacityconnect.internal`).

Key excerpt from `terraform/main.tf`:

```hcl
resource "aws_security_group" "devops_sg" {
  name        = "capacity-connect-devops-sg"
  description = "Permits SSH, HTTP, Gunicorn, and Puppet Master-Agent traffic"
  vpc_id      = aws_vpc.capacity_vpc.id

  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  ingress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  ingress {
    from_port   = 8000
    to_port     = 8000
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  ingress {
    from_port   = 8140
    to_port     = 8140
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}
```

Execution commands run in PowerShell:

```powershell
cd terraform
terraform init
terraform validate
terraform plan
terraform apply -auto-approve
terraform output
```

Upon completion, `terraform/outputs.tf` exports `puppet_master_public_ip`, `puppet_master_private_ip`, `puppet_agent_public_ip`, pre-formatted SSH connection commands, and `web_portal_url`.

### 8.5 Puppet Master-Agent Configuration Management

On the Puppet Master EC2 instance, `puppetserver` is installed and configured with `puppet/site.pp` copied to `/etc/puppetlabs/code/environments/production/manifests/site.pp`. On the Puppet Agent instance, `puppet-agent` is installed and pointed toward the Master via `puppet config set server`.

Certificate signing workflow executed across Master and Agent:

```bash
# On Puppet Agent: Request SSL certificate from Master
sudo /opt/puppetlabs/bin/puppet agent -t

# On Puppet Master: Inspect and sign the Agent's CSR
sudo /opt/puppetlabs/bin/puppetserver ca list
sudo /opt/puppetlabs/bin/puppetserver ca sign --all

# On Puppet Agent: Pull compiled catalog and enforce server state
sudo /opt/puppetlabs/bin/puppet agent -t
```

Core manifest excerpt from `puppet/site.pp`:

```puppet
node default {

  exec { 'apt_update':
    command => '/usr/bin/apt-get update -y',
    path    => ['/usr/bin', '/bin'],
    timeout => 300,
  }

  package { ['python3', 'python3-pip', 'python3-venv', 'git', 'nginx']:
    ensure  => installed,
    require => Exec['apt_update'],
  }

  file { '/var/www/capacity_connect':
    ensure  => directory,
    owner   => 'www-data',
    group   => 'www-data',
    mode    => '0755',
    require => Package['nginx'],
  }

  exec { 'deploy_capacity_connect':
    command => '/bin/bash -c "
      set -e
      if [ ! -f /var/www/capacity_connect/manage.py ]; then
        rm -rf /var/www/capacity_connect/* /var/www/capacity_connect/.[!.]* || true
        git clone https://github.com/Tushar1813/Capacity-Connect-Application.git /var/www/capacity_connect
      fi
      if [ ! -d /var/www/capacity_connect/venv ]; then
        python3 -m venv /var/www/capacity_connect/venv
      fi
      /var/www/capacity_connect/venv/bin/pip install --upgrade pip
      /var/www/capacity_connect/venv/bin/pip install -r /var/www/capacity_connect/requirements.txt
      /var/www/capacity_connect/venv/bin/python /var/www/capacity_connect/manage.py migrate --noinput
      /var/www/capacity_connect/venv/bin/python /var/www/capacity_connect/manage.py collectstatic --noinput || true
      if [ -f /var/www/capacity_connect/seed_data.py ]; then
        /var/www/capacity_connect/venv/bin/python /var/www/capacity_connect/seed_data.py || true
      fi
      chown -R www-data:www-data /var/www/capacity_connect
    "',
    path    => ['/usr/bin', '/usr/local/bin', '/bin'],
    creates => '/var/www/capacity_connect/manage.py',
    require => [Package['python3-venv'], Package['git'], File['/var/www/capacity_connect']],
  }

  file { '/etc/systemd/system/capacity_connect.service':
    ensure  => file,
    mode    => '0644',
    content => "[Unit]
Description=Gunicorn WSGI daemon for Capacity Connect LMS Portal
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/capacity_connect
ExecStart=/var/www/capacity_connect/venv/bin/gunicorn --workers 3 --bind 127.0.0.1:8000 capacity_connect.wsgi:application
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
",
    notify  => Exec['systemd_daemon_reload'],
    require => Exec['deploy_capacity_connect'],
  }

  service { 'capacity_connect':
    ensure    => running,
    enable    => true,
    require   => [File['/etc/systemd/system/capacity_connect.service'], Exec['systemd_daemon_reload']],
    subscribe => File['/etc/systemd/system/capacity_connect.service'],
  }

  file { '/etc/nginx/sites-available/capacity_connect':
    ensure  => file,
    mode    => '0644',
    content => "server {
    listen 80;
    server_name _;
    client_max_body_size 50M;
    location /static/ { alias /var/www/capacity_connect/staticfiles/; }
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
}
",
    require => Package['nginx'],
  }

  service { 'nginx':
    ensure    => running,
    enable    => true,
    require   => Package['nginx'],
    subscribe => File['/etc/nginx/sites-available/capacity_connect'],
  }
}
```

Service validation commands executed on the Agent node:

```bash
sudo nginx -t
sudo systemctl restart nginx
sudo systemctl status capacity_connect --no-pager
curl -I http://localhost
```

### 8.6 Technical Specifications and System Limits

While the pipeline delivers complete end-to-end automation, careful documentation of its operational boundaries is essential:

1. **Compute Instance Memory Boundary (`t3.micro`):** Although `variables.tf` notes that Puppet Server's JVM generally benefits from at least 2 GB of RAM (`t3.medium`), both `master_instance_type` and `agent_instance_type` are configured to `t3.micro` (1 GiB RAM) to stay compatible with AWS Free Tier limits, restricting concurrent agent scaling on the Master node.
2. **Permissive Network Security & HTTP-Only Transport:** `devops_sg` opens ports `22`, `80`, `8000`, and `8140` to `0.0.0.0/0` for flexible evaluation across changing network connections, and Nginx serves unencrypted HTTP on port 80 without TLS/HTTPS certificates. Furthermore, `settings.py` defaults to `ALLOWED_HOSTS = ['*']` and `DEBUG = True` unless overridden via environment variables.
3. **Database Architecture Split:** Containerized deployments via `docker-compose.yml` activate MySQL 8.0 (`USE_MYSQL=True`), whereas the Puppet-managed AWS EC2 instance runs against local `db.sqlite3` inside `/var/www/capacity_connect` rather than an external managed RDS MySQL server.
4. **CI-Only GitHub Actions Scope:** `.github/workflows/main.yml` validates linting, unit testing, and Docker image compilation (`push: false`), meaning automated pushes to a container registry or automated webhook triggers to EC2 are outside the current pipeline.
5. **Local Terraform State & Ephemeral Public IPs:** Infrastructure state is recorded locally in `terraform/terraform.tfstate` rather than an S3 remote backend with DynamoDB locking, and EC2 instances rely on dynamic public IPs instead of static Elastic IPs.
6. **Absence of Active Telemetry Daemon:** Continuous monitoring tools such as Nagios Core/NRPE or Prometheus are not deployed in the current infrastructure; verification relies on `systemctl` status checks, `nginx -t`, and HTTP probing.

---

## 9. Results and Screenshots

*(Insert your captured screenshots beneath each numbered figure caption below and confirm that each matches your academic report layout.)*

**Figure 1:** Local Django project initialization, database migration execution, and automated test suite passing all 19 unit tests (`Ran 19 tests in 8.857s — OK`) in VS Code PowerShell.  
`[Insert screenshot here]`  
*Demonstration:* Confirms that the Capacity Connect MVT architecture, 6 relational ORM models, custom ModelForm validations, and authentication guards operate without errors prior to containerization or cloud deployment.

**Figure 2:** `Dockerfile` and `docker-compose.yml` container orchestration definitions inside VS Code Explorer.  
`[Insert screenshot here]`  
*Demonstration:* Shows multi-tier containerization linking the Gunicorn Django service (`web`) and MySQL 8.0 (`db`) across bridge network `capacity_net` with automated healthchecks.

**Figure 3:** GitHub repository and GitHub Actions workflow execution showing successful completion of `Code Linting & Automated Django Unit Tests` and `Container Build & Compose Orchestration Check`.  
`[Insert screenshot here]`  
*Demonstration:* Verifies that every commit to `main` passes Flake8 static analysis, Django system checks, automated unit tests, and Docker build reproducibility cleanly.

**Figure 4:** Terraform provider initialization (`terraform init`) and configuration validation (`terraform validate`) inside the `terraform/` directory.  
`[Insert screenshot here]`  
*Demonstration:* Confirms installation of `hashicorp/aws` (`~> 5.0`) and syntactic validity of the AWS VPC, Security Group, and EC2 specifications.

**Figure 5:** Terraform execution plan (`terraform plan`) comparing declared HCL resources against infrastructure state.  
`[Insert screenshot here]`  
*Demonstration:* Shows deterministic resource evaluation across the VPC, subnet, security group (ports 22, 80, 8000, 8140), and two EC2 nodes.

**Figure 6:** Terraform provisioning completion (`terraform apply -auto-approve`) displaying generated public IPs, Master private IP, SSH commands, and web endpoint outputs.  
`[Insert screenshot here]`  
*Demonstration:* Confirms automated creation of AWS resources without manual AWS Console configuration.

**Figure 7:** AWS Management Console EC2 Dashboard showing `CapacityConnect-Puppet-Master` and `CapacityConnect-Puppet-Agent-Production` in running state.  
`[Insert screenshot here]`  
*Demonstration:* Validates live provisioning of the dual-node Master-Agent topology in AWS region `us-east-1`.

**Figure 8:** Puppet Master SSL certificate verification and signing (`puppetserver ca list` and `puppetserver ca sign --all`).  
`[Insert screenshot here]`  
*Demonstration:* Illustrates secure PKI trust establishment over TCP port 8140 between the Puppet Master and the Puppet Agent node.

**Figure 9:** Puppet Agent catalog execution (`sudo puppet agent -t`) applying `site.pp` and converging packages, application deployment, systemd service, and Nginx reverse proxy in 53.76 seconds.  
`[Insert screenshot here]`  
*Demonstration:* Proves idempotent, end-to-end declarative server configuration convergence without manual installation scripts.

**Figure 10:** Agent service validation (`sudo nginx -t`, `sudo systemctl status capacity_connect`) and live Capacity Connect portal rendered in the browser via Nginx on port 80 (`http://<PUPPET_AGENT_PUBLIC_IP>/`).  
`[Insert screenshot here]`  
*Demonstration:* Confirms live public accessibility of the Capacity Connect Dashboard, Competency Matrix charts, and course player served over Nginx and Gunicorn.

---

## 10. Challenges Faced

During practical implementation across local Windows environments, CI runners, AWS provisioning, and Puppet orchestration, six distinct technical issues were encountered and resolved:

1. **AWS Credential Resolution & IMDS Timeout Error in Terraform:**  
   *Issue:* Running `terraform plan` initially failed with `Error: No valid credential sources found` followed by a timeout querying `http://169.254.169.254/latest/meta-data/iam/security-credentials/`. Because Terraform could not find local AWS keys, it attempted to reach the EC2 Instance Metadata Service (IMDS), which is unreachable from a local Windows workstation.  
   *Resolution:* Exported valid AWS IAM access keys (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_DEFAULT_REGION`) into the PowerShell session environment and adjusted instance types in `terraform/variables.tf` to `t3.micro` for Free Tier compliance.

2. **Flake8 Linter Scanning Virtual Environment Packages:**  
   *Issue:* Executing `flake8 .` initially crawled `venv/Lib/site-packages/`, flagging false-positive undefined symbols inside third-party dependencies (`F821 undefined name 'unicode'`) and stalling pipeline verification.  
   *Resolution:* Authored a `.flake8` configuration file explicitly excluding `.git`, `__pycache__`, `venv`, `env`, `core_lms/migrations`, and `staticfiles`, reducing project linting errors cleanly to `0`.

3. **Systemd `status=203/EXEC` Error During Initial Puppet Convergence:**  
   *Issue:* After the initial `puppet agent -t` catalog run applied in 53.76 seconds, `systemctl status capacity_connect` entered an auto-restart failure loop with `code=exited, status=203/EXEC`. Inspecting `/var/www/capacity_connect` via `ls -la` revealed only an empty `venv/` directory without `manage.py` or `venv/bin/gunicorn`. The root cause was a placeholder Git repository URL in the first draft of `site.pp` whose clone error was masked by `|| true`, causing `pip install -r requirements.txt` to be skipped.  
   *Resolution:* Updated `puppet/site.pp` with the verified repository URL (`https://github.com/Tushar1813/Capacity-Connect-Application.git`), removed error suppression via `set -e`, set the idempotency guard to `creates => '/var/www/capacity_connect/manage.py'`, deployed the codebase, installed requirements, executed `migrate`, `seed_data.py`, and `collectstatic`, assigned `www-data` permissions, and restarted `capacity_connect.service`.

4. **External Browser Timeout (`ERR_CONNECTION_TIMED_OUT`) on AWS Public IP:**  
   *Issue:* Even after `nginx -t` passed and `curl -I http://localhost` responded cleanly inside the Agent SSH session, accessing the Agent's public IP from a browser hung and timed out.  
   *Resolution:* Verified that AWS Security Group inbound rules permitted HTTP port 80 from `0.0.0.0/0`, opened ports `80/tcp` and `8000/tcp` in `ufw` on Ubuntu, and explicitly entered `http://` (preventing modern browsers from auto-upgrading the request to blocked port 443 `https://`).

5. **WhiteNoise `staticfiles` Directory Warning During Unit Tests:**  
   *Issue:* Running `python manage.py test` emitted `UserWarning: No directory at: .../staticfiles/` from Django's WhiteNoise middleware handler.  
   *Resolution:* Created the `staticfiles/` target directory and integrated `python manage.py collectstatic --noinput` directly into both the `Dockerfile` and Puppet `site.pp` provisioning step.

6. **Free-Tier Compute Memory Constraint (`t3.micro` vs `t3.medium`):**  
   *Issue:* Puppet Server's Java Virtual Machine typically requests 2 GB+ RAM (`t3.medium`), which exceeds AWS Free Tier eligibility.  
   *Resolution:* Tested and adjusted `master_instance_type` to `t3.micro` in `terraform/variables.tf`, keeping cloud experimentation cost-free while documenting the single-agent concurrency limit.

---

## 11. Conclusion

This project successfully designed, automated, tested, containerized, and cloud-deployed **Capacity Connect** using an integrated DevOps and configuration management toolchain. By uniting Git/GitHub, GitHub Actions, Docker, Docker Compose, HashiCorp Terraform, Amazon Web Services, and Puppet Master-Agent architecture, every phase of software delivery—from local unit testing to live cloud reverse-proxy exposure—was transitioned from error-prone manual procedures into version-controlled automation.

Key quantitative outcomes achieved include a clean codebase passing Flake8 static checks with 0 errors, 19 automated unit tests passing across ORM models, custom ModelForms, and authentication views, verified multi-container composition with MySQL 8.0 health checks, automated AWS VPC and dual-EC2 provisioning via Terraform, and complete Puppet catalog convergence establishing Gunicorn (3 workers) behind Nginx on port 80 in 53.76 seconds. Practically, the project imparted firsthand proficiency in diagnosing systemd `203/EXEC` failures, resolving AWS IMDS and security-group timeout behaviors, managing PKI certificate signing in Puppet, and critically evaluating architectural trade-offs and system limits.

---

## 12. Future Scope

To evolve this academic deployment into an enterprise-grade production platform and directly address the current specifications and limits documented in Section 8.6, the following enhancements are planned:

1. **Continuous Infrastructure & Application Monitoring:** Deploy **Nagios Core** with NRPE plugins (or Prometheus with Grafana) on a dedicated monitoring node to track EC2 CPU, memory usage on `t3.micro`, Gunicorn worker health, and HTTP port 80 latency with automated email/Slack alerting.
2. **Security Hardening & HTTPS Encryption:** Restrict SSH port `22` ingress solely to administrator IP CIDR blocks, scope Puppet port `8140` strictly to internal VPC traffic (`10.0.0.0/16`), enforce `DEBUG=False` and specific `ALLOWED_HOSTS` domains, and automate SSL/TLS certificate provisioning on Nginx using Certbot (Let's Encrypt).
3. **Remote Terraform State & Locking:** Migrate local `terraform.tfstate` storage to an encrypted Amazon S3 bucket paired with a DynamoDB state-locking table to enable safe multi-engineer collaboration.
4. **Managed Database & High Availability on AWS:** Transition the Puppet-deployed production node from local SQLite3 to a managed **Amazon RDS MySQL 8.0** instance (`USE_MYSQL=True`), attach static Elastic IPs or an AWS Application Load Balancer, and support Auto Scaling Groups for the Django application tier.
5. **Continuous Deployment (CD) Automation:** Extend `.github/workflows/main.yml` to push verified Docker images to Amazon ECR or Docker Hub and trigger zero-downtime rolling updates on target EC2 nodes automatically upon passing CI checks.
6. **Automated Puppet Continuous Code Sync:** Replace the initial-bootstrap `creates` guard in `puppet/site.pp` with the `puppetlabs-vcsrepo` module so Puppet periodically pulls new commits from GitHub and triggers graceful Gunicorn reloads automatically.

---

## 13. References

1. Puppet, Inc. *Puppet Official Documentation — Language, Manifests, and Master-Agent Architecture*. Available at: https://www.puppet.com/docs/puppet/latest/puppet_index.html
2. HashiCorp. *Terraform AWS Provider Documentation & HCL Configuration Language*. Available at: https://registry.terraform.io/providers/hashicorp/aws/latest/docs
3. Docker, Inc. *Docker Engine, Dockerfile Reference, and Docker Compose Specification*. Available at: https://docs.docker.com/
4. GitHub, Inc. *GitHub Actions Documentation — Automating Workflows & CI Pipelines*. Available at: https://docs.github.com/en/actions
5. Amazon Web Services. *Amazon EC2 and Amazon VPC User Guides*. Available at: https://docs.aws.amazon.com/
6. Django Software Foundation. *Django 5.1 Documentation — Models, Forms, Testing, and Deployment*. Available at: https://docs.djangoproject.com/en/5.1/
7. Gunicorn & Nginx Documentation. *Deploying Gunicorn Behind an Nginx Reverse Proxy*. Available at: https://docs.gunicorn.org/en/stable/deploy.html
8. Morris, K. (2020). *Infrastructure as Code: Dynamic Systems for the Cloud Age* (2nd ed.). O'Reilly Media.
9. Kim, G., Humble, J., Debois, P., & Willis, J. (2016). *The DevOps Handbook: How to Create World-Class Agility, Reliability, and Security in Technology Organizations*. IT Revolution Press.
