"""
ATS (Applicant Tracking System) Scorer Service

This service calculates ATS scores for users based on their resume data
against job role skill templates.
"""

import logging
from typing import Dict, Optional, List
from django.core.exceptions import ObjectDoesNotExist

logger = logging.getLogger(__name__)


class SkillGapAnalysis:
    """
    Analyzes skill gaps and computes ATS scores for job applications.
    """

    # Scoring weights (must sum to 1.0)
    SKILL_MATCH_WEIGHT = 0.6
    OPTIONAL_SKILL_WEIGHT = 0.2
    EXPERIENCE_WEIGHT = 0.2

    @staticmethod
    def analyze_user_for_role(user, role_title: str) -> Optional[Dict]:
        """
        Analyze a user's resume against a specific job role template.

        Args:
            user: User instance
            role_title: Target job role title (e.g., "Frontend Developer")

        Returns:
            Dictionary containing analysis results or None if analysis cannot be performed

        Example:
            >>> result = analyze_user_for_role(user, "Backend Engineer")
            >>> print(result['ats_score'])
            75
        """
        from accounts.models import JobRoleSkillTemplate, ParsedResume, UserProfile

        # Get the job role template
        try:
            role_template = JobRoleSkillTemplate.objects.get(title__iexact=role_title)
        except ObjectDoesNotExist:
            logger.warning(f"No job role template found for: {role_title}")
            return None

        # Get user's parsed resume
        try:
            parsed_resume = user.parsed_resume
        except ObjectDoesNotExist:
            logger.warning(f"No parsed resume found for user: {user.username}")
            return None

        # Get user's profile for experience data
        try:
            user_profile = user.profile
            years_of_experience = user_profile.years_of_experience or 0
        except ObjectDoesNotExist:
            years_of_experience = 0

        # Perform the analysis
        analysis = SkillGapAnalysis._calculate_ats_score(
            parsed_resume,
            role_template,
            years_of_experience
        )

        return analysis

    @staticmethod
    def _calculate_ats_score(parsed_resume, role_template, years_of_experience: float) -> Dict:
        """
        Calculate ATS score based on skills, experience, and education.

        Args:
            parsed_resume: ParsedResume instance
            role_template: JobRoleSkillTemplate instance
            years_of_experience: User's years of experience

        Returns:
            Dictionary with complete analysis results
        """
        # Extract data from parsed resume
        user_skills = [skill.lower().strip() for skill in parsed_resume.skills or []]
        required_skills = [skill.lower().strip() for skill in role_template.required_skills or []]
        optional_skills = [skill.lower().strip() for skill in role_template.optional_skills or []]

        # Calculate skill matching
        matched_skills = []
        missing_skills = []

        for skill in required_skills:
            if skill in user_skills:
                matched_skills.append(skill)
            else:
                missing_skills.append(skill)

        # Calculate skill match score (0-1)
        if required_skills:
            skill_match_score = len(matched_skills) / len(required_skills)
        else:
            skill_match_score = 1.0

        # Calculate optional skill bonus
        optional_matched_skills = []
        for skill in optional_skills:
            if skill in user_skills:
                optional_matched_skills.append(skill)

        if optional_skills:
            optional_skill_bonus = len(optional_matched_skills) / len(optional_skills)
        else:
            optional_skill_bonus = 0.0

        # Calculate experience score
        min_experience = role_template.min_years_of_experience
        if min_experience and min_experience > 0:
            experience_score = min(years_of_experience / min_experience, 1.0)
        else:
            experience_score = 1.0

        # Calculate overall ATS score (0-100)
        ats_score = int(round(
            (skill_match_score * SkillGapAnalysis.SKILL_MATCH_WEIGHT * 100) +
            (optional_skill_bonus * SkillGapAnalysis.OPTIONAL_SKILL_WEIGHT * 100) +
            (experience_score * SkillGapAnalysis.EXPERIENCE_WEIGHT * 100)
        ))

        # Generate suggestions for missing skills
        suggestions = SkillGapAnalysis._generate_suggestions(
            missing_skills,
            role_template
        )

        return {
            'role_title': role_template.title,
            'ats_score': ats_score,
            'matched_skills': matched_skills,
            'missing_skills': missing_skills,
            'optional_matched_skills': optional_matched_skills,
            'skill_match_score': skill_match_score,
            'optional_skill_bonus': optional_skill_bonus,
            'experience_score_component': experience_score,
            'total_required_skills': len(required_skills),
            'total_matched_skills': len(matched_skills),
            'total_optional_skills': len(optional_skills),
            'suggestions': suggestions,
            'years_of_experience': years_of_experience,
            'min_required_experience': min_experience,
        }

    @staticmethod
    def _generate_suggestions(missing_skills: List[str], role_template) -> List[str]:
        """
        Generate actionable suggestions for improving ATS score.

        Args:
            missing_skills: List of skills the user is missing
            role_template: JobRoleSkillTemplate instance

        Returns:
            List of suggestion strings
        """
        suggestions = []

        if not missing_skills:
            suggestions.append("Great job! You have all the required skills for this role.")
        else:
            skill_list = ", ".join(missing_skills[:5])  # List first 5
            if len(missing_skills) > 5:
                skill_list += f", and {len(missing_skills) - 5} more"
            suggestions.append(f"Focus on learning: {skill_list}")

        # Experience suggestions
        if role_template.min_years_of_experience:
            suggestions.append(
                f"This role typically requires {role_template.min_years_of_experience}+ years of experience. "
                f"Highlight relevant projects and achievements."
            )

        # Optional skills suggestions
        if role_template.optional_skills:
            suggestions.append(
                f"Consider also learning these optional skills to stand out: "
                f"{', '.join(role_template.optional_skills[:3])}"
            )

        # General suggestions
        suggestions.append("Add specific projects that demonstrate your skills.")
        suggestions.append("Quantify your achievements with metrics and results.")
        suggestions.append("Include relevant certifications and online courses.")

        return suggestions

    @staticmethod
    def save_analysis(user, analysis_result: Dict) -> None:
        """
        Save or update ATS analysis in the database.

        Args:
            user: User instance
            analysis_result: Analysis result dictionary from calculate_ats_score
        """
        from accounts.models import ATSAnalysis

        # Get or create analysis
        analysis, created = ATSAnalysis.objects.update_or_create(
            user=user,
            role_title=analysis_result['role_title'],
            defaults={
                'ats_score': analysis_result['ats_score'],
                'matched_skills': analysis_result['matched_skills'],
                'missing_skills': analysis_result['missing_skills'],
                'optional_matched_skills': analysis_result['optional_matched_skills'],
                'skill_match_score': analysis_result['skill_match_score'],
                'optional_skill_bonus': analysis_result['optional_skill_bonus'],
                'experience_score_component': analysis_result['experience_score_component'],
            }
        )

        logger.info(
            f"{'Created' if created else 'Updated'} ATS analysis for "
            f"{user.username} - {analysis_result['role_title']} "
            f"(Score: {analysis_result['ats_score']})"
        )

    @staticmethod
    def get_available_roles() -> List[str]:
        """
        Get list of all available job role titles.

        Returns:
            List of role title strings
        """
        from accounts.models import JobRoleSkillTemplate
        return list(JobRoleSkillTemplate.objects.values_list('title', flat=True).order_by('title'))

    @staticmethod
    def get_role_description(role_title: str) -> str:
        """
        Get description for a job role.

        Args:
            role_title: Job role title

        Returns:
            Description string or empty string if not found
        """
        from accounts.models import JobRoleSkillTemplate
        try:
            role = JobRoleSkillTemplate.objects.get(title__iexact=role_title)
            return role.description or ""
        except JobRoleSkillTemplate.DoesNotExist:
            return ""
