"""
Management command to seed job role templates for ATS analysis.

Run: python manage.py seed_job_roles
"""

from django.core.management.base import BaseCommand
from accounts.models import JobRoleSkillTemplate


class Command(BaseCommand):
    help = 'Seeds the database with job role skill templates'

    def handle(self, *args, **options):
        job_roles = [
            {
                'title': 'Frontend Developer',
                'description': 'Develops user interfaces for web applications using HTML, CSS, and JavaScript frameworks.',
                'required_skills': [
                    'HTML', 'CSS', 'JavaScript', 'React', 'TypeScript',
                    'Responsive Design', 'Git', 'REST APIs', 'DOM Manipulation'
                ],
                'optional_skills': [
                    'Vue.js', 'Angular', 'Next.js', 'Webpack', 'Jest',
                    'GraphQL', 'Tailwind CSS', 'SASS', 'Storybook'
                ],
                'min_years_of_experience': 2.0,
                'preferred_education_keywords': ['Bachelor', 'Computer Science', 'Software Engineering', 'Web Development']
            },
            {
                'title': 'Backend Engineer',
                'description': 'Builds and maintains server-side logic, databases, and APIs for web applications.',
                'required_skills': [
                    'Python', 'Django', 'SQL', 'REST APIs', 'Database Design',
                    'Git', 'Authentication', 'API Development', 'Data Structures'
                ],
                'optional_skills': [
                    'Flask', 'FastAPI', 'PostgreSQL', 'MongoDB', 'Redis',
                    'Docker', 'Kubernetes', 'AWS', 'Microservices', 'Celery'
                ],
                'min_years_of_experience': 3.0,
                'preferred_education_keywords': ['Bachelor', 'Master', 'Computer Science', 'Software Engineering', 'Information Technology']
            },
            {
                'title': 'Full Stack Developer',
                'description': 'Develops both frontend and backend components of web applications.',
                'required_skills': [
                    'JavaScript', 'Python', 'React', 'Django', 'SQL',
                    'HTML', 'CSS', 'REST APIs', 'Git', 'Database Management'
                ],
                'optional_skills': [
                    'TypeScript', 'Node.js', 'PostgreSQL', 'Docker', 'AWS',
                    'GraphQL', 'MongoDB', 'Next.js', 'Redis', 'CI/CD'
                ],
                'min_years_of_experience': 3.0,
                'preferred_education_keywords': ['Bachelor', 'Master', 'Computer Science', 'Software Engineering']
            },
            {
                'title': 'Data Scientist',
                'description': 'Analyzes complex data to help organizations make better decisions.',
                'required_skills': [
                    'Python', 'SQL', 'Statistics', 'Machine Learning', 'Data Analysis',
                    'Pandas', 'NumPy', 'Data Visualization', 'R', 'Jupyter'
                ],
                'optional_skills': [
                    'TensorFlow', 'PyTorch', 'Scikit-learn', 'Deep Learning',
                    'NLP', 'Big Data', 'Spark', 'Tableau', 'Azure ML', 'AWS'
                ],
                'min_years_of_experience': 2.0,
                'preferred_education_keywords': ['Master', 'PhD', 'Data Science', 'Statistics', 'Mathematics', 'Computer Science']
            },
            {
                'title': 'DevOps Engineer',
                'description': 'Implements development operations and maintains infrastructure.',
                'required_skills': [
                    'Linux', 'Docker', 'CI/CD', 'Git', 'Scripting',
                    'Networking', 'Cloud Platforms', 'Monitoring', 'Automation'
                ],
                'optional_skills': [
                    'Kubernetes', 'Terraform', 'Ansible', 'Jenkins', 'AWS',
                    'Azure', 'GCP', 'Prometheus', 'Grafana', 'Python'
                ],
                'min_years_of_experience': 3.0,
                'preferred_education_keywords': ['Bachelor', 'Computer Science', 'Information Technology', 'Systems Engineering']
            },
            {
                'title': 'Mobile App Developer',
                'description': 'Develops applications for mobile devices (iOS and Android).',
                'required_skills': [
                    'Mobile Development', 'Swift', 'Kotlin', 'React Native',
                    'Flutter', 'iOS', 'Android', 'JavaScript', 'APIs'
                ],
                'optional_skills': [
                    'Objective-C', 'Java', 'Dart', 'SwiftUI', 'Jetpack Compose',
                    'Firebase', 'Mobile UI/UX', 'App Store', 'Google Play'
                ],
                'min_years_of_experience': 2.0,
                'preferred_education_keywords': ['Bachelor', 'Computer Science', 'Mobile Development', 'Software Engineering']
            },
            {
                'title': 'UI/UX Designer',
                'description': 'Designs user interfaces and experiences for digital products.',
                'required_skills': [
                    'UI Design', 'UX Design', 'Figma', 'Adobe XD', 'Prototyping',
                    'Wireframing', 'User Research', 'Visual Design', 'Design Systems'
                ],
                'optional_skills': [
                    'Sketch', 'Illustrator', 'Photoshop', 'HTML', 'CSS',
                    'Interaction Design', 'Usability Testing', 'Design Thinking'
                ],
                'min_years_of_experience': 2.0,
                'preferred_education_keywords': ['Bachelor', 'Design', 'HCI', 'Graphic Design', 'Visual Arts']
            },
            {
                'title': 'Machine Learning Engineer',
                'description': 'Designs and implements machine learning models and systems.',
                'required_skills': [
                    'Python', 'Machine Learning', 'TensorFlow', 'PyTorch',
                    'Scikit-learn', 'Statistics', 'SQL', 'Data Preprocessing',
                    'MLOps', 'Model Deployment'
                ],
                'optional_skills': [
                    'Deep Learning', 'NLP', 'Computer Vision', 'CUDA',
                    'AWS SageMaker', 'Kubernetes', 'Docker', 'Spark'
                ],
                'min_years_of_experience': 3.0,
                'preferred_education_keywords': ['Master', 'PhD', 'Computer Science', 'Machine Learning', 'AI', 'Mathematics']
            }
        ]

        created_count = 0
        updated_count = 0

        for role_data in job_roles:
            role, created = JobRoleSkillTemplate.objects.get_or_create(
                title=role_data['title'],
                defaults={
                    'description': role_data['description'],
                    'required_skills': role_data['required_skills'],
                    'optional_skills': role_data['optional_skills'],
                    'min_years_of_experience': role_data['min_years_of_experience'],
                    'preferred_education_keywords': role_data['preferred_education_keywords'],
                }
            )

            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f"Created role: {role.title}")
                )
            else:
                # Update existing role
                role.description = role_data['description']
                role.required_skills = role_data['required_skills']
                role.optional_skills = role_data['optional_skills']
                role.min_years_of_experience = role_data['min_years_of_experience']
                role.preferred_education_keywords = role_data['preferred_education_keywords']
                role.save()
                updated_count += 1
                self.stdout.write(
                    self.style.WARNING(f"Updated role: {role.title}")
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"\nSummary: {created_count} roles created, {updated_count} roles updated.\n"
                f"Total job roles in database: {JobRoleSkillTemplate.objects.count()}"
            )
        )
