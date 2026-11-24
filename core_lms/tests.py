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

from .models import Course, Module, Quiz, Enrollment, CompetencyScore, KnowledgeArticle
from .forms import CourseCreateForm, ModuleCreateForm, CompetencyAssessmentForm, LearnerRegistrationForm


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
