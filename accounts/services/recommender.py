"""
Job Role Recommendation Service

This service analyzes user skills and experience to recommend
suitable job roles based on industry templates.
"""

import logging
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)


class RoleRecommender:
    """
    Recommends job roles based on user's skills, experience, and preferences.
    """

    # Scoring weights
    SKILL_COVERAGE_WEIGHT = 0.7
    EXPERIENCE_FIT_WEIGHT = 0.3

    @staticmethod
    def recommend_roles_for_user(user, top_n: int = 10) -> List[Dict]:
        """
        Generate job role recommendations for a user.

        Args:
            user: User instance
            top_n: Maximum number of recommendations to return

        Returns:
            List of recommendation dictionaries sorted by match score (descending)

        Example:
            >>> recommendations = recommend_roles_for_user(user, top_n=5)
            >>> for rec in recommendations:
            ...     print(f"{rec['title']}: {rec['match_score']:.0f}%")
        """
        from accounts.models import JobRoleSkillTemplate, ParsedResume, UserProfile

        # Get user's skills and experience
        try:
            parsed_resume = user.parsed_resume
            user_skills = [skill.lower().strip() for skill in (parsed_resume.skills or [])]
        except Exception:
            logger.warning(f"No parsed resume found for user: {user.username}")
            return []

        # Get user's experience
        try:
            user_profile = user.profile
            years_of_experience = user_profile.years_of_experience or 0
        except Exception:
            years_of_experience = 0

        # Get all job role templates
        role_templates = JobRoleSkillTemplate.objects.all()

        recommendations = []

        for template in role_templates:
            # Calculate match score for this role
            recommendation = RoleRecommender._calculate_match_score(
                user_skills,
                years_of_experience,
                template
            )

            if recommendation:
                recommendations.append(recommendation)

        # Sort by match score descending
        recommendations.sort(key=lambda x: x['match_score'], reverse=True)

        # Return top N
        return recommendations[:top_n]

    @staticmethod
    def _calculate_match_score(user_skills: List[str], years_of_experience: float,
                                role_template) -> Optional[Dict]:
        """
        Calculate how well a user matches a job role template.

        Args:
            user_skills: List of user's skills (lowercase)
            years_of_experience: User's years of experience
            role_template: JobRoleSkillTemplate instance

        Returns:
            Dictionary with match details or None if required skills is empty
        """
        # Get template skills
        required_skills = [skill.lower().strip() for skill in (role_template.required_skills or [])]
        optional_skills = [skill.lower().strip() for skill in (role_template.optional_skills or [])]

        # Skip if no required skills defined
        if not required_skills:
            return None

        # Calculate skill overlap
        matched_required = [skill for skill in required_skills if skill in user_skills]
        missing_required = [skill for skill in required_skills if skill not in user_skills]
        skill_overlap = len(matched_required)

        # Calculate skill coverage (0-1)
        skill_coverage = skill_overlap / len(required_skills)

        # Calculate experience fit (0-1)
        min_experience = role_template.min_years_of_experience
        if min_experience and min_experience > 0:
            experience_fit = min(years_of_experience / min_experience, 1.0)
        else:
            experience_fit = 1.0

        # Calculate optional matched skills
        optional_matched = [skill for skill in optional_skills if skill in user_skills]

        # Calculate overall match score (0-100)
        match_score = (
            (skill_coverage * RoleRecommender.SKILL_COVERAGE_WEIGHT * 100) +
            (experience_fit * RoleRecommender.EXPERIENCE_FIT_WEIGHT * 100)
        )

        return {
            'title': role_template.title,
            'description': role_template.description or '',
            'match_score': round(match_score, 2),
            'skill_coverage': round(skill_coverage, 3),
            'experience_fit': round(experience_fit, 3),
            'matched_required_skills': matched_required,
            'missing_required_skills': missing_required,
            'optional_matched_skills': optional_matched,
            'total_required_skills': len(required_skills),
            'total_matched_required': len(matched_required),
            'total_optional_skills': len(optional_skills),
            'total_matched_optional': len(optional_matched),
            'years_of_experience': years_of_experience,
            'min_required_experience': min_experience,
        }

    @staticmethod
    def save_recommendations(user, recommendations: List[Dict], top_n: int = 5) -> int:
        """
        Save recommendations to the database.

        Args:
            user: User instance
            recommendations: List of recommendation dictionaries
            top_n: Number of top recommendations to save

        Returns:
            Number of recommendations saved
        """
        from accounts.models import JobRoleRecommendation

        # Clear old recommendations for this user
        JobRoleRecommendation.objects.filter(user=user).delete()

        # Save new recommendations
        saved_count = 0
        for rec in recommendations[:top_n]:
            JobRoleRecommendation.objects.create(
                user=user,
                role_title=rec['title'],
                match_score=rec['match_score'],
                matched_required_skills=rec['matched_required_skills'],
                missing_required_skills=rec['missing_required_skills'],
                optional_matched_skills=rec['optional_matched_skills'],
                skill_coverage=rec['skill_coverage'],
                experience_fit=rec['experience_fit'],
            )
            saved_count += 1

        logger.info(f"Saved {saved_count} recommendations for user: {user.username}")
        return saved_count

    @staticmethod
    def get_recommendation_insights(recommendations: List[Dict]) -> Dict:
        """
        Generate insights from recommendations.

        Args:
            recommendations: List of recommendation dictionaries

        Returns:
            Dictionary with insights and statistics
        """
        if not recommendations:
            return {
                'total_roles': 0,
                'average_match': 0,
                'best_match': None,
                'most_common_missing_skills': [],
            }

        total_roles = len(recommendations)
        average_match = sum(rec['match_score'] for rec in recommendations) / total_roles
        best_match = recommendations[0]

        # Find most common missing skills across all recommended roles
        all_missing_skills = []
        for rec in recommendations:
            all_missing_skills.extend(rec['missing_required_skills'])

        # Count frequency of missing skills
        from collections import Counter
        missing_skill_counts = Counter(all_missing_skills)
        most_common_missing = [
            {'skill': skill, 'count': count}
            for skill, count in missing_skill_counts.most_common(5)
        ]

        return {
            'total_roles': total_roles,
            'average_match': round(average_match, 2),
            'best_match': best_match,
            'most_common_missing_skills': most_common_missing,
        }

    @staticmethod
    def filter_by_score(recommendations: List[Dict], min_score: float) -> List[Dict]:
        """
        Filter recommendations by minimum match score.

        Args:
            recommendations: List of recommendation dictionaries
            min_score: Minimum match score (0-100)

        Returns:
            Filtered list of recommendations
        """
        return [rec for rec in recommendations if rec['match_score'] >= min_score]

    @staticmethod
    def get_skill_gap_summary(recommendations: List[Dict]) -> Dict[str, List[str]]:
        """
        Get a summary of skill gaps across recommended roles.

        Args:
            recommendations: List of recommendation dictionaries

        Returns:
            Dictionary with 'high_priority' and 'low_priority' skill gaps
        """
        # Count missing skill frequency
        from collections import Counter
        all_missing = []
        for rec in recommendations[:5]:  # Top 5 roles
            all_missing.extend(rec['missing_required_skills'])

        missing_counts = Counter(all_missing)

        # Categorize by frequency
        high_priority = [skill for skill, count in missing_counts.items() if count >= 3]
        medium_priority = [skill for skill, count in missing_counts.items() if 1 < count < 3]
        low_priority = [skill for skill, count in missing_counts.items() if count == 1]

        return {
            'high_priority': high_priority,
            'medium_priority': medium_priority,
            'low_priority': low_priority,
        }
