from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib import messages
from django.urls import reverse
from .models import Job, JobApplication, UserProfile, ParsedResume, ATSAnalysis, JobRoleRecommendation
from .forms import EmployerRegistrationForm, CandidateRegistrationForm, JobForm, JobApplicationForm, UserProfileForm


def home(request):
    """
    Home page - landing page for all users.
    """
    return render(request, 'accounts/home.html')


@login_required
def dashboard(request):
    """
    Redirect users to their role-specific dashboard.
    Employers go to /dashboard/employer/
    Candidates go to /dashboard/candidate/
    """
    if request.user.role == 'employer':
        return redirect('accounts:employer_dashboard')
    elif request.user.role == 'candidate':
        return redirect('accounts:candidate_dashboard')
    else:
        # Fallback for users without a proper role
        return render(request, 'accounts/dashboard_error.html', {
            'message': 'Your account does not have a valid role assigned.'
        })


@login_required
def employer_dashboard(request):
    """
    Employer dashboard - accessible only to users with employer role.
    Includes admin-level access to manage jobs, applications, and candidates.
    """
    if request.user.role != 'employer':
        return render(request, 'accounts/dashboard_error.html', {
            'message': 'You do not have permission to view this page. This dashboard is for employers only.'
        })

    # Get statistics
    from django.db.models import Count, Q

    active_jobs = Job.objects.filter(employer=request.user, status='active').count()
    total_applications = JobApplication.objects.filter(job__employer=request.user).count()
    pending_reviews = JobApplication.objects.filter(job__employer=request.user, status='pending').count()
    hired_candidates = JobApplication.objects.filter(job__employer=request.user, status='accepted').count()

    # Get recent applications (last 5)
    recent_applications = JobApplication.objects.filter(
        job__employer=request.user
    ).order_by('-applied_at')[:5]

    # Build recent activities list
    recent_activities = []
    for app in recent_applications:
        activity = {
            'type': 'job_application',
            'title': f'New application from {app.candidate.username}',
            'company': app.job.title,
            'status': app.get_status_display(),
            'date': app.applied_at,
            'job_id': app.job.id,
            'candidate_id': app.candidate.id,
        }
        recent_activities.append(activity)

    context = {
        'user': request.user,
        'active_jobs': active_jobs,
        'total_applications': total_applications,
        'pending_reviews': pending_reviews,
        'hired_candidates': hired_candidates,
        'recent_activities': recent_activities,
    }
    return render(request, 'accounts/employer_dashboard.html', context)


@login_required
def candidate_dashboard(request):
    """
    Candidate dashboard - accessible only to users with candidate role.
    """
    if request.user.role != 'candidate':
        return render(request, 'accounts/dashboard_error.html', {
            'message': 'You do not have permission to view this page. This dashboard is for candidates only.'
        })

    # Get statistics
    applications_sent = JobApplication.objects.filter(candidate=request.user).count()
    interviews_scheduled = JobApplication.objects.filter(candidate=request.user, status='interviewed').count()
    saved_jobs = 0  # Placeholder for future saved jobs feature
    profile_views = 0  # Placeholder for future profile views feature

    # Get recent activities
    recent_applications = JobApplication.objects.filter(
        candidate=request.user
    ).order_by('-applied_at')[:5]

    recent_activities = []
    for app in recent_applications:
        activity = {
            'type': 'job_application',
            'title': f'Applied to {app.job.title}',
            'company': app.job.company_name,
            'status': app.get_status_display(),
            'date': app.applied_at,
            'job_id': app.job.id,
        }
        recent_activities.append(activity)

    # Add ATS analysis activities if any
    try:
        recent_ats = ATSAnalysis.objects.filter(
            user=request.user
        ).order_by('-analyzed_at')[:3]

        for ats in recent_ats:
            activity = {
                'type': 'ats_analysis',
                'title': f'ATS Analysis for {ats.role_title}',
                'company': ats.role_title,
                'status': f'Score: {ats.ats_score:.0f}%',
                'date': ats.analyzed_at,
                'job_id': None,
            }
            recent_activities.append(activity)
    except:
        pass

    # Sort all activities by date
    recent_activities.sort(key=lambda x: x['date'], reverse=True)
    recent_activities = recent_activities[:5]  # Keep only top 5

    context = {
        'user': request.user,
        'applications_sent': applications_sent,
        'interviews_scheduled': interviews_scheduled,
        'saved_jobs': saved_jobs,
        'profile_views': profile_views,
        'recent_activities': recent_activities,
    }
    return render(request, 'accounts/candidate_dashboard.html', context)


def register_employer(request):
    """
    Handle employer registration.
    """
    if request.method == 'POST':
        form = EmployerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('accounts:dashboard')
    else:
        form = EmployerRegistrationForm()

    return render(request, 'accounts/register_employer.html', {'form': form})


def register_candidate(request):
    """
    Handle candidate registration.
    """
    if request.method == 'POST':
        form = CandidateRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('accounts:dashboard')
    else:
        form = CandidateRegistrationForm()

    return render(request, 'accounts/register_candidate.html', {'form': form})


@login_required
def job_list(request):
    """
    Display all active jobs. Candidates can browse, employers can see their own jobs.
    """
    if request.user.role == 'employer':
        # Employers see their own jobs
        jobs = Job.objects.filter(employer=request.user)
    else:
        # Candidates see all active jobs
        jobs = Job.objects.filter(status='active')

    context = {
        'jobs': jobs,
        'is_employer': request.user.role == 'employer',
    }
    return render(request, 'accounts/job_list.html', context)


@login_required
def job_detail(request, job_id):
    """
    Display details of a specific job.
    """
    job = get_object_or_404(Job, id=job_id)
    has_applied = False

    if request.user.role == 'candidate':
        has_applied = JobApplication.objects.filter(
            job=job,
            candidate=request.user
        ).exists()

    context = {
        'job': job,
        'has_applied': has_applied,
        'is_candidate': request.user.role == 'candidate',
    }
    return render(request, 'accounts/job_detail.html', context)


@login_required
def create_job(request):
    """
    Allow employers to create a new job posting.
    """
    if request.user.role != 'employer':
        messages.error(request, 'Only employers can post jobs.')
        return redirect('accounts:job_list')

    if request.method == 'POST':
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.employer = request.user
            job.save()
            messages.success(request, 'Job posted successfully!')
            return redirect('accounts:job_detail', job_id=job.id)
    else:
        form = JobForm()

    context = {
        'form': form,
        'action': 'Create',
    }
    return render(request, 'accounts/job_form.html', context)


@login_required
def apply_job(request, job_id):
    """
    Allow candidates to apply for a job.
    """
    if request.user.role != 'candidate':
        messages.error(request, 'Only candidates can apply for jobs.')
        return redirect('accounts:job_list')

    job = get_object_or_404(Job, id=job_id)

    # Check if already applied
    if JobApplication.objects.filter(job=job, candidate=request.user).exists():
        messages.warning(request, 'You have already applied for this job.')
        return redirect('accounts:job_detail', job_id=job.id)

    if request.method == 'POST':
        form = JobApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            application = form.save(commit=False)
            application.job = job
            application.candidate = request.user
            application.save()
            messages.success(request, 'Application submitted successfully!')
            return redirect('accounts:job_list')
    else:
        form = JobApplicationForm()

    context = {
        'form': form,
        'job': job,
    }
    return render(request, 'accounts/job_apply.html', context)


@login_required
def my_applications(request):
    """
    Show candidates their job applications.
    """
    if request.user.role != 'candidate':
        messages.error(request, 'This page is for candidates only.')
        return redirect('accounts:dashboard')

    applications = JobApplication.objects.filter(candidate=request.user).select_related('job')

    context = {
        'applications': applications,
    }
    return render(request, 'accounts/my_applications.html', context)


@login_required
def view_applications(request):
    """
    Show employers applications for their job postings.
    """
    if request.user.role != 'employer':
        messages.error(request, 'This page is for employers only.')
        return redirect('accounts:dashboard')

    # Get all jobs posted by this employer
    jobs = Job.objects.filter(employer=request.user)
    # Get all applications for those jobs
    applications = JobApplication.objects.filter(job__in=jobs).select_related('candidate', 'job').order_by('-applied_at')

    context = {
        'applications': applications,
    }
    return render(request, 'accounts/view_applications.html', context)


@login_required
def profile_detail(request):
    """
    Display the user's profile details.
    """
    profile, created = UserProfile.objects.get_or_create(user=request.user)

    context = {
        'profile': profile,
        'user': request.user,
    }
    return render(request, 'accounts/profile_detail.html', context)


@login_required
def profile_edit(request):
    """
    Allow users to edit their profile and upload/update resume.
    Automatically parses resume if a new one is uploaded.
    """
    profile, created = UserProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            # Check if a new resume was uploaded
            new_resume_uploaded = 'resume' in request.FILES

            # Save the profile
            form.save()

            # If a new resume was uploaded, just save it (don't parse automatically to prevent timeout)
            if new_resume_uploaded:
                messages.success(request, 'Profile updated successfully! Resume uploaded. Click "Refresh Parsing" on the profile page to extract data.')
            else:
                messages.success(request, 'Profile updated successfully!')

            return redirect('accounts:profile_detail')
    else:
        form = UserProfileForm(instance=profile)

    context = {
        'form': form,
        'profile': profile,
    }
    return render(request, 'accounts/profile_edit.html', context)


@login_required
def parsed_resume(request):
    """
    Display the parsed resume data for the logged-in user.
    Automatically parses if resume has been updated since last parsing.
    """
    # Get the user's profile to check if they have a resume
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        profile = None

    # Get the user's parsed resume (if exists)
    try:
        parsed_resume = request.user.parsed_resume
    except ParsedResume.DoesNotExist:
        parsed_resume = None

    # Auto-parse if resume exists and is newer than parsed data
    should_parse = False
    if profile and profile.resume:
        if not parsed_resume:
            # No parsed data exists, parse for the first time
            should_parse = True
        elif parsed_resume:
            # Check if resume file was updated after the last parsing
            # Compare file modification time with parsed_resume updated_at time
            import os
            from django.utils import timezone

            resume_path = profile.resume.path
            if os.path.exists(resume_path):
                resume_mod_time = timezone.make_aware(
                    timezone.datetime.fromtimestamp(os.path.getmtime(resume_path))
                )
                # If resume was modified after last parsing, re-parse it
                if resume_mod_time > parsed_resume.updated_at:
                    should_parse = True

    # Perform auto-parsing if needed
    if should_parse:
        try:
            from accounts.services.resume_parser_optimized import parse_resume_optimized, update_parsed_resume

            parsed_data = parse_resume_optimized(profile.resume.path)

            if parsed_data:
                # Update ParsedResume record
                update_parsed_resume(request.user, parsed_data)
                messages.info(request, 'Resume has been automatically parsed with the latest version.')
                # Refresh parsed_resume to get updated data
                parsed_resume = request.user.parsed_resume
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Auto-parsing failed: {str(e)}")
            # Don't show error to user, just show old data or no data

    context = {
        'parsed_resume': parsed_resume,
        'profile': profile,
    }
    return render(request, 'accounts/parsed_resume.html', context)


@login_required
def refresh_resume_parsing(request):
    """
    Re-trigger resume parsing for the logged-in user.
    Called via AJAX/POST from the parsed_resume page.
    """
    if request.method != 'POST':
        return redirect('accounts:parsed_resume')

    try:
        # Get the user's profile
        profile = request.user.profile

        if not profile.resume:
            messages.error(request, 'No resume found. Please upload a resume first.')
            return redirect('accounts:profile_edit')

        # Parse the resume using the optimized parser (uses pyresparser with NLP)
        from accounts.services.resume_parser_optimized import parse_resume_optimized, update_parsed_resume

        parsed_data = parse_resume_optimized(profile.resume.path)

        if parsed_data:
            # Update ParsedResume record
            update_parsed_resume(request.user, parsed_data)
            messages.success(request, 'Resume has been re-parsed successfully!')
        else:
            messages.warning(request, 'Resume parsing returned no data.')

    except UserProfile.DoesNotExist:
        messages.error(request, 'Profile not found.')
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Resume re-parsing failed: {str(e)}")
        messages.error(request, f'Resume parsing failed: {str(e)}')

    return redirect('accounts:parsed_resume')


@login_required
def analyze_ats(request):
    """
    Analyze user's resume against a job role template and display ATS score.
    """
    from accounts.services.ats_scorer import SkillGapAnalysis

    # Get target role from user profile or query parameter
    profile = getattr(request.user, 'profile', None)
    target_role = None

    if request.method == 'POST':
        # Allow role selection via POST
        target_role = request.POST.get('target_role')
        # Clean up the target_role - strip whitespace
        if target_role:
            target_role = target_role.strip()
        # If still empty, use profile target role
        if not target_role and profile:
            target_role = profile.target_role
    else:
        # GET request - use query param or profile target role
        target_role = request.GET.get('role')
        # Clean up the target_role - strip whitespace
        if target_role:
            target_role = target_role.strip()
        # If still empty, use profile target role
        if not target_role and profile:
            target_role = profile.target_role

    # Get available roles for dropdown
    available_roles = SkillGapAnalysis.get_available_roles()

    analysis = None
    selected_role = None

    # Only analyze if we have a valid target_role
    if target_role and target_role.strip() != '':
        # Perform ATS analysis
        try:
            result = SkillGapAnalysis.analyze_user_for_role(request.user, target_role)

            if result:
                # Save analysis to database
                SkillGapAnalysis.save_analysis(request.user, result)

                analysis = result
                selected_role = target_role
                messages.success(request, f'ATS analysis completed for {target_role}!')
            else:
                if not hasattr(request.user, 'parsed_resume'):
                    messages.warning(request, 'No parsed resume found. Please upload a resume first.')
                else:
                    messages.error(request, f'No job role template found for "{target_role}".')

        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"ATS analysis failed: {str(e)}")
            messages.error(request, f'ATS analysis failed: {str(e)}')
    else:
        if request.method == 'POST':
            messages.warning(request, 'Please select a job role to analyze.')
        else:
            messages.info(request, 'Please select a target job role or set one in your profile.')

    # Get recent analyses
    recent_analyses = ATSAnalysis.objects.filter(user=request.user)[:5]

    context = {
        'analysis': analysis,
        'selected_role': selected_role,
        'available_roles': available_roles,
        'recent_analyses': recent_analyses,
        'user_profile': profile,
    }
    return render(request, 'accounts/ats_report.html', context)


@login_required
def reanalyze_ats(request):
    """
    Re-trigger ATS analysis for a specific role (POST only).
    """
    if request.method != 'POST':
        return redirect('accounts:analyze_ats')

    target_role = request.POST.get('target_role')

    if not target_role:
        messages.error(request, 'Please select a job role to analyze.')
        return redirect('accounts:analyze_ats')

    return redirect(f'{reverse("accounts:analyze_ats")}?role={target_role}')


@login_required
def recommend_roles(request):
    """
    Recommend suitable job roles based on user's skills and experience.
    """
    from accounts.services.recommender import RoleRecommender

    recommendations = []
    insights = None
    min_score_filter_str = request.GET.get('min_score')
    min_score_filter = float(min_score_filter_str) if min_score_filter_str else None

    # Check if user has parsed resume
    try:
        parsed_resume = request.user.parsed_resume
    except:
        parsed_resume = None

    if not parsed_resume:
        messages.warning(request, 'No parsed resume found. Please upload a resume first.')
        return render(request, 'accounts/role_recommendations.html', {
            'recommendations': [],
            'insights': None,
            'min_score_filter': min_score_filter,
        })

    # Generate recommendations
    try:
        all_recommendations = RoleRecommender.recommend_roles_for_user(request.user, top_n=10)

        # Save top 5 recommendations to database
        saved_count = RoleRecommender.save_recommendations(request.user, all_recommendations, top_n=5)

        # Apply filter if specified
        if min_score_filter is not None:
            recommendations = RoleRecommender.filter_by_score(all_recommendations, min_score_filter)
        else:
            recommendations = all_recommendations

        # Generate insights
        insights = RoleRecommender.get_recommendation_insights(all_recommendations)

        messages.success(request, f'Found {len(all_recommendations)} suitable job roles for you!')

    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Role recommendation failed: {str(e)}")
        messages.error(request, f'Failed to generate recommendations: {str(e)}')

    context = {
        'recommendations': recommendations,
        'insights': insights,
        'min_score_filter': min_score_filter,
        'total_skills': len(parsed_resume.skills) if parsed_resume else 0,
    }
    return render(request, 'accounts/role_recommendations.html', context)


@login_required
def refresh_recommendations(request):
    """
    Re-generate role recommendations (POST only).
    """
    if request.method != 'POST':
        return redirect('accounts:recommend_roles')

    # Clear existing recommendations
    JobRoleRecommendation.objects.filter(user=request.user).delete()

    messages.info(request, 'Recommendations refreshed successfully!')

    return redirect('accounts:recommend_roles')


@login_required
def analytics_dashboard(request):
    """
    Display career progress analytics dashboard.
    For candidates: Shows personal career progress
    For employers: Shows candidate-related statistics and trends
    """
    from accounts.services.analytics import CareerAnalytics

    # Check if user is employer
    if request.user.role == 'employer':
        # Get employer analytics (candidate-related data)
        from accounts.models import Job, JobApplication, User, UserProfile
        from django.db.models import Count, Q

        # Get employer's statistics
        total_candidates = User.objects.filter(role='candidate').count()
        total_applications = JobApplication.objects.filter(job__employer=request.user).count()
        pending_applications = JobApplication.objects.filter(job__employer=request.user, status='pending').count()
        accepted_applications = JobApplication.objects.filter(job__employer=request.user, status='accepted').count()
        total_jobs = Job.objects.filter(employer=request.user).count()

        summary = {
            'total_candidates': total_candidates,
            'total_applications': total_applications,
            'pending_applications': pending_applications,
            'accepted_applications': accepted_applications,
            'total_jobs': total_jobs,
        }
    else:
        # Get candidate analytics (personal career progress)
        summary = CareerAnalytics.get_summary_stats(request.user)

    context = {
        'summary': summary,
        'is_employer': request.user.role == 'employer',
    }
    return render(request, 'accounts/analytics_dashboard.html', context)


@login_required
def analytics_data(request):
    """
    JSON endpoint for analytics chart data.
    For candidates: Returns personal career progress data
    For employers: Returns candidate-related statistics and trends
    """
    from django.http import JsonResponse
    from accounts.services.analytics import CareerAnalytics

    try:
        # Check if user is employer
        if request.user.role == 'employer':
            # Get employer analytics data
            data = CareerAnalytics.get_employer_analytics_data(request.user)
        else:
            # Get candidate analytics data
            data = CareerAnalytics.get_all_analytics_data(request.user)

        return JsonResponse(data)
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Failed to fetch analytics data: {str(e)}")
        return JsonResponse({
            'error': 'Failed to load analytics data',
            'message': str(e)
        }, status=500)


@login_required
def generate_interview_questions(request):
    """
    Generate interview questions based on user's role and skills.
    """
    from accounts.services.interview_generator import generate_interview_questions
    from accounts.models import InterviewQuestion

    # Get user's profile to determine default role and skills
    profile = getattr(request.user, 'profile', None)
    default_role = profile.target_role if profile and profile.target_role else 'Backend Engineer'
    default_skills = []

    # Get skills from parsed resume if available
    if hasattr(request.user, 'parsed_resume') and request.user.parsed_resume:
        default_skills = request.user.parsed_resume.skills or []

    if request.method == 'POST':
        role_title = request.POST.get('role_title', default_role).strip()
        question_type = request.POST.get('question_type', 'mixed')
        difficulty = request.POST.get('difficulty', 'mixed')

        # Validate inputs
        if question_type not in ['behavioral', 'technical', 'mixed']:
            messages.error(request, 'Invalid question type selected.')
            return redirect('accounts:generate_interview_questions')

        if difficulty not in ['easy', 'medium', 'hard', 'mixed']:
            messages.error(request, 'Invalid difficulty level selected.')
            return redirect('accounts:generate_interview_questions')

        if not role_title:
            messages.error(request, 'Please select a role title.')
            return redirect('accounts:generate_interview_questions')

        try:
            # Generate questions
            questions = generate_interview_questions(
                role_title=role_title,
                skills_focused=default_skills,
                question_type=question_type,
                difficulty=difficulty,
                use_ai=False  # Set to True when you implement real AI
            )

            if not questions:
                messages.warning(request, 'No questions could be generated for the selected role.')
            else:
                # Save to database
                interview_q = InterviewQuestion.objects.create(
                    user=request.user,
                    role_title=role_title,
                    skills_focused=default_skills,
                    question_type=question_type,
                    difficulty=difficulty,
                    questions=questions
                )
                messages.success(request, f'Generated {len(questions)} interview questions for {role_title}!')
                return redirect('accounts:interview_detail', interview_id=interview_q.id)

        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Failed to generate interview questions: {str(e)}")
            messages.error(request, f'Failed to generate questions: {str(e)}')

    # GET request - show form
    context = {
        'default_role': default_role,
        'default_skills': default_skills[:10] if default_skills else [],  # Show first 10 skills
        'has_resume': hasattr(request.user, 'parsed_resume') and request.user.parsed_resume is not None,
    }
    return render(request, 'accounts/interview_form.html', context)


@login_required
def my_interview_questions(request):
    """
    Display list of generated interview question sets for the user.
    """
    from accounts.models import InterviewQuestion

    # Get recent question sets (last 10)
    question_sets = InterviewQuestion.objects.filter(
        user=request.user
    ).order_by('-generated_at')[:10]

    context = {
        'question_sets': question_sets,
    }
    return render(request, 'accounts/interview_list.html', context)


@login_required
def interview_detail(request, interview_id):
    """
    Display details of a specific interview question set.
    """
    from accounts.models import InterviewQuestion

    # Get the question set
    try:
        interview_q = InterviewQuestion.objects.get(id=interview_id, user=request.user)
    except InterviewQuestion.DoesNotExist:
        messages.error(request, 'Interview question set not found.')
        return redirect('accounts:my_interview_questions')

    # Group questions by difficulty for easier viewing
    questions_by_difficulty = {
        'easy': interview_q.get_questions_by_difficulty('easy'),
        'medium': interview_q.get_questions_by_difficulty('medium'),
        'hard': interview_q.get_questions_by_difficulty('hard'),
    }

    context = {
        'interview_q': interview_q,
        'questions_by_difficulty': questions_by_difficulty,
    }
    return render(request, 'accounts/interview_detail.html', context)

