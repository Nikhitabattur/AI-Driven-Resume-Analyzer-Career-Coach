from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Job, JobApplication, UserProfile, ParsedResume, JobRoleSkillTemplate, ATSAnalysis, JobRoleRecommendation, InterviewQuestion


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """
    Custom User admin with role field support.
    """
    list_display = ['username', 'email', 'role', 'is_staff', 'is_active']
    list_filter = ['role', 'is_staff', 'is_active']

    # Add role field to the add form
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Additional Info', {
            'fields': ('role',),
        }),
    )

    # Add role field to the edit form
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Additional Info', {
            'fields': ('role',),
        }),
    )


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    """
    Admin interface for Job model.
    """
    list_display = ['title', 'company_name', 'location', 'status', 'application_count', 'created_at']
    list_filter = ['status', 'created_at', 'location']
    search_fields = ['title', 'company_name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'created_at'


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    """
    Admin interface for JobApplication model.
    """
    list_display = ['job', 'candidate', 'status', 'applied_at']
    list_filter = ['status', 'applied_at']
    search_fields = ['job__title', 'candidate__username', 'cover_letter']
    readonly_fields = ['applied_at', 'updated_at']
    date_hierarchy = 'applied_at'


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """
    Admin interface for UserProfile model.
    """
    list_display = ['user', 'phone', 'location', 'current_role', 'target_role', 'years_of_experience', 'created_at']
    list_filter = ['created_at', 'updated_at']
    search_fields = ['user__username', 'user__email', 'phone', 'location', 'current_role', 'target_role']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'created_at'


@admin.register(ParsedResume)
class ParsedResumeAdmin(admin.ModelAdmin):
    """
    Admin interface for ParsedResume model.
    """
    list_display = ['user', 'name', 'email', 'get_skills_count', 'get_education_count', 'get_experience_count', 'parsed_at', 'updated_at']
    list_filter = ['parsed_at', 'updated_at']
    search_fields = ['user__username', 'user__email', 'name', 'email', 'mobile']
    readonly_fields = ['user', 'raw_data', 'skills', 'education', 'experience', 'name', 'email', 'mobile', 'parsed_at', 'updated_at']
    date_hierarchy = 'parsed_at'

    def get_skills_count(self, obj):
        """Return the number of skills extracted."""
        return len(obj.skills) if obj.skills else 0
    get_skills_count.short_description = 'Skills Count'

    def get_education_count(self, obj):
        """Return the number of education entries."""
        return len(obj.education) if obj.education else 0
    get_education_count.short_description = 'Education Count'

    def get_experience_count(self, obj):
        """Return the number of experience entries."""
        return len(obj.experience) if obj.experience else 0
    get_experience_count.short_description = 'Experience Count'


@admin.register(JobRoleSkillTemplate)
class JobRoleSkillTemplateAdmin(admin.ModelAdmin):
    """
    Admin interface for JobRoleSkillTemplate model.
    """
    list_display = ['title', 'get_required_skills_count', 'get_optional_skills_count', 'min_years_of_experience', 'created_at']
    list_filter = ['min_years_of_experience', 'created_at']
    search_fields = ['title', 'description', 'required_skills', 'optional_skills']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'created_at'

    def get_required_skills_count(self, obj):
        """Return the number of required skills."""
        return len(obj.required_skills) if obj.required_skills else 0
    get_required_skills_count.short_description = 'Required Skills'

    def get_optional_skills_count(self, obj):
        """Return the number of optional skills."""
        return len(obj.optional_skills) if obj.optional_skills else 0
    get_optional_skills_count.short_description = 'Optional Skills'


@admin.register(ATSAnalysis)
class ATSAnalysisAdmin(admin.ModelAdmin):
    """
    Admin interface for ATSAnalysis model.
    """
    list_display = ['user', 'role_title', 'ats_score', 'get_matched_count', 'get_missing_count', 'analyzed_at']
    list_filter = ['ats_score', 'analyzed_at', 'role_title']
    search_fields = ['user__username', 'user__email', 'role_title', 'matched_skills', 'missing_skills']
    readonly_fields = ['user', 'role_title', 'ats_score', 'matched_skills', 'missing_skills',
                      'optional_matched_skills', 'skill_match_score', 'optional_skill_bonus',
                      'experience_score_component', 'analyzed_at']
    date_hierarchy = 'analyzed_at'

    def get_matched_count(self, obj):
        """Return the number of matched skills."""
        return len(obj.matched_skills) if obj.matched_skills else 0
    get_matched_count.short_description = 'Matched Skills'

    def get_missing_count(self, obj):
        """Return the number of missing skills."""
        return len(obj.missing_skills) if obj.missing_skills else 0
    get_missing_count.short_description = 'Missing Skills'


@admin.register(JobRoleRecommendation)
class JobRoleRecommendationAdmin(admin.ModelAdmin):
    """
    Admin interface for JobRoleRecommendation model.
    """
    list_display = ['user', 'role_title', 'match_score', 'get_matched_required_count', 'get_missing_required_count', 'recommended_at']
    list_filter = ['match_score', 'recommended_at', 'role_title']
    search_fields = ['user__username', 'user__email', 'role_title', 'matched_required_skills', 'missing_required_skills']
    readonly_fields = ['user', 'role_title', 'match_score', 'matched_required_skills', 'missing_required_skills',
                      'optional_matched_skills', 'skill_coverage', 'experience_fit', 'recommended_at']
    date_hierarchy = 'recommended_at'

    def get_matched_required_count(self, obj):
        """Return the number of matched required skills."""
        return len(obj.matched_required_skills) if obj.matched_required_skills else 0
    get_matched_required_count.short_description = 'Matched Skills'

    def get_missing_required_count(self, obj):
        """Return the number of missing required skills."""
        return len(obj.missing_required_skills) if obj.missing_required_skills else 0
    get_missing_required_count.short_description = 'Missing Skills'


@admin.register(InterviewQuestion)
class InterviewQuestionAdmin(admin.ModelAdmin):
    """
    Admin interface for InterviewQuestion model.
    """
    list_display = ['user', 'role_title', 'question_type', 'difficulty', 'question_count', 'generated_at']
    list_filter = ['question_type', 'difficulty', 'generated_at', 'role_title']
    search_fields = ['user__username', 'user__email', 'role_title', 'skills_focused']
    readonly_fields = ['user', 'role_title', 'skills_focused', 'question_type', 'difficulty', 'questions', 'generated_at']
    date_hierarchy = 'generated_at'

    def question_count(self, obj):
        """Return the number of questions in this set."""
        return obj.question_count()
    question_count.short_description = 'Questions'

