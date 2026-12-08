"""
Comprehensive Unit Test Suite for Capacity Connect Core LMS.

Covers:
1. Model Architecture & Relational Integrity (Course, Module, Quiz, Enrollment, CompetencyScore, KnowledgeArticle)
2. Custom Form Validation Logic (CourseCreateForm, ModuleCreateForm, CompetencyAssessmentForm, LearnerRegistrationForm)
3. MVT View Resolution & Authentication Guards (Dashboard, Catalog, CoursePlayer, CompetencyMatrix, KnowledgeHub)

Run via: python manage.py test
"""

from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from django.core.exceptions import ValidationError
from django.db import IntegrityError

from .models import (
    CareerTrack,
    Certificate,
    CompetencyScore,
    Course,
    KnowledgeArticle,
    LabChallenge,
    LabSubmission,
    Module,
    ModuleNote,
    ModuleProgress,
    PeerFollow,
    Quiz,
    QuizAttempt,
    QuizChoice,
    QuizQuestion,
    Enrollment,
)
from .forms import CourseCreateForm, ModuleCreateForm, CompetencyAssessmentForm, LearnerRegistrationForm
from .services import generate_futuristic_recommendations


class ModelArchitectureTests(TestCase):
    """
    Validates Django ORM schema constraints, string representations, and relational behavior.
    """
    def setUp(self):
        self.instructor = User.objects.create_user(
            username='prof_taylor',
            email='taylor@capacityconnect.in',
            password='Password@123'
        )
        self.learner = User.objects.create_user(
            username='student_alex',
            email='alex@capacityconnect.in',
            password='Password@123'
        )
        self.course = Course.objects.create(
            title="Automated Cloud Infrastructure with Terraform",
            code="CC-TF-101",
            category="cloud_devops",
            level="intermediate",
            description="Comprehensive syllabus on Infrastructure as Code, AWS providers, and state locking.",
            instructor=self.instructor
        )

    def test_course_creation_and_str(self):
        """Verifies Course string representation and default fields."""
        self.assertEqual(str(self.course), "[CC-TF-101] Automated Cloud Infrastructure with Terraform")
        self.assertTrue(self.course.is_published)
        self.assertEqual(self.course.total_modules, 0)

    def test_module_creation_and_ordering(self):
        """Verifies Module foreign key relationship and sequential ordering."""
        mod1 = Module.objects.create(
            course=self.course,
            title="Introduction to HCL Syntax",
            order=1,
            estimated_duration=30,
            content="Module 1 content on Terraform providers."
        )
        mod2 = Module.objects.create(
            course=self.course,
            title="AWS VPC and Subnets Configuration",
            order=2,
            estimated_duration=45,
            content="Module 2 content on networking topologies."
        )
        self.assertEqual(mod2.order, 2)
        self.assertEqual(self.course.total_modules, 2)
        modules = list(self.course.modules.all())
        self.assertEqual(modules[0].order, 1)
        self.assertEqual(modules[1].order, 2)
        self.assertIn("Mod 1: Introduction to HCL Syntax", str(mod1))

    def test_quiz_one_to_one_relationship(self):
        """Verifies Quiz attachment to Module and default passing threshold."""
        mod = Module.objects.create(
            course=self.course,
            title="Terraform Remote Backends",
            order=1,
            estimated_duration=25,
            content="Module content."
        )
        quiz = Quiz.objects.create(
            module=mod,
            title="Backend State Lock Quiz",
            passing_score=75,
            total_questions=5
        )
        self.assertEqual(mod.quiz, quiz)
        self.assertEqual(quiz.passing_score, 75)
        self.assertIn("Quiz: Backend State Lock Quiz", str(quiz))

    def test_enrollment_unique_constraint(self):
        """Verifies that duplicate enrollments for the same user and course trigger IntegrityError."""
        Enrollment.objects.create(user=self.learner, course=self.course)
        with self.assertRaises(IntegrityError):
            Enrollment.objects.create(user=self.learner, course=self.course)

    def test_competency_score_metrics(self):
        """Verifies multi-dimensional competency scoring for Chart.js rendering."""
        score_record = CompetencyScore.objects.create(
            user=self.learner,
            competency_area="cloud_devops",
            score=89.50,
            evaluator=self.instructor,
            remarks="Strong grasp of AWS and declarative automation."
        )
        self.assertEqual(float(score_record.score), 89.50)
        self.assertIn("Cloud Infrastructure & DevOps: 89.5%", str(score_record))

    def test_knowledge_article_slug_generation(self):
        """Verifies automated slugification of article titles upon save."""
        article = KnowledgeArticle.objects.create(
            title="Declarative System Convergence using Puppet Manifests",
            author=self.instructor,
            category="playbook",
            summary="A deep dive into Puppet agent catalog compilation.",
            content="Detailed architecture documentation.",
            tags="Puppet, DevOps, Automation"
        )
        self.assertEqual(article.slug, "declarative-system-convergence-using-puppet-manifests")
        self.assertIn("[DevOps & Infrastructure Playbook]", str(article))


class FormValidationTests(TestCase):
    """
    Validates custom ModelForm business rules and clean() methods.
    """
    def setUp(self):
        self.instructor = User.objects.create_user(
            username='evaluator_pat',
            email='pat@capacityconnect.in',
            password='Password@123'
        )

    def test_course_create_form_valid(self):
        """Tests valid submission for CourseCreateForm."""
        form_data = {
            'title': "Declarative Puppet Configuration Management",
            'code': "CC-PUPPET-201",
            'category': "cloud_devops",
            'level': "intermediate",
            'description': "Comprehensive operational guide to Puppet Master-Agent configuration management.",
            'is_published': True
        }
        form = CourseCreateForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_course_create_form_invalid_code(self):
        """Tests that invalid course code format (e.g. lowercase with spaces) is rejected."""
        form_data = {
            'title': "Declarative Puppet Configuration Management",
            'code': "invalid code with spaces",
            'category': "cloud_devops",
            'level': "intermediate",
            'description': "Detailed operational syllabus with sufficient length for validation.",
            'is_published': True
        }
        form = CourseCreateForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('code', form.errors)

    def test_course_create_form_short_description(self):
        """Tests that course description under 30 characters fails validation."""
        form_data = {
            'title': "Declarative Puppet Management",
            'code': "CC-PUPPET-201",
            'category': "cloud_devops",
            'level': "intermediate",
            'description': "Too short",
            'is_published': True
        }
        form = CourseCreateForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('description', form.errors)

    def test_module_create_form_duration_validation(self):
        """Tests that non-positive module duration is rejected."""
        form_data = {
            'title': "Overview Module",
            'order': 1,
            'estimated_duration': 0,
            'content': "Detailed instructional content."
        }
        form = ModuleCreateForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('estimated_duration', form.errors)

    def test_competency_assessment_form_clean(self):
        """Tests that score below 60 requires constructive feedback in remarks."""
        form_data = {
            'user': self.instructor.id,
            'competency_area': "cybersecurity",
            'score': 45.00,
            'remarks': "Short"  # Less than 15 chars
        }
        form = CompetencyAssessmentForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('remarks', form.errors)

    def test_learner_registration_form_valid(self):
        """Tests that LearnerRegistrationForm successfully validates and saves a new user."""
        form_data = {
            'first_name': "Tushar",
            'last_name': "Thakur",
            'username': "tushar_test",
            'email': "tushar.test@lpu.in",
            'password': "SecurePassword123!",
            'password_confirm': "SecurePassword123!"
        }
        form = LearnerRegistrationForm(data=form_data)
        self.assertTrue(form.is_valid())
        user = form.save()
        self.assertEqual(user.username, "tushar_test")
        self.assertTrue(user.check_password("SecurePassword123!"))

    def test_learner_registration_password_mismatch(self):
        """Tests that password mismatch is detected and rejected."""
        form_data = {
            'first_name': "Tushar",
            'last_name': "Thakur",
            'username': "tushar_mismatch",
            'email': "mismatch@lpu.in",
            'password': "SecurePassword123!",
            'password_confirm': "DifferentPassword456!"
        }
        form = LearnerRegistrationForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('password_confirm', form.errors)


class ViewAndRoutingTests(TestCase):
    """
    Validates HTTP status codes, authentication guards, and context rendering across views.
    """
    def setUp(self):
        self.client = Client()
        self.instructor = User.objects.create_user(
            username='instructor_jane',
            password='Password@123'
        )
        self.learner = User.objects.create_user(
            username='learner_bob',
            password='Password@123'
        )
        self.course = Course.objects.create(
            title="Enterprise Django Web Engineering",
            code="CC-DJANGO-101",
            category="software_eng",
            level="intermediate",
            description="In-depth exploration of Django MVT patterns, ORM optimization, and WhiteNoise.",
            instructor=self.instructor
        )
        self.module = Module.objects.create(
            course=self.course,
            title="Django MVT Structure",
            order=1,
            estimated_duration=30,
            content="Module content."
        )

    def test_dashboard_unauthenticated_redirect(self):
        """Verifies that unauthenticated requests to dashboard redirect to login."""
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)

    def test_dashboard_authenticated_success(self):
        """Verifies authenticated access to dashboard with KPI context."""
        self.client.login(username='learner_bob', password='Password@123')
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core_lms/dashboard.html')
        self.assertIn('total_enrolled', response.context)
        self.assertIn('avg_competency', response.context)

    def test_catalog_view(self):
        """Verifies catalog listing and course display."""
        response = self.client.get(reverse('catalog'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core_lms/catalog.html')
        self.assertContains(response, "CC-DJANGO-101")

    def test_course_player_auto_enrollment(self):
        """Verifies that launching the course player automatically initializes learner enrollment without 404."""
        self.client.login(username='learner_bob', password='Password@123')
        response = self.client.get(reverse('course_player', kwargs={'course_id': self.course.id}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core_lms/course_player.html')
        self.assertTrue(Enrollment.objects.filter(user=self.learner, course=self.course).exists())

    def test_competency_matrix_view_authenticated(self):
        """Verifies that competency matrix renders for authenticated learner."""
        self.client.login(username='learner_bob', password='Password@123')
        response = self.client.get(reverse('competency_matrix'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core_lms/competency_matrix.html')

    def test_knowledge_hub_view(self):
        """Verifies that knowledge hub public catalog returns HTTP 200."""
        response = self.client.get(reverse('knowledge_hub'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core_lms/knowledge_hub.html')


class PredictiveAdvisorAndPeerTests(TestCase):
    """Validates CareerTrack gap diagnostics, recommendation ranking, and peer following."""

    def setUp(self):
        self.client = Client()
        self.track = CareerTrack.objects.create(
            title="SecOps Architect",
            description="Security benchmark role.",
            target_cloud_devops=80,
            target_software_eng=75,
            target_agile_delivery=75,
            target_data_literacy=70,
            target_cybersecurity=95,
        )
        self.instructor = User.objects.create_user(
            username='mentor_sec',
            password='Password@123',
            is_staff=True,
        )
        self.learner = User.objects.create_user(
            username='learner_sam',
            password='Password@123',
        )
        self.learner.profile.target_track = self.track
        self.learner.profile.save()

        self.sec_course = Course.objects.create(
            title="Cloud Hardening & Nagios Telemetry",
            code="CC-SEC-901",
            category="security",
            level="intermediate",
            description="Practical course covering VPC hardening, HTTPS proxies, and telemetry monitoring.",
            instructor=self.instructor,
        )
        Module.objects.create(
            course=self.sec_course,
            title="Hardening Foundations",
            order=1,
            estimated_duration=60,
            content="Security foundations module.",
        )

        CompetencyScore.objects.create(
            user=self.learner, competency_area='cybersecurity', score=50.0, remarks="Needs improvement"
        )
        CompetencyScore.objects.create(
            user=self.learner, competency_area='cloud_devops', score=85.0, remarks="Strong baseline"
        )
        CompetencyScore.objects.create(
            user=self.learner, competency_area='software_eng', score=75.0, remarks="Target met"
        )
        CompetencyScore.objects.create(
            user=self.learner, competency_area='agile_delivery', score=75.0, remarks="Target met"
        )
        CompetencyScore.objects.create(
            user=self.learner, competency_area='data_literacy', score=70.0, remarks="Target met"
        )
        CompetencyScore.objects.create(
            user=self.instructor, competency_area='cybersecurity', score=96.0, remarks="Mentor level"
        )

    def test_career_track_readiness_and_recommendations(self):
        """Weakest competency gap should drive top course and mentor recommendation."""
        result = generate_futuristic_recommendations(self.learner)
        diagnostics = result['diagnostics']
        self.assertEqual(diagnostics['weakest_area']['area'], 'cybersecurity')
        self.assertTrue(len(result['recommendations']) >= 1)
        top_rec = result['recommendations'][0]
        self.assertEqual(top_rec['course'], self.sec_course)
        self.assertEqual(top_rec['mentor_match'].user, self.instructor)

    def test_peer_follow_and_self_follow_guard(self):
        """Users can follow peers, cannot self-follow, and see leaderboard on /network/."""
        self_follow = PeerFollow(follower=self.learner, following=self.learner)
        with self.assertRaises(ValidationError):
            self_follow.clean()

        self.client.login(username='learner_sam', password='Password@123')
        resp = self.client.post(reverse('toggle_follow', kwargs={'username': 'mentor_sec'}))
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(PeerFollow.objects.filter(follower=self.learner, following=self.instructor).exists())

        network_resp = self.client.get(reverse('peer_network'))
        self.assertEqual(network_resp.status_code, 200)
        self.assertContains(network_resp, 'mentor_sec')

    def test_peer_profile_and_matrix_comparison(self):
        """Peer profile blueprint and matrix comparison overlay render cleanly."""
        self.client.login(username='learner_sam', password='Password@123')
        peer_resp = self.client.get(reverse('peer_profile', kwargs={'username': 'mentor_sec'}))
        self.assertEqual(peer_resp.status_code, 200)
        self.assertTemplateUsed(peer_resp, 'core_lms/peer_profile.html')

        matrix_resp = self.client.get(reverse('competency_matrix') + '?compare=mentor_sec')
        self.assertEqual(matrix_resp.status_code, 200)
        self.assertEqual(matrix_resp.context['compared_peer'], self.instructor)

    def test_non_staff_cannot_override_competency_scores(self):
        """Regular learners are blocked from submitting formal assessor scores."""
        self.client.login(username='learner_sam', password='Password@123')
        resp = self.client.post(
            reverse('competency_matrix'),
            {
                'user': self.learner.id,
                'competency_area': 'cybersecurity',
                'score': 99.0,
                'remarks': 'Attempting unauthorized boost across all areas.',
            },
        )
        self.assertEqual(resp.status_code, 302)
        score = CompetencyScore.objects.get(user=self.learner, competency_area='cybersecurity')
        self.assertEqual(float(score.score), 50.0)

    def test_profile_settings_update(self):
        """Learners can customize their target career track and weekly study pace."""
        self.client.login(username='learner_sam', password='Password@123')
        resp = self.client.post(
            reverse('profile_settings'),
            {
                'headline': 'Cloud Security Specialist',
                'target_track': self.track.id,
                'primary_focus': 'cybersecurity',
                'weekly_goal_modules': 5,
                'bio': 'Focusing on Zero-Trust pipelines.',
                'is_public': True,
            },
        )
        self.assertEqual(resp.status_code, 302)
        self.learner.profile.refresh_from_db()
        self.assertEqual(self.learner.profile.weekly_goal_modules, 5)
        self.assertEqual(self.learner.profile.headline, 'Cloud Security Specialist')


class InteractiveQuizLabAndCertificateTests(TestCase):
    """Validates graded multi-question quizzes, scenario labs, notes, certificates, and health check."""

    def setUp(self):
        self.client = Client()
        self.instructor = User.objects.create_user(username='prof_dev', password='Password@123', is_staff=True)
        self.learner = User.objects.create_user(username='learner_dev', password='Password@123')
        self.course = Course.objects.create(
            title="Production Containers & Verification",
            code="CC-CONT-501",
            category="cloud_devops",
            level="advanced",
            description="End-to-end Docker, Compose volumes, and healthcheck probing.",
            instructor=self.instructor,
        )
        self.module = Module.objects.create(
            course=self.course,
            title="Docker Volumes & Healthchecks",
            order=1,
            estimated_duration=45,
            content="Detailed container storage instructions.",
        )
        self.quiz = Quiz.objects.create(
            module=self.module,
            title="Container Persistence Check",
            passing_score=70,
            total_questions=2,
        )
        self.q1 = QuizQuestion.objects.create(
            quiz=self.quiz, prompt="Which option persists DB state across container restarts?", order=1
        )
        self.q1_right = QuizChoice.objects.create(question=self.q1, text="Named Docker volume", is_correct=True)
        self.q1_wrong = QuizChoice.objects.create(question=self.q1, text="Container memory only", is_correct=False)

        self.challenge = LabChallenge.objects.create(
            module=self.module,
            title="Configure Compose Healthcheck",
            scenario="Add healthcheck and volume definitions.",
            validation_keywords="volume, healthcheck, restart",
            difficulty="advanced",
            xp_reward=80,
        )

    def test_quiz_grading_boosts_score_and_issues_certificate(self):
        """Passing the quiz updates ModuleProgress, issues Certificate at 100%, and boosts skill."""
        self.client.login(username='learner_dev', password='Password@123')
        fail_resp = self.client.post(
            reverse('submit_quiz', kwargs={'course_id': self.course.id, 'module_id': self.module.id}),
            {f'question_{self.q1.id}': self.q1_wrong.id},
        )
        self.assertEqual(fail_resp.status_code, 302)
        self.assertFalse(QuizAttempt.objects.filter(user=self.learner, quiz=self.quiz, passed=True).exists())

        pass_resp = self.client.post(
            reverse('submit_quiz', kwargs={'course_id': self.course.id, 'module_id': self.module.id}),
            {f'question_{self.q1.id}': self.q1_right.id},
        )
        self.assertEqual(pass_resp.status_code, 302)
        self.assertTrue(ModuleProgress.objects.filter(user=self.learner, module=self.module, completed=True).exists())
        cert = Certificate.objects.get(user=self.learner, course=self.course)
        cert_page = self.client.get(reverse('certificate_detail', kwargs={'cert_code': cert.certificate_code}))
        self.assertEqual(cert_page.status_code, 200)
        self.assertContains(cert_page, cert.certificate_code)

    def test_scenario_lab_verification_and_note_and_health(self):
        """Lab submission verifier, peer notes, and Render /health/ probe work cleanly."""
        self.client.login(username='learner_dev', password='Password@123')
        short_resp = self.client.post(
            reverse('submit_lab', kwargs={'course_id': self.course.id, 'module_id': self.module.id}),
            {'submission_text': 'needs healthcheck volume and restart policy configured cleanly in yaml'},
        )
        self.assertEqual(short_resp.status_code, 302)
        sub = LabSubmission.objects.get(user=self.learner, challenge=self.challenge)
        self.assertEqual(sub.status, 'verified')

        note_resp = self.client.post(
            reverse('add_module_note', kwargs={'course_id': self.course.id, 'module_id': self.module.id}),
            {'content': 'Remember to mount named volumes under /var/lib/postgresql/data.'},
        )
        self.assertEqual(note_resp.status_code, 302)
        self.assertTrue(ModuleNote.objects.filter(module=self.module, author=self.learner).exists())

        health = self.client.get(reverse('health_check'))
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.json()['status'], 'ok')


class InstructorAuthoringStudioTests(TestCase):
    """Validates in-portal course, module, custom quiz/question, and lab authoring for instructors."""

    def setUp(self):
        self.client = Client()
        self.instructor = User.objects.create_user(
            username='studio_prof',
            password='Password@123',
            is_staff=True,
        )
        self.learner = User.objects.create_user(
            username='studio_student',
            password='Password@123',
        )

    def test_instructor_can_create_course_module_custom_quiz_and_lab(self):
        """Instructors can author courses, chapters, custom quiz questions, and labs from the portal."""
        self.client.login(username='studio_prof', password='Password@123')

        course_resp = self.client.post(
            reverse('course_create'),
            {
                'title': 'Custom Kubernetes Delivery',
                'code': 'CC-K8S-301',
                'category': 'cloud_devops',
                'level': 'advanced',
                'description': 'Hands-on Kubernetes workloads, probes, and declarative Helm pipelines.',
                'is_published': True,
            },
        )
        self.assertEqual(course_resp.status_code, 302)
        course = Course.objects.get(code='CC-K8S-301')

        mod_resp = self.client.post(
            reverse('module_create', kwargs={'course_id': course.id}),
            {
                'title': 'Readiness & Liveness Probes',
                'order': 1,
                'estimated_duration': 45,
                'content': 'Configure HTTP livenessProbe and readinessProbe endpoints safely.',
                'next_action': 'build_quiz',
            },
        )
        self.assertEqual(mod_resp.status_code, 302)
        module = Module.objects.get(course=course, order=1)

        quiz_meta = self.client.post(
            reverse('quiz_builder', kwargs={'course_id': course.id, 'module_id': module.id}),
            {
                'action': 'save_quiz',
                'title': 'K8s Health Probe Mastery Quiz',
                'passing_score': 80,
            },
        )
        self.assertEqual(quiz_meta.status_code, 302)
        quiz = Quiz.objects.get(module=module)
        self.assertEqual(quiz.title, 'K8s Health Probe Mastery Quiz')

        q_resp = self.client.post(
            reverse('quiz_builder', kwargs={'course_id': course.id, 'module_id': module.id}),
            {
                'action': 'add_question',
                'prompt': 'Which probe stops Kubernetes from routing Service traffic until ready?',
                'explanation': 'readinessProbe gates Service endpoint readiness.',
                'choice_1': 'readinessProbe',
                'choice_2': 'docker_build',
                'choice_3': 'static_url',
                'choice_4': '',
                'correct_choice': '1',
            },
        )
        self.assertEqual(q_resp.status_code, 302)
        quiz.refresh_from_db()
        self.assertEqual(quiz.total_questions, 1)
        self.assertEqual(quiz.questions.first().choices.filter(is_correct=True).first().text, 'readinessProbe')

        lab_resp = self.client.post(
            reverse('lab_builder', kwargs={'course_id': course.id, 'module_id': module.id}),
            {
                'title': 'Author HTTP Readiness Probe',
                'difficulty': 'advanced',
                'xp_reward': 95,
                'scenario': 'Add a Kubernetes HTTP readinessProbe targeting /health/ on port 8000.',
                'starter_code': 'readinessProbe:\n  # configure httpGet',
                'validation_keywords': 'readinessProbe, httpGet, /health/, 8000',
            },
        )
        self.assertEqual(lab_resp.status_code, 302)
        self.assertTrue(LabChallenge.objects.filter(module=module, title='Author HTTP Readiness Probe').exists())

        player_resp = self.client.get(reverse('course_player', kwargs={'course_id': course.id}))
        self.assertEqual(player_resp.status_code, 200)
        self.assertContains(player_resp, 'K8s Health Probe Mastery Quiz')
        self.assertContains(player_resp, 'readinessProbe')

        question_id = quiz.questions.first().id
        del_resp = self.client.post(
            reverse(
                'delete_quiz_question',
                kwargs={'course_id': course.id, 'module_id': module.id, 'question_id': question_id},
            )
        )
        self.assertEqual(del_resp.status_code, 302)
        quiz.refresh_from_db()
        self.assertEqual(quiz.total_questions, 0)

    def test_learner_cannot_access_instructor_course_or_quiz_builder(self):
        """Regular learners are blocked from creating catalog courses or authoring quizzes."""
        course = Course.objects.create(
            title="Restricted Course",
            code="CC-LOCK-101",
            category="security",
            level="foundational",
            description="Security syllabus managed solely by authorized faculty.",
            instructor=self.instructor,
        )
        module = Module.objects.create(
            course=course, title="Locked Mod", order=1, estimated_duration=30, content="Security text."
        )
        self.client.login(username='studio_student', password='Password@123')

        create_course_resp = self.client.post(
            reverse('course_create'),
            {
                'title': 'Unauthorized Course',
                'code': 'CC-BAD-999',
                'category': 'security',
                'level': 'foundational',
                'description': 'Should be rejected for non-staff accounts.',
                'is_published': True,
            },
        )
        self.assertEqual(create_course_resp.status_code, 302)
        self.assertFalse(Course.objects.filter(code='CC-BAD-999').exists())

        builder_resp = self.client.get(
            reverse('quiz_builder', kwargs={'course_id': course.id, 'module_id': module.id})
        )
        self.assertEqual(builder_resp.status_code, 302)

    def test_updating_quiz_passing_marks_persists_across_both_forms(self):
        """Updating passing_score works both via Update Settings and synced Add Question submits."""
        course = Course.objects.create(
            title="Custom Passing Marks Course",
            code="CC-PASS-101",
            category="software_eng",
            level="intermediate",
            description="Course validating minimum passing threshold updates cleanly.",
            instructor=self.instructor,
        )
        module = Module.objects.create(
            course=course, title="Grading Criteria Mod", order=1, estimated_duration=25, content="Module body."
        )
        self.client.login(username='studio_prof', password='Password@123')

        url = reverse('quiz_builder', kwargs={'course_id': course.id, 'module_id': module.id})
        resp_add = self.client.post(
            url,
            {
                'action': 'add_question',
                'quiz_title_sync': 'Synced Quiz Title',
                'quiz_passing_score_sync': '85',
                'prompt': 'Synced threshold question?',
                'explanation': '',
                'choice_1': 'Yes',
                'choice_2': 'No',
                'choice_3': '',
                'choice_4': '',
                'correct_choice': '1',
            },
        )
        self.assertEqual(resp_add.status_code, 302)
        quiz = Quiz.objects.get(module=module)
        self.assertEqual(quiz.title, 'Synced Quiz Title')
        self.assertEqual(quiz.passing_score, 85)

        resp_update = self.client.post(
            url,
            {
                'action': 'save_quiz',
                'title': 'Updated Quiz Criteria',
                'passing_score': '5',
            },
        )
        self.assertEqual(resp_update.status_code, 302)
        quiz.refresh_from_db()
        self.assertEqual(quiz.passing_score, 5)

        player_resp = self.client.get(reverse('course_player', kwargs={'course_id': course.id}))
        self.assertContains(player_resp, 'Pass: 5%')
