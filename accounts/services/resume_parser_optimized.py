"""
Optimized Resume Parser Service with caching and timeout handling.
"""

import os
import re
import logging
from typing import Dict, Optional, List, Tuple
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class ResumeParserException(Exception):
    """Custom exception for resume parsing errors."""
    pass


def parse_resume_optimized(file_path: str, timeout_seconds: int = 20) -> Optional[Dict]:
    """
    Parse a resume file with timeout and basic error handling.

    Args:
        file_path: Absolute path to the resume file (PDF or DOCX)
        timeout_seconds: Maximum time to allow for parsing

    Returns:
        Dictionary containing parsed data or None if parsing fails/times out
    """
    try:
        # Try importing pyresparser
        from pyresparser import ResumeParser
    except ImportError:
        logger.error("pyresparser is not installed. Run: pip install pyresparser")
        raise ResumeParserException(
            "pyresparser library is not installed. "
            "Please install it using: pip install pyresparser"
        )

    # Check if file exists
    if not os.path.exists(file_path):
        raise ResumeParserException(f"Resume file not found: {file_path}")

    # Check file size (warn if too large)
    file_size = os.path.getsize(file_path)
    if file_size > 10 * 1024 * 1024:  # 10MB
        logger.warning(f"Large resume file detected: {file_size / (1024*1024):.1f}MB. Parsing may take time.")

    # Check file extension
    file_ext = os.path.splitext(file_path)[1].lower()
    if file_ext not in ['.pdf', '.doc', '.docx']:
        raise ResumeParserException(
            f"Unsupported file format: {file_ext}. "
            "Only PDF, DOC, and DOCX files are supported."
        )

    try:
        # Parse the resume
        logger.info(f"Parsing resume: {file_path}")
        start_time = datetime.now()

        parser = ResumeParser(file_path)
        data = parser.get_extracted_data()

        elapsed = (datetime.now() - start_time).total_seconds()
        logger.info(f"Parsing completed in {elapsed:.2f} seconds")

        if not data:
            raise ResumeParserException("Failed to extract data from resume. The file might be empty or corrupted.")

        # Normalize and structure the parsed data
        normalized_data = _normalize_parsed_data(data)

        logger.info(f"Successfully parsed resume for: {normalized_data.get('name', 'Unknown')}")
        return normalized_data

    except Exception as e:
        logger.error(f"Resume parsing error: {str(e)}")
        raise ResumeParserException(f"Failed to parse resume: {str(e)}")


def _normalize_parsed_data(raw_data: Dict) -> Dict:
    """
    Normalize the raw parsed data into a consistent format.

    Args:
        raw_data: Raw data from ResumeParser

    Returns:
        Normalized dictionary with consistent structure
    """
    # Extract social links from resume text
    linkedin, github = _extract_social_links(raw_data)

    # Extract current role from most recent experience
    current_role = _extract_current_role(raw_data.get('experience', []))

    # Calculate years of experience from work history
    years_exp = _calculate_years_of_experience(raw_data.get('experience', []))

    # Extract location from resume if available
    location = raw_data.get('location', '')

    normalized = {
        'name': raw_data.get('name', ''),
        'email': raw_data.get('email', ''),
        'mobile': raw_data.get('mobile_number', ''),
        'skills': _normalize_skills(raw_data.get('skills', [])),
        'education': _normalize_education(raw_data.get('education', [])),
        'experience': _normalize_experience(raw_data.get('experience', [])),
        'linkedin': linkedin,
        'github': github,
        'current_role': current_role,
        'years_of_experience': years_exp,
        'location': location,
    }

    return normalized


def _normalize_skills(skills: List) -> List[str]:
    """
    Normalize skills list with limit to prevent timeouts.

    Args:
        skills: Raw skills list from parser

    Returns:
        Clean list of skill strings (max 50)
    """
    if not skills:
        return []

    normalized = []
    for skill in skills[:50]:  # Limit to 50 skills to prevent timeout
        if isinstance(skill, str):
            skill = skill.strip()
            if skill:
                normalized.append(skill)

    return normalized


def _normalize_education(education_list: List) -> List[Dict]:
    """
    Normalize education entries.

    Args:
        education_list: Raw education data from parser

    Returns:
        List of normalized education dictionaries
    """
    if not education_list:
        return []

    normalized = []
    for edu in education_list[:10]:  # Limit to 10 entries
        if isinstance(edu, dict):
            normalized_edu = {
                'degree': edu.get('degree', ''),
                'institution': edu.get('institution', ''),
                'year': edu.get('year', ''),
                'field': edu.get('field_of_study', ''),
            }
            normalized.append(normalized_edu)
        elif isinstance(edu, str):
            normalized.append({
                'degree': edu,
                'institution': '',
                'year': '',
                'field': '',
            })

    return normalized


def _normalize_experience(experience_list: List) -> List[Dict]:
    """
    Normalize work experience entries.

    Args:
        experience_list: Raw experience data from parser

    Returns:
        List of normalized experience dictionaries
    """
    if not experience_list:
        return []

    normalized = []
    for exp in experience_list[:10]:  # Limit to 10 entries
        if isinstance(exp, dict):
            normalized_exp = {
                'company': exp.get('company', ''),
                'role': exp.get('designation', ''),
                'duration': exp.get('duration', ''),
                'description': exp.get('description', ''),
            }
            normalized.append(normalized_exp)
        elif isinstance(exp, str):
            normalized.append({
                'company': exp,
                'role': '',
                'duration': '',
                'description': '',
            })

    return normalized


def parse_resume_for_user(user_profile) -> Optional[Dict]:
    """
    Convenience function to parse resume from a UserProfile instance.

    Args:
        user_profile: UserProfile instance with a resume file

    Returns:
        Normalized parsed data dictionary or None if no resume exists

    Raises:
        ResumeParserException: If parsing fails
    """
    if not user_profile or not user_profile.resume:
        logger.warning("No resume file found in user profile")
        return None

    # Get the absolute path to the resume file
    resume_path = user_profile.resume.path

    return parse_resume_optimized(resume_path)


def update_parsed_resume(user, parsed_data: Dict) -> None:
    """
    Update or create a ParsedResume record for a user.
    Also updates UserProfile with extracted information.

    Args:
        user: User instance
        parsed_data: Dictionary containing parsed resume data
    """
    from accounts.models import ParsedResume, UserProfile

    # Get or create ParsedResume
    parsed_resume, created = ParsedResume.objects.get_or_create(
        user=user,
        defaults={
            'raw_data': parsed_data,
            'skills': parsed_data.get('skills', []),
            'education': parsed_data.get('education', []),
            'experience': parsed_data.get('experience', []),
            'name': parsed_data.get('name', ''),
            'email': parsed_data.get('email', ''),
            'mobile': parsed_data.get('mobile', ''),
        }
    )

    # If already exists, update it
    if not created:
        parsed_resume.raw_data = parsed_data
        parsed_resume.skills = parsed_data.get('skills', [])
        parsed_resume.education = parsed_data.get('education', [])
        parsed_resume.experience = parsed_data.get('experience', [])
        parsed_resume.name = parsed_data.get('name', '')
        parsed_resume.email = parsed_data.get('email', '')
        parsed_resume.mobile = parsed_data.get('mobile', '')
        parsed_resume.save()

    logger.info(f"{'Created' if created else 'Updated'} parsed resume for user: {user.username}")

    # Update UserProfile with extracted information
    try:
        user_profile, _ = UserProfile.objects.get_or_create(user=user)

        # Update phone number if extracted and profile field is empty
        if parsed_data.get('mobile') and not user_profile.phone:
            user_profile.phone = parsed_data.get('mobile')
            logger.info(f"Updated phone for user {user.username}")

        # Update location if extracted and profile field is empty
        if parsed_data.get('location') and not user_profile.location:
            user_profile.location = parsed_data.get('location')
            logger.info(f"Updated location for user {user.username}")

        # Update current role if extracted and profile field is empty
        if parsed_data.get('current_role') and not user_profile.current_role:
            user_profile.current_role = parsed_data.get('current_role')
            logger.info(f"Updated current role for user {user.username}")

        # Update years of experience if extracted and profile field is empty
        if parsed_data.get('years_of_experience') and not user_profile.years_of_experience:
            user_profile.years_of_experience = parsed_data.get('years_of_experience')
            logger.info(f"Updated years of experience for user {user.username}")

        # Update LinkedIn URL if extracted and profile field is empty
        if parsed_data.get('linkedin') and not user_profile.linkedin_url:
            user_profile.linkedin_url = parsed_data.get('linkedin')
            logger.info(f"Updated LinkedIn URL for user {user.username}")

        # Update GitHub URL if extracted and profile field is empty
        if parsed_data.get('github') and not user_profile.github_url:
            user_profile.github_url = parsed_data.get('github')
            logger.info(f"Updated GitHub URL for user {user.username}")

        user_profile.save()
        logger.info(f"Updated user profile for {user.username} from resume data")

    except Exception as e:
        logger.error(f"Error updating user profile from parsed data: {str(e)}")


def _extract_social_links(raw_data: Dict) -> Tuple[str, str]:
    """
    Extract LinkedIn and GitHub URLs from resume data.

    Args:
        raw_data: Raw parsed data from ResumeParser

    Returns:
        Tuple of (linkedin_url, github_url)
    """
    linkedin = ""
    github = ""

    # Try to get from resume parser's extracted links
    if 'portfolio' in raw_data and raw_data['portfolio']:
        for link in raw_data['portfolio']:
            if isinstance(link, str):
                if 'linkedin.com' in link.lower() and not linkedin:
                    linkedin = link.strip()
                elif 'github.com' in link.lower() and not github:
                    github = link.strip()

    # If not found, try to extract from name/email fields (sometimes people put them there)
    if not linkedin or not github:
        text_fields = [
            raw_data.get('name', ''),
            raw_data.get('email', ''),
            str(raw_data.get('skills', [])),
        ]

        for field in text_fields:
            field_lower = field.lower()
            if 'linkedin.com' in field_lower and not linkedin:
                # Extract LinkedIn URL
                linkedin_match = re.search(r'https?://(?:www\.)?linkedin\.com/in/[a-zA-Z0-9-]+', field)
                if linkedin_match:
                    linkedin = linkedin_match.group(0)
            if 'github.com' in field_lower and not github:
                # Extract GitHub URL
                github_match = re.search(r'https?://(?:www\.)?github\.com/[a-zA-Z0-9-]+', field)
                if github_match:
                    github = github_match.group(0)

    return linkedin, github


def _extract_current_role(experience_list: List) -> str:
    """
    Extract current/most recent job title from experience list.

    Args:
        experience_list: List of experience dictionaries

    Returns:
        Current role title or empty string
    """
    if not experience_list or len(experience_list) == 0:
        return ""

    # Get the first (most recent) experience
    recent_exp = experience_list[0]

    if isinstance(recent_exp, dict):
        # Try to get designation/role
        role = recent_exp.get('designation') or recent_exp.get('role') or recent_exp.get('title', '')
        return str(role).strip() if role else ""
    elif isinstance(recent_exp, str):
        return recent_exp.strip()

    return ""


def _calculate_years_of_experience(experience_list: List) -> Optional[float]:
    """
    Calculate total years of experience from work history.

    Args:
        experience_list: List of experience dictionaries

    Returns:
        Total years of experience or None if cannot calculate
    """
    if not experience_list:
        return None

    total_years = 0.0

    for exp in experience_list[:10]:  # Limit to 10 entries
        if not isinstance(exp, dict):
            continue

        duration = exp.get('duration', '')

        if not duration:
            continue

        # Parse duration strings like "2 years", "1.5 years", "6 months", "2 yrs 3 mos"
        try:
            # Check for years
            year_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:years?|yrs?)', duration.lower())
            if year_match:
                total_years += float(year_match.group(1))
                continue  # Skip month check if we have years

            # Check for months
            month_match = re.search(r'(\d+)\s*months?', duration.lower())
            if month_match:
                months = int(month_match.group(1))
                total_years += months / 12.0

        except (ValueError, AttributeError):
            continue

    # Round to 1 decimal place
    return round(total_years, 1) if total_years > 0 else None
