# Capacity Connect — Django Presentation & Viva Preparation Guide (`VIVA_PREP.md`)

> **How to use this guide:** Everything below is written in **simple, beginner-friendly language** based directly on your actual Django codebase (`capacity_connect` + `core_lms`). Read the **"What to Say Out Loud"** tips to explain each part clearly and confidently during your presentation and live code walkthrough.

---

## 1. Project Overview & Architecture

### What Does My Project Do? (Plain-English Summary)
**Capacity Connect** is a web-based **Learning Management System (LMS) and Skill-Tracking Portal** built with **Python and Django**.

Instead of just listing courses like a basic website, it gives every learner a personalized experience:
1. Learners can **register, log in, browse courses, enroll, and read structured modules**.
2. Inside each module, they can **take auto-graded multiple-choice quizzes**, **submit hands-on scenario lab answers**, and **post study notes** for classmates.
3. Completing modules, quizzes, and labs automatically **awards XP points**, **boosts their skill scores**, and **issues a verifiable digital certificate** when a course reaches 100%.
4. An **Adaptive Recommendation Engine** compares a learner's 5 skill scores against their chosen **Career Track** (e.g., *Cloud & DevOps Architect*), plots the gap on interactive **Chart.js Radar & Bar charts**, recommends the best next courses and peer mentors, and lets learners follow peers on a leaderboard.
5. A **Knowledge Hub** acts like an internal technical blog where users can read and publish engineering playbooks.

> **30-Second Opening Pitch (Say This on Slide 1):**
> *"My project is **Capacity Connect**, a full-stack Learning Management and Workforce Skill-Tracking Portal built using Django's Model-View-Template (MVT) architecture. Learners can enroll in structured courses, pass auto-graded quizzes and hands-on labs, earn verifiable certificates, and track their competency growth across 5 technical domains using interactive Chart.js radar graphs. It also includes a peer benchmarking network, a Knowledge Hub for technical playbooks, and a role-protected Admin & Staff evaluation panel."*

---

### Exact Tech Stack Used (Django Application Layer)
From `requirements.txt` and `templates/base.html`:

| Layer | Technology / Library | Purpose in This Project |
| :--- | :--- | :--- |
| **Language & Web Framework** | Python 3.11 + **Django (`>=5.0.0,<5.2.0`, running 5.1.15)** | Core backend logic, routing, ORM, templates, authentication, and admin portal |
| **Frontend Styling** | **Django Template Language (DTL)** + **Tailwind CSS (CDN)** | Server-rendered HTML pages inheriting from `templates/base.html` |
| **Data Visualization** | **Chart.js (CDN)** | Draws interactive Radar charts (Dashboard, Competency Matrix, Peer Profile) and Bar charts |
| **Database ORM & Drivers** | **SQLite3** (built-in) + **PostgreSQL** (`psycopg[binary]`, `dj-database-url`) + optional **MySQL** (`PyMySQL`, `cryptography`) | Stores all users, courses, progress, quizzes, labs, scores, and certificates |
| **Static Files & Environment** | **WhiteNoise (`whitenoise>=6.6.0`)** + **`python-dotenv`** | Serves static assets efficiently in production and loads `.env` config variables |
| **Production WSGI Server** | **Gunicorn (`gunicorn>=22.0.0`)** + **`asgiref`** | Serves `capacity_connect.wsgi:application` in multi-worker production environments |
| **Code Quality** | **Flake8 (`flake8>=7.0.0`)** | Checks Python syntax and code complexity |

---

### Breakdown of Django Project & Apps

Django organizes work into a **Project folder** (global settings/routing) and **App folders** (actual features):

1. **`capacity_connect/` (The Project Configuration Package — the "Brain" of the site)**
   * `settings.py` — Controls installed apps, middleware, database selection (SQLite/PostgreSQL/MySQL), templates, static files, and login redirects.
   * `urls.py` — The main front-door router. Sends `/admin/` to Django Admin and sends everything else (`''`) to `core_lms/urls.py`. Also customizes the Admin Portal header text.
   * `wsgi.py` & `asgi.py` — Standard entrypoints used by servers like Gunicorn to boot Django.

2. **`core_lms/` (Your Custom Application — registered as `'core_lms.apps.CoreLmsConfig'`)**
   * `models.py` — Defines **17 custom database tables** (Courses, Modules, Quizzes, Labs, Enrollments, Certificates, Profiles, Competency Scores, Peer Follows, Notes, Knowledge Articles).
   * `views.py` — Contains **23 view functions** (plus 1 helper) that handle incoming HTTP requests, call forms/services, and return HTML pages, JSON, or redirects.
   * `services.py` — Contains **business logic helpers** (skill-gap calculations, course recommendation scoring, quiz grading, lab keyword verification, XP/progress updates) so `views.py` stays clean and readable.
   * `forms.py` — Contains **8 custom `ModelForm` classes** with validation rules (`clean()` and `clean_<field>()`).
   * `urls.py` — Maps **23 URL paths** to their view functions.
   * `admin.py` — Registers all 17 models into `/admin/` with search bars, filters, list columns, and inline editors (`ModuleInline`, `QuizChoiceInline`).
   * `tests.py` — Contains **26 automated unit tests** verifying models, forms, views, recommendations, quizzes, labs, and certificates.

3. **Built-in Django Apps (`INSTALLED_APPS` in `capacity_connect/settings.py`, lines 49–57)**
   * `django.contrib.admin` — Gives you the ready-made `/admin/` dashboard for staff/admins.
   * `django.contrib.auth` — Handles user accounts, password hashing, login/logout, and permissions (`is_staff`, `is_superuser`, `@login_required`).
   * `django.contrib.contenttypes` — Tracks model types internally so permissions and admin logs work.
   * `django.contrib.sessions` — Remembers which user is logged in across page reloads and stores temporary data (like one-time quiz feedback).
   * `django.contrib.messages` — Displays green/red/amber notification banners (`messages.success`, `messages.error`, `messages.warning`).
   * `django.contrib.staticfiles` — Manages CSS/JS/static assets (`collectstatic` + `WhiteNoise`).

4. **`templates/` (The Presentation Layer)**
   * `templates/base.html` — Master layout containing the navbar, mobile menu, flash messages banner, Tailwind/Chart.js scripts, and footer. Every other page uses `{% extends "base.html" %}`.
   * `templates/registration/` — `login.html` and `register.html`.
   * `templates/core_lms/` — 13 feature pages (`dashboard.html`, `catalog.html`, `course_detail.html`, `course_form.html`, `course_player.html`, `competency_matrix.html`, `peer_network.html`, `peer_profile.html`, `profile_settings.html`, `certificate_detail.html`, `knowledge_hub.html`, `article_detail.html`, `article_form.html` — 16 HTML templates total).

---

## 2. End-to-End Request-Response Flow (Using My Actual Code)

### How Every Request Travels in Django (The 6-Step Picture)
When a user clicks a button or opens a link in their browser, this is the exact journey:
1. **Browser sends HTTP request** (e.g., `GET /catalog/` or `POST /login/`).
2. **Django Middleware** (`capacity_connect/settings.py`, lines 59–68) checks security, static files (`WhiteNoise`), session cookie, CSRF token (for `POST`), and attaches `request.user`.
3. **Root URLs** (`capacity_connect/urls.py`, lines 12–15) forwards the path to `core_lms/urls.py`.
4. **App URLs** (`core_lms/urls.py`) matches the URL pattern and calls the matching **view function** in `core_lms/views.py`.
5. **View Function** validates input with `forms.py` (if `POST`), reads/writes data through `models.py` (and `services.py`), and prepares a `context` dictionary.
6. **Template Engine** merges `context` into an HTML file in `templates/`, returning an **HTTP `200` HTML page** (or **`302` Redirect** after form actions, or **`200` JSON** for `/health/`).

---

### Feature-by-Feature Exact Trace (`URL -> View -> Model/Query -> Template`)

#### 1. User Registration & Login (`/register/` and `/login/`)
* **URL (`core_lms/urls.py`, lines 40–42):** `path('register/', views.register_view, name='register')` and `path('login/', views.login_view, name='login')`
* **View (`core_lms/views.py`):** `register_view` (lines 62–82) & `login_view` (lines 85–107)
* **Form (`core_lms/forms.py`):** `LearnerRegistrationForm` (lines 193–278) checks unique username/email, matching passwords, minimum 8 characters, and hashes the password via `user.set_password(...)`. Login uses Django's built-in `AuthenticationForm`.
* **Model / Signal:** Saves `User` (`django.contrib.auth.models.User`), which triggers the `post_save` signal `ensure_learner_profile` (`core_lms/models.py`, lines 491–496) and `get_or_create_profile(user)` (`core_lms/services.py`, lines 44–52) to attach a `LearnerProfile` and default `CareerTrack`.
* **Template & Response:** `templates/registration/register.html` / `templates/registration/login.html`. On valid `POST`, calls `login(request, user)` to create a session cookie and returns `redirect('dashboard')` (`302`).

#### 2. Personalized Learner Dashboard (`/`)
* **URL (`core_lms/urls.py`, line 10):** `path('', views.dashboard_view, name='dashboard')`
* **View (`core_lms/views.py`, lines 117–164):** `@login_required def dashboard_view(request)` (redirects to `/login/` if user is not logged in).
* **Model / Queries & Services:**
  * `Enrollment.objects.filter(user=user).select_related('course')` — gets enrolled, in-progress, and completed course counts.
  * `CompetencyScore.objects.filter(user=user).aggregate(Avg('score'))` — calculates average skill score in SQL.
  * `generate_futuristic_recommendations(user, limit=3)` (`core_lms/services.py`, lines 188–230) — computes skill gaps vs. `CareerTrack`, ranks uncompleted courses by `priority_score`, matches mentors, and forecasts mastery ETA date.
  * `get_peer_directory_and_matches(user)` and `get_peer_activity_feed(user, limit=5)` — loads suggested peers and recent cohort milestones.
  * `Certificate.objects.filter(user=user).select_related('course')` and `KnowledgeArticle.objects.all()[:3]`.
  * Serializes chart data into JSON strings (`json.dumps(...)`) for Chart.js.
* **Template:** `templates/core_lms/dashboard.html` (draws the 3-layer Radar chart in `{% block extra_js %}` at lines 352–417).

#### 3. Course Catalog & Course Details (`/catalog/` and `/courses/<id>/`)
* **URL (`core_lms/urls.py`, lines 12, 16):** `path('catalog/', views.catalog_view, name='catalog')` and `path('courses/<int:course_id>/', views.course_detail_view, name='course_detail')`
* **View (`core_lms/views.py`):** `catalog_view` (lines 167–203) and `course_detail_view` (lines 206–233)
* **Model / Queries:**
  * `Course.objects.filter(is_published=True).select_related('instructor').annotate(module_count=Count('modules'))`
  * Applies dynamic `GET` filters (`category`, `level`, and `Q(title__icontains=...) | Q(code__icontains=...) | Q(description__icontains=...)`).
  * In `course_detail_view`: `get_object_or_404(Course, id=course_id)`, fetches `course.modules.all().order_by('order')`, `Enrollment`, `ModuleProgress`, and `Certificate`.
* **Templates:** `templates/core_lms/catalog.html` and `templates/core_lms/course_detail.html`.

#### 4. Enrollment & Interactive Course Player (`/courses/<id>/enroll/` and `/courses/<id>/player/`)
* **URL (`core_lms/urls.py`, lines 17–18):** `enroll_course_view` and `course_player_view`
* **View (`core_lms/views.py`, lines 236–321):** Both decorated with `@login_required`.
* **Model / Queries:**
  * `Enrollment.objects.get_or_create(user=request.user, course=course, ...)` — auto-enrolls cleanly without duplicates.
  * Loads all `Module` objects, determines `current_module` from `?module_id=`, calculates `prev_module` / `next_module`, loads `ModuleProgress`, `Quiz` + `quiz.questions.prefetch_related('choices')`, `QuizAttempt`, `LabChallenge`, `LabSubmission`, `current_module.notes.select_related('author', 'author__profile')[:10]`, and `Certificate`.
  * Pops one-time quiz feedback from `request.session.pop(f"quiz_feedback_{quiz.id}", None)`.
* **Template:** `templates/core_lms/course_player.html`.

#### 5. Completing Modules, Auto-Graded Quizzes, Labs & Notes
* **Module Completion:**
  * URL: `courses/<int:course_id>/modules/<int:module_id>/complete/` -> `complete_module_view` (`views.py`, lines 324–345) -> `mark_module_completed()` + `recalculate_course_progress()` (`services.py`, lines 292–356).
  * Marks `ModuleProgress.completed = True`, grants `+35 XP` (only on first completion), recalculates `Enrollment.progress_percentage`, and if `100%`, creates a `Certificate` + grants `+120 XP` + `+8.0` skill boost -> redirects (`302`) to next module.
* **Graded Quiz:**
  * URL: `courses/<int:course_id>/modules/<int:module_id>/quiz/` -> `submit_quiz_view` (`views.py`, lines 348–377) -> `evaluate_quiz_submission()` (`services.py`, lines 359–411).
  * Checks each selected radio choice (`question_<id>`) against `QuizChoice.is_correct`, logs `QuizAttempt`, and if `passed`, updates `ModuleProgress`, recalculates course progress, grants `+50 XP` + `+6.0` competency boost (first pass only), saves question-by-question explanations in `request.session`, and redirects (`302`) back to `course_player`.
* **Scenario Lab:**
  * URL: `courses/<int:course_id>/modules/<int:module_id>/lab/` -> `submit_lab_view` (`views.py`, lines 380–401) -> `LabSubmissionForm` -> `evaluate_lab_submission()` (`services.py`, lines 414–470).
  * Checks technical keyword matches from `LabChallenge.validation_keywords`. Requires `>= 60%` coverage and `>= 40` characters to mark `status='verified'`, saves via `LabSubmission.objects.update_or_create(...)`, awards `challenge.xp_reward` + `+7.5` competency score on first verification, and redirects (`302`).
* **Peer Module Note:**
  * URL: `courses/<int:course_id>/modules/<int:module_id>/note/` -> `add_module_note_view` (`views.py`, lines 404–424) -> `ModuleNoteForm` -> saves `ModuleNote` and adds `+10 XP` -> redirects (`302`).

#### 6. Competency Matrix, What-If Simulator & Staff Evaluation (`/competency/`)
* **URL (`core_lms/urls.py`, line 25):** `path('competency/', views.competency_matrix_view, name='competency_matrix')`
* **View (`core_lms/views.py`, lines 448–506):** `@login_required def competency_matrix_view(request)`
* **Model / Queries & Logic:**
  * **`GET`:** Reads `?track_id=` and `?compare=` (`cohort_avg` or peer username via `_resolve_comparison_overlay`), runs `generate_futuristic_recommendations()`, passes JSON datasets for 3-way Radar + Bar comparison charts, plus all `CareerTrack` and `followed_users` options.
  * **`POST`:** Checks `if not (user.is_staff or user.is_superuser):` to block normal learners. Staff submit `CompetencyAssessmentForm` (`forms.py`, lines 108–149), which saves `CompetencyScore` with `evaluator = user`.
* **Template:** `templates/core_lms/competency_matrix.html` (also contains live JavaScript sliders for the "What-If Simulator").

#### 7. Peer Network, Peer Blueprint, Follow & Settings (`/network/`, `/peers/<username>/`, `/profile/settings/`)
* **URLs (`core_lms/urls.py`, lines 29–32):** `peer_network_view`, `peer_profile_view`, `toggle_follow_view`, `profile_settings_view`.
* **Views (`core_lms/views.py`, lines 509–603):**
  * `peer_network_view` calls `get_peer_directory_and_matches()` (`services.py`, lines 245–289) to build the sorted cohort leaderboard and gap-matched suggested mentors -> `templates/core_lms/peer_network.html`.
  * `peer_profile_view` checks privacy (`if not peer_profile.is_public...`), compares your radar scores vs. the peer's scores, shows their enrolled courses ("Adopt Course" button), and renders `templates/core_lms/peer_profile.html`.
  * `toggle_follow_view` (`POST` only) guards against self-following and toggles a `PeerFollow` row.
  * `profile_settings_view` uses `LearnerProfileForm` (`forms.py`, lines 281–310) -> `templates/core_lms/profile_settings.html`.

#### 8. Knowledge Hub, Course Creation, Certificates & Health Probe
* **Knowledge Hub:** `/hub/` (`knowledge_hub_view` -> `templates/core_lms/knowledge_hub.html`), `/hub/new/` (`article_create_view` -> `KnowledgeArticleForm` -> `article_form.html`), `/hub/<slug:slug>/` (`article_detail_view` -> `article_detail.html`).
* **Course Creation:** `/courses/new/` (`course_create_view` -> `CourseCreateForm` -> `course_form.html`).
* **Certificate Verification:** `/certificates/<str:cert_code>/` (`certificate_detail_view` -> `certificate_detail.html`).
* **Liveness Health Probe:** `/health/` (`health_check_view` -> returns `JsonResponse({'status': 'ok', 'service': 'capacity-connect'})`).

---

### Quick Cheat Sheet: Which File to Open During a Live Code Walkthrough
| If the Teacher Asks to See... | Open This File & Line Range |
| :--- | :--- |
| **Database switch (SQLite vs PostgreSQL vs MySQL)** | `capacity_connect/settings.py` (lines 91–126) |
| **Middleware, Templates, Static & Login settings** | `capacity_connect/settings.py` (lines 59–86, 141–162) |
| **URL Routing & Admin Headers** | `capacity_connect/urls.py` & `core_lms/urls.py` |
| **Database Tables, Relationships & `post_save` Signal** | `core_lms/models.py` (signal at lines 491–496) |
| **Dashboard KPIs, Radar JSON & Catalog Filtering** | `core_lms/views.py` (`dashboard_view` lines 117–164, `catalog_view` lines 167–203) |
| **Quiz Grading, Lab Checking & Recommendations** | `core_lms/services.py` (`evaluate_quiz_submission` line 359, `evaluate_lab_submission` line 414) |
| **Custom Form Validations (`clean()`)** | `core_lms/forms.py` (`CourseCreateForm` line 25, `CompetencyAssessmentForm` line 108) |
| **Master Navbar, Messages, Tailwind & Chart.js** | `templates/base.html` |

---

## 3. Database & Models Explanation

### How Database Data Is Managed (SQLite vs. PostgreSQL vs. MySQL)
If an examiner sees both `db.sqlite3` and PostgreSQL packages (`dj-database-url`, `psycopg`) in your project and asks *"Why do you have both SQLite and PostgreSQL, and how do they work together?"*, here is the exact, simple answer:

1. **Django ORM Makes Our Code Database-Independent:**
   I never write raw SQL tables by hand. All 17 models are written once in Python (`core_lms/models.py`), and Django's migration files (`core_lms/migrations/0001_initial.py` and `0002_...py`) build the exact same schema on any SQL engine when `python manage.py migrate` runs.
2. **They Are Balanced Across Environments (Not Running at the Same Time):**
   In `capacity_connect/settings.py` (lines 92–126), Django checks environment variables in a 3-step priority order:
   * **Priority 1 — PostgreSQL (Cloud Production):** If `DATABASE_URL` exists (like on Render), Django connects to PostgreSQL using `dj-database-url` and `psycopg`, with connection pooling (`conn_max_age=600`) and SSL (`ssl_require=IS_RENDER`). We use PostgreSQL in production because cloud web containers wipe local disk files on restart, and PostgreSQL handles multiple simultaneous users safely without database-locking errors.
   * **Priority 2 — MySQL 8.0 (Optional Container Mode):** If `USE_MYSQL=True`, Django connects via `PyMySQL`.
   * **Priority 3 — SQLite3 (Local Development & Testing Default):** If neither is set, Django automatically falls back to `db.sqlite3` on disk (and an in-memory SQLite database during `python manage.py test`). We use SQLite locally because it needs zero installation or background server setup.
3. **Consistent Initial Data (`seed_data.py`):**
   Both SQLite and PostgreSQL stay consistent for demos because `seed_data.py` uses `get_or_create()` to populate tracks, demo users, courses, quizzes, labs, and articles idempotently without duplicating rows or overwriting live student progress.

---

### All 17 Custom Models (+ `User`) Explained in Plain English

#### Group A: Users, Profiles & Career Goals
1. **`User` (Built-in `django.contrib.auth.models.User`)**
   * **Role:** Stores login username, hashed password, name, email, and staff/admin flags (`is_staff`, `is_superuser`).
2. **`CareerTrack` (`core_lms/models.py`, lines 205–240)**
   * **Key Fields:** `title` (unique), `slug`, `tagline`, `description`, and 5 target score thresholds (`target_cloud_devops`, `target_software_eng`, `target_agile_delivery`, `target_data_literacy`, `target_cybersecurity`).
   * **Plain English:** Represents a target job role (like *Cloud & DevOps Architect*) and the target skill scores needed for that role.
3. **`LearnerProfile` (`core_lms/models.py`, lines 243–286)**
   * **Relationship:** **`OneToOneField` to `User`** (every user gets exactly 1 profile) + **`ForeignKey` to `CareerTrack`** (`on_delete=SET_NULL`, so deleting a track doesn't delete the user).
   * **Key Fields:** `headline`, `bio`, `primary_focus`, `xp_points` (default 100), `streak_days`, `weekly_goal_modules`, `is_public`, `mentor_badge`.

#### Group B: Courses & Knowledge Hub
4. **`Course` (`core_lms/models.py`, lines 20–63)**
   * **Relationship:** **`ForeignKey` to `User`** (`instructor`, many courses can belong to one instructor).
   * **Key Fields:** `title`, `code` (unique, e.g., `CC-DEVOPS-401`), `description`, `category`, `level`, `is_published`, `created_at`, `updated_at`.
5. **`Module` (`core_lms/models.py`, lines 66–84)**
   * **Relationship:** **`ForeignKey` to `Course`** (`on_delete=CASCADE` — deleting a course deletes its modules).
   * **Key Fields:** `title`, `order`, `content`, `estimated_duration` (minutes). Enforces `unique_together = ('course', 'order')` so two chapters in the same course can't share the same order number.
6. **`KnowledgeArticle` (`core_lms/models.py`, lines 169–202)**
   * **Relationship:** **`ForeignKey` to `User`** (`author`).
   * **Key Fields:** `title`, `slug` (unique URL-friendly name), `category`, `summary`, `content`, `tags`, `is_featured`.

#### Group C: Enrollments, Progress & Certificates
> **Note on `ManyToManyField`:** Notice that instead of a plain `ManyToManyField` between `User` and `Course` (or `User` and `User`), you used **explicit junction models** (`Enrollment`, `ModuleProgress`, `PeerFollow`) with `unique_together`. That lets you attach extra columns like `progress_percentage`, `status`, `quiz_passed`, and `created_at` to each connection!

7. **`Enrollment` (`core_lms/models.py`, lines 105–130)**
   * **Relationships:** **`ForeignKey` to `User`** + **`ForeignKey` to `Course`** (`unique_together = ('user', 'course')` so a student cannot enroll twice in the same course).
   * **Key Fields:** `status` (`enrolled`, `in_progress`, `completed`, `dropped`), `progress_percentage` (`0–100`), `enrolled_at`, `completed_at`.
8. **`ModuleProgress` (`core_lms/models.py`, lines 311–329)**
   * **Relationships:** **`ForeignKey` to `User`** + **`ForeignKey` to `Module`** (`unique_together = ('user', 'module')`).
   * **Key Fields:** `completed` (boolean), `quiz_passed` (boolean), `completed_at`.
9. **`Certificate` (`core_lms/models.py`, lines 465–488)**
   * **Relationships:** **`ForeignKey` to `User`** + **`ForeignKey` to `Course`** (`unique_together = ('user', 'course')`).
   * **Key Fields:** `certificate_code` (unique, auto-generated), `final_score`, `issued_at`.

#### Group D: Interactive Quizzes & Scenario Labs
10. **`Quiz` (`core_lms/models.py`, lines 87–102)** — **`OneToOneField` to `Module`** (each module has at most 1 quiz). Fields: `title`, `passing_score` (default 70), `total_questions`.
11. **`QuizQuestion` (`core_lms/models.py`, lines 332–347)** — **`ForeignKey` to `Quiz`**. Fields: `prompt`, `explanation`, `order`.
12. **`QuizChoice` (`core_lms/models.py`, lines 350–365)** — **`ForeignKey` to `QuizQuestion`**. Fields: `text`, `is_correct`.
13. **`QuizAttempt` (`core_lms/models.py`, lines 368–386)** — **`ForeignKey` to `User`** + **`ForeignKey` to `Quiz`**. Logs every attempt's `score_percentage`, `correct_count`, `total_count`, `passed`, `attempted_at`.
14. **`LabChallenge` (`core_lms/models.py`, lines 389–415)** — **`OneToOneField` to `Module`**. Fields: `title`, `scenario`, `starter_code`, `validation_keywords`, `difficulty`, `xp_reward`.
15. **`LabSubmission` (`core_lms/models.py`, lines 418–443)** — **`ForeignKey` to `User`** + **`ForeignKey` to `LabChallenge`** (`unique_together = ('user', 'challenge')`). Fields: `submission_text`, `score_percentage`, `status` (`pending`, `verified`, `needs_revision`), `feedback`.

#### Group E: Competency Analytics & Peer Collaboration
16. **`CompetencyScore` (`core_lms/models.py`, lines 133–166)** — **`ForeignKey` to `User`** + **`ForeignKey` to `User`** (`evaluator`, `on_delete=SET_NULL`), `unique_together = ('user', 'competency_area')`. Stores numeric `score` (`0.00–100.00`) across the 5 skill areas and `remarks`.
17. **`PeerFollow` (`core_lms/models.py`, lines 289–308)** — Two **`ForeignKey`s to `User`** (`follower` and `following`), `unique_together = ('follower', 'following')`.
18. **`ModuleNote` (`core_lms/models.py`, lines 446–462)** — **`ForeignKey` to `Module`** + **`ForeignKey` to `User`** (`author`). Fields: `content` (max 600 chars), `is_pinned`, `created_at`.

---

### Custom Methods, Signals, and Admin Registrations
* **Custom Model Methods & Properties (`core_lms/models.py`):**
  * `Course.total_modules` (`@property`, lines 61–63): Counts how many modules belong to a course.
  * `KnowledgeArticle.save()` (lines 196–199): Automatically creates a URL `slug` using `slugify(self.title)` if empty.
  * `CareerTrack.target_vector()` (lines 229–237): Returns a dictionary mapping the 5 competency keys to target scores for gap calculations.
  * `LearnerProfile.tier_title` (`@property`, lines 274–283): Converts `xp_points` into a rank (*Rising Learner* `<300`, *Systems Builder* `>=300`, *Senior Practitioner* `>=700`, *Principal Architect* `>=1200`).
  * `PeerFollow.clean()` (lines 303–305): Raises `ValidationError` if someone tries to follow themselves.
  * `Certificate.save()` (lines 481–485): Auto-generates a unique code like `CC-2026-A1B2C3D4` using `uuid.uuid4()`.
* **Django Signal (`core_lms/models.py`, lines 491–496):**
  * `@receiver(post_save, sender=User)` on `ensure_learner_profile`: Every time a new `User` is saved for the first time (`created=True`), Django automatically creates a matching `LearnerProfile` (`LearnerProfile.objects.get_or_create(user=instance)`).
* **Admin Customizations (`core_lms/admin.py` & `capacity_connect/urls.py`):**
  * All **17 models** are registered with `@admin.register(...)`, custom `list_display` columns, `list_filter` sidebars, and `search_fields`.
  * `ModuleInline` (`admin.StackedInline`, lines 33–40) lets instructors add/edit `Module` chapters directly inside the `CourseAdmin` page (`Course` + `Modules` on one screen).
  * `QuizChoiceInline` (`admin.TabularInline`, lines 132–135) lets instructors add multiple-choice answers directly inside the `QuizQuestionAdmin` page.
  * `KnowledgeArticleAdmin` and `CareerTrackAdmin` use `prepopulated_fields = {'slug': ('title',)}`.
  * `capacity_connect/urls.py` (lines 18–20) customizes `admin.site.site_header`, `site_title`, and `index_title`.

---

## 4. How the Project Runs

### Exact Commands to Run Locally (Windows PowerShell)
A virtual environment (`venv`) already exists in the project root (`d:\LPU\Project\Django and DevOps`).

1. **Open PowerShell in the project root and activate the virtual environment:**
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```
   *(If setting up fresh on a new machine: `python -m venv venv`, activate it, then run `pip install -r requirements.txt`.)*

2. **Apply database migrations (creates tables in `db.sqlite3`):**
   ```powershell
   python manage.py migrate
   ```

3. **Populate initial courses, quizzes, labs, career tracks, and demo accounts:**
   ```powershell
   python seed_data.py
   ```

4. *(Optional)* **Run Django system check and all 26 unit tests:**
   ```powershell
   python manage.py check
   python manage.py test
   ```

5. *(Optional)* **Create your own admin superuser (already seeded as `admin / admin123`):**
   ```powershell
   python manage.py createsuperuser
   ```

6. **Start the local Django development server:**
   ```powershell
   python manage.py runserver
   ```
   Open **http://127.0.0.1:8000/** in your browser.

> **Pre-Seeded Demo Logins (from `seed_data.py` & `login.html`):**
> * **Student Account:** `tushar` / `learner123`
> * **Admin / Superuser:** `admin` / `admin123`
> * **Instructor / Staff:** `instructor1` / `instructor123`
> * **Cohort Peers:** `aria_cloud`, `kavya_sec`, `rohan_devops`, `meera_data` (password: `peerpass123`)

---

### Key Configurations in `capacity_connect/settings.py`
* **Environment & Security (`lines 13–46`):** Uses `load_dotenv()` to load `.env` variables, detects `RENDER`, sets `DEBUG` (`True` locally, `False` on Render), configures `ALLOWED_HOSTS`, and sets `SECURE_PROXY_SSL_HEADER` + `CSRF_TRUSTED_ORIGINS` for HTTPS proxies.
* **Database Engine (`lines 91–126`):** Priority switch: `DATABASE_URL` (PostgreSQL via `dj_database_url`) → `USE_MYSQL` (MySQL via `PyMySQL`) → fallback `sqlite3` (`db.sqlite3`).
* **Static & Media Setup (`lines 141–158`):**
  * `STATIC_URL = '/static/'`, `STATIC_ROOT = BASE_DIR / 'staticfiles'`.
  * `STORAGES['staticfiles']` uses `whitenoise.storage.CompressedStaticFilesStorage` when `DEBUG=False`, and standard `StaticFilesStorage` during local development (`DEBUG=True`).
  * `STORAGES['default']` uses `FileSystemStorage`. There is no `MEDIA_URL` / uploaded media folder because all course content, notes, labs, and articles are stored cleanly in database text fields, while Tailwind CSS and Chart.js load via CDN in `base.html`.
* **Middleware Stack (`lines 59–68`):** Runs in exact order:
  1. `SecurityMiddleware` (security headers)
  2. `WhiteNoiseMiddleware` (serves static files fast)
  3. `SessionMiddleware` (manages user sessions)
  4. `CommonMiddleware` (URL handling)
  5. `CsrfViewMiddleware` (blocks Cross-Site Request Forgery on `POST` forms)
  6. `AuthenticationMiddleware` (attaches `request.user`)
  7. `MessageMiddleware` (one-time flash messages)
  8. `XFrameOptionsMiddleware` (prevents clickjacking)
* **Authentication (`lines 129–134, 160–162`):** Enables Django's 4 built-in password strength validators and configures:
  * `LOGIN_URL = 'login'` (where `@login_required` sends guests)
  * `LOGIN_REDIRECT_URL = 'dashboard'`
  * `LOGOUT_REDIRECT_URL = 'login'`

---

## 5. Project-Specific Viva Q&A (15 Questions)

**Q1. Why did you use Function-Based Views (FBVs) instead of Class-Based Views (CBVs) in `core_lms/views.py`?**
> I chose Function-Based Views because my pages combine multiple custom queries, service calls, and JSON serialization in one place—like `dashboard_view` and `course_player_view`. FBVs make the exact `GET` vs `POST` flow explicit and easy to read line-by-line, and allow simple route protection using the `@login_required` decorator.

**Q2. Why did you create a separate `services.py` file instead of writing everything inside `views.py`?**
> Keeping business logic in `core_lms/services.py` keeps `views.py` focused only on handling HTTP requests and rendering templates. For example, quiz grading (`evaluate_quiz_submission`), lab checking (`evaluate_lab_submission`), and recommendation scoring (`generate_futuristic_recommendations`) live in `services.py`, making them easy to reuse across views and test directly in `tests.py`.

**Q3. Why didn't you use a `ManyToManyField` for course enrollments or peer following?**
> Instead of an implicit `ManyToManyField`, I created explicit junction models—`Enrollment` (connecting `User` and `Course`) and `PeerFollow` (connecting `follower` and `following`)—with `unique_together` constraints. This lets me store extra fields on the relationship itself, such as `status`, `progress_percentage`, `completed_at`, and `created_at`.

**Q4. How does your project work with both SQLite and PostgreSQL without changing your Python code?**
> Django's ORM translates our Python models and QuerySets into the SQL dialect of whichever database is active in `settings.py`. Locally and during unit tests it defaults to `db.sqlite3` for zero-config speed, while in cloud deployment when `DATABASE_URL` is set, `dj-database-url` switches `DATABASES['default']` to PostgreSQL with SSL and connection pooling.

**Q5. How does `@login_required` work when a logged-out user tries to open `/` (`dashboard`) or the Course Player?**
> Because `LOGIN_URL = 'login'` is configured in `settings.py`, `@login_required` intercepts unauthenticated requests and returns a `302` redirect to `/login/?next=/`. Once the user logs in successfully, `login_view` checks `request.GET.get('next', 'dashboard')` and returns them to the exact page they wanted to visit.

**Q6. How is CSRF protection implemented across your forms like registration, quiz submission, and follow buttons?**
> Django's `CsrfViewMiddleware` is active in `MIDDLEWARE`, and every `<form method="POST">` in our templates includes the `{% csrf_token %}` tag. When a form is submitted, Django verifies that the hidden token matches the user's session cookie, rejecting forged cross-site requests with a `403` error.

**Q7. What happens step-by-step behind the scenes when a new learner submits the `/register/` form?**
> `register_view` validates the `POST` data using `LearnerRegistrationForm`, checking unique username/email, password length, and matching passwords, then hashes the password via `user.set_password()` before saving `User`. Saving `User` automatically triggers our `post_save` signal `ensure_learner_profile` in `models.py` to create a `LearnerProfile`, after which `login(request, user)` logs them in and redirects to the dashboard.

**Q8. Explain how searching and filtering works in `catalog_view` without failing when filters are empty.**
> `catalog_view` starts with published courses (`Course.objects.filter(is_published=True)`), then reads `category`, `level`, and `q` from `request.GET` with empty-string defaults. It only chains `.filter(...)` when a value is non-empty, using Django's `Q` objects with `icontains` to search across `title`, `code`, and `description` simultaneously with SQL `OR` logic.

**Q9. What is the N+1 query problem and how did you prevent it in `views.py`?**
> An N+1 query happens if looping over records fires a separate SQL query for each related object. I prevented this using `.select_related('course')` and `.select_related('instructor')` for `ForeignKey` joins, `.prefetch_related('choices')` and `.prefetch_related('modules')` for reverse sets, and `.annotate(module_count=Count('modules'))` so counts are computed in one SQL query.

**Q10. Why do `submit_quiz_view` and `submit_lab_view` use `redirect(...)` after `POST` instead of calling `render(...)` directly?**
> This follows the **Post/Redirect/Get (PRG)** pattern so that if a learner hits browser refresh after submitting a quiz or lab, the browser reloads a `GET` page rather than resubmitting the `POST` form twice. To still display per-question quiz explanations after redirecting, `submit_quiz_view` saves the feedback list in `request.session` and `course_player_view` pops it once via `request.session.pop(...)`.

**Q11. How do you stop a student from farming infinite XP by clicking "Mark Completed" or retaking a passed quiz repeatedly?**
> All reward functions in `services.py` check completion flags before awarding points. For example, `mark_module_completed` checks `first_completion = not progress.completed`, `evaluate_quiz_submission` checks `first_pass = not progress.quiz_passed`, and `evaluate_lab_submission` checks `already_verified`, so XP and competency boosts are only granted once per achievement.

**Q12. How do you prevent a regular learner from changing their own official `CompetencyScore` on `/competency/`?**
> Even though the template hides the "Record Formal Assessment" form from non-staff users, hiding HTML is not real security. Inside `competency_matrix_view` (`core_lms/views.py`, line 455), the server explicitly checks `if not (user.is_staff or user.is_superuser):` on `POST` requests and rejects unauthorized submissions with an error message and redirect.

**Q13. How does Chart.js on the Dashboard and Competency Matrix get live numbers from Django?**
> Django queries and aggregates the learner's `CompetencyScore`, `CareerTrack` target thresholds, and cohort/peer scores on the server, then converts those Python lists into JSON strings using `json.dumps()`. In the template, Chart.js reads those JSON arrays directly inside `<script>` tags to draw the Radar and Bar charts dynamically.

**Q14. What custom validation rules did you write in `forms.py` and `models.py`?**
> In `forms.py`, `CourseCreateForm` enforces a regex (`^[A-Z0-9_-]{3,20}$`) on `code` and a minimum of 30 characters on `description`, while `CompetencyAssessmentForm.clean()` requires at least 15 characters of constructive `remarks` whenever an evaluator enters a score below 60. In `models.py`, `PeerFollow.clean()` prevents a user from following themselves, and composite `unique_together` constraints block duplicate enrollments or duplicate module order numbers.

**Q15. What happens if someone runs `python seed_data.py` multiple times?**
> Nothing breaks and existing user progress is preserved because `seed_data.py` is idempotent. It uses `Model.objects.get_or_create(...)` for tracks, users, courses, modules, enrollments, and articles, and checks `if quiz.questions.exists(): return` before adding questions so no duplicate records are created.

---

## 6. Live Demo & "Small Change" Readiness

### Smooth 5-Minute Live Demo Order (Zero-Error Path)
Run `python manage.py runserver`, open `http://127.0.0.1:8000/`, and follow this sequence:

1. **0:00 – 0:45 | Authentication & Adaptive Dashboard (`/login/` → `/`)**
   * Log in with the demo student account: **`tushar`** / **`learner123`**.
   * Highlight on the Dashboard: XP tier badge (`Systems Builder`), streak, **Role Readiness Index**, the 3-layer **Trajectory Radar** (Chart.js), and the top 3 **Course Recommendations** with mentor matches.
2. **0:45 – 1:50 | Catalog Search, Course Player, Quiz & Lab (`/catalog/` → `/courses/<id>/player/`)**
   * Click **Catalog** in the top navbar, filter by category or type `Terraform` in the search box, and click **Apply Filters**.
   * Open **CC-DEVOPS-401** (*Advanced DevOps & Cloud Infrastructure with AWS & Terraform*) → click **Resume** / **Launch Course Player**.
   * In Module 1, scroll to the **Hands-On Scenario Lab** (or open Module 3 for the Docker Compose Quiz), submit a solution containing `aws_security_group, cidr_blocks, from_port, to_port, protocol`, and show the green verified badge + XP boost.
   * Scroll down and post a quick **Peer Study Note** (at least 5 characters) to show live `+10 XP` feedback.
3. **1:50 – 2:25 | Verifiable Completion Certificate (`/certificates/<cert_code>/`)**
   * Return to **Dashboard**, click **View →** under **Verified Completion Credentials** (for `CC-PY-201`), and show the printable digital certificate with its unique `CC-2026-...` verification code.
4. **2:25 – 3:30 | Competency Matrix, What-If Simulator & Peer Network (`/competency/` → `/network/`)**
   * Open **Competency Matrix**, change the comparison dropdown to **Overlay Peer: @aria_cloud**, and click **Compare**.
   * Drag the **Futuristic What-If Simulator** sliders on the right to show the Radar chart and Simulated Readiness % updating live in the browser.
   * Click **Peer Network**, show the cohort leaderboard, click **Inspect Blueprint / Path** on `@aria_cloud`, and show the side-by-side radar chart and **Adopt Course** button.
5. **3:30 – 4:10 | Knowledge Hub (`/hub/`)**
   * Click **Knowledge Hub**, show Featured Playbooks, filter by category, and click into an article to show clean slug-based URL routing (`/hub/<slug>/`).
6. **4:10 – 5:00 | Admin & Staff Features (`/admin/` & `/competency/`)**
   * Click **Sign Out**, sign in as **`admin`** / **`admin123`**.
   * Show that **Admin** now appears in the navbar and the **Staff Assessor Tool** form is visible on `/competency/`.
   * Click **Admin** (`/admin/`), open **Courses**, click a course to show **Modules inline (`ModuleInline`)**, and open **Quiz Questions** to show **`QuizChoiceInline`**.

---

### 4 Small Live Code Changes a Teacher Might Ask You to Do On the Spot

#### Live Change 1: Change the XP Reward for Posting a Module Note
* **Teacher asks:** *"Change the XP awarded for posting a module study note from +10 XP to +20 XP."*
* **File to edit:** `core_lms/views.py`
* **Exact Lines (418–421):**
  ```python
  profile = get_or_create_profile(request.user)
  profile.xp_points += 20  # was: += 10
  profile.save(update_fields=['xp_points'])
  messages.success(request, "Study note shared with peers (+20 XP).")  # was: (+10 XP)
  ```
* **Also optionally update label in:** `templates/core_lms/course_player.html` (line 206, changing `(+10 XP)` to `(+20 XP)`).

#### Live Change 2: Relax or Tighten Form Validation (Course Description Minimum Length)
* **Teacher asks:** *"Right now course descriptions must be at least 30 characters—make it 15 characters instead."*
* **File to edit:** `core_lms/forms.py`
* **Exact Lines (66–70):**
  ```python
  def clean_description(self):
      description = self.cleaned_data.get('description', '').strip()
      if len(description) < 15:  # was: < 30
          raise forms.ValidationError("Course description must be at least 15 characters to ensure syllabus clarity.")
      return description
  ```
  *(Note: Remember that `test_course_create_form_short_description` in `core_lms/tests.py` lines 182–194 tests `"Too short"` (9 chars), so `"Too short"` still fails as expected!)*

#### Live Change 3: Change How Many Recent Articles Appear on the Dashboard
* **Teacher asks:** *"Show 6 recent Knowledge Hub articles on the Dashboard instead of 3."*
* **File to edit:** `core_lms/views.py`
* **Exact Line (150):**
  ```python
  'recent_articles': KnowledgeArticle.objects.all()[:6],  # was: [:3]
  ```

#### Live Change 4: Customize the Brand Subtitle or Footer Text Globally
* **Teacher asks:** *"Update the navbar subtitle or footer text across all pages."*
* **File to edit:** `templates/base.html`
* **Exact Lines:**
  * Navbar subtitle: **Line 41** (`Adaptive LMS & Talent Hub`)
  * Footer text: **Lines 139–148** (`Capacity Connect Portal`, `Django 5.1 MVT Intelligence`, student name/roll info)
  * Because every template uses `{% extends "base.html" %}`, editing `base.html` updates the entire website in one place.
