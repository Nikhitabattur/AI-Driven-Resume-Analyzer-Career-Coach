# Job Portal with AI-Powered Resume Analysis & Career Analytics

A comprehensive Django-based job portal platform that helps candidates optimize their resumes, analyze skill gaps, get personalized job recommendations, and practice for interviews. The platform leverages NLP and AI to provide actionable insights for career growth.

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Django 4.0+](https://img.shields.io/badge/django-4.0+-green.svg)](https://www.djangoproject.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [Tech Stack](#tech-stack)
- [Prerequisites](#prerequisites)
- [Installation & Setup](#installation--setup)
- [Project Structure](#project-structure)
- [Usage Guide](#usage-guide)
- [Future Enhancements](#future-enhancements)
- [License](#license)
- [Contributing](#contributing)

## Overview

This Job Portal is an intelligent career management platform designed to bridge the gap between job seekers and employers. It provides candidates with powerful tools to upload and parse resumes, analyze their skills against job requirements, receive personalized role recommendations, and practice with AI-generated interview questions. For employers, it offers a streamlined way to post jobs and manage applications.

Built with Django and powered by advanced NLP libraries, this platform transforms traditional resumes into structured, actionable data that helps candidates understand their strengths, identify skill gaps, and prepare effectively for interviews.

## Key Features

### 🎯 **1. User Authentication & Role Management**
- Separate registration flows for **Employers** and **Candidates**
- Role-based dashboards with tailored functionality
- Secure authentication with Django's built-in user system

### 📄 **2. Resume Upload & Profile Management**
- Easy resume upload (PDF/DOCX support, up to 2MB)
- Comprehensive profile management:
  - Personal information (name, email, phone, location)
  - Professional details (current role, target role, years of experience)
  - Social links (LinkedIn, GitHub)
- Profile completion tracking

### 🤖 **3. AI-Powered Resume Parsing**
- **Automatic extraction** of key information from resumes:
  - **Skills**: Identifies technical and soft skills
  - **Education**: Extracts degrees, institutions, and graduation years
  - **Experience**: Captures work history, companies, roles, and durations
- **Optimized parser** that processes resumes in seconds (not minutes!)
- Uses **pyresparser** with spaCy and NLTK for accurate NLP extraction

### 📊 **4. ATS Score & Skill Gap Analysis**
- **ATS Score Calculator**: Compares candidate skills against job requirements
  - **Skills Match**: Percentage of required skills possessed
  - **Optional Skills**: Bonus points for additional relevant skills
  - **Experience Fit**: Evaluation against required experience
- **Detailed breakdown** showing:
  - ✅ Matched required skills
  - ❌ Missing required skills
  - ⭐ Optional skills you have
- **Actionable suggestions** to improve ATS score

### 🎯 **5. Job Role Recommendation Engine**
- **Smart recommendations** based on candidate's actual skills and experience
- **Match scoring algorithm** that considers:
  - Skill coverage (how many required skills you have)
  - Experience fit (years of experience alignment)
  - Optional skills bonuses
- **Personalized recommendations** with insights into why each role fits

### 💡 **6. Interview Question Generator**
- **Role-specific interview questions** for practice
- Customizable by:
  - **Question Type**: Technical, Behavioral, or Mixed
  - **Difficulty Level**: Easy, Medium, Hard, or Mixed
- **Pre-built question bank** for common roles:
  - Backend Engineer
  - Frontend Engineer
  - Data Scientist
  - Full Stack Developer
- **Organized display** with expandable tips and STAR method guidance
- Ready for **AI integration** (OpenAI, Claude, etc.)

### 📈 **7. Career Progress Analytics Dashboard**
- **Visual analytics** with Chart.js graphs:
  - Career progression timeline
  - Skills growth over time
  - Application success rate
  - ATS score trends
- **Comprehensive statistics** to track improvement
- Export capabilities for data analysis

## Tech Stack

### Backend
- **Django 6.0.1** - Web framework
- **Python 3.12.9** - Programming language
- **SQLite** - Database (default Django DB)

### Frontend
- **HTML5** - Markup
- **CSS3** - Styling with responsive design
- **Vanilla JavaScript** - Interactivity (no frameworks)
- **Chart.js** - Data visualization

### Key Libraries & Tools
- **pyresparser** - Resume parsing and NLP extraction
- **spaCy** - Advanced NLP processing
- **NLTK** - Natural language toolkit
- **pdfminer.six** - PDF text extraction
- **docx2txt** - DOCX text extraction
- **Django authentication system** - User management

## Prerequisites

### System Requirements

- **Python**: 3.8 or higher (tested with 3.12.9)
- **Operating System**: Windows, macOS, or Linux
- **Disk Space**: 500MB free space
- **RAM**: 2GB minimum, 4GB recommended

### System-Level Dependencies

**⚠️ CRITICAL**: The `pyresparser` library requires system-level packages to parse PDF and DOCX files.

#### **Ubuntu/Debian**
```bash
# Install system dependencies for PDF and DOCX parsing
sudo apt-get update
sudo apt-get install -y \
    poppler-utils \
    antiword \
    libxml2 \
    libxslt1.1 \
    python3-dev \
    build-essential
```

#### **macOS**
```bash
# Install using Homebrew
brew install poppler antiword
```

#### **Windows**
- Download and install:
  - **Poppler**: [https://github.com/oschwartz10612/poppler-windows/releases/](https://github.com/oschwartz10612/poppler-windows/releases/)
  - **Antiword**: [http://www.winfield.demon.co.uk/antiword/](http://www.winfield.demon.co.uk/antiword/)
- Add to system PATH

### Python Dependencies

All Python packages are listed in `requirements.txt`:
```
Django==6.0.1
pyresparser==1.0.6
spacy==3.8.11
pdfminer.six==20260107
docx2txt==0.9
nltk
```

## Installation & Setup

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd "Employer & Candidate Authentication/job_portal"
```

### Step 2: Create Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Python Dependencies

```bash
pip install -r requirements.txt
```

**⚠️ Note**: The installation may take several minutes due to spaCy and machine learning dependencies.

### Step 4: Download NLP Data

```bash
# Download spaCy English model
python -m spacy download en_core_web_sm

# Download NLTK data
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('averaged_perceptron_tagger'); nltk.download('words')"
```

### Step 5: Run Database Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 6: Seed Job Role Templates (Optional)

```bash
python manage.py seed_job_roles
```

This creates predefined job roles with required skills for the ATS analyzer.

### Step 7: Create Superuser (Optional)

```bash
python manage.py createsuperuser
```

Follow the prompts to create an admin account.

### Step 8: Run Development Server

```bash
python manage.py runserver
```

The server will start at: **http://127.0.0.1:8000/**

### Step 9: Access the Application

- **Main Page**: http://127.0.0.1:8000/
- **Admin Panel**: http://127.0.0.1:8000/admin/
- **User Registration**: http://127.0.0.1:8000/register/candidate/

## Project Structure

```
job_portal/
├── manage.py                 # Django management script
├── db.sqlite3                # SQLite database
├── requirements.txt          # Python dependencies
│
├── accounts/                 # Main application
│   ├── __init__.py
│   ├── admin.py              # Django admin configuration
│   ├── apps.py               # App configuration
│   ├── forms.py              # Django forms
│   ├── models.py             # Database models
│   ├── urls.py               # URL routing
│   ├── views.py              # View functions
│   │
│   ├── migrations/           # Database migrations
│   │   ├── 0001_initial.py
│   │   ├── 0002_*.py
│   │   └── ...
│   │
│   ├── services/             # Business logic services
│   │   ├── resume_parser.py          # Resume parsing (original)
│   │   ├── resume_parser_optimized.py # Optimized parser
│   │   ├── resume_parser_simple.py    # Simple fast parser
│   │   ├── ats_scorer.py              # ATS analysis
│   │   ├── recommender.py             # Role recommendations
│   │   ├── analytics.py                # Career analytics
│   │   └── interview_generator.py      # Interview questions
│   │
│   ├── templates/            # HTML templates
│   │   └── accounts/
│   │       ├── base.html              # Base template
│   │       ├── login.html
│   │       ├── register_employer.html
│   │       ├── register_candidate.html
│   │       ├── profile_detail.html     # Profile page
│   │       ├── profile_edit.html       # Edit profile
│   │       ├── parsed_resume.html      # Parsed resume view
│   │       ├── ats_report.html         # ATS analysis
│   │       ├── role_recommendations.html # Job recommendations
│   │       ├── interview_form.html     # Generate questions
│   │       ├── interview_list.html     # View all questions
│   │       ├── interview_detail.html   # Question details
│   │       ├── analytics_dashboard.html # Analytics dashboard
│   │       ├── employer_dashboard.html
│   │       └── candidate_dashboard.html
│   │
│   └── static/               # Static files
│       └── accounts/
│           ├── css/
│           │   └── styles.css       # Custom styles
│           └── js/
│
├── media/                    # User-uploaded files (resumes)
│   └── resumes/
│
└── RESUME_PARSING_FIX.md   # Troubleshooting guide
```

## Usage Guide

### For Candidates

#### 1. **Register as a Candidate**
- Navigate to: http://127.0.0.1:8000/register/candidate/
- Fill in your details (username, email, password)
- Click "Register"

#### 2. **Complete Your Profile**
- Go to "My Profile" after logging in
- Click "Edit Profile"
- Fill in:
  - Phone number and location
  - Current role and target role
  - Years of experience
  - Social links (LinkedIn, GitHub)
- Upload your **resume** (PDF or DOCX, max 2MB)
- Click "Save Profile"

#### 3. **Parse Your Resume**
- On the profile page, click "🔍 View Parsed Data"
- Review extracted information:
  - Personal details (name, email, phone)
  - Skills (technical and soft skills)
  - Education history
  - Work experience
- Click "🔄 Refresh Parsing" to re-parse if needed

#### 4. **Analyze Your ATS Score**
- Go to "📊 Analyze My Resume"
- Select your target job role
- Click "Analyze My Resume"
- Review your ATS score:
  - Overall score (0-100)
  - Matched vs. missing skills
  - Experience evaluation
  - Actionable suggestions

#### 5. **Get Job Recommendations**
- Click "🎯 View Recommended Roles"
- See personalized job suggestions based on your skills
- View match scores and skill fit analysis
- Apply to recommended roles

#### 6. **Generate Interview Questions**
- Click "💡 Interview Practice"
- Select:
  - Target role (e.g., "Backend Engineer")
  - Question type (Technical, Behavioral, or Mixed)
  - Difficulty level (Easy, Medium, Hard, or Mixed)
- Click "Generate Questions"
- Practice with the generated questions
- Use "Show Tips" for STAR method guidance

#### 7. **Track Your Progress**
- Access "Analytics" from the navigation menu
- View visual charts showing:
  - Career progression
  - Skills growth
  - Application statistics
  - ATS score trends

### For Employers

#### 1. **Register as an Employer**
- Navigate to: http://127.0.0.1:8000/register/employer/
- Fill in company details
- Click "Register"

#### 2. **Post a Job**
- Go to "Dashboard"
- Click "Post New Job"
- Fill in:
  - Job title and description
  - Company name and location
  - Salary range (optional)
  - Requirements and qualifications
- Click "Post Job"

#### 3. **Review Applications**
- Go to "Applications"
- View candidate applications
- Filter by status (Pending, Accepted, Rejected)
- Review candidate profiles and resumes

## Admin Panel

Access the admin panel at: http://127.0.0.1:8000/admin/

**Models available for management:**
- **Users**: View and manage user accounts
- **Jobs**: Manage job postings
- **Job Applications**: Track application status
- **User Profiles**: View candidate information
- **Parsed Resumes**: Review extracted resume data
- **Job Role Templates**: Manage ATS skill templates
- **ATS Analyses**: View candidate ATS scores
- **Job Recommendations**: Track recommendation history
- **Interview Questions**: Manage generated question sets

## Troubleshooting

### Resume Parsing Issues

**Problem**: "Resume parsing is taking too long"

**Solutions**:
1. **Reduce file size**: Keep resumes under 2MB
2. **Use simple PDFs**: Avoid complex formatting and images
3. **Check dependencies**: Ensure Poppler and antiword are installed
4. **Refresh parsing**: Click "Refresh Parsing" to retry

See [RESUME_PARSING_FIX.md](RESUME_PARSING_FIX.md) for detailed solutions.

### Common Issues

**Issue**: "No parsed resume found for user"
- **Solution**: Upload a resume first, then click "Refresh Parsing"

**Issue**: "No job roles available"
- **Solution**: Run `python manage.py seed_job_roles` to create job templates

**Issue**: ModuleNotFoundError: No module named 'pyresparser'
- **Solution**: Run `pip install -r requirements.txt`

**Issue**: "Interview questions not generating"
- **Solution**: Check that you've selected a valid role from the suggestions (Backend Engineer, Frontend Engineer, Data Scientist, Full Stack Developer)

## Future Enhancements

### Planned Features

1. **Real AI Integration**
   - Replace mock AI with actual LLM APIs (OpenAI GPT-4, Anthropic Claude)
   - Generate truly personalized questions based on individual skills
   - Provide AI-powered feedback on interview answers

2. **Email Notifications**
   - Email alerts for new job postings matching candidate profile
   - Application status updates
   - Weekly career progress summaries

3. **Advanced Analytics**
   - Compare your profile with market averages
   - Salary recommendations based on skills and location
   - Industry trend analysis

4. **Enhanced Resume Builder**
   - Interactive resume editor with live preview
   - ATS optimization tips in real-time
   - Template library for different industries

5. **Video Interview Preparation**
   - Record practice answers
   - AI-powered feedback on body language and speech
   - Mock interview scheduling

6. **Skill Assessments**
   - Coding challenges for technical roles
   - Multiple-choice quizzes for knowledge validation
   - Skill gap identification with learning resources

## Database Models

### Core Models

- **User**: Custom Django user model with role field
- **Job**: Job postings with company details and requirements
- **JobApplication**: Link between jobs and candidates
- **UserProfile**: Extended profile information
- **ParsedResume**: Extracted resume data (skills, education, experience)
- **JobRoleSkillTemplate**: Job role definitions with required skills
- **ATSAnalysis**: ATS score and skill gap analysis results
- **JobRoleRecommendation**: Personalized role recommendations
- **InterviewQuestion**: Generated interview question sets

## API Endpoints

### Candidate URLs
- `/register/candidate/` - Candidate registration
- `/dashboard/candidate/` - Candidate dashboard
- `/profile/` - View and edit profile
- `/profile/parsed/` - View parsed resume
- `/profile/parsed/refresh/` - Re-parse resume
- `/profile/ats/` - ATS analysis
- `/profile/recommendations/` - Job recommendations
- `/profile/interview/generate/` - Generate interview questions
- `/profile/interview/` - View all question sets
- `/profile/analytics/` - Career analytics dashboard

### Employer URLs
- `/register/employer/` - Employer registration
- `/dashboard/employer/` - Employer dashboard
- `/jobs/create/` - Post a new job
- `/applications/view/` - View applications

### Shared URLs
- `/jobs/` - Browse all jobs
- `/jobs/<id>/` - Job details and apply
- `/admin/` - Admin panel

## Performance Optimization

### Implemented Optimizations

1. **Fast Resume Parsing**
   - Optimized parser limits skills to 50 and entries to 10
   - Reduces parsing time from minutes to seconds
   - Simple parser fallback for complex resumes

2. **Database Indexing**
   - Indexed user queries, job listings, and analytics
   - Optimized foreign key lookups

3. **Caching Strategy**
   - Static file caching
   - Template fragment caching (ready to enable)

4. **Frontend Optimization**
   - Minimal JavaScript for faster load times
   - Responsive images
   - Lazy loading for large datasets

## Security Considerations

- **CSRF Protection**: All forms use Django's CSRF tokens
- **Password Security**: Passwords are hashed using Django's default PBKDF2
- **File Upload Validation**: Restricts file types (PDF/DOCX) and size (2MB max)
- **SQL Injection Protection**: Django ORM prevents SQL injection
- **XSS Protection**: Template auto-escaping prevents XSS attacks

## Testing

### Manual Testing Checklist

- [ ] User registration (employer and candidate)
- [ ] Profile creation and editing
- [ ] Resume upload (PDF and DOCX)
- [ ] Resume parsing and data extraction
- [ ] ATS analysis for different roles
- [ ] Job role recommendations
- [ ] Interview question generation
- [ ] Analytics dashboard visualization
- [ ] Job posting (employer)
- [ ] Job application flow

### Running Tests (Future)

```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test accounts

# Run with coverage
pip install coverage
coverage run --source='.' manage.py test
coverage report
```

## Contributing

We welcome contributions! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- **Django Team**: For the excellent web framework
- **pyresparser**: For the resume parsing library
- **spaCy**: For advanced NLP processing
- **Chart.js**: For beautiful data visualization

## Support

For issues, questions, or suggestions, please:
- Open an issue on GitHub
- Check existing documentation
- Review troubleshooting guide

---

**Built with ❤️ using Django and Python**

*Last Updated: January 20, 2026*
