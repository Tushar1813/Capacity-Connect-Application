"""
Capacity Connect - Database Seeding Script.

Seeds the database with:
- Academic Evaluator, Instructor, and Learner accounts
- 4 Multi-tiered Courses with sequential learning modules & quizzes
- Active learner enrollments with realistic syllabus progress percentages
- Multi-dimensional competency scores (for Chart.js radar & bar metrics)
- 4 Enterprise Knowledge Hub publications and technical playbooks

Run via: python seed_data.py
"""

import os
import django

# Initialize Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'capacity_connect.settings')
django.setup()

from django.contrib.auth.models import User
from django.utils import timezone
from core_lms.models import Course, Module, Quiz, Enrollment, CompetencyScore, KnowledgeArticle


def seed_database():
    print("🌱 Initiating Capacity Connect database seeding...")

    # 1. Seed Users
    # Admin superuser
    admin_user, created = User.objects.get_or_create(username='admin')
    admin_user.set_password('admin123')
    admin_user.is_staff = True
    admin_user.is_superuser = True
    admin_user.first_name = "System"
    admin_user.last_name = "Administrator"
    admin_user.email = "admin@capacityconnect.lpu.in"
    admin_user.save()
    print("  ✓ Admin User: 'admin' (password: admin123)")

    # Instructor user
    instructor, _ = User.objects.get_or_create(username='instructor1')
    instructor.set_password('instructor123')
    instructor.is_staff = True
    instructor.first_name = "Dr. Aris"
    instructor.last_name = "Thorne"
    instructor.email = "aris.thorne@capacityconnect.lpu.in"
    instructor.save()
    print("  ✓ Instructor User: 'instructor1' (password: instructor123)")

    # Learner user (Tushar Thakur)
    learner, _ = User.objects.get_or_create(username='tushar')
    learner.set_password('learner123')
    learner.first_name = "Tushar"
    learner.last_name = "Thakur"
    learner.email = "tushar.12321168@lpu.in"
    learner.save()
    print("  ✓ Learner User: 'tushar' (password: learner123)")

    # 2. Seed Courses
    c1, _ = Course.objects.get_or_create(
        code="CC-DEVOPS-401",
        defaults={
            'title': "Advanced DevOps & Cloud Infrastructure with AWS & Terraform",
            'category': 'cloud_devops',
            'level': 'advanced',
            'instructor': instructor,
            'is_published': True,
            'description': (
                "Master automated cloud delivery pipelines utilizing HashiCorp Terraform for Infrastructure as Code, "
                "orchestrate GitHub Actions CI/CD workflows, manage containerized runtimes with Docker, and ensure "
                "drift-free configuration state enforcement via Puppet Master-Agent topologies."
            )
        }
    )

    c2, _ = Course.objects.get_or_create(
        code="CC-PUPPET-301",
        defaults={
            'title': "Declarative Configuration Management with Puppet Master-Agent",
            'category': 'cloud_devops',
            'level': 'intermediate',
            'instructor': instructor,
            'is_published': True,
            'description': (
                "In-depth guide to enterprise configuration management. Learn to establish secure SSL certificate "
                "authorities, author parameterized Puppet manifests (site.pp), enforce systemd service daemons, "
                "and maintain automated configuration convergence across cloud nodes."
            )
        }
    )

    c3, _ = Course.objects.get_or_create(
        code="CC-PY-201",
        defaults={
            'title': "Enterprise Web Engineering with Python & Django 5.x",
            'category': 'software_eng',
            'level': 'intermediate',
            'instructor': instructor,
            'is_published': True,
            'description': (
                "Explore production-grade web application development adhering to Model-View-Template (MVT) architecture. "
                "Covers Django ORM query optimization, custom ModelForm validations, WhiteNoise static distribution, "
                "and robust database switching across SQLite and MySQL."
            )
        }
    )

    c4, _ = Course.objects.get_or_create(
        code="CC-SEC-101",
        defaults={
            'title': "Cybersecurity Compliance & Telemetry Monitoring with Nagios",
            'category': 'security',
            'level': 'foundational',
            'instructor': instructor,
            'is_published': True,
            'description': (
                "A comprehensive foundational course exploring proactive server health monitoring, NRPE daemon checks, "
                "AWS security group hardening, and automated incident alert dispatch mechanisms."
            )
        }
    )
    print("  ✓ Courses seeded: 4 curriculum tracks created.")

    # 3. Seed Modules & Quizzes
    # Modules for CC-DEVOPS-401
    m1_1, _ = Module.objects.get_or_create(
        course=c1, order=1,
        defaults={
            'title': "Infrastructure as Code Principles with Terraform & AWS",
            'estimated_duration': 45,
            'content': (
                "Infrastructure as Code (IaC) revolutionizes modern IT operations by treating infrastructure configurations "
                "with the same rigor and versioning as software source code. In this module, we examine declarative syntax "
                "using HashiCorp Configuration Language (HCL).\n\n"
                "Key Topics Covered:\n"
                "1. AWS Provider initialization and remote state storage\n"
                "2. Virtual Private Cloud (VPC) segmentation with custom CIDR blocks\n"
                "3. Ingress and Egress security group definitions for SSH (22), HTTP (80), Gunicorn (8000), and Puppet (8140)\n"
                "4. Programmatic EC2 compute provisioning and Elastic IP attachments\n\n"
                "Executing Terraform Workflow:\n"
                "- terraform init (Initializes plugins and backends)\n"
                "- terraform plan (Generates speculative execution plan)\n"
                "- terraform apply (Provisions real-world cloud resources)"
            )
        }
    )
    Quiz.objects.get_or_create(
        module=m1_1,
        defaults={
            'title': "Terraform & AWS Cloud Provisioning Knowledge Check",
            'passing_score': 75,
            'total_questions': 5
        }
    )

    m1_2, _ = Module.objects.get_or_create(
        course=c1, order=2,
        defaults={
            'title': "Automated CI/CD Quality Gates with GitHub Actions",
            'estimated_duration': 40,
            'content': (
                "Continuous Integration (CI) guarantees that new code increments merge cleanly without breaking existing "
                "functionality. Continuous Delivery (CD) automates the transition from tested commits to deployable artifacts.\n\n"
                "Core Pipeline Stages:\n"
                "1. Trigger: push or pull_request events on main branch\n"
                "2. Static Analysis: Flake8 syntax and PEP8 compliance checks\n"
                "3. Unit & Integration Testing: Isolated Django test runners\n"
                "4. Artifact Packaging: Docker image build validation and container registry publishing"
            )
        }
    )

    m1_3, _ = Module.objects.get_or_create(
        course=c1, order=3,
        defaults={
            'title': "Multi-Tier Container Orchestration using Docker & Docker Compose",
            'estimated_duration': 50,
            'content': (
                "Containerization provides lightweight, reproducible runtimes across all stages of the software development lifecycle.\n\n"
                "Architectural Highlights:\n"
                "- Lean multi-stage Python slim base images\n"
                "- Docker Compose multi-service definitions linking Django web workers and MySQL database servers\n"
                "- Persistent named volumes for database storage (/var/lib/mysql)\n"
                "- Healthcheck probes and automated restart policies"
            )
        }
    )

    # Modules for CC-PUPPET-301
    m2_1, _ = Module.objects.get_or_create(
        course=c2, order=1,
        defaults={
            'title': "Puppet Master-Agent Architecture & Secure SSL Handshake",
            'estimated_duration': 35,
            'content': (
                "Puppet operates on a client-server architecture where the Puppet Master acts as the central source of truth.\n\n"
                "Handshake Protocol:\n"
                "1. Puppet Agent issues a Certificate Signing Request (CSR) over port 8140\n"
                "2. Puppet Master signs the agent certificate (puppetserver ca sign)\n"
                "3. Agent securely requests compiled catalog\n"
                "4. Agent converges local system state to match compiled manifest declarations"
            )
        }
    )

    m2_2, _ = Module.objects.get_or_create(
        course=c2, order=2,
        defaults={
            'title': "Authoring Declarative Manifests (site.pp) & Systemd Service Management",
            'estimated_duration': 45,
            'content': (
                "A Puppet manifest uses declarative syntax to model system resources (packages, files, services, and users).\n\n"
                "In our production deployment manifest (site.pp), we define:\n"
                "- package { 'nginx': ensure => installed }\n"
                "- package { 'python3-pip': ensure => installed }\n"
                "- service { 'gunicorn': ensure => running, enable => true }\n"
                "- file { '/etc/nginx/sites-available/capacity_connect': ensure => file }"
            )
        }
    )

    # Modules for CC-PY-201
    m3_1, _ = Module.objects.get_or_create(
        course=c3, order=1,
        defaults={
            'title': "Django MVT Architecture & Relational ORM Mapping",
            'estimated_duration': 30,
            'content': (
                "Django's Model-View-Template architecture clearly separates data modeling, request routing logic, "
                "and client-side presentation.\n\n"
                "In Capacity Connect, the ORM establishes relational schemas between Courses, Modules, Quizzes, "
                "Enrollments, CompetencyScores, and KnowledgeArticles with referential integrity and cascading rules."
            )
        }
    )
    print("  ✓ Modules & Quizzes seeded.")

    # 4. Seed Enrollments
    # Tushar (Learner) enrollments
    Enrollment.objects.get_or_create(
        user=learner, course=c1,
        defaults={'status': 'in_progress', 'progress_percentage': 66}
    )
    Enrollment.objects.get_or_create(
        user=learner, course=c2,
        defaults={'status': 'in_progress', 'progress_percentage': 50}
    )
    Enrollment.objects.get_or_create(
        user=learner, course=c3,
        defaults={'status': 'completed', 'progress_percentage': 100, 'completed_at': timezone.now()}
    )

    # Admin enrollments
    Enrollment.objects.get_or_create(
        user=admin_user, course=c1,
        defaults={'status': 'completed', 'progress_percentage': 100, 'completed_at': timezone.now()}
    )
    Enrollment.objects.get_or_create(
        user=admin_user, course=c2,
        defaults={'status': 'in_progress', 'progress_percentage': 50}
    )
    print("  ✓ Enrollments seeded with realistic completion progress.")

    # 5. Seed Competency Scores (For Radar & Bar Visualizations)
    competencies_learner = [
        ('cloud_devops', 92.50, "Demonstrates advanced proficiency in Terraform AWS topologies and Puppet manifests."),
        ('software_eng', 88.00, "Solid command over Django 5.x MVT design patterns, clean validation, and ORM abstractions."),
        ('agile_delivery', 85.50, "Effective integration of GitHub Actions CI/CD workflows and automated test checks."),
        ('data_literacy', 78.00, "Thorough relational database schema normalization across SQLite and MySQL."),
        ('cybersecurity', 90.00, "Strong grasp of least-privilege AWS security groups, SSL certificates, and Nagios telemetry."),
    ]

    for area, score, remarks in competencies_learner:
        CompetencyScore.objects.update_or_create(
            user=learner,
            competency_area=area,
            defaults={
                'score': score,
                'evaluator': instructor,
                'remarks': remarks
            }
        )

    for area, score, remarks in competencies_learner:
        CompetencyScore.objects.update_or_create(
            user=admin_user,
            competency_area=area,
            defaults={
                'score': min(100.0, score + 4.0),
                'evaluator': instructor,
                'remarks': f"System Administrator baseline evaluation for {area}."
            }
        )
    print("  ✓ Competency Scores seeded for Chart.js analytics.")

    # 6. Seed Knowledge Hub Articles
    KnowledgeArticle.objects.get_or_create(
        slug="mastering-puppet-master-agent-convergence-aws",
        defaults={
            'title': "Mastering Puppet Master-Agent Configuration Convergence on AWS EC2",
            'author': instructor,
            'category': 'playbook',
            'is_featured': True,
            'tags': "Puppet, AWS, Configuration Management, DevOps, EC2",
            'summary': (
                "An operational playbook for configuring Puppet Master-Agent topology across Amazon EC2 instances, "
                "managing SSL trust certificates, compiling catalog manifests, and eliminating configuration drift."
            ),
            'content': (
                "In enterprise cloud environments, configuration drift occurs when individual server instances diverge from "
                "their expected baseline over time due to ad-hoc manual hotfixes, uncoordinated package updates, or variable "
                "dependency installations.\n\n"
                "1. Master Installation & Port Configuration:\n"
                "Ensure port 8140 is open on the Master's AWS security group. Install 'puppetserver' on the master node "
                "and 'puppet-agent' on all target production nodes.\n\n"
                "2. SSL Certificate Authorization:\n"
                "Run 'puppet agent -t' on the target node to dispatch the certificate signing request. On the master, "
                "inspect pending requests with 'puppetserver ca list' and approve via 'puppetserver ca sign --all'.\n\n"
                "3. Catalog Compilation:\n"
                "The agent polls the master every 30 minutes, pulls its compiled catalog, checks current state, and executes "
                "only the necessary actions to converge the state. This property of idempotency is the cornerstone of modern DevOps."
            )
        }
    )

    KnowledgeArticle.objects.get_or_create(
        slug="zero-downtime-deployments-with-docker-compose",
        defaults={
            'title': "Zero-Downtime Multi-Tier Deployments with Docker Compose and Nginx",
            'author': instructor,
            'category': 'architecture',
            'is_featured': True,
            'tags': "Docker, Docker Compose, Nginx, Gunicorn, Django",
            'summary': (
                "Architectural blueprint detailing container composition, reverse proxy routing, volume persistence, "
                "and production deployment procedures for Django applications."
            ),
            'content': (
                "Containerizing web applications bridges the historic divide between local development environments and production hosts.\n\n"
                "Key Composition Rules:\n"
                "1. Database Decoupling: Never store database files inside ephemeral container layers; utilize named volumes.\n"
                "2. Network Isolation: Connect the application and database containers through an internal bridge network.\n"
                "3. Gunicorn WSGI Optimization: Run 2-4 worker processes per CPU core for optimal request throughput.\n"
                "4. Nginx Reverse Proxy: Terminate SSL and offload static file requests directly from WhiteNoise or cached storage."
            )
        }
    )

    KnowledgeArticle.objects.get_or_create(
        slug="aws-vpc-subnetting-and-security-group-hardening",
        defaults={
            'title': "AWS VPC Subnetting and Security Group Hardening Playbook",
            'author': admin_user,
            'category': 'best_practice',
            'is_featured': False,
            'tags': "AWS, Terraform, Security, VPC, Networking",
            'summary': (
                "Best practices for provisioning hardened cloud infrastructure on AWS utilizing HashiCorp Terraform "
                "with least-privilege security group policies."
            ),
            'content': (
                "Security in the cloud starts at the networking boundary.\n\n"
                "1. Restrict Ingress Rules: Permit port 22 (SSH) strictly from administrator CIDR blocks, port 8140 from agent subnets, "
                "and expose ports 80/443 only through load balancers or verified proxies.\n"
                "2. State File Locking: Store Terraform state in encrypted Amazon S3 buckets backed by DynamoDB state locking.\n"
                "3. Automated Teardown: Easily audit and decommission test environments using 'terraform destroy'."
            )
        }
    )

    KnowledgeArticle.objects.get_or_create(
        slug="institutional-digital-capacity-building-case-study",
        defaults={
            'title': "Institutional Digital Capacity Building: A Technical Case Study",
            'author': instructor,
            'category': 'case_study',
            'is_featured': False,
            'tags': "Capacity Building, LMS, Analytics, Governance",
            'summary': (
                "Analyzing how digitized capacity-building portals streamline competency evaluation, reduce skill gaps, "
                "and improve institutional agility."
            ),
            'content': (
                "Traditional paper-based or disconnected learning environments suffer from poor visibility into employee competencies.\n\n"
                "Capacity Connect addresses this by introducing continuous evaluation matrices. As learners progress through "
                "curricula and pass verified module knowledge checks, their capability scores are dynamically recalculated "
                "and visualized via Chart.js radar analytics, providing actionable insights for engineering leadership."
            )
        }
    )
    print("  ✓ Knowledge Hub publications seeded.")

    print("\n🎉 Database Seeding Completed Successfully!")
    print("--------------------------------------------------")
    print("Demo Accounts Created:")
    print("1. Administrator:   username='admin'      | password='admin123'")
    print("2. Course Instructor: username='instructor1' | password='instructor123'")
    print("3. Student Learner:   username='tushar'     | password='learner123'")
    print("--------------------------------------------------")


if __name__ == '__main__':
    seed_database()
