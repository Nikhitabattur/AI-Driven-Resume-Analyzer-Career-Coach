from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'accounts'

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', auth_views.LoginView.as_view(template_name='accounts/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(template_name='accounts/logout.html'), name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('dashboard/employer/', views.employer_dashboard, name='employer_dashboard'),
    path('dashboard/candidate/', views.candidate_dashboard, name='candidate_dashboard'),
    path('register/employer/', views.register_employer, name='register_employer'),
    path('register/candidate/', views.register_candidate, name='register_candidate'),
    # Jobs and Applications
    path('jobs/', views.job_list, name='job_list'),
    path('jobs/<int:job_id>/', views.job_detail, name='job_detail'),
    path('jobs/create/', views.create_job, name='create_job'),
    path('jobs/<int:job_id>/apply/', views.apply_job, name='apply_job'),
    path('applications/my/', views.my_applications, name='my_applications'),
    path('applications/view/', views.view_applications, name='view_applications'),
    # User Profile
    path('profile/', views.profile_detail, name='profile_detail'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    path('profile/parsed/', views.parsed_resume, name='parsed_resume'),
    path('profile/parsed/refresh/', views.refresh_resume_parsing, name='refresh_parsing'),
    path('profile/ats/', views.analyze_ats, name='analyze_ats'),
    path('profile/ats/reanalyze/', views.reanalyze_ats, name='reanalyze_ats'),
    path('profile/recommendations/', views.recommend_roles, name='recommend_roles'),
    path('profile/recommendations/refresh/', views.refresh_recommendations, name='refresh_recommendations'),
    # Analytics
    path('profile/analytics/', views.analytics_dashboard, name='analytics_dashboard'),
    path('profile/analytics/data/', views.analytics_data, name='analytics_data'),
    # Interview Questions
    path('profile/interview/generate/', views.generate_interview_questions, name='generate_interview_questions'),
    path('profile/interview/', views.my_interview_questions, name='my_interview_questions'),
    path('profile/interview/<int:interview_id>/', views.interview_detail, name='interview_detail'),
]
