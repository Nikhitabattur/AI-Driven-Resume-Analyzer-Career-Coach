"""
Simple Resume Parser Service - faster alternative to pyresparser.
Uses basic PDF/DOCX parsing without heavy NLP processing.
"""

import os
import logging
from typing import Dict, Optional, List

logger = logging.getLogger(__name__)


def parse_resume_simple(file_path: str) -> Optional[Dict]:
    """
    Parse a resume file using simple text extraction (no NLP).

    Args:
        file_path: Absolute path to the resume file (PDF or DOCX)

    Returns:
        Dictionary containing parsed data or None if parsing fails
    """
    try:
        from pdfminer.high_level import extract_text
        import docx2txt
    except ImportError:
        logger.error("Required libraries not installed. Run: pip install pdfminer.six docx2txt")
        return None

    # Check if file exists
    if not os.path.exists(file_path):
        logger.error(f"Resume file not found: {file_path}")
        return None

    # Check file extension
    file_ext = os.path.splitext(file_path)[1].lower()
    if file_ext not in ['.pdf', '.doc', '.docx']:
        logger.error(f"Unsupported file format: {file_ext}")
        return None

    try:
        # Extract text from resume
        logger.info(f"Extracting text from resume: {file_path}")
        text = ""

        if file_ext == '.pdf':
            text = extract_text(file_path)
        elif file_ext in ['.doc', '.docx']:
            text = docx2txt.process(file_path)

        if not text or len(text.strip()) < 50:
            logger.warning("Extracted text is too short or empty")
            return None

        # Parse the extracted text
        parsed_data = _parse_resume_text(text)

        logger.info(f"Successfully parsed resume using simple parser")
        return parsed_data

    except Exception as e:
        logger.error(f"Resume parsing error: {str(e)}")
        return None


def _parse_resume_text(text: str) -> Dict:
    """
    Parse resume text into structured data using basic pattern matching.

    Args:
        text: Raw text extracted from resume

    Returns:
        Dictionary with structured resume data
    """
    lines = text.split('\n')

    parsed = {
        'name': '',
        'email': '',
        'mobile': '',
        'skills': [],
        'education': [],
        'experience': []
    }

    # Extract email
    import re
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    emails = re.findall(email_pattern, text)
    if emails:
        parsed['email'] = emails[0]

    # Extract mobile number
    phone_pattern = r'(?:\+?(\d{1,3}))?[-. (]*(\d{3})[-. )]*(\d{3})[-. ]*(\d{4})(?: *x(\d+))?'
    phones = re.findall(phone_pattern, text)
    if phones:
        phone = ''.join(phones[0][:4])
        parsed['mobile'] = phone

    # Extract name (usually first non-empty line)
    for i, line in enumerate(lines):
        line = line.strip()
        if line and len(line) < 50 and not any(x in line.lower() for x in ['resume', 'cv', 'curriculum']):
            parsed['name'] = line
            break

    # Extract skills (common technical skills)
    common_skills = [
        'python', 'java', 'javascript', 'html', 'css', 'sql', 'react', 'angular', 'vue',
        'django', 'flask', 'nodejs', 'mongodb', 'postgresql', 'mysql', 'aws', 'azure',
        'docker', 'kubernetes', 'git', 'linux', 'excel', 'powerpoint', 'tableau',
        'machine learning', 'data analysis', 'project management', 'agile', 'scrum',
        'c++', 'c#', '.net', 'php', 'ruby', 'swift', 'kotlin', 'rust', 'go',
        'tensorflow', 'pytorch', 'pandas', 'numpy', 'matplotlib', 'jupyter',
        'typescript', 'jquery', 'bootstrap', 'sass', 'webpack', 'babel',
        'rest api', 'graphql', 'microservices', 'ci/cd', 'jenkins', 'gitlab'
    ]

    text_lower = text.lower()
    found_skills = []
    for skill in common_skills:
        if skill.lower() in text_lower:
            found_skills.append(skill)

    parsed['skills'] = found_skills[:50]  # Limit to 50

    # Try to extract education (lines with "education", "university", "college", "school")
    education_section = False
    for line in lines:
        line_lower = line.strip().lower()
        if any(x in line_lower for x in ['education', 'university', 'college', 'school', 'degree']):
            education_section = True
        elif education_section and line.strip():
            if len(line.strip()) < 200:
                parsed['education'].append({
                    'degree': line.strip(),
                    'institution': '',
                    'year': '',
                    'field': ''
                })
                if len(parsed['education']) >= 5:  # Limit to 5 entries
                    break

    # Try to extract experience (lines with "experience", "work", "job", "company")
    experience_section = False
    for line in lines:
        line_lower = line.strip().lower()
        if any(x in line_lower for x in ['experience', 'work history', 'employment']):
            experience_section = True
        elif experience_section and line.strip():
            if len(line.strip()) < 200:
                parsed['experience'].append({
                    'company': line.strip(),
                    'role': '',
                    'duration': '',
                    'description': ''
                })
                if len(parsed['experience']) >= 5:  # Limit to 5 entries
                    break

    return parsed


def parse_resume_for_user(user_profile) -> Optional[Dict]:
    """
    Convenience function to parse resume from a UserProfile instance.

    Args:
        user_profile: UserProfile instance with a resume file

    Returns:
        Normalized parsed data dictionary or None if no resume exists
    """
    if not user_profile or not user_profile.resume:
        logger.warning("No resume file found in user profile")
        return None

    # Get the absolute path to the resume file
    resume_path = user_profile.resume.path

    return parse_resume_simple(resume_path)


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
