# SOFTWARE REQUIREMENTS SPECIFICATION (SRS)

**Project Name:** Capacity Connect — A Digital Capacity Building and Learning Management Portal  
**Document Type:** Software Requirements Specification (IEEE 830 Format)  
**Course Code:** `[Enter Django Course Code]`  
**Course Name:** Web Development in Python using Django  
**Student Name:** Tushar Thakur  
**Student Registration Number:** 12321168  
**Section:** K402314 | **Roll No.:** 48  
**Prepared for:** Continuous Assessment 3 — Autumn 2026  

---

## Revision History

| Version | Date | Author | Description of Changes |
| :--- | :--- | :--- | :--- |
| 1.0 | November 2026 | Tushar Thakur (12321168) | Initial baseline Software Requirements Specification (SRS) for Capacity Connect LMS (Django 5.1.15 MVT implementation). |
| 1.1 | November 2026 | Tushar Thakur (12321168) | Added detailed functional specification (`3.2.1`–`3.2.7`), dual-database environment rules, Level-0/Level-1/Level-2 DFDs, and verified test traceability. |

---

## Table of Contents

- Revision History .................................................... ii
- 1. Introduction ..................................................... 1
  - 1.1 Purpose ....................................................... 1
  - 1.2 Scope ......................................................... 1
  - 1.3 Definitions, Acronyms, and Abbreviations ...................... 1
  - 1.4 References .................................................... 1
  - 1.5 Overview ...................................................... 1
- 2. General Description .............................................. 2
  - 2.1 Product Perspective ........................................... 2
  - 2.2 Product Functions ............................................. 2
  - 2.3 User Characteristics .......................................... 2
  - 2.4 General Constraints ........................................... 2
  - 2.5 Assumptions and Dependencies .................................. 2
- 3. Specific Requirements ............................................ 2
  - 3.1 External Interface Requirements ............................... 3
    - 3.1.1 User Interfaces ........................................... 3
    - 3.1.2 Hardware Interfaces ....................................... 3
    - 3.1.3 Software Interfaces ....................................... 3
    - 3.1.4 Communications Interfaces ................................. 3
  - 3.2 Functional Requirements ....................................... 3
    - 3.2.1 User Registration, Authentication, and Session Control .... 3
    - 3.2.2 Learner Dashboard and KPI Analytics Aggregation ........... 4
    - 3.2.3 Course Catalog Discovery and Syllabus Inspection .......... 4
    - 3.2.4 Course Enrollment and Interactive Module Player ........... 5
    - 3.2.5 Competency Matrix Visualization and Score Assessment ...... 5
    - 3.2.6 Knowledge Hub Repository and Publication Authoring ........ 6
    - 3.2.7 Course Authoring and Administrative Console ............... 6
  - 3.5 Non-Functional Requirements ................................... 7
    - 3.5.1 Performance ............................................... 7
    - 3.5.2 Reliability ............................................... 7
    - 3.5.3 Availability .............................................. 7
    - 3.5.4 Security .................................................. 7
    - 3.5.5 Maintainability ........................................... 7
    - 3.5.6 Portability ............................................... 7
  - 3.7 Design Constraints ............................................ 8
  - 3.9 Other Requirements ............................................ 8
- 4. Analysis Models .................................................. 8
  - 4.1 Data Flow Diagrams (DFD) ...................................... 8
- 5. GitHub Link ...................................................... 9
- 6. Deployed Link .................................................... 9

---

## 1. Introduction

This Software Requirements Specification (SRS) establishes a complete, unambiguous engineering baseline for **Capacity Connect**, a web-based Digital Capacity Building and Learning Management Portal built in Python using the Django web framework. Structured in accordance with the IEEE Std 830 guide for software requirements, this document specifies external interfaces, granular functional behaviors, system-wide non-functional properties, design constraints, and analytical Data Flow Diagrams needed to design, test, and evaluate the software product.

### 1.1 Purpose

The purpose of this SRS is to define all functional, architectural, data, and operational requirements for the **Capacity Connect** web application (`capacity_connect` project and `core_lms` application). The intended audience includes:
- **Course Faculty & Academic Evaluators:** Assessing compliance with Django Model-View-Template (MVT) principles, relational ORM design, custom form validation, authentication workflows, and automated unit testing for Continuous Assessment 3 (Autumn 2026).
- **Backend & Frontend Developers:** Implementing views, data models, `ModelForm` clean validations, URL routing, and responsive Django Template Language (DTL) layouts.
- **Quality Assurance & DevOps Engineers:** Validating automated test cases (`core_lms/tests.py`), database migrations, static asset bundling, and container/cloud deployment readiness.

### 1.2 Scope

1. **Software Product Identification:** **Capacity Connect** (`capacity_connect` Django 5.1.15 project housing the `core_lms` application).
2. **Capabilities Included Within Scope:**
   - Authenticated user onboarding, login, and session termination backed by Django's `auth` framework and custom `LearnerRegistrationForm` validation.
   - Structured learning curriculum management across six relational ORM entities: `Course`, `Module`, `Quiz`, `Enrollment`, `CompetencyScore`, and `KnowledgeArticle`.
   - Personalized learner dashboard summarizing active enrollments, completion counts, average competency percentages, and recent Knowledge Hub publications.
   - Searchable and filterable course catalog supporting domain category, difficulty level, and keyword queries.
   - Interactive split-pane course player enabling sequential module navigation, syllabus progress updates, and module quiz metadata display.
   - Organizational Competency Matrix visualizing five technical capability dimensions using Chart.js radar and bar charts, alongside evaluator score submission.
   - Knowledge Hub repository supporting category/tag filtering, featured publication banners, slug-routed reading pages, and article publishing.
   - Customized Django Admin portal (`CourseAdmin` with `ModuleInline`, filters, and search) plus environment-driven dual-database support (`SQLite3` default and `MySQL 8.0` via `PyMySQL`).
3. **Explicit Scope Boundaries (What the Product Will Not Do):**
   - It will not grade interactive multi-question quiz submissions server-side; the `Quiz` entity currently serves as a module knowledge-check display and threshold reference (`passing_score`, `total_questions`), while progress updates are triggered via explicit module completion actions.
   - It will not stream self-hosted video media files (`MEDIA_URL` / video transcoding is excluded); instructional content is delivered through formatted text/markdown guides.
   - It will not integrate third-party payment gateways, external SSO/OAuth identity providers, or synchronous real-time WebSocket chat.
4. **Application Benefits & Measurable Goals:** Centralizes workforce skill governance into one database-backed portal, reduces invalid curriculum/assessment entries through server-side `clean()` validation, renders interactive analytics dynamically from ORM queries, and verifies core business logic via 19 automated unit tests (`python manage.py test`).

### 1.3 Definitions, Acronyms, and Abbreviations

| Term / Acronym | Definition |
| :--- | :--- |
| **API / ORM** | Object-Relational Mapper — Django's abstraction layer mapping Python model classes in `core_lms/models.py` to relational SQL tables. |
| **CDN** | Content Delivery Network — External edge delivery used to load Tailwind CSS and Chart.js scripts in `templates/base.html`. |
| **CSRF** | Cross-Site Request Forgery — Attack prevented by Django's `CsrfViewMiddleware` and `{% csrf_token %}` template tags on POST forms. |
| **DFD** | Data Flow Diagram — Graphical representation tracing external entities, core processes, data flows, and relational data stores. |
| **DTL** | Django Template Language — Server-side HTML templating engine combining inherited layouts (`base.html`) with context variables. |
| **KPI** | Key Performance Indicator — Summary metrics rendered on the Dashboard (`total_enrolled`, `completed_courses`, `in_progress_courses`, `avg_competency`). |
| **LMS** | Learning Management System — Software platform for managing courses, learner enrollments, module tracking, and skill evaluation. |
| **MVT** | Model-View-Template — Architectural pattern used by Django separating data schemas (`models.py`), controller logic (`views.py`), and HTML presentation (`templates/`). |
| **SRS** | Software Requirements Specification — Structured requirement baseline defined by IEEE Std 830. |
| **WSGI** | Web Server Gateway Interface — Standard Python server protocol used by Gunicorn (`capacity_connect.wsgi:application`). |

### 1.4 References

1. IEEE Computer Society. *IEEE Recommended Practice for Software Requirements Specifications (IEEE Std 830-1998)*. Institute of Electrical and Electronics Engineers, 1998.
2. Django Software Foundation. *Django 5.1 Official Documentation (Models, Forms, Authentication, Testing, Static Files)*. Published online: https://docs.djangoproject.com/en/5.1/
3. Tailwind Labs. *Tailwind CSS Documentation (CDN & Utility-First Styling)*. Published online: https://tailwindcss.com/docs
4. Chart.js Contributors. *Chart.js v4 Documentation (Radar and Bar Chart Configuration)*. Published online: https://www.chartjs.org/docs/latest/
5. WhiteNoise Project. *WhiteNoise Documentation — Radically Simplified Static File Serving for Python Web Apps*. Published online: https://whitenoise.readthedocs.io/
6. PyMySQL Contributors. *PyMySQL Pure-Python MySQL Client Library Documentation*. Published online: https://pymysql.readthedocs.io/

### 1.5 Overview

The remainder of this SRS is organized into five major parts. **Section 2 (General Description)** contextualizes Capacity Connect within the broader ecosystem, summarizes core capabilities, classifies user personas, and outlines platform constraints and assumptions. **Section 3 (Specific Requirements)** establishes detailed, testable specifications for external interfaces, seven core functional modules (with inputs, processing, outputs, and error handling), six non-functional quality attributes, and concrete design constraints. **Section 4 (Analysis Models)** provides Level-0, Level-1, and Level-2 Data Flow Diagrams traceable to Section 3. **Sections 5 and 6** supply the verified GitHub source repository link and deployment endpoint reference.

---

## 2. General Description

### 2.1 Product Perspective

Capacity Connect is a standalone, self-contained web application designed around Django's **Model-View-Template (MVT)** framework. Rather than acting as a headless REST API paired with a separate JavaScript Single-Page Application (e.g., React or Angular), Capacity Connect performs authoritative server-side HTML rendering via Django templates (`templates/`), utilizing Tailwind CSS and Chart.js purely as lightweight CDN presentation enhancements.

At the persistence tier, the product is engineered for portability across two relational engines via `capacity_connect/settings.py`: local development, academic demonstration, and automated CI test runners default to file-based **SQLite3** (`db.sqlite3`), while multi-container or production configurations toggle `USE_MYSQL=True` to connect to **MySQL 8.0** (`utf8mb4` encoding) through `PyMySQL` and `cryptography`. Static files are routed through `WhiteNoiseMiddleware` to support standalone WSGI serving via Gunicorn behind Nginx without requiring external object storage.

### 2.2 Product Functions

At a high level, Capacity Connect performs seven interconnected functional capabilities:
1. **Learner Onboarding & Session Governance:** Registers new learner accounts (`first_name`, `last_name`, `username`, `email`, confirmed passwords), authenticates credentials, and restricts protected routes via `@login_required`.
2. **Dashboard Analytics & Progress Tracking:** Computes enrollment counts (`enrolled`, `in_progress`, `completed`), calculates mean competency indexes, serializes 5-axis skill datasets for radar charting, and surfaces recent technical articles.
3. **Curriculum Catalog Search & Filtering:** Exposes published courses filtered dynamically by domain category, difficulty level, and keyword query (`title`, `code`, `description`).
4. **Course Syllabus & Interactive Module Player:** Displays ordered course modules, auto-initializes learner enrollment upon player entry, presents lecture content alongside quiz thresholds, and advances syllabus completion percentages.
5. **Organizational Competency Matrix:** Visualizes individual capability profiles across five competencies (`cloud_devops`, `software_eng`, `agile_delivery`, `data_literacy`, `cybersecurity`) using Chart.js Radar and Bar graphs and records evaluated scores.
6. **Enterprise Knowledge Hub:** Organizes technical articles by category (`playbook`, `architecture`, `best_practice`, `case_study`), highlights featured publications, supports keyword/tag filtering, and allows authenticated publishing with automatic slug generation.
7. **Administrative Data Management:** Provides customized `/admin/` interfaces with inline module editing (`ModuleInline`), multi-column filtering, and keyword search across all six LMS entities.

### 2.3 User Characteristics

| User Class | Technical Proficiency | Primary System Interactions & Permissions |
| :--- | :--- | :--- |
| **Learner / Student** | Moderate web familiarity; engineering/university learners | Registers via `/register/`, logs in, filters catalog, enrolls in courses, navigates modules in the course player, tracks personal progress, inspects personal competency charts, and reads Knowledge Hub articles. |
| **Instructor / Assessor** | High domain knowledge; faculty or technical leads | Shares authenticated portal capabilities plus authors new courses (`/courses/new/`), records competency evaluations (`/competency/`), publishes Knowledge Hub playbooks (`/hub/new/`), and accesses `/admin/` if assigned `is_staff=True`. |
| **System Administrator** | High technical & Django administration proficiency | Holds `is_superuser=True`, manages all users, courses, inline modules, quizzes, enrollments, competency records, and featured publications via `/admin/`, and manages database migrations (`seed_data.py`). |
| **Unauthenticated Visitor** | Basic web navigation | Can view public routes (`/catalog/`, `/courses/<id>/`, `/hub/`, `/hub/<slug>/`, `/login/`, `/register/`) without modification rights; redirected to `/login/` when accessing protected dashboards or players. |

### 2.4 General Constraints

1. **Backend & Templating Stack Constraint:** Implementation is strictly constrained to Python 3.x and Django 5.x (`Django>=5.0.0,<5.2.0`) using server-rendered DTL templates; React, Node.js, and NoSQL databases (such as MongoDB) are excluded.
2. **External CDN Dependency for Styling & Charts:** UI utility styling (`cdn.tailwindcss.com`) and analytics graphs (`cdn.jsdelivr.net/npm/chart.js`) require client-side internet access because Tailwind and Chart.js are loaded via CDN rather than bundled locally into `staticfiles/`.
3. **Database Compatibility & Uniqueness Rules:** Models enforce strict uniqueness constraints (`Course.code`, `Module(course, order)`, `Enrollment(user, course)`, `CompetencyScore(user, competency_area)`, `KnowledgeArticle.slug`). Submitting a duplicate `(user, competency_area)` via the web form raises a uniqueness validation error rather than overwriting the existing row.
4. **Environment Configuration Fallback Defaults:** In `capacity_connect/settings.py`, `DEBUG` defaults to `True` and `ALLOWED_HOSTS` defaults to `['*']` unless overridden via environment variables, requiring explicit production hardening prior to public enterprise exposure.
5. **Module Progress Accounting:** `complete_module_view` increments `Enrollment.progress_percentage` using step size `int(100 / total_modules)` rather than maintaining a per-module completion join table; consequently, individual module completion flags are not stored independently.

### 2.5 Assumptions and Dependencies

- **Python Runtime Availability:** Target local, CI, and cloud hosts provide Python 3.11+ with `venv` support and system headers required by `cryptography` and `PyMySQL`.
- **Database Availability:** Local development and CI tests assume write permissions on the workspace directory for `db.sqlite3`; containerized MySQL deployments assume a reachable MySQL 8.0 server matching `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_DATABASE`, `MYSQL_USER`, and `MYSQL_PASSWORD`.
- **Modern Web Browser:** Users access the portal through an HTML5/CSS3/ES6-compliant browser (Chrome, Edge, Firefox) with JavaScript enabled for Chart.js canvas rendering and message dismissal.
- **Database Seeding:** Rich initial demonstration views assume `python manage.py migrate` and `python seed_data.py` have been executed to populate sample courses, modules, users, scores, and articles.

---

## 3. Specific Requirements

All requirements defined in this section are uniquely numbered, verifiable through automated test cases in `core_lms/tests.py` or manual browser verification, and traceable to `core_lms` modules.

### 3.1 External Interface Requirements

#### 3.1.1 User Interfaces
- **Global Navigation Shell (`templates/base.html`):** Sticky top navigation bar (`#0f172a` Slate 900) containing brand badge (`CC CapacityConnect`), primary route links (`Dashboard`, `Course Catalog`, `Competency Matrix`, `Knowledge Hub`), conditional `Admin Console` link for `is_staff` / `is_superuser` users, authenticated avatar badge with `Sign Out` link, dismissible Django message banners (`success`, `error`, `warning`, `info`), and footer.
- **Authentication Pages (`login.html`, `register.html`):** Centered form card for login displaying pre-configured demo credentials hint; dual-column responsive registration card (`lg:grid-cols-12`) pairing a dark feature showcase panel with a 6-field learner registration form, inline field validation messages, Academic Integrity checkbox, and bidirectional sign-in links.
- **Dashboard (`dashboard.html`):** Hero welcome banner, 4 KPI metric cards, active course cards with percentage progress bars, embedded Chart.js competency radar canvas (`#competencyRadarChart`), and 3-column Knowledge Hub preview cards.
- **Catalog & Course Pages (`catalog.html`, `course_detail.html`, `course_player.html`):** Multi-filter search form, course grid cards with category/level badges, syllabus breakdown, and two-pane Course Player (`lg:grid-cols-4`) combining left sidebar module chapter navigation with right-pane instructional content, quiz knowledge-check panel, and completion controls.
- **Competency Matrix & Knowledge Hub (`competency_matrix.html`, `knowledge_hub.html`, `article_detail.html`, `course_form.html`, `article_form.html`):** Side-by-side Chart.js Radar (`#matrixRadarChart`) and Bar (`#matrixBarChart`) canvases, assessed dimensions table, right-hand assessment recording form, featured article banner cards, and clean single-column article reader.

#### 3.1.2 Hardware Interfaces
- **Client Device:** Standard desktop, laptop, or mobile viewport (>= 320 px width) capable of running a modern web browser.
- **Server / Host Environment:** Standard x86_64/ARM64 workstation or cloud virtual machine (tested on local Windows 11 host and AWS `t3.micro` Ubuntu 22.04 LTS EC2 instance with 1 GiB RAM) with disk storage for Python dependencies, static assets (`staticfiles/`), and `db.sqlite3` or MySQL data volumes.

#### 3.1.3 Software Interfaces
- **Web Framework & Server:** Django 5.1.15 (`django.contrib.admin`, `auth`, `contenttypes`, `sessions`, `messages`, `staticfiles`), WhiteNoise `>=6.6.0`, and Gunicorn `>=22.0.0` WSGI interface (`capacity_connect.wsgi:application`).
- **Database Interface:** Django ORM connecting either to `django.db.backends.sqlite3` (`db.sqlite3`) or `django.db.backends.mysql` via `PyMySQL>=1.1.0` (`pymysql.install_as_MySQLdb()`).
- **Environment Management:** `python-dotenv>=1.0.1` loading `.env` configuration variables (`USE_MYSQL`, `MYSQL_*`, `DJANGO_SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`).
- **Client Visualization Libraries:** Tailwind CSS CDN (`https://cdn.tailwindcss.com`) and Chart.js CDN (`https://cdn.jsdelivr.net/npm/chart.js`) consuming JSON-serialized context strings (`safe` filter).

#### 3.1.4 Communications Interfaces
- **HTTP/1.1 Protocol:** All client-server interactions occur over HTTP (`GET` for page retrieval and filtering; `POST` for form submissions, authentication, and enrollments) on port `8000` (local Django `runserver` / Docker Gunicorn) or port `80` (Nginx reverse proxy forwarding to `127.0.0.1:8000`).
- **Session & CSRF State:** State persistence relies on Django session cookies (`SessionMiddleware`) and hidden CSRF tokens (`CsrfViewMiddleware`) transmitted in POST payloads.

---

### 3.2 Functional Requirements

#### 3.2.1 User Registration, Authentication, and Session Control (`REQ-F1`)
- **3.2.1.1 Introduction:** Enables new learners to create user profiles (`register_view` via `/register/`), existing users to authenticate (`login_view` via `/login/`), and active users to terminate sessions (`logout_view` via `/logout/`).
- **3.2.1.2 Inputs:**
  - *Registration:* `first_name` (string, max 30, required), `last_name` (string, max 30, required), `username` (string, max 150, required), `email` (email, required), `password` (string, required), `password_confirm` (string, required), Academic Integrity checkbox.
  - *Login:* `username`, `password`, optional `next` query parameter.
- **3.2.1.3 Processing:**
  - `LearnerRegistrationForm` trims and validates `username` uniqueness (`User.objects.filter(username__iexact=username)`) and character regex `^[a-zA-Z0-9_.-]+$`.
  - `clean_email()` lowercases input and checks uniqueness (`email__iexact`).
  - `clean()` verifies `password == password_confirm` and `len(password) >= 8`, then `save()` hashes the password via `user.set_password()` and saves the `User` record.
  - Upon successful registration or `AuthenticationForm` authentication, `login(request, user)` establishes a session cookie. `logout_view` invokes `logout(request)`.
- **3.2.1.4 Outputs:** Authenticated users redirect to `dashboard` (or `next` URL on `login_view` GET query string) with a success toast; logged-out users redirect to `/login/` with an info toast. Already-authenticated visitors to `/login/` or `/register/` redirect directly to `dashboard`.
- **3.2.1.5 Error Handling:** Duplicate usernames, malformed usernames, duplicate emails, passwords under 8 characters, or mismatched confirmation passwords attach field-level error strings rendered beneath the offending input and trigger an error banner without creating a database row. Invalid login credentials display `"Invalid username or password."`.

#### 3.2.2 Learner Dashboard and KPI Analytics Aggregation (`REQ-F2`)
- **3.2.2.1 Introduction:** Provides authenticated users with a consolidated overview of learning progress, competency metrics, and recent knowledge resources at root path `/`.
- **3.2.2.2 Inputs:** Authenticated `request.user` session object.
- **3.2.2.3 Processing:**
  - Queries `Enrollment.objects.filter(user=user).select_related('course')` and computes `total_enrolled`, `completed_courses` (`status='completed'`), and `in_progress_courses` (`status='in_progress'`).
  - Queries `CompetencyScore.objects.filter(user=user)` and computes `avg_competency` using Django's `Avg('score')` rounded to 1 decimal place.
  - Iterates over the 5 `CompetencyScore.COMPETENCY_DIMENSIONS`, mapping recorded scores (defaulting missing dimensions to `0.0`) and serializing `radar_labels_json` and `radar_data_json` via `json.dumps()`.
  - Fetches top 3 `KnowledgeArticle` records and top 3 published `Course` records.
- **3.2.2.4 Outputs:** Renders `templates/core_lms/dashboard.html` displaying 4 KPI cards, enrolled course progress bars, live Chart.js Radar canvas, and Knowledge Hub preview cards.
- **3.2.2.5 Error Handling:** Enforces `@login_required`; unauthenticated requests automatically receive HTTP `302` redirect to `/login/?next=/`. Missing competency entries safely evaluate to `0.0` without `NoneType` arithmetic failures.

#### 3.2.3 Course Catalog Discovery and Syllabus Inspection (`REQ-F3`)
- **3.2.3.1 Introduction:** Allows both visitors and authenticated learners to browse, search, and inspect published training courses (`/catalog/`, `/courses/<int:course_id>/`).
- **3.2.3.2 Inputs:** Optional GET query parameters `category`, `level`, and `q` on `/catalog/`; integer `course_id` path parameter on `/courses/<int:course_id>/`.
- **3.2.3.3 Processing:**
  - `catalog_view` filters `Course.objects.filter(is_published=True)` annotated with `Count('modules')`.
  - Applies exact filtering on `category` and `level`, and case-insensitive substring matching across `title`, `code`, and `description` via Django `Q` objects when `q` is provided.
  - Checks `Enrollment` records for authenticated users to flag already-enrolled courses (`enrolled_course_ids`).
  - `course_detail_view` fetches the target `Course` and orders its child `Module` records by `order`.
- **3.2.3.4 Outputs:** Renders `catalog.html` with filtered course cards (`Resume ->` if enrolled, `View Syllabus` otherwise) and `course_detail.html` displaying course metadata, module syllabus durations, quiz tags, and enrollment action buttons.
- **3.2.3.5 Error Handling:** Requesting a nonexistent `course_id` triggers `get_object_or_404` returning HTTP `404`. Empty search results render a friendly empty-state card with a `Reset Filters` link.

#### 3.2.4 Course Enrollment and Interactive Module Player (`REQ-F4`)
- **3.2.4.1 Introduction:** Manages learner registration into individual courses (`/courses/<int:course_id>/enroll/`), interactive chapter navigation (`/courses/<int:course_id>/player/`), and completion tracking (`/courses/<int:course_id>/modules/<int:module_id>/complete/`).
- **3.2.4.2 Inputs:** Authenticated user, `course_id` path parameter, optional `?module_id=<id>` query parameter, and `module_id` path parameter on completion.
- **3.2.4.3 Processing:**
  - `enroll_course_view` and `course_player_view` both invoke `Enrollment.objects.get_or_create(user=request.user, course=course, defaults={'status': 'in_progress', 'progress_percentage': 0})`, guaranteeing seamless auto-enrollment without 404 errors on direct player links.
  - `course_player_view` loads ordered modules, selects the requested `module_id` (or `modules[0]`), calculates `prev_module` and `next_module`, and fetches any attached `OneToOneField` `Quiz`.
  - `complete_module_view` calculates `step_increment = int(100 / total_modules)`, updates `progress_percentage = min(100, current + step_increment)`, sets `status = 'completed'` and `completed_at = timezone.now()` when `new_progress >= 95` or `module.order == total_modules`, saves the record, and redirects to the next sequential module.
- **3.2.4.4 Outputs:** Renders `course_player.html` with left-hand module sidebar, progress bar, lecture text, quiz threshold panel, and navigation controls; outputs progress toast notifications upon completion.
- **3.2.4.5 Error Handling:** If a course has zero modules, `course_player_view` emits a warning message and redirects safely to `course_detail`. Invalid `course_id` or `module_id` values return HTTP `404`. Unauthenticated users are redirected to `/login/`.

#### 3.2.5 Competency Matrix Visualization and Score Assessment (`REQ-F5`)
- **3.2.5.1 Introduction:** Displays multi-dimensional workforce capability profiles via Chart.js Radar and Bar visualizations and allows authorized recording of competency assessments (`/competency/`).
- **3.2.5.2 Inputs:** Authenticated user session; POST submission of `CompetencyAssessmentForm` (`user`, `competency_area`, `score`, `remarks`).
- **3.2.5.3 Processing:**
  - `CompetencyAssessmentForm.clean()` validates `0 <= score <= 100` and enforces that any `score < 60` includes `remarks` of at least 15 non-whitespace characters.
  - Valid submissions assign `score_instance.evaluator = request.user` and persist the `CompetencyScore` row.
  - On GET, queries all `CompetencyScore` records for `request.user`, builds `chart_labels_json` and `chart_data_json` across all 5 dimensions, and calculates `avg_score`.
- **3.2.5.4 Outputs:** Renders `competency_matrix.html` with synchronized Radar and Bar charts, scored dimensions table, and inline assessment form.
- **3.2.5.5 Error Handling:** Out-of-bounds scores (`< 0` or `> 100`) or missing development feedback for scores `< 60` return field validation errors and display `"Failed to update competency score. Please review form errors."`. Duplicate `(user, competency_area)` submissions are blocked by the model's `unique_together` validation.

#### 3.2.6 Knowledge Hub Repository and Publication Authoring (`REQ-F6`)
- **3.2.6.1 Introduction:** Serves technical playbooks, architecture blueprints, best practices, and case studies (`/hub/`, `/hub/<slug:slug>/`) and enables authenticated publishing (`/hub/new/`).
- **3.2.6.2 Inputs:** Optional GET filters (`category`, `tag`, `q`) on `/hub/`; `slug` path parameter on detail view; POST `KnowledgeArticleForm` fields (`title`, `category`, `summary`, `content`, `tags`, `is_featured`).
- **3.2.6.3 Processing:**
  - `knowledge_hub_view` queries `KnowledgeArticle.objects.all().select_related('author')`, applies category, `tags__icontains`, and `Q` search filters, and retrieves up to 2 `is_featured=True` articles.
  - `article_detail_view` retrieves the article by `slug`, splits comma-separated `tags` into `tag_list`, and fetches up to 3 related articles in the same category.
  - `article_create_view` (`@login_required`) validates `KnowledgeArticleForm` (`clean_tags()` requires non-empty tags), sets `article.author = request.user`, and auto-generates `slug = slugify(self.title)` inside `KnowledgeArticle.save()`.
- **3.2.6.4 Outputs:** Renders `knowledge_hub.html`, `article_detail.html`, or `article_form.html`, redirecting newly published articles to their detail slug URL with a confirmation message.
- **3.2.6.5 Error Handling:** Invalid slugs return HTTP `404`. Empty tag submissions raise `ValidationError` on `tags`. Unauthenticated access to `/hub/new/` redirects to `/login/`.

#### 3.2.7 Course Authoring and Administrative Console (`REQ-F7`)
- **3.2.7.1 Introduction:** Enables authenticated course creation via `/courses/new/` and comprehensive administrative oversight via Django Admin (`/admin/`).
- **3.2.7.2 Inputs:** POST `CourseCreateForm` (`title`, `code`, `category`, `level`, `description`, `is_published`); admin CRUD actions across all 6 registered models.
- **3.2.7.3 Processing:**
  - `CourseCreateForm.clean_code()` strips whitespace, converts to uppercase, and enforces regex `^[A-Z0-9_-]{3,20}$`.
  - `CourseCreateForm.clean_description()` enforces minimum length of 30 characters.
  - `course_create_view` binds `course.instructor = request.user`, saves the record, and redirects to `course_detail`.
  - `core_lms/admin.py` registers custom `ModelAdmin` classes (`CourseAdmin` with `ModuleInline`, `ModuleAdmin`, `QuizAdmin`, `EnrollmentAdmin` with readonly `enrolled_at`, `CompetencyScoreAdmin`, and `KnowledgeArticleAdmin` with `prepopulated_fields`).
- **3.2.7.4 Outputs:** Newly created courses appear immediately in `catalog` and `course_detail` with confirmation messages; `/admin/` renders searchable, filterable data tables.
- **3.2.7.5 Error Handling:** Malformed codes, duplicate unique `Course.code` values, or descriptions under 30 characters trigger inline form validation errors without saving. Non-staff users cannot access `/admin/`.

---

### 3.5 Non-Functional Requirements

#### 3.5.1 Performance
- **Query Optimization:** List views (`dashboard_view`, `catalog_view`, `knowledge_hub_view`) employ `select_related('course' / 'instructor' / 'author')` and ORM `annotate(module_count=Count('modules'))` to minimize N+1 SQL query overhead.
- **Concurrency & Timeout:** In WSGI deployment (`Dockerfile`, `docker-compose.yml`, and `puppet/site.pp`), Gunicorn serves HTTP traffic using `--workers 3` and `--timeout 120` seconds.
- **Static Asset Delivery:** Under non-debug execution (`DEBUG=False`), `WhiteNoiseMiddleware` serves pre-compressed, hashed assets via `CompressedManifestStaticFilesStorage` without hitting Django view handlers.
- **Test Execution Benchmark:** The full 19-test automated suite in `core_lms/tests.py` completes within `< 10` seconds on local hardware (observed `Ran 19 tests in 8.857s`).

#### 3.5.2 Reliability
- **Data Integrity & Constraints:** Relational integrity is enforced at the database schema level via cascading foreign keys (`on_delete=models.CASCADE` on `Course`, `Module`, `Enrollment`, `CompetencyScore`, `KnowledgeArticle`; `SET_NULL` on `CompetencyScore.evaluator`) and `unique_together` rules (`('course', 'order')`, `('user', 'course')`, `('user', 'competency_area')`), verified in `ModelArchitectureTests`.
- **Automated Regression Suite:** 19 unit tests (`ModelArchitectureTests`, `FormValidationTests`, `ViewAndRoutingTests`) verify model invariants, validation rejections, and endpoint status codes on every CI run.
- **Graceful Handling of Edge States:** Auto-enrollment in `course_player_view` prevents 404 crashes for direct player URLs; empty module lists redirect gracefully with user warning alerts.

#### 3.5.3 Availability
- **Process Supervision & Restart Policies:** Systemd unit configuration (`capacity_connect.service`) enforces `Restart=always` and `RestartSec=3`, while Docker Compose specifies `restart: always` (`db`) and `restart: unless-stopped` (`web`) alongside `mysqladmin ping` health checks (`interval: 5s`, `retries: 12`).
- **Scope Boundary:** Availability applies to single-node deployments; high-availability multi-node failover or zero-downtime blue/green load balancing is outside the current single-host specification.

#### 3.5.4 Security
- **Authentication & Access Control:** Protected user views enforce `@login_required` (`LOGIN_URL = 'login'`); passwords are salted and hashed using Django's built-in password hashers via `user.set_password()` and validated with `AUTH_PASSWORD_VALIDATORS` (similarity, minimum length, common password, numeric validators).
- **CSRF & XSS Protections:** `CsrfViewMiddleware` protects all state-changing forms (`register`, `login`, `enroll_course`, `competency_matrix`, `course_create`, `article_create`), and DTL auto-escapes rendered context variables (except explicitly JSON-serialized chart payloads).
- **Transport & Configuration Boundaries:** Production deployments require setting `DJANGO_SECRET_KEY`, `DEBUG=False`, restricted `ALLOWED_HOSTS`, and HTTPS termination in front of Nginx, as development defaults (`DEBUG=True`, `ALLOWED_HOSTS=['*']`) remain permissive for local and academic testing.

#### 3.5.5 Maintainability
- **Modular App Separation:** Core LMS logic resides cleanly in `core_lms/` separated by concern (`models.py`, `forms.py`, `views.py`, `urls.py`, `admin.py`, `tests.py`), decoupled from project-wide configuration in `capacity_connect/`.
- **Code Quality & Linting:** `.flake8` enforces syntax error checks (`E9,F63,F7,F82`) and caps cyclomatic complexity (`max-complexity = 10`, `max-line-length = 127`) across all non-migration Python modules.
- **Template Inheritance:** `templates/base.html` centralizes layout, navigation, message toasts, and CDN links across all 11 child templates.

#### 3.5.6 Portability
- **Database Engine Abstraction:** Environment toggle `USE_MYSQL` switches transparently between `SQLite3` and `MySQL 8.0` (`PyMySQL`) without altering application view or model code.
- **Cross-Platform Execution:** Runs identically on Windows (`venv` + `manage.py runserver`), Linux Ubuntu 22.04 LTS (`venv` + Gunicorn + Nginx), and containerized `python:3.11-slim` Docker runners.

---

### 3.7 Design Constraints

1. **Django 5.x MVT Architecture Mandate:** Must use Python 3.x, Django `>=5.0.0,<5.2.0`, server-side templates, and Django ORM without introducing separate SPA frameworks (React/Vue) or REST-only decoupling.
2. **UI Libraries via CDN:** Tailwind CSS and Chart.js are loaded via external CDN tags in `templates/base.html`, requiring client connectivity to render utility classes and charts properly.
3. **Environment-Driven Credentials:** Database connections and secret keys in `settings.py` rely on `os.environ.get()` / `.env` loading via `python-dotenv`, keeping production secrets outside source control.
4. **Django 5.x Logout Route Design:** Because Django 5.0+ built-in `LogoutView` requires POST, Capacity Connect implements a custom `logout_view` supporting `GET` navigation from the `<a href="{% url 'logout' %}">` navbar link.
5. **Single-Table Competency Uniqueness:** `CompetencyScore` enforces `unique_together = ('user', 'competency_area')`, limiting each learner to one active scorecard entry per dimension rather than preserving historical score time-series rows.

---

### 3.9 Other Requirements

- **Idempotent Seed Data Script (`seed_data.py`):** The application provides a standalone initialization script using `get_or_create()` and `update_or_create()` to populate 3 sample user roles (`admin`, `instructor1`, `tushar`), 4 published courses (`CC-DEVOPS-401`, `CC-PUPPET-301`, `CC-PY-201`, `CC-SEC-101`), 6 sequential modules, 1 quiz, 5 baseline enrollments, competency scores across 5 dimensions, and 4 Knowledge Hub articles without duplicating rows on repeat runs.
- **Admin Branding Customization:** `capacity_connect/urls.py` configures `admin.site.site_header`, `site_title`, and `index_title` for academic demonstration clarity.

---

## 4. Analysis Models

### 4.1 Data Flow Diagrams (DFD)

The following Data Flow Diagrams trace how external user actors interact with Capacity Connect processes and persist/retrieve state across Django's relational database stores, directly mapping to Functional Requirements `REQ-F1` through `REQ-F7`.

#### Level-0 DFD (Context Diagram)

```text
+-------------------+                                    +-------------------+
|                   |  Registration, Login, Enrollment,  |                   |
| Learner / Student |----------------------------------->|                   |
|                   |  Module Completion, Search Filters |     0.0           |
|                   |<-----------------------------------|  Capacity Connect |
+-------------------+  Dashboards, Course Content,       |   LMS Portal      |
                       Radar Charts, Knowledge Articles  |  (Django 5.1.15)  |
+-------------------+                                    |                   |
|   Instructor /    |  New Courses, Competency Scores,   |                   |
|   Administrator   |----------------------------------->|                   |
|                   |  Knowledge Articles, Admin CRUD    |                   |
|                   |<-----------------------------------|                   |
+-------------------+  Validation Feedback, Analytics    +-------------------+
```

*Narrative:* At Level 0, Capacity Connect acts as a unified processing boundary (`0.0`) mediating between two external human actors (**Learner/Student** and **Instructor/Administrator**). Learners supply registration credentials, search parameters, enrollment actions, and module completion events, receiving personalized dashboards, course content, radar charts, and technical articles. Instructors and administrators submit curriculum definitions, competency evaluations, Knowledge Hub publications, and `/admin/` updates, receiving validation responses and institutional analytics.

#### Level-1 DFD (System Functional Decomposition)

```text
+------------+  Credentials  +-------------------+  R/W  +---------------+
|  Learner   |-------------->| 1.0 Auth &        |<----->| D1: auth_user |
| / Visitor  |<--------------|     Onboarding    |       +---------------+
+-----+------+ Session/Toast +---------+---------+               ^
      |                                | Auth User               |
      | Catalog Query                  v                         |
      |--------------------->+-------------------+  Read +---------------+
      |<---------------------| 2.0 Catalog &     |<----->| D2: Course,   |
      | Courses / Module     |     Player        |       | Module, Quiz  |
      |                      +---------+---------+       +---------------+
      | Enroll / Complete              |                         ^
      |--------------------------------+---------+               |
      |                                          v               |
      | Dashboard Req.       +-------------------+  R/W  +---------------+
      |--------------------->| 3.0 Dashboard &   |<----->| D3:Enrollment |
      |<---------------------|     Progress      |       +---------------+
      | KPIs + Radar JSON    +---------+---------+               ^
      |                                |                         |
+-----+------+ Score+Remarks           v                         |
| Instructor |-------------->+-------------------+  R/W  +---------------+
| / Assessor |<--------------| 4.0 Competency    |<----->| D4:Competency |
+-----+------+ Chart.js JSON |     Matrix        |       |    Score      |
      |                      +-------------------+       +---------------+
      | Article / Filter     +-------------------+  R/W  +---------------+
      +--------------------->| 5.0 Knowledge Hub |<----->| D5:Knowledge  |
      |<---------------------|     & Admin       |       |    Article    |
        Articles / CRUD      +-------------------+       +---------------+
```

*Narrative & Traceability:* Level 1 decomposes Capacity Connect into five core process groups interacting with five relational data stores mapped to `core_lms/models.py`:
- **Process 1.0 (`REQ-F1`):** Validates registration/login forms and persists/queries user identities in `D1 (auth_user)`.
- **Process 2.0 (`REQ-F3`, `REQ-F4`):** Queries published curricula (`D2: Course, Module, Quiz`) and drives syllabus viewing and interactive module navigation.
- **Process 3.0 (`REQ-F2`, `REQ-F4`):** Updates and aggregates learner progress (`D3: Enrollment`) and merges competency metrics (`D4`) for the Dashboard.
- **Process 4.0 (`REQ-F5`):** Validates evaluator scorecards (`0–100`, mandatory remarks `< 60%`) in `D4 (CompetencyScore)` and outputs serialized arrays for Chart.js Radar and Bar graphs.
- **Process 5.0 (`REQ-F6`, `REQ-F7`):** Manages filtered publication retrieval, slug generation (`D5: KnowledgeArticle`), course authoring (`D2`), and Django Admin CRUD operations.

#### Level-2 DFD (Course Player & Progress Update — Process 2.0 / 3.0 Detail)

```text
+---------+ GET /courses/<id>/player/ +---------------------+
| Learner |-------------------------->| 2.1 Auto-Enroll &   |-> D2: Course/Mod
+---------+                           | Load Module (REQ-F4)|<-> D3:Enrollment
     |                                +----------+----------+
     |                                           | Render Module + Quiz Info
     | Click "Mark Module Completed"             v
     |------------------------------->+---------------------+
                                      | 2.2 Compute Step    |
                                      | int(100/total_mods) |
                                      +----------+----------+
                                                 |
                                                 v
                                      +---------------------+
                                      | 2.3 Save Progress   |-> Update D3
                                      | & completed_at      |   (Enrollment)
                                      +----------+----------+
                                                 |
                                                 v
                                      Redirect to Next Module + Toast
```

*Narrative:* Level 2 details the internal execution flow of `course_player_view` (`2.1`) and `complete_module_view` (`2.2`, `2.3`). Direct entry to the course player automatically guarantees an `Enrollment` record exists in `D3` via `get_or_create`, retrieves ordered modules and any attached `Quiz` from `D2`, computes incremental completion percentage upon module completion, transitions enrollment status to `completed` with a timestamp (`completed_at`) on the final chapter, and redirects cleanly to the next module.

---

## 5. GitHub Link

**Repository URL:** https://github.com/Tushar1813/Capacity-Connect-Application

*(Contains the complete `capacity_connect` project configuration, `core_lms` models/forms/views/tests, `templates/`, `seed_data.py`, `requirements.txt`, Docker definitions, GitHub Actions CI workflow, Terraform HCL scripts, and Puppet manifests.)*

---

## 6. Deployed Link

**Live Cloud Deployment Endpoint (Nginx Reverse Proxy on AWS EC2):** `http://<YOUR_ACTIVE_AWS_EC2_PUBLIC_IP>/`  
*(Note: Replace `<YOUR_ACTIVE_AWS_EC2_PUBLIC_IP>` with the active Public IPv4 output of your `CapacityConnect-Puppet-Agent-Production` EC2 instance when running, as dynamic EC2 public IPs rotate after stopping/restarting instances to avoid AWS billing charges.)*  

**Local Development Server Endpoint:** `http://127.0.0.1:8000/` (via `python manage.py runserver`)
