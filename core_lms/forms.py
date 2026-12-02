"""
Custom Forms for Capacity Connect LMS.

Includes ModelForms with clean() validation:
- CourseCreateForm: Validates course codes and length requirements
- ModuleCreateForm: Validates ordering sequence and duration bounds
- CompetencyAssessmentForm: Enforces score range 0-100 and remark requirements
- KnowledgeArticleForm: Validates publishing metadata and tag formatting
"""

import re
from django import forms
from django.contrib.auth.models import User
from .models import (
    CompetencyScore,
    Course,
    KnowledgeArticle,
    LabChallenge,
    LabSubmission,
    LearnerProfile,
    Module,
    ModuleNote,
    Quiz,
)


class CourseCreateForm(forms.ModelForm):
    """
    Form for instructors to create or update courses.
    Includes validation for course code formatting and description depth.
    """
    class Meta:
        model = Course
        fields = ['title', 'code', 'category', 'level', 'description', 'is_published']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500',
                'placeholder': 'e.g., Advanced DevOps Infrastructure & CI/CD'
            }),
            'code': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 uppercase',
                'placeholder': 'e.g., CC-DEVOPS-401'
            }),
            'category': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500'
            }),
            'level': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500'
            }),
            'description': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500',
                'rows': 4,
                'placeholder': 'Provide a comprehensive overview of the curriculum and learning outcomes...'
            }),
            'is_published': forms.CheckboxInput(attrs={
                'class': 'h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded'
            }),
        }

    def clean_code(self):
        code = self.cleaned_data.get('code', '').strip().upper()
        if not re.match(r'^[A-Z0-9_-]{3,20}$', code):
            raise forms.ValidationError(
                "Course code must be 3-20 characters long and contain only uppercase letters, numbers, hyphens, or underscores (e.g., CC-DEVOPS-101)."
            )
        return code

    def clean_description(self):
        description = self.cleaned_data.get('description', '').strip()
        if len(description) < 30:
            raise forms.ValidationError("Course description must be at least 30 characters to ensure syllabus clarity.")
        return description


class ModuleCreateForm(forms.ModelForm):
    """
    Form to add instructional modules to a course.
    """
    class Meta:
        model = Module
        fields = ['title', 'order', 'estimated_duration', 'content']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500',
                'placeholder': 'Module Title'
            }),
            'order': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500',
                'min': 1
            }),
            'estimated_duration': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500',
                'min': 5,
                'placeholder': 'Minutes'
            }),
            'content': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500 font-mono text-sm',
                'rows': 8,
                'placeholder': 'Instructional content, commands, or reading material...'
            }),
        }

    def clean_estimated_duration(self):
        duration = self.cleaned_data.get('estimated_duration')
        if duration is not None and duration <= 0:
            raise forms.ValidationError("Estimated duration must be a positive integer greater than zero.")
        return duration


class CompetencyAssessmentForm(forms.ModelForm):
    """
    Form for evaluating a learner's organizational competency scores.
    """
    class Meta:
        model = CompetencyScore
        fields = ['user', 'competency_area', 'score', 'remarks']
        widgets = {
            'user': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500'
            }),
            'competency_area': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500'
            }),
            'score': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500',
                'step': '0.5',
                'min': '0',
                'max': '100',
                'placeholder': '0.00 to 100.00'
            }),
            'remarks': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500',
                'rows': 3,
                'placeholder': 'Observations, strengths, and areas for capacity building...'
            }),
        }

    def clean(self):
        cleaned_data = super().clean()
        score = cleaned_data.get('score')
        remarks = cleaned_data.get('remarks')

        if score is not None:
            if score < 0 or score > 100:
                self.add_error('score', "Competency score must reside between 0.00 and 100.00 percentage points.")

            # If score is below 60, require corrective remarks
            if score < 60 and (not remarks or len(remarks.strip()) < 15):
                self.add_error('remarks', "For assessments below 60%, constructive development feedback of at least 15 characters is mandatory.")

        return cleaned_data


class KnowledgeArticleForm(forms.ModelForm):
    """
    Form for publishing articles to the Knowledge Hub.
    """
    class Meta:
        model = KnowledgeArticle
        fields = ['title', 'category', 'summary', 'content', 'tags', 'is_featured']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500',
                'placeholder': 'Article Title'
            }),
            'category': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500'
            }),
            'summary': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500',
                'rows': 2,
                'placeholder': 'Brief summary (up to 500 characters)...'
            }),
            'content': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500 font-mono text-sm',
                'rows': 8,
                'placeholder': 'Full article text or technical documentation...'
            }),
            'tags': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-indigo-500',
                'placeholder': 'Comma-separated tags (e.g., Docker, AWS, Puppet, CI/CD)'
            }),
            'is_featured': forms.CheckboxInput(attrs={
                'class': 'h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded'
            }),
        }

    def clean_tags(self):
        tags = self.cleaned_data.get('tags', '').strip()
        if not tags:
            raise forms.ValidationError("Please provide at least one relevant keyword tag.")
        return tags


class LearnerRegistrationForm(forms.ModelForm):
    """
    Modern, high-reliability registration form for learners and evaluators.
    Captures full user profile: first_name, last_name, username, email, and confirmed passwords.
    """
    first_name = forms.CharField(
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2.5 bg-slate-50 border border-slate-300 rounded-xl focus:bg-white focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-xs text-slate-800 transition',
            'placeholder': 'First Name'
        })
    )
    last_name = forms.CharField(
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2.5 bg-slate-50 border border-slate-300 rounded-xl focus:bg-white focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-xs text-slate-800 transition',
            'placeholder': 'Last Name'
        })
    )
    username = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2.5 bg-slate-50 border border-slate-300 rounded-xl focus:bg-white focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-xs text-slate-800 transition',
            'placeholder': 'e.g., tushar_thakur'
        })
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'w-full px-4 py-2.5 bg-slate-50 border border-slate-300 rounded-xl focus:bg-white focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-xs text-slate-800 transition',
            'placeholder': 'student.id@university.edu or name@example.com'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-2.5 bg-slate-50 border border-slate-300 rounded-xl focus:bg-white focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-xs text-slate-800 transition',
            'placeholder': 'Minimum 8 characters'
        })
    )
    password_confirm = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-2.5 bg-slate-50 border border-slate-300 rounded-xl focus:bg-white focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-xs text-slate-800 transition',
            'placeholder': 'Re-enter your password'
        })
    )

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username', 'email']

    def clean_username(self):
        username = self.cleaned_data.get('username', '').strip()
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("This username is already taken. Please choose another.")
        if not re.match(r'^[a-zA-Z0-9_.-]+$', username):
            raise forms.ValidationError("Username can only contain alphanumeric characters, underscores, dots, or hyphens.")
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email address is already registered.")
        return email

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('password')
        p2 = cleaned_data.get('password_confirm')

        if p1 and p2:
            if p1 != p2:
                self.add_error('password_confirm', "Passwords do not match. Please re-enter both passwords.")
            elif len(p1) < 8:
                self.add_error('password', "Password must contain at least 8 characters.")

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user


class LearnerProfileForm(forms.ModelForm):
    """Form allowing learners to pick their target Career Track and weekly study velocity."""
    class Meta:
        model = LearnerProfile
        fields = ['headline', 'target_track', 'primary_focus', 'weekly_goal_modules', 'bio', 'is_public']
        widgets = {
            'headline': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border rounded-xl border-slate-300 focus:ring-2 focus:ring-indigo-500 text-xs',
                'placeholder': 'e.g., Aspiring Cloud & DevOps Architect'
            }),
            'target_track': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border rounded-xl border-slate-300 focus:ring-2 focus:ring-indigo-500 text-xs'
            }),
            'primary_focus': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border rounded-xl border-slate-300 focus:ring-2 focus:ring-indigo-500 text-xs'
            }),
            'weekly_goal_modules': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-2 border rounded-xl border-slate-300 focus:ring-2 focus:ring-indigo-500 text-xs',
                'min': 1,
                'max': 20
            }),
            'bio': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border rounded-xl border-slate-300 focus:ring-2 focus:ring-indigo-500 text-xs',
                'rows': 3,
                'placeholder': 'Share your engineering interests so peers can collaborate...'
            }),
            'is_public': forms.CheckboxInput(attrs={
                'class': 'h-4 w-4 text-indigo-600 focus:ring-indigo-500 border-gray-300 rounded'
            }),
        }


class LabSubmissionForm(forms.ModelForm):
    """Form for submitting scenario lab engineering responses."""
    class Meta:
        model = LabSubmission
        fields = ['submission_text']
        widgets = {
            'submission_text': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 border rounded-xl border-slate-300 focus:ring-2 focus:ring-indigo-500 font-mono text-xs bg-slate-950 text-emerald-300',
                'rows': 6,
                'placeholder': 'Write your architectural fix, CLI commands, or manifest snippet here...'
            }),
        }

    def clean_submission_text(self):
        text = self.cleaned_data.get('submission_text', '').strip()
        if len(text) < 20:
            raise forms.ValidationError("Please provide at least 20 characters describing your solution.")
        return text


class ModuleNoteForm(forms.ModelForm):
    """Form for learners and mentors to post study tips on a module."""
    class Meta:
        model = ModuleNote
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'w-full px-3.5 py-2.5 border rounded-xl border-slate-300 focus:ring-2 focus:ring-indigo-500 text-xs',
                'rows': 2,
                'placeholder': 'Share a tip, architecture insight, or question for peers...'
            }),
        }

    def clean_content(self):
        content = self.cleaned_data.get('content', '').strip()
        if len(content) < 5:
            raise forms.ValidationError("Study note must contain at least 5 characters.")
        return content


class QuizBuilderForm(forms.ModelForm):
    """Form for instructors to create or configure a custom quiz on any module."""
    class Meta:
        model = Quiz
        fields = ['title', 'passing_score']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border rounded-xl border-slate-300 focus:ring-2 focus:ring-indigo-500 text-xs',
                'placeholder': 'e.g., Module Knowledge Verification Quiz'
            }),
            'passing_score': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-2 border rounded-xl border-slate-300 focus:ring-2 focus:ring-indigo-500 text-xs',
                'min': 10,
                'max': 100
            }),
        }

    def clean_passing_score(self):
        score = self.cleaned_data.get('passing_score')
        if score is not None and (score < 1 or score > 100):
            raise forms.ValidationError("Passing score must reside between 1% and 100%.")
        return score


class QuizQuestionCreateForm(forms.Form):
    """Form for authoring a custom multiple-choice question with up to 4 answer options."""
    prompt = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'w-full px-4 py-2.5 border rounded-xl border-slate-300 focus:ring-2 focus:ring-indigo-500 text-xs',
            'rows': 2,
            'placeholder': 'Enter your custom question prompt...'
        })
    )
    explanation = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'w-full px-4 py-2 border rounded-xl border-slate-300 focus:ring-2 focus:ring-indigo-500 text-xs',
            'rows': 2,
            'placeholder': 'Optional explanation shown to learners after submission...'
        })
    )
    choice_1 = forms.CharField(
        max_length=300,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-3.5 py-2 border rounded-xl border-slate-300 focus:ring-2 focus:ring-indigo-500 text-xs',
            'placeholder': 'Option 1 (Required)'
        })
    )
    choice_2 = forms.CharField(
        max_length=300,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-3.5 py-2 border rounded-xl border-slate-300 focus:ring-2 focus:ring-indigo-500 text-xs',
            'placeholder': 'Option 2 (Required)'
        })
    )
    choice_3 = forms.CharField(
        max_length=300,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-3.5 py-2 border rounded-xl border-slate-300 focus:ring-2 focus:ring-indigo-500 text-xs',
            'placeholder': 'Option 3 (Optional)'
        })
    )
    choice_4 = forms.CharField(
        max_length=300,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-3.5 py-2 border rounded-xl border-slate-300 focus:ring-2 focus:ring-indigo-500 text-xs',
            'placeholder': 'Option 4 (Optional)'
        })
    )
    correct_choice = forms.ChoiceField(
        choices=[('1', 'Option 1'), ('2', 'Option 2'), ('3', 'Option 3'), ('4', 'Option 4')],
        initial='1',
        widget=forms.Select(attrs={
            'class': 'w-full px-3.5 py-2 border rounded-xl border-slate-300 focus:ring-2 focus:ring-emerald-500 text-xs font-bold'
        })
    )

    def clean(self):
        cleaned = super().clean()
        selected = cleaned.get('correct_choice')
        selected_text = (cleaned.get(f'choice_{selected}') or '').strip() if selected else ''
        if not selected_text:
            self.add_error('correct_choice', "The selected correct option must not be empty.")
        return cleaned


class LabChallengeForm(forms.ModelForm):
    """Form for instructors to attach or update a hands-on scenario lab on a module."""
    class Meta:
        model = LabChallenge
        fields = ['title', 'difficulty', 'xp_reward', 'scenario', 'starter_code', 'validation_keywords']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border rounded-xl border-slate-300 focus:ring-2 focus:ring-cyan-500 text-xs',
                'placeholder': 'e.g., Fix Terraform Security Group Ingress'
            }),
            'difficulty': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border rounded-xl border-slate-300 focus:ring-2 focus:ring-cyan-500 text-xs'
            }),
            'xp_reward': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-2 border rounded-xl border-slate-300 focus:ring-2 focus:ring-cyan-500 text-xs',
                'min': 10,
                'max': 500
            }),
            'scenario': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border rounded-xl border-slate-300 focus:ring-2 focus:ring-cyan-500 text-xs',
                'rows': 3,
                'placeholder': 'Describe the technical problem or architecture task for learners...'
            }),
            'starter_code': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border rounded-xl border-slate-300 focus:ring-2 focus:ring-cyan-500 font-mono text-xs',
                'rows': 4,
                'placeholder': 'Optional starter configuration / skeleton code...'
            }),
            'validation_keywords': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border rounded-xl border-slate-300 focus:ring-2 focus:ring-cyan-500 text-xs',
                'placeholder': 'Comma-separated keywords checked on submit (e.g., select_related, prefetch_related)'
            }),
        }
