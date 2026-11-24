"""
Django Admin Configuration for Capacity Connect Core LMS.

Provides customized ModelAdmin interfaces with:
- Informative list_display tables
- Multi-field search capabilities
- Dimensional filters
- Inline module management for courses
"""

from django.contrib import admin
from .models import Course, Module, Quiz, Enrollment, CompetencyScore, KnowledgeArticle


class ModuleInline(admin.StackedInline):
    """
    Allows instructors to add modules directly when editing a Course.
    """
    model = Module
    extra = 1
    fields = ('title', 'order', 'estimated_duration', 'content')


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('code', 'title', 'category', 'level', 'instructor', 'is_published', 'total_modules', 'created_at')
    list_filter = ('category', 'level', 'is_published', 'created_at')
    search_fields = ('code', 'title', 'description', 'instructor__username')
    ordering = ('-created_at',)
    inlines = [ModuleInline]
    fieldsets = (
        ('Course Identification', {
            'fields': ('code', 'title', 'category', 'level', 'instructor')
        }),
        ('Curriculum Details', {
            'fields': ('description', 'is_published')
        }),
    )


@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'order', 'estimated_duration', 'created_at')
    list_filter = ('course__category', 'course')
    search_fields = ('title', 'content', 'course__title', 'course__code')
    ordering = ('course', 'order')


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ('title', 'module', 'passing_score', 'total_questions', 'created_at')
    list_filter = ('passing_score', 'created_at')
    search_fields = ('title', 'module__title', 'module__course__code')


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('user', 'course', 'status', 'progress_percentage', 'enrolled_at', 'completed_at')
    list_filter = ('status', 'enrolled_at', 'course__category')
    search_fields = ('user__username', 'user__email', 'course__title', 'course__code')
    ordering = ('-enrolled_at',)
    readonly_fields = ('enrolled_at',)


@admin.register(CompetencyScore)
class CompetencyScoreAdmin(admin.ModelAdmin):
    list_display = ('user', 'competency_area', 'score', 'assessment_date', 'evaluator')
    list_filter = ('competency_area', 'assessment_date')
    search_fields = ('user__username', 'evaluator__username', 'remarks')
    ordering = ('user', 'competency_area')


@admin.register(KnowledgeArticle)
class KnowledgeArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'author', 'is_featured', 'created_at', 'updated_at')
    list_filter = ('category', 'is_featured', 'created_at')
    search_fields = ('title', 'summary', 'content', 'tags', 'author__username')
    prepopulated_fields = {'slug': ('title',)}
    ordering = ('-created_at',)
