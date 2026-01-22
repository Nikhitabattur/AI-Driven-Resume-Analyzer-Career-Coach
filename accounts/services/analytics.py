"""
Career Progress Analytics Service

This service aggregates and formats data for the career progress dashboard,
including ATS scores, skill growth, role recommendations, and activity metrics.
"""

import logging
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from collections import defaultdict

logger = logging.getLogger(__name__)


class CareerAnalytics:
    """
    Aggregates career progress data for analytics dashboards.
    """

    @staticmethod
    def get_ats_scores_over_time(user, role_title: Optional[str] = None, limit: int = 10) -> Dict:
        """
        Get ATS score distribution as a pie chart.

        Args:
            user: User instance
            role_title: Filter by specific role (optional)
            limit: Maximum number of data points

        Returns:
            Dictionary with labels and datasets for Chart.js pie chart
        """
        from accounts.models import ATSAnalysis

        queryset = ATSAnalysis.objects.filter(user=user)

        if role_title:
            queryset = queryset.filter(role_title__iexact=role_title)

        analyses = queryset.order_by('-analyzed_at')[:limit]

        if not analyses:
            return {'labels': [], 'datasets': []}

        # Get the latest score for each role
        role_scores = {}
        for analysis in analyses:
            role = analysis.role_title
            if role not in role_scores or analysis.analyzed_at > role_scores[role]['date']:
                role_scores[role] = {
                    'score': float(analysis.ats_score),
                    'date': analysis.analyzed_at
                }

        # Prepare data for pie chart
        labels = list(role_scores.keys())
        scores = [role_scores[role]['score'] for role in labels]

        # Color palette for pie slices
        colors = [
            'rgba(102, 126, 234, 0.8)',   # Purple
            'rgba(40, 167, 69, 0.8)',    # Green
            'rgba(255, 193, 7, 0.8)',   # Yellow
            'rgba(220, 53, 69, 0.8)',   # Red
            'rgba(23, 162, 184, 0.8)',  # Cyan
            'rgba(156, 39, 176, 0.8)',  # Magenta
            'rgba(255, 159, 28, 0.8)',  # Orange
            'rgba(75, 192, 192, 0.8)',  # Teal
        ]

        return {
            'labels': labels,
            'datasets': [{
                'data': scores,
                'backgroundColor': colors[:len(labels)],
                'borderColor': '#ffffff',
                'borderWidth': 2
            }]
        }

    @staticmethod
    def get_skills_growth_over_time(user, limit: int = 10) -> Dict:
        """
        Get skills count history over time.

        Note: Since ParsedResume doesn't track versions, we'll use the current
        skill count and create a simulated growth curve based on updated_at.

        Args:
            user: User instance
            limit: Maximum number of data points

        Returns:
            Dictionary with labels and datasets for Chart.js
        """
        from accounts.models import ParsedResume
        from django.utils import timezone

        current_skills_count = 0
        first_updated = timezone.now()

        try:
            parsed_resume = user.parsed_resume
            if parsed_resume and parsed_resume.skills:
                current_skills_count = len(parsed_resume.skills)
                if parsed_resume.parsed_at:
                    first_updated = parsed_resume.parsed_at
                elif parsed_resume.updated_at:
                    first_updated = parsed_resume.updated_at
        except Exception as e:
            logger.error(f"Error getting skills data: {str(e)}")
            current_skills_count = 0
            first_updated = timezone.now()

        # Create a simulated growth curve (in production, you'd track actual versions)
        labels = []
        data = []

        # Generate monthly data points from first update to now
        current_date = timezone.now()
        date_diff = (current_date - first_updated).days

        # Generate up to 6 data points
        points = min(6, max(3, date_diff // 30 + 1))

        for i in range(points):
            # Calculate date for this point
            days_ago = (date_diff * i // (points - 1)) if points > 1 else 0
            point_date = first_updated + timedelta(days=days_ago)
            labels.append(point_date.strftime('%b %Y'))

            # Simulate skill growth (in production, use actual historical data)
            if i == points - 1:
                data.append(current_skills_count)
            else:
                # Simulate gradual growth
                growth_factor = i / (points - 1)
                estimated_skills = int(current_skills_count * growth_factor * 0.9)
                data.append(max(1, estimated_skills))

        return {
            'labels': labels,
            'datasets': [{
                'label': 'Number of Skills',
                'data': data,
                'borderColor': 'rgba(40, 167, 69, 1)',
                'backgroundColor': 'rgba(40, 167, 69, 0.1)',
                'tension': 0.4,
                'fill': True,
            }]
        }

    @staticmethod
    def get_role_match_scores_over_time(user, limit: int = 20) -> Dict:
        """
        Get match score history for recommended roles.

        Args:
            user: User instance
            limit: Maximum number of data points

        Returns:
            Dictionary with labels and datasets for Chart.js
        """
        from accounts.models import JobRoleRecommendation
        from collections import defaultdict

        try:
            recommendations = JobRoleRecommendation.objects.filter(
                user=user
            ).order_by('recommended_at')[:limit]
        except:
            return {
                'labels': [],
                'datasets': []
            }

        if not recommendations:
            return {
                'labels': [],
                'datasets': []
            }

        # Group by role
        role_data = defaultdict(lambda: {'dates': [], 'scores': []})

        for rec in recommendations:
            date_str = rec.recommended_at.strftime('%Y-%m-%d')
            role_data[rec.role_title]['dates'].append(date_str)
            role_data[rec.role_title]['scores'].append(float(rec.match_score))

        # Get all unique dates across all roles
        all_dates = sorted(set([
            date for role in role_data.values()
            for date in role['dates']
        ]))

        # Create datasets for top 5 roles
        role_scores = [(role, data['scores'][-1]) for role, data in role_data.items()]
        role_scores.sort(key=lambda x: x[1], reverse=True)

        top_roles = role_scores[:5]
        colors = [
            'rgba(102, 126, 234, 1)',
            'rgba(40, 167, 69, 1)',
            'rgba(255, 193, 7, 1)',
            'rgba(220, 53, 69, 1)',
            'rgba(23, 162, 184, 1)',
        ]

        datasets = []
        for idx, (role, _) in enumerate(top_roles):
            # Map scores to dates
            date_score_map = dict(zip(role_data[role]['dates'], role_data[role]['scores']))
            scores = [date_score_map.get(date, None) for date in all_dates]

            datasets.append({
                'label': role,
                'data': scores,
                'borderColor': colors[idx % len(colors)],
                'backgroundColor': colors[idx % len(colors)].replace('1)', '0.1)'),
                'tension': 0.3,
                'fill': False,
                'spanGaps': True,
            })

        # Format labels to be more readable
        labels = [d.strftime('%b %Y') for d in [datetime.strptime(date_str, '%Y-%m-%d') for date_str in all_dates]]

        return {
            'labels': labels,
            'datasets': datasets,
        }

    @staticmethod
    def get_interview_activity_over_time(user, months: int = 6) -> Dict:
        """
        Get interview preparation activity over time.

        Counts ATS analyses, recommendations, resume updates, and interview question generation.

        Args:
            user: User instance
            months: Number of months to include

        Returns:
            Dictionary with labels and datasets for Chart.js
        """
        from accounts.models import ATSAnalysis, JobRoleRecommendation, InterviewQuestion
        from django.utils import timezone
        from datetime import datetime
        import calendar

        # Get current date
        now = timezone.now()

        # Generate month labels (going back from current month)
        labels = []
        data = []

        for i in range(months):
            # Calculate proper month boundaries
            # i=0 is current month, i=1 is last month, etc.
            year = now.year - (now.month - i - 1) // 12
            month = (now.month - i - 1) % 12 + 1

            # Get first and last day of the month
            first_day = timezone.make_aware(datetime(year, month, 1))
            last_day = timezone.make_aware(datetime(
                year,
                month,
                calendar.monthrange(year, month)[1]  # Last day of month
            ))
            # End of the last day (23:59:59)
            last_day = last_day.replace(hour=23, minute=59, second=59, microsecond=999999)

            month_label = first_day.strftime('%b %Y')
            labels.insert(0, month_label)  # Insert at beginning to maintain chronological order

            # Count activities in this month (ATS analyses + recommendations + resume updates + interview questions)
            activity_count = 0

            # Count ATS analyses
            activity_count += ATSAnalysis.objects.filter(
                user=user,
                analyzed_at__gte=first_day,
                analyzed_at__lte=last_day
            ).count()

            # Count recommendations
            activity_count += JobRoleRecommendation.objects.filter(
                user=user,
                recommended_at__gte=first_day,
                recommended_at__lte=last_day
            ).count() * 2  # Weight recommendations higher

            # Count interview question generation
            activity_count += InterviewQuestion.objects.filter(
                user=user,
                generated_at__gte=first_day,
                generated_at__lte=last_day
            ).count() * 3  # Interview practice is high-value activity

            # Count resume updates
            try:
                if user.parsed_resume:
                    parsed_updated = user.parsed_resume.updated_at
                    if first_day <= parsed_updated <= last_day:
                        activity_count += 5  # Resume update is significant activity
            except Exception as e:
                logger.error(f"Error checking resume update: {str(e)}")

            data.insert(0, activity_count)  # Insert at beginning to match labels order

        return {
            'labels': labels,
            'datasets': [{
                'label': 'Activity Score',
                'data': data,
                'backgroundColor': [
                    'rgba(30, 64, 175, 0.8)',    # Dark blue
                    'rgba(16, 185, 129, 0.8)',   # Dark green
                    'rgba(245, 158, 11, 0.8)',   # Dark amber
                    'rgba(139, 92, 246, 0.8)',   # Dark purple
                    'rgba(236, 72, 153, 0.8)',   # Dark pink
                    'rgba(20, 184, 166, 0.8)',   # Dark teal
                ][:months],
                'borderColor': 'rgb(30, 64, 175)',
                'borderWidth': 2
            }]
        }

    @staticmethod
    def get_summary_stats(user) -> Dict:
        """
        Get summary statistics for the dashboard.

        Args:
            user: User instance

        Returns:
            Dictionary with summary statistics
        """
        from accounts.models import ParsedResume, ATSAnalysis, JobRoleRecommendation, UserProfile

        stats = {
            'current_ats_score': None,
            'target_role': None,
            'skills_count': 0,
            'top_recommendation': None,
            'top_match_score': 0,
            'total_analyses': 0,
            'last_updated': None,
        }

        # Get target role from profile
        try:
            profile = user.profile
            stats['target_role'] = profile.target_role
            stats['years_of_experience'] = profile.years_of_experience or 0
        except:
            pass

        # Get current skills count
        try:
            parsed_resume = user.parsed_resume
            stats['skills_count'] = len(parsed_resume.skills or [])
        except:
            pass

        # Get latest ATS score for target role, or any role if no target set
        try:
            if stats['target_role']:
                # Try to get ATS score for target role
                latest_ats = ATSAnalysis.objects.filter(
                    user=user,
                    role_title__iexact=stats['target_role']
                ).order_by('-analyzed_at').first()
            else:
                # Get the most recent ATS analysis for any role
                latest_ats = ATSAnalysis.objects.filter(
                    user=user
                ).order_by('-analyzed_at').first()

            if latest_ats:
                stats['current_ats_score'] = latest_ats.ats_score
                # If no target role was set, use the role from the latest analysis
                if not stats['target_role']:
                    stats['target_role'] = latest_ats.role_title
        except:
            pass

        # Get top recommendation
        try:
            top_rec = JobRoleRecommendation.objects.filter(
                user=user
            ).order_by('-match_score').first()

            if top_rec:
                stats['top_recommendation'] = top_rec.role_title
                stats['top_match_score'] = top_rec.match_score
        except:
            pass

        # Get total analyses count
        stats['total_analyses'] = ATSAnalysis.objects.filter(user=user).count()

        # Get last updated timestamp
        timestamps = []
        try:
            if user.parsed_resume:
                timestamps.append(user.parsed_resume.updated_at)
        except:
            pass

        try:
            latest_ats = ATSAnalysis.objects.filter(user=user).order_by('-analyzed_at').first()
            if latest_ats:
                timestamps.append(latest_ats.analyzed_at)
        except:
            pass

        try:
            latest_rec = JobRoleRecommendation.objects.filter(user=user).order_by('-recommended_at').first()
            if latest_rec:
                timestamps.append(latest_rec.recommended_at)
        except:
            pass

        if timestamps:
            stats['last_updated'] = max(timestamps)

        return stats

    @staticmethod
    def get_all_analytics_data(user) -> Dict:
        """
        Get all analytics data for the dashboard in a single call.

        Args:
            user: User instance

        Returns:
            Dictionary with all analytics data
        """
        try:
            ats_over_time = CareerAnalytics.get_ats_scores_over_time(user)
        except Exception as e:
            logger.error(f"Error getting ATS scores: {str(e)}")
            ats_over_time = {'labels': [], 'datasets': []}

        try:
            skills_over_time = CareerAnalytics.get_skills_growth_over_time(user)
        except Exception as e:
            logger.error(f"Error getting skills growth: {str(e)}")
            skills_over_time = {'labels': [], 'datasets': []}

        try:
            role_matches_over_time = CareerAnalytics.get_role_match_scores_over_time(user)
        except Exception as e:
            logger.error(f"Error getting role matches: {str(e)}")
            role_matches_over_time = {'labels': [], 'datasets': []}

        try:
            interview_activity = CareerAnalytics.get_interview_activity_over_time(user)
        except Exception as e:
            logger.error(f"Error getting interview activity: {str(e)}")
            interview_activity = {'labels': [], 'datasets': []}

        try:
            summary = CareerAnalytics.get_summary_stats(user)
        except Exception as e:
            logger.error(f"Error getting summary stats: {str(e)}")
            summary = {}

        return {
            'ats_over_time': ats_over_time,
            'skills_over_time': skills_over_time,
            'role_matches_over_time': role_matches_over_time,
            'interview_activity': interview_activity,
            'summary': summary,
        }

    @staticmethod
    def get_employer_analytics_data(employer_user) -> Dict:
        """
        Get analytics data for employers - shows candidate-related statistics and trends.

        Args:
            employer_user: Employer User instance

        Returns:
            Dictionary with employer analytics data
        """
        from accounts.models import Job, JobApplication, User, UserProfile
        from django.db.models import Count
        from django.utils import timezone
        from datetime import datetime, timedelta
        import calendar

        # Get data for last 6 months
        months = 6
        now = timezone.now()

        # 1. Applications received over time
        applications_labels = []
        applications_data = []

        for i in range(months):
            year = now.year - (now.month - i - 1) // 12
            month = (now.month - i - 1) % 12 + 1

            first_day = timezone.make_aware(datetime(year, month, 1))
            last_day = timezone.make_aware(datetime(
                year,
                month,
                calendar.monthrange(year, month)[1]
            ))
            last_day = last_day.replace(hour=23, minute=59, second=59, microsecond=999999)

            month_label = first_day.strftime('%b %Y')
            applications_labels.insert(0, month_label)

            # Count applications received in this month
            app_count = JobApplication.objects.filter(
                job__employer=employer_user,
                applied_at__gte=first_day,
                applied_at__lte=last_day
            ).count()

            applications_data.insert(0, app_count)

        applications_over_time = {
            'labels': applications_labels,
            'datasets': [{
                'label': 'Applications Received',
                'data': applications_data,
                'backgroundColor': 'rgba(40, 167, 69, 0.8)',
                'borderColor': 'rgb(40, 167, 69)',
                'borderWidth': 2
            }]
        }

        # 2. Applications by status (pie chart)
        pending_count = JobApplication.objects.filter(
            job__employer=employer_user,
            status='pending'
        ).count()

        reviewed_count = JobApplication.objects.filter(
            job__employer=employer_user,
            status='reviewed'
        ).count()

        interviewed_count = JobApplication.objects.filter(
            job__employer=employer_user,
            status='interviewed'
        ).count()

        accepted_count = JobApplication.objects.filter(
            job__employer=employer_user,
            status='accepted'
        ).count()

        rejected_count = JobApplication.objects.filter(
            job__employer=employer_user,
            status='rejected'
        ).count()

        application_status = {
            'labels': ['Pending', 'Reviewed', 'Interviewed', 'Accepted', 'Rejected'],
            'datasets': [{
                'data': [pending_count, reviewed_count, interviewed_count, accepted_count, rejected_count],
                'backgroundColor': [
                    'rgba(255, 193, 7, 0.8)',   # Yellow for pending
                    'rgba(23, 162, 184, 0.8)',  # Cyan for reviewed
                    'rgba(111, 66, 193, 0.8)',  # Purple for interviewed
                    'rgba(40, 167, 69, 0.8)',   # Green for accepted
                    'rgba(220, 53, 69, 0.8)'    # Red for rejected
                ],
                'borderColor': [
                    'rgb(255, 193, 7)',
                    'rgb(23, 162, 184)',
                    'rgb(111, 66, 193)',
                    'rgb(40, 167, 69)',
                    'rgb(220, 53, 69)'
                ],
                'borderWidth': 2
            }]
        }

        # 3. Candidates registered over time
        candidates_labels = []
        candidates_data = []

        for i in range(months):
            year = now.year - (now.month - i - 1) // 12
            month = (now.month - i - 1) % 12 + 1

            first_day = timezone.make_aware(datetime(year, month, 1))
            last_day = timezone.make_aware(datetime(
                year,
                month,
                calendar.monthrange(year, month)[1]
            ))
            last_day = last_day.replace(hour=23, minute=59, second=59, microsecond=999999)

            month_label = first_day.strftime('%b %Y')
            candidates_labels.insert(0, month_label)

            # Count new candidates registered in this month
            candidate_count = User.objects.filter(
                role='candidate',
                date_joined__gte=first_day,
                date_joined__lte=last_day
            ).count()

            candidates_data.insert(0, candidate_count)

        candidates_growth = {
            'labels': candidates_labels,
            'datasets': [{
                'label': 'New Candidates',
                'data': candidates_data,
                'backgroundColor': 'rgba(102, 126, 234, 0.8)',
                'borderColor': 'rgb(102, 126, 234)',
                'borderWidth': 2
            }]
        }

        # 4. Jobs posted over time
        jobs_labels = []
        jobs_data = []

        for i in range(months):
            # Calculate month going backwards from current month
            year = now.year - (now.month - i - 1) // 12
            month = (now.month - i - 1) % 12 + 1

            first_day = timezone.make_aware(datetime(year, month, 1))
            last_day = timezone.make_aware(datetime(
                year,
                month,
                calendar.monthrange(year, month)[1]
            ))
            last_day = last_day.replace(hour=23, minute=59, second=59, microsecond=999999)

            month_label = first_day.strftime('%b %Y')

            # Count jobs posted in this month
            job_count = Job.objects.filter(
                employer=employer_user,
                created_at__gte=first_day,
                created_at__lte=last_day
            ).count()

            # Build arrays in reverse order (newest first), then reverse at end
            jobs_labels.insert(0, month_label)
            jobs_data.insert(0, job_count)

        jobs_posted = {
            'labels': jobs_labels,
            'datasets': [{
                'label': 'Jobs Posted',
                'data': jobs_data,
                'backgroundColor': 'rgba(23, 162, 184, 0.8)',
                'borderColor': 'rgb(23, 162, 184)',
                'borderWidth': 2
            }]
        }

        return {
            'applications_over_time': applications_over_time,
            'application_status': application_status,
            'candidates_growth': candidates_growth,
            'jobs_posted': jobs_posted,
        }
