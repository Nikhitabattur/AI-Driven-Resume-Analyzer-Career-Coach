"""
Resume Parser Service

This service handles parsing of resume files (PDF/DOCX) to extract
structured information like skills, education, experience, etc.
"""

import os
import logging
from typing import Dict, Optional, List

logger = logging.getLogger(__name__)


class ResumeParserException(Exception):
    """Custom exception for resume parsing errors."""
    pass


def parse_resume(file_path: str) -> Optional[Dict]:
    """
    Parse a resume file and extract structured data.

    Args:
        file_path: Absolute path to the resume file (PDF or DOCX)

    Returns:
        Dictionary containing parsed data with keys:
        - name: str (full name)
        - email: str (email address)
        - mobile: str (phone number)
        - skills: List[str] (list of skills)
        - education: List[Dict] (education entries)
        - experience: List[Dict] (work experience entries)

    Raises:
        ResumeParserException: If parsing fails

    Example:
        >>> result = parse_resume('/path/to/resume.pdf')
        >>> print(result['skills'])
        ['Python', 'Django', 'JavaScript']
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
        parser = ResumeParser(file_path)
        data = parser.get_extracted_data()

        if not data:
            raise ResumeParserException("Failed to extract data from resume. The file might be empty or corrupted.")

        # Normalize and structure the parsed data
        normalized_data = _normalize_parsed_data(data)

        logger.info(f"Successfully parsed resume for: {normalized_data.get('name', 'Unknown')}")
        return normalized_data

    except Exception as e:
        logger.error(f"Error parsing resume: {str(e)}")
        raise ResumeParserException(f"Failed to parse resume: {str(e)}")


def _normalize_parsed_data(raw_data: Dict) -> Dict:
    """
    Normalize the raw parsed data into a consistent format.

    Args:
        raw_data: Raw data from ResumeParser

    Returns:
        Normalized dictionary with consistent structure
    """
    normalized = {
        'name': raw_data.get('name', ''),
        'email': raw_data.get('email', ''),
        'mobile': raw_data.get('mobile_number', ''),
        'skills': _normalize_skills(raw_data.get('skills', [])),
        'education': _normalize_education(raw_data.get('education', [])),
        'experience': _normalize_experience(raw_data.get('experience', [])),
    }

    return normalized


def _normalize_skills(skills: List) -> List[str]:
    """
    Normalize skills list.

    Args:
        skills: Raw skills list from parser

    Returns:
        Clean list of skill strings
    """
    if not skills:
        return []

    normalized = []
    for skill in skills:
        if isinstance(skill, str):
            # Clean up skill name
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
    for edu in education_list:
        if isinstance(edu, dict):
            normalized_edu = {
                'degree': edu.get('degree', ''),
                'institution': edu.get('institution', ''),
                'year': edu.get('year', ''),
                'field': edu.get('field_of_study', ''),
            }
            normalized.append(normalized_edu)
        elif isinstance(edu, str):
            # If education is just a string, create a simple entry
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
    for exp in experience_list:
        if isinstance(exp, dict):
            normalized_exp = {
                'company': exp.get('company', ''),
                'role': exp.get('designation', ''),
                'duration': exp.get('duration', ''),
                'description': exp.get('description', ''),
            }
            normalized.append(normalized_exp)
        elif isinstance(exp, str):
            # If experience is just a string, create a simple entry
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

    return parse_resume(resume_path)


def update_parsed_resume(user, parsed_data: Dict) -> None:
    """
    Update or create a ParsedResume record for a user.

    Args:
        user: User instance
        parsed_data: Dictionary containing parsed resume data
    """
    from accounts.models import ParsedResume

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
