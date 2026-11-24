"""
Data Models for Capacity Connect LMS.

Covers:
- Course: Central capacity-building curriculum
- Module: Sequential instructional units within a course
- Quiz: Knowledge checks attached to modules
- Enrollment: Learner enrollment state & progress tracking
- CompetencyScore: Multi-dimensional skill assessments
- KnowledgeArticle: Knowledge Hub publications & playbooks
"""

from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify


class Course(models.Model):
    """
    Represents a training or capacity-building course in the portal.
    """
    CATEGORY_CHOICES = [
        ('cloud_devops', 'Cloud Infrastructure & DevOps'),
        ('software_eng', 'Software Engineering & Architecture'),
        ('agile_gov', 'Agile Governance & Delivery'),
        ('data_analytics', 'Data Literacy & Analytics'),
        ('security', 'Cybersecurity & Compliance'),
    ]

    LEVEL_CHOICES = [
        ('foundational', 'Foundational'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]

    title = models.CharField(max_length=200, help_text="Course title")
    code = models.CharField(max_length=50, unique=True, help_text="Course identification code (e.g., CC-DEVOPS-101)")
    description = models.TextField(help_text="Comprehensive overview of the course objectives")
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='cloud_devops')
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default='foundational')
    instructor = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='courses_instructed',
        help_text="Course author or instructor"
    )
    is_published = models.BooleanField(default=True, help_text="Visibility toggle for learner catalog")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Course"
        verbose_name_plural = "Courses"

    def __str__(self):
        return f"[{self.code}] {self.title}"

    @property
    def total_modules(self):
        return self.modules.count()


class Module(models.Model):
    """
    A single instructional chapter or unit inside a Course.
    """
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='modules')
    title = models.CharField(max_length=200, help_text="Module title")
    order = models.PositiveIntegerField(default=1, help_text="Sequence order within the course")
    content = models.TextField(help_text="Detailed instructional content, lecture notes, or guide")
    estimated_duration = models.PositiveIntegerField(default=30, help_text="Estimated study duration in minutes")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['course', 'order']
        unique_together = ('course', 'order')
        verbose_name = "Course Module"
        verbose_name_plural = "Course Modules"

    def __str__(self):
        return f"{self.course.code} - Mod {self.order}: {self.title}"


class Quiz(models.Model):
    """
    A knowledge verification quiz associated with a Course Module.
    """
    module = models.OneToOneField(Module, on_delete=models.CASCADE, related_name='quiz')
    title = models.CharField(max_length=200, help_text="Quiz assessment title")
    passing_score = models.PositiveIntegerField(default=70, help_text="Minimum passing percentage (e.g., 70 for 70%)")
    total_questions = models.PositiveIntegerField(default=5, help_text="Number of evaluation questions")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Module Quiz"
        verbose_name_plural = "Module Quizzes"

    def __str__(self):
        return f"Quiz: {self.title} ({self.module.course.code})"


class Enrollment(models.Model):
    """
    Learner enrollment status, progress percentage, and completion timestamps.
    """
    STATUS_CHOICES = [
        ('enrolled', 'Enrolled'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('dropped', 'Dropped'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    enrolled_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='enrolled')
    progress_percentage = models.PositiveIntegerField(default=0, help_text="Progress from 0 to 100")
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('user', 'course')
        ordering = ['-enrolled_at']
        verbose_name = "Enrollment"
        verbose_name_plural = "Enrollments"

    def __str__(self):
        return f"{self.user.username} -> {self.course.code} ({self.status} - {self.progress_percentage}%)"


class CompetencyScore(models.Model):
    """
    Quantitative capability scores for workforce skill matrices and radar chart analytics.
    """
    COMPETENCY_DIMENSIONS = [
        ('cloud_devops', 'Cloud Infrastructure & DevOps'),
        ('software_eng', 'Software Architecture & Development'),
        ('agile_delivery', 'Agile Governance & Delivery'),
        ('data_literacy', 'Data Literacy & Analytics'),
        ('cybersecurity', 'Cybersecurity & Compliance'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='competency_scores')
    competency_area = models.CharField(max_length=50, choices=COMPETENCY_DIMENSIONS)
    score = models.DecimalField(max_digits=5, decimal_places=2, help_text="Assessed score (0.00 to 100.00)")
    assessment_date = models.DateField(auto_now=True)
    evaluator = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='evaluated_scores',
        help_text="Lead assessor or automated evaluation engine"
    )
    remarks = models.TextField(blank=True, null=True, help_text="Evaluator observations or recommended action plan")

    class Meta:
        ordering = ['user', 'competency_area']
        unique_together = ('user', 'competency_area')
        verbose_name = "Competency Score"
        verbose_name_plural = "Competency Scores"

    def __str__(self):
        return f"{self.user.username} - {self.get_competency_area_display()}: {self.score}%"


class KnowledgeArticle(models.Model):
    """
    Knowledge Hub publication for organizational best practices, architecture blueprints, and playbooks.
    """
    CATEGORY_CHOICES = [
        ('playbook', 'DevOps & Infrastructure Playbook'),
        ('architecture', 'Systems Architecture Blueprint'),
        ('best_practice', 'Engineering Best Practice'),
        ('case_study', 'Capacity Building Case Study'),
    ]

    title = models.CharField(max_length=250)
    slug = models.SlugField(max_length=250, unique=True, blank=True)
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='knowledge_articles')
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='best_practice')
    summary = models.TextField(max_length=500, help_text="Executive summary of the publication")
    content = models.TextField(help_text="Detailed article content in markdown/HTML format")
    tags = models.CharField(max_length=200, help_text="Comma-separated keywords (e.g., Docker, Terraform, AWS, CI/CD)")
    is_featured = models.BooleanField(default=False, help_text="Highlight in Knowledge Hub carousel")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Knowledge Article"
        verbose_name_plural = "Knowledge Articles"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"[{self.get_category_display()}] {self.title}"
