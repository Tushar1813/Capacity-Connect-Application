"""
Capacity Connect V2 - Idempotent Database Seeding Script.

Seeds realistic production/demo data without overwriting live user progress:
- 4 CareerTrack Benchmarks
- Instructors, Evaluators, Tushar (Demo Student), and 4 Cohort Peers/Mentors
- 5 Multi-Module Courses with Multi-Question Quizzes & Scenario Labs
- Pre-populated Peer Follows, Module Progress, Certificates, Lab Submissions, and Notes
- 5 Enterprise Knowledge Hub Playbooks & Architecture Guides

Run via: python seed_data.py
"""

import os
import sys


def _create_user_with_profile(User, LearnerProfile, spec, track):
    user, created = User.objects.get_or_create(username=spec['username'])
    if created:
        user.set_password(spec['password'])
    user.is_staff = spec.get('is_staff', False)
    user.is_superuser = spec.get('is_superuser', False)
    user.first_name = spec['first_name']
    user.last_name = spec['last_name']
    user.email = spec['email']
    user.save()

    profile, _ = LearnerProfile.objects.get_or_create(user=user)
    if profile.target_track is None:
        profile.target_track = track
    if created or profile.headline == "Digital Capacity Builder":
        profile.headline = spec['headline']
        profile.bio = spec['bio']
        profile.primary_focus = spec['primary_focus']
        profile.xp_points = spec['xp_points']
        profile.streak_days = spec['streak_days']
        profile.weekly_goal_modules = spec.get('weekly_goal', 3)
        profile.mentor_badge = spec.get('mentor_badge', False)
        profile.is_public = True
        profile.save()
    return user


def _seed_quiz_questions(QuizQuestion, QuizChoice, quiz, items):
    if quiz.questions.exists():
        return
    for idx, item in enumerate(items, start=1):
        question = QuizQuestion.objects.create(
            quiz=quiz,
            prompt=item['prompt'],
            explanation=item['explanation'],
            order=idx,
        )
        for choice_text, is_correct in item['choices']:
            QuizChoice.objects.create(
                question=question,
                text=choice_text,
                is_correct=is_correct,
            )


def _seed_tracks(CareerTrack):
    specs = [
        {
            'key': 'cloud',
            'title': 'Cloud & DevOps Architect',
            'tagline': 'Terraform IaC, CI/CD Governance, Containers & Production Security',
            'description': 'Architect resilient AWS infrastructure, automated GitHub Actions gates, and Puppet topologies.',
            'scores': (90, 75, 80, 70, 85),
        },
        {
            'key': 'django',
            'title': 'Full-Stack Django Engineer',
            'tagline': 'MVT Engineering, ORM Query Tuning & Relational Scale',
            'description': 'Design clean Django applications backed by PostgreSQL/MySQL and WhiteNoise distribution.',
            'scores': (75, 92, 82, 86, 76),
        },
        {
            'key': 'secops',
            'title': 'DevSecOps & Site Reliability Lead',
            'tagline': 'Zero-Trust Hardening, Telemetry Alerts & Drift Elimination',
            'description': 'Harden VPC security boundaries, monitor hosts with Nagios, and eliminate server configuration drift.',
            'scores': (88, 75, 78, 74, 94),
        },
        {
            'key': 'data_gov',
            'title': 'Platform & Telemetry Data Analyst',
            'tagline': 'SQL Schema Normalization, Metrics & Agile Capacity Analytics',
            'description': 'Transform platform telemetry and learner assessments into quantitative workforce insights.',
            'scores': (72, 76, 88, 92, 75),
        },
    ]
    tracks = {}
    for spec in specs:
        c, s, a, d, sec = spec['scores']
        track, _ = CareerTrack.objects.get_or_create(
            title=spec['title'],
            defaults={
                'tagline': spec['tagline'],
                'description': spec['description'],
                'target_cloud_devops': c,
                'target_software_eng': s,
                'target_agile_delivery': a,
                'target_data_literacy': d,
                'target_cybersecurity': sec,
            },
        )
        tracks[spec['key']] = track
    return tracks


def _seed_courses_and_content(models_dict, instructor):
    Course = models_dict['Course']
    Module = models_dict['Module']
    Quiz = models_dict['Quiz']
    QuizQuestion = models_dict['QuizQuestion']
    QuizChoice = models_dict['QuizChoice']
    LabChallenge = models_dict['LabChallenge']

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
                "orchestrate GitHub Actions CI/CD workflows, and manage containerized runtimes with Docker."
            ),
        },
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
                "Establish secure SSL certificate authorities, author parameterized Puppet manifests (site.pp), "
                "and enforce automated configuration convergence across cloud nodes."
            ),
        },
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
                "Production-grade web development adhering to MVT architecture, Django ORM query optimization, "
                "custom ModelForm validation, and PostgreSQL/MySQL switching."
            ),
        },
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
                "Proactive server health monitoring, NRPE daemon checks, AWS security group hardening, "
                "and least-privilege cloud firewall rules."
            ),
        },
    )
    c5, _ = Course.objects.get_or_create(
        code="CC-DATA-201",
        defaults={
            'title': "Platform Telemetry Analytics & Relational Schema Governance",
            'category': 'data_analytics',
            'level': 'intermediate',
            'instructor': instructor,
            'is_published': True,
            'description': (
                "Design normalized PostgreSQL schemas, index high-cardinality telemetry tables, "
                "and build cohort competency aggregations with Django ORM."
            ),
        },
    )

    m1_1, _ = Module.objects.get_or_create(
        course=c1, order=1,
        defaults={
            'title': "Infrastructure as Code Principles with Terraform & AWS",
            'estimated_duration': 45,
            'content': (
                "Infrastructure as Code (IaC) treats cloud infrastructure with the same versioning and testing rigor "
                "as application source code.\n\n"
                "Core Workflow:\n- terraform init (plugins & backend)\n- terraform plan (diff preview)\n- terraform apply (resource provisioning)"
            ),
        },
    )
    q1_1, _ = Quiz.objects.get_or_create(
        module=m1_1,
        defaults={'title': "Terraform & AWS Cloud Provisioning Knowledge Check", 'passing_score': 70, 'total_questions': 3},
    )
    _seed_quiz_questions(QuizQuestion, QuizChoice, q1_1, [
        {
            'prompt': "Which Terraform command previews proposed infrastructure changes before provisioning AWS resources?",
            'explanation': "terraform plan calculates a speculative execution diff against state without modifying infrastructure.",
            'choices': [("terraform plan", True), ("terraform init", False), ("terraform taint", False)],
        },
        {
            'prompt': "Why should Terraform remote state be paired with state locking in team environments?",
            'explanation': "State locking prevents concurrent apply runs from corrupting shared infrastructure state.",
            'choices': [
                ("To prevent concurrent apply race conditions and state corruption", True),
                ("To disable IAM authentication on AWS S3", False),
                ("To compile Python bytecode inside containers", False),
            ],
        },
        {
            'prompt': "Which port allows Puppet Agents to communicate securely with the Puppet Master?",
            'explanation': "Puppet Master-Agent TLS/SSL catalog exchange runs on TCP port 8140.",
            'choices': [("TCP 8140", True), ("TCP 3306", False), ("TCP 25", False)],
        },
    ])
    LabChallenge.objects.get_or_create(
        module=m1_1,
        defaults={
            'title': "Harden Terraform Security Group Ingress Rules",
            'difficulty': 'advanced',
            'xp_reward': 90,
            'validation_keywords': "cidr_blocks, from_port, to_port, aws_security_group, protocol",
            'scenario': (
                "An audit flagged an overly permissive Terraform rule exposing SSH (22) and Puppet (8140) to the public internet. "
                "Write a corrected HCL ingress snippet inside an aws_security_group restricting SSH to 10.0.1.0/24 and HTTP to port 80."
            ),
            'starter_code': 'resource "aws_security_group" "web_sg" {\n  ingress {\n    # Fix open 0.0.0.0/0 SSH exposure\n  }\n}',
        },
    )

    m1_2, _ = Module.objects.get_or_create(
        course=c1, order=2,
        defaults={
            'title': "Automated CI/CD Quality Gates with GitHub Actions",
            'estimated_duration': 40,
            'content': (
                "Continuous Integration executes Flake8 linting, Django system checks, automated unit tests, "
                "and Docker image build validation before commits reach production."
            ),
        },
    )
    m1_3, _ = Module.objects.get_or_create(
        course=c1, order=3,
        defaults={
            'title': "Multi-Tier Container Orchestration using Docker & Compose",
            'estimated_duration': 50,
            'content': (
                "Containerization unifies runtime environments with multi-service healthchecks, "
                "named volumes for stateful databases, and Gunicorn WSGI workers."
            ),
        },
    )
    q1_3, _ = Quiz.objects.get_or_create(
        module=m1_3,
        defaults={'title': "Docker Compose Resilience Assessment", 'passing_score': 70, 'total_questions': 2},
    )
    _seed_quiz_questions(QuizQuestion, QuizChoice, q1_3, [
        {
            'prompt': "Why must database data directories be mounted on named Docker volumes?",
            'explanation': "Named volumes persist data across container restarts and image upgrades.",
            'choices': [
                ("Container writable layers are ephemeral and reset when recreated", True),
                ("Volumes automatically compile Dockerfile instructions faster", False),
            ],
        },
        {
            'prompt': "Which Gunicorn setting increases request concurrency for WSGI web containers?",
            'explanation': "Increasing --workers spawns parallel worker processes to serve concurrent HTTP traffic.",
            'choices': [("--workers", True), ("--collectstatic", False)],
        },
    ])

    m2_1, _ = Module.objects.get_or_create(
        course=c2, order=1,
        defaults={
            'title': "Puppet Master-Agent Architecture & SSL Handshake",
            'estimated_duration': 35,
            'content': "Puppet enforces declarative desired-state convergence over TLS port 8140 using signed agent certificates.",
        },
    )
    m2_2, _ = Module.objects.get_or_create(
        course=c2, order=2,
        defaults={
            'title': "Authoring Declarative Manifests (site.pp) & Systemd Services",
            'estimated_duration': 45,
            'content': "Use package, file, and service declarations with require/notify dependencies to keep Nginx and Gunicorn healthy.",
        },
    )
    LabChallenge.objects.get_or_create(
        module=m2_2,
        defaults={
            'title': "Enforce Idempotent Gunicorn & Nginx State in Puppet DSL",
            'difficulty': 'advanced',
            'xp_reward': 85,
            'validation_keywords': "package, service, ensure, running, require",
            'scenario': (
                "Author a Puppet manifest block ensuring Nginx is installed and the Gunicorn systemd service stays "
                "running and enabled at boot, ordering dependencies properly."
            ),
            'starter_code': "node default {\n  # Declare package and service blocks cleanly\n}",
        },
    )

    m3_1, _ = Module.objects.get_or_create(
        course=c3, order=1,
        defaults={
            'title': "Django MVT Architecture & Relational ORM Mapping",
            'estimated_duration': 30,
            'content': "Separate relational schema design, controller views, and Tailwind templates cleanly with ORM prefetching.",
        },
    )
    LabChallenge.objects.get_or_create(
        module=m3_1,
        defaults={
            'title': "Eliminate N+1 Queries in LMS Enrollment Dashboards",
            'difficulty': 'intermediate',
            'xp_reward': 75,
            'validation_keywords': "select_related, prefetch_related, filter, objects",
            'scenario': (
                "Write the Django ORM QuerySet expression that loads a user's enrollments together with related Course "
                "and pre-fetched Module objects in minimal SQL roundtrips."
            ),
            'starter_code': "enrollments = Enrollment.objects.filter(user=request.user)",
        },
    )

    m4_1, _ = Module.objects.get_or_create(
        course=c4, order=1,
        defaults={
            'title': "Least-Privilege Security Groups, CSRF Proxies & Nagios Telemetry",
            'estimated_duration': 40,
            'content': (
                "Configure HTTPS proxy headers (SECURE_PROXY_SSL_HEADER, CSRF_TRUSTED_ORIGINS), "
                "lock down SSH CIDR rules, and monitor CPU/HTTP thresholds via NRPE."
            ),
        },
    )
    q4_1, _ = Quiz.objects.get_or_create(
        module=m4_1,
        defaults={'title': "Cloud Security & Telemetry Readiness Check", 'passing_score': 70, 'total_questions': 2},
    )
    _seed_quiz_questions(QuizQuestion, QuizChoice, q4_1, [
        {
            'prompt': "Which Django setting lets a reverse proxy forward HTTPS termination details reliably?",
            'explanation': "SECURE_PROXY_SSL_HEADER tells Django when X-Forwarded-Proto equals https.",
            'choices': [
                ("SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')", True),
                ("PYTHONDONTWRITEBYTECODE = True", False),
            ],
        },
        {
            'prompt': "What is the security risk of exposing TCP port 22 to 0.0.0.0/0 in production?",
            'explanation': "Allowing unrestricted SSH exposes the instance to internet-wide brute-force scanning.",
            'choices': [
                ("Any IP worldwide can attempt brute-force SSH authentication", True),
                ("Static CSS assets fail to load via WhiteNoise", False),
            ],
        },
    ])

    m5_1, _ = Module.objects.get_or_create(
        course=c5, order=1,
        defaults={
            'title': "PostgreSQL Aggregation & Competency Matrix Indexing",
            'estimated_duration': 45,
            'content': "Use Django Avg/Count annotations, unique_together composite indexes, and dj-database-url connection pooling.",
        },
    )
    q5_1, _ = Quiz.objects.get_or_create(
        module=m5_1,
        defaults={'title': "Telemetry Aggregation & PostgreSQL Check", 'passing_score': 70, 'total_questions': 2},
    )
    _seed_quiz_questions(QuizQuestion, QuizChoice, q5_1, [
        {
            'prompt': "Which Django ORM method delegates average score calculation directly to PostgreSQL?",
            'explanation': "aggregate(Avg('score')) computes the SQL AVG in PostgreSQL instead of Python loops.",
            'choices': [
                ("QuerySet.aggregate(Avg('score'))", True),
                ("QuerySet.delete()", False),
            ],
        },
        {
            'prompt': "How does Render inject managed PostgreSQL connection details into Django settings?",
            'explanation': "Render populates DATABASE_URL, which dj-database-url parses into DATABASES['default'].",
            'choices': [("Via the DATABASE_URL environment variable", True), ("Via db.sqlite3 git commits", False)],
        },
    ])

    return {
        'courses': {'c1': c1, 'c2': c2, 'c3': c3, 'c4': c4, 'c5': c5},
        'modules': {'m1_1': m1_1, 'm1_2': m1_2, 'm1_3': m1_3, 'm2_1': m2_1, 'm2_2': m2_2, 'm3_1': m3_1, 'm4_1': m4_1, 'm5_1': m5_1},
    }


def _seed_cohort_scores_and_social(models_dict, users, tracks, catalog):
    CompetencyScore = models_dict['CompetencyScore']
    Enrollment = models_dict['Enrollment']
    ModuleProgress = models_dict['ModuleProgress']
    PeerFollow = models_dict['PeerFollow']
    Certificate = models_dict['Certificate']
    ModuleNote = models_dict['ModuleNote']
    LabSubmission = models_dict['LabSubmission']
    QuizAttempt = models_dict['QuizAttempt']
    timezone = models_dict['timezone']

    tushar = users['tushar']
    instructor = users['instructor1']
    admin_user = users['admin']
    aria = users['aria_cloud']
    kavya = users['kavya_sec']
    rohan = users['rohan_devops']
    meera = users['meera_data']

    score_matrix = {
        tushar: [
            ('cloud_devops', 91.0, "Strong Terraform AWS topologies and CI/CD delivery."),
            ('software_eng', 87.0, "Clean Django MVT & automated test coverage."),
            ('agile_delivery', 82.0, "Consistent GitHub Actions workflow automation."),
            ('data_literacy', 62.0, "Opportunity to deepen PostgreSQL analytics queries."),
            ('cybersecurity', 65.0, "Recommended: complete CC-SEC-101 hardening labs."),
        ],
        admin_user: [
            ('cloud_devops', 95.0, "Administrator baseline benchmark."),
            ('software_eng', 91.0, "Administrator baseline benchmark."),
            ('agile_delivery', 89.0, "Administrator baseline benchmark."),
            ('data_literacy', 84.0, "Administrator baseline benchmark."),
            ('cybersecurity', 92.0, "Administrator baseline benchmark."),
        ],
        aria: [
            ('cloud_devops', 96.0, "Principal Cloud Architect AWS mentor benchmark."),
            ('software_eng', 89.5, "Production Django & Gunicorn WSGI optimization."),
            ('agile_delivery', 88.0, "Enterprise release pipeline governance."),
            ('data_literacy', 79.0, "Solid database scaling practices."),
            ('cybersecurity', 89.0, "VPC isolation & least-privilege policy lead."),
        ],
        kavya: [
            ('cloud_devops', 84.0, "AWS IAM and container runtime security."),
            ('software_eng', 78.0, "Secure Django form validation."),
            ('agile_delivery', 81.0, "Automated security gates in CI."),
            ('data_literacy', 82.0, "Telemetry audit log analytics."),
            ('cybersecurity', 95.0, "Top cohort SecOps & Nagios mentor."),
        ],
        rohan: [
            ('cloud_devops', 91.5, "Puppet Master-Agent SSL automation specialist."),
            ('software_eng', 83.0, "Django backend service integration."),
            ('agile_delivery', 89.0, "Rapid container deployment velocity."),
            ('data_literacy', 76.0, "MySQL & SQLite migration benchmarking."),
            ('cybersecurity', 84.0, "Firewall and systemd hardening."),
        ],
        meera: [
            ('cloud_devops', 76.0, "Cloud analytics deployment familiarity."),
            ('software_eng', 85.0, "ORM query tuning and dashboard telemetry."),
            ('agile_delivery', 92.0, "Agile KPI governance specialist."),
            ('data_literacy', 94.5, "Top cohort PostgreSQL & metrics architect."),
            ('cybersecurity', 80.0, "Compliance telemetry alerting."),
        ],
    }

    for person, rows in score_matrix.items():
        for area, val, remark in rows:
            CompetencyScore.objects.get_or_create(
                user=person,
                competency_area=area,
                defaults={'score': val, 'evaluator': instructor, 'remarks': remark},
            )

    courses = catalog['courses']
    mods = catalog['modules']

    Enrollment.objects.get_or_create(user=tushar, course=courses['c1'], defaults={'status': 'in_progress', 'progress_percentage': 67})
    Enrollment.objects.get_or_create(user=tushar, course=courses['c2'], defaults={'status': 'in_progress', 'progress_percentage': 50})
    Enrollment.objects.get_or_create(
        user=tushar,
        course=courses['c3'],
        defaults={'status': 'completed', 'progress_percentage': 100, 'completed_at': timezone.now()},
    )
    for mod in (mods['m1_1'], mods['m1_2'], mods['m2_1'], mods['m3_1']):
        ModuleProgress.objects.get_or_create(
            user=tushar,
            module=mod,
            defaults={'completed': True, 'quiz_passed': True, 'completed_at': timezone.now()},
        )
    Certificate.objects.get_or_create(user=tushar, course=courses['c3'], defaults={'final_score': 94.50})

    for peer, c_list in [
        (aria, ['c1', 'c2', 'c4']),
        (kavya, ['c4', 'c1']),
        (rohan, ['c1', 'c2', 'c3']),
        (meera, ['c5', 'c3']),
    ]:
        for c_key in c_list:
            Enrollment.objects.get_or_create(
                user=peer,
                course=courses[c_key],
                defaults={'status': 'completed', 'progress_percentage': 100, 'completed_at': timezone.now()},
            )
            Certificate.objects.get_or_create(user=peer, course=courses[c_key], defaults={'final_score': 96.00})

    PeerFollow.objects.get_or_create(follower=tushar, following=aria)
    PeerFollow.objects.get_or_create(follower=aria, following=kavya)

    LabSubmission.objects.get_or_create(
        user=aria,
        challenge=mods['m1_1'].lab_challenge,
        defaults={
            'submission_text': 'resource "aws_security_group" "web_sg" { ingress { from_port=22 to_port=22 protocol="tcp" cidr_blocks=["10.0.1.0/24"] } }',
            'score_percentage': 100,
            'status': 'verified',
            'feedback': 'Reference CIDR isolation verified cleanly.',
        },
    )
    if hasattr(mods['m4_1'], 'quiz'):
        QuizAttempt.objects.get_or_create(
            user=kavya,
            quiz=mods['m4_1'].quiz,
            defaults={'score_percentage': 100.00, 'correct_count': 2, 'total_count': 2, 'passed': True},
        )

    ModuleNote.objects.get_or_create(
        module=mods['m1_1'],
        author=aria,
        defaults={
            'is_pinned': True,
            'content': "Pro tip: Always lock port 22 CIDR rules to your jump host subnet rather than 0.0.0.0/0 before running terraform apply.",
        },
    )
    ModuleNote.objects.get_or_create(
        module=mods['m4_1'],
        author=kavya,
        defaults={
            'is_pinned': True,
            'content': "When deploying behind Render or Nginx HTTPS, verify SECURE_PROXY_SSL_HEADER so CSRF origin checks pass cleanly.",
        },
    )


def _seed_articles(KnowledgeArticle, instructor, admin_user):
    articles = [
        {
            'slug': 'mastering-puppet-master-agent-convergence-aws',
            'title': 'Mastering Puppet Master-Agent Configuration Convergence on AWS EC2',
            'author': instructor,
            'category': 'playbook',
            'is_featured': True,
            'tags': 'Puppet, AWS, Configuration Management, DevOps, EC2',
            'summary': (
                "Operational playbook for configuring Puppet Master-Agent across EC2 instances, "
                "managing SSL certificates, and eliminating configuration drift."
            ),
            'content': (
                "Configuration drift arises when manual patching causes hosts to diverge from baseline manifests.\n\n"
                "Open TCP port 8140 on the Master security group, sign agent certificates cleanly, and verify idempotent "
                "runs with 'puppet agent -t'."
            ),
        },
        {
            'slug': 'zero-downtime-deployments-with-docker-compose',
            'title': 'Zero-Downtime Multi-Tier Deployments with Docker Compose and Nginx',
            'author': instructor,
            'category': 'architecture',
            'is_featured': True,
            'tags': 'Docker, Docker Compose, Nginx, Gunicorn, Django',
            'summary': "Blueprint for multi-container isolation, persistent volumes, and Gunicorn reverse proxies.",
            'content': (
                "Always decouple database files onto named volumes, join services on an isolated bridge network, "
                "and tune Gunicorn --workers behind Nginx or WhiteNoise static serving."
            ),
        },
        {
            'slug': 'aws-vpc-subnetting-and-security-group-hardening',
            'title': 'AWS VPC Subnetting and Security Group Hardening Playbook',
            'author': admin_user,
            'category': 'best_practice',
            'is_featured': False,
            'tags': 'AWS, Terraform, Security, VPC, Networking',
            'summary': "Least-privilege cloud ingress policies and encrypted remote state locking with Terraform.",
            'content': "Restrict SSH port 22 to admin CIDRs, keep HTTPS behind TLS proxies, and lock Terraform state.",
        },
        {
            'slug': 'institutional-digital-capacity-building-case-study',
            'title': 'Institutional Digital Capacity Building: Predictive Analytics Case Study',
            'author': instructor,
            'category': 'case_study',
            'is_featured': False,
            'tags': 'Capacity Building, LMS, Analytics, Governance',
            'summary': "How continuous quiz verification and peer benchmarking accelerate skill mastery.",
            'content': "Combining target role vectors, real-time gap diagnostics, and cohort peer modeling closes training blind spots.",
        },
    ]
    for art in articles:
        KnowledgeArticle.objects.get_or_create(slug=art['slug'], defaults=art)


def seed_database():
    """Idempotently populate Capacity Connect V2 tracks, peers, courses, quizzes, labs, and articles."""
    from django.contrib.auth.models import User
    from django.utils import timezone
    from core_lms.models import (
        CareerTrack,
        Certificate,
        CompetencyScore,
        Course,
        Enrollment,
        KnowledgeArticle,
        LabChallenge,
        LabSubmission,
        LearnerProfile,
        Module,
        ModuleNote,
        ModuleProgress,
        PeerFollow,
        Quiz,
        QuizAttempt,
        QuizChoice,
        QuizQuestion,
    )

    print("Initiating Capacity Connect V2 database seeding...")
    tracks = _seed_tracks(CareerTrack)

    user_specs = [
        {
            'username': 'admin', 'password': 'admin123', 'is_staff': True, 'is_superuser': True,
            'first_name': 'System', 'last_name': 'Administrator', 'email': 'admin@capacityconnect.lpu.in',
            'headline': 'Platform Governance Administrator', 'bio': 'Oversees LMS architecture and evaluator quality benchmarks.',
            'primary_focus': 'cloud_devops', 'xp_points': 1350, 'streak_days': 12, 'mentor_badge': True, 'track': 'cloud',
        },
        {
            'username': 'instructor1', 'password': 'instructor123', 'is_staff': True, 'is_superuser': False,
            'first_name': 'Dr. Aris', 'last_name': 'Thorne', 'email': 'aris.thorne@capacityconnect.lpu.in',
            'headline': 'Lead Cloud & DevOps Faculty', 'bio': 'Designs DevOps IaC tracks and competency rubrics.',
            'primary_focus': 'cloud_devops', 'xp_points': 1520, 'streak_days': 18, 'mentor_badge': True, 'track': 'cloud',
        },
        {
            'username': 'tushar', 'password': 'learner123', 'is_staff': False, 'is_superuser': False,
            'first_name': 'Tushar', 'last_name': 'Thakur', 'email': 'tushar.12321168@lpu.in',
            'headline': 'Cloud & Django Systems Builder', 'bio': 'Building production Django + Terraform pipelines toward Architect readiness.',
            'primary_focus': 'cloud_devops', 'xp_points': 640, 'streak_days': 6, 'mentor_badge': False, 'track': 'cloud',
        },
        {
            'username': 'aria_cloud', 'password': 'peerpass123', 'is_staff': False, 'is_superuser': False,
            'first_name': 'Aria', 'last_name': 'Nair', 'email': 'aria.nair@capacityconnect.lpu.in',
            'headline': 'Principal AWS & Terraform Mentor', 'bio': 'Specializes in scalable AWS VPC topologies and container CI/CD.',
            'primary_focus': 'cloud_devops', 'xp_points': 1420, 'streak_days': 21, 'mentor_badge': True, 'track': 'cloud',
        },
        {
            'username': 'kavya_sec', 'password': 'peerpass123', 'is_staff': False, 'is_superuser': False,
            'first_name': 'Kavya', 'last_name': 'Menon', 'email': 'kavya.menon@capacityconnect.lpu.in',
            'headline': 'SecOps & Nagios Telemetry Lead', 'bio': 'Helps learners harden security groups, CSRF proxies, and NRPE alerts.',
            'primary_focus': 'cybersecurity', 'xp_points': 1180, 'streak_days': 14, 'mentor_badge': True, 'track': 'secops',
        },
        {
            'username': 'rohan_devops', 'password': 'peerpass123', 'is_staff': False, 'is_superuser': False,
            'first_name': 'Rohan', 'last_name': 'Verma', 'email': 'rohan.verma@capacityconnect.lpu.in',
            'headline': 'Puppet & Container Specialist', 'bio': 'Passionate about zero-drift Linux provisioning and Docker workflows.',
            'primary_focus': 'agile_delivery', 'xp_points': 980, 'streak_days': 9, 'mentor_badge': False, 'track': 'cloud',
        },
        {
            'username': 'meera_data', 'password': 'peerpass123', 'is_staff': False, 'is_superuser': False,
            'first_name': 'Meera', 'last_name': 'Iyer', 'email': 'meera.iyer@capacityconnect.lpu.in',
            'headline': 'Platform & Telemetry Data Architect', 'bio': 'Mentors engineers on PostgreSQL tuning and competency metric pipelines.',
            'primary_focus': 'data_literacy', 'xp_points': 1120, 'streak_days': 11, 'mentor_badge': True, 'track': 'data_gov',
        },
    ]

    users = {}
    for spec in user_specs:
        users[spec['username']] = _create_user_with_profile(User, LearnerProfile, spec, tracks[spec['track']])

    models_dict = {
        'Course': Course, 'Module': Module, 'Quiz': Quiz, 'QuizQuestion': QuizQuestion,
        'QuizChoice': QuizChoice, 'LabChallenge': LabChallenge, 'CompetencyScore': CompetencyScore,
        'Enrollment': Enrollment, 'ModuleProgress': ModuleProgress, 'PeerFollow': PeerFollow,
        'Certificate': Certificate, 'ModuleNote': ModuleNote, 'LabSubmission': LabSubmission,
        'QuizAttempt': QuizAttempt, 'timezone': timezone,
    }
    catalog = _seed_courses_and_content(models_dict, users['instructor1'])
    _seed_cohort_scores_and_social(models_dict, users, tracks, catalog)
    _seed_articles(KnowledgeArticle, users['instructor1'], users['admin'])

    print("Capacity Connect V2 seeding completed cleanly.")
    print("Demo Logins -> Student: tushar / learner123 | Admin: admin / admin123")


def main():
    """Bootstrap Django settings cleanly before running database seed."""
    import django
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'capacity_connect.settings')
    django.setup()
    seed_database()


if __name__ == '__main__':
    main()
