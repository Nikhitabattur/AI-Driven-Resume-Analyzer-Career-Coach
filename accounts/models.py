from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
import json


class User(AbstractUser):
    """
    Custom User model with role field for employer and candidate.
    """
    ROLE_CHOICES = [
        ('employer', 'Employer'),
        ('candidate', 'Candidate'),
    ]

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='candidate',
        help_text='User role: employer or candidate'
    )

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


class Job(models.Model):
    """
    Job posting model for employers to post jobs.
    """
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('closed', 'Closed'),
        ('draft', 'Draft'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    company_name = models.CharField(max_length=200, default='Company')
    location = models.CharField(max_length=200, default='Remote')
    salary_min = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    salary_max = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    requirements = models.TextField(help_text='Job requirements and qualifications', blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    employer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posted_jobs')

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Job'
        verbose_name_plural = 'Jobs'

    def __str__(self):
        return f"{self.title} at {self.company_name}"

    @property
    def application_count(self):
        return self.applications.count()


class UserProfile(models.Model):
    """
    Extended user profile with additional details and resume.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=20, blank=True, null=True, help_text='Contact phone number')
    location = models.CharField(max_length=200, blank=True, null=True, help_text='City, State/Country')
    linkedin_url = models.URLField(blank=True, null=True, help_text='LinkedIn profile URL')
    github_url = models.URLField(blank=True, null=True, help_text='GitHub profile URL')
    current_role = models.CharField(max_length=200, blank=True, null=True, help_text='Current job title')
    target_role = models.CharField(max_length=200, blank=True, null=True, help_text='Target job title')
    years_of_experience = models.DecimalField(max_digits=4, decimal_places=1, blank=True, null=True, help_text='Total years of experience')
    resume = models.FileField(upload_to='resumes/%Y/%m/%d/', blank=True, null=True, help_text='Upload your resume (PDF, DOC, DOCX - Max 5MB)')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'

    def __str__(self):
        return f"{self.user.username}'s Profile"


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """
    Automatically create a UserProfile when a new User is created.
    """
    if created:
        UserProfile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """
    Automatically save the UserProfile when the User is saved.
    """
    if hasattr(instance, 'profile'):
        instance.profile.save()
    else:
        UserProfile.objects.get_or_create(user=instance)


class JobApplication(models.Model):
    """
    Job application model for candidates to apply for jobs.
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('reviewed', 'Reviewed'),
        ('interviewed', 'Interviewed'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    ]

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='applications')
    candidate = models.ForeignKey(User, on_delete=models.CASCADE, related_name='job_applications')
    cover_letter = models.TextField(help_text='Why are you interested in this position?', blank=True)
    resume = models.FileField(upload_to='resumes/%Y/%m/', blank=True, null=True, help_text='Upload your resume (PDF, DOC, DOCX)')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-applied_at']
        verbose_name = 'Job Application'
        verbose_name_plural = 'Job Applications'
        unique_together = ['job', 'candidate']  # Prevent duplicate applications

    def __str__(self):
        return f"{self.candidate.username} - {self.job.title}"


class ParsedResume(models.Model):
    """
    Stores parsed resume data extracted from uploaded resumes.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='parsed_resume')
    raw_data = models.JSONField(default=dict, help_text='Complete raw parsed data from resume')
    skills = models.JSONField(default=list, help_text='List of extracted skills')
    education = models.JSONField(default=list, help_text='List of education entries')
    experience = models.JSONField(default=list, help_text='List of work experience entries')
    name = models.CharField(max_length=200, blank=True, null=True, help_text='Extracted full name')
    email = models.EmailField(blank=True, null=True, help_text='Extracted email address')
    mobile = models.CharField(max_length=20, blank=True, null=True, help_text='Extracted mobile number')
    parsed_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Parsed Resume'
        verbose_name_plural = 'Parsed Resumes'

    def __str__(self):
        return f"Parsed Resume - {self.user.username}"


class JobRoleSkillTemplate(models.Model):
    """
    Template defining required and optional skills for different job roles.
    Used for ATS scoring and skill gap analysis.
    """
    title = models.CharField(max_length=200, unique=True, help_text='Job role title (e.g., Frontend Developer, Backend Engineer)')
    description = models.TextField(blank=True, help_text='Description of the role')
    required_skills = models.JSONField(default=list, help_text='List of required skills for this role')
    optional_skills = models.JSONField(default=list, help_text='List of optional/desirable skills')
    min_years_of_experience = models.FloatField(null=True, blank=True, help_text='Minimum years of experience required')
    preferred_education_keywords = models.JSONField(default=list, help_text='Preferred education keywords (e.g., Bachelor, Master, PhD)')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Job Role Skill Template'
        verbose_name_plural = 'Job Role Skill Templates'
        ordering = ['title']

    def __str__(self):
        return self.title


class ATSAnalysis(models.Model):
    """
    Stores ATS (Applicant Tracking System) analysis results for users.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ats_analyses')
    role_title = models.CharField(max_length=200, help_text='Job role title analyzed against')
    ats_score = models.IntegerField(help_text='Overall ATS score (0-100)')
    matched_skills = models.JSONField(default=list, help_text='Skills the user has that match requirements')
    missing_skills = models.JSONField(default=list, help_text='Required skills the user is missing')
    optional_matched_skills = models.JSONField(default=list, help_text='Optional skills the user has')
    skill_match_score = models.FloatField(default=0.0, help_text='Skill matching component (0-1)')
    optional_skill_bonus = models.FloatField(default=0.0, help_text='Optional skills bonus (0-1)')
    experience_score_component = models.FloatField(default=0.0, help_text='Experience score component (0-1)')
    analyzed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'ATS Analysis'
        verbose_name_plural = 'ATS Analyses'
        ordering = ['-analyzed_at']
        unique_together = ['user', 'role_title']  # One analysis per user per role

    def __str__(self):
        return f"{self.user.username} - {self.role_title} (Score: {self.ats_score})"


class JobRoleRecommendation(models.Model):
    """
    Stores job role recommendations for users based on their skills and experience.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='role_recommendations')
    role_title = models.CharField(max_length=200, help_text='Recommended job role title')
    match_score = models.FloatField(help_text='Match score (0-100)')
    matched_required_skills = models.JSONField(default=list, help_text='Required skills user has')
    missing_required_skills = models.JSONField(default=list, help_text='Required skills user is missing')
    optional_matched_skills = models.JSONField(default=list, help_text='Optional skills user has')
    skill_coverage = models.FloatField(default=0.0, help_text='Skill coverage component (0-1)')
    experience_fit = models.FloatField(default=0.0, help_text='Experience fit component (0-1)')
    recommended_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Job Role Recommendation'
        verbose_name_plural = 'Job Role Recommendations'
        ordering = ['-match_score', '-recommended_at']
        indexes = [
            models.Index(fields=['user', '-match_score']),
            models.Index(fields=['recommended_at']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.role_title} ({self.match_score:.0f}%)"


class InterviewQuestion(models.Model):
    """
    Stores generated interview questions for users based on their target role and skills.
    """
    QUESTION_TYPE_CHOICES = [
        ('behavioral', 'Behavioral'),
        ('technical', 'Technical'),
        ('mixed', 'Mixed (Behavioral + Technical)'),
    ]

    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
        ('mixed', 'Mixed Difficulty'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='interview_questions')
    role_title = models.CharField(max_length=200, help_text='Job role title for interview')
    skills_focused = models.JSONField(default=list, help_text='List of skills focused in questions')
    question_type = models.CharField(
        max_length=20,
        choices=QUESTION_TYPE_CHOICES,
        default='mixed',
        help_text='Type of interview questions'
    )
    difficulty = models.CharField(
        max_length=20,
        choices=DIFFICULTY_CHOICES,
        default='mixed',
        help_text='Difficulty level of questions'
    )
    questions = models.JSONField(
        default=list,
        help_text='List of question objects with question_text, type, difficulty, suggested_topic'
    )
    generated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Interview Question Set'
        verbose_name_plural = 'Interview Question Sets'
        ordering = ['-generated_at']
        indexes = [
            models.Index(fields=['user', '-generated_at']),
            models.Index(fields=['role_title']),
            models.Index(fields=['question_type']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.role_title} ({self.get_question_type_display()}) - {self.generated_at.strftime('%Y-%m-%d')}"

    def question_count(self):
        """Return the total number of questions in this set."""
        return len(self.questions) if self.questions else 0

    def get_questions_by_difficulty(self, difficulty):
        """Filter questions by difficulty level."""
        if not self.questions:
            return []
        return [q for q in self.questions if q.get('difficulty') == difficulty]