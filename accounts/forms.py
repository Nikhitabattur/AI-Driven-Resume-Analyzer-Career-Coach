from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from .models import User, Job, JobApplication, UserProfile


class BaseRegistrationForm(UserCreationForm):
    """
    Base registration form with common fields for both employer and candidate registration.
    """
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'placeholder': 'Enter your email address'
        }),
        help_text='Required. Enter a valid email address.'
    )

    first_name = forms.CharField(
        required=False,
        max_length=30,
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter your first name (optional)'
        }),
        help_text='Optional. Your first name.'
    )

    last_name = forms.CharField(
        required=False,
        max_length=30,
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter your last name (optional)'
        }),
        help_text='Optional. Your last name.'
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'placeholder': 'Choose a username'
        })
        self.fields['username'].help_text = 'Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only.'
        self.fields['password1'].widget.attrs.update({
            'placeholder': 'Enter a password'
        })
        self.fields['password2'].widget.attrs.update({
            'placeholder': 'Confirm your password'
        })

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data.get('first_name', '')
        user.last_name = self.cleaned_data.get('last_name', '')
        if commit:
            user.save()
        return user


class EmployerRegistrationForm(BaseRegistrationForm):
    """
    Registration form for employers. Automatically sets role to 'employer'.
    """

    class Meta(BaseRegistrationForm.Meta):
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'employer'
        if commit:
            user.save()
        return user


class CandidateRegistrationForm(BaseRegistrationForm):
    """
    Registration form for candidates. Automatically sets role to 'candidate'.
    """

    class Meta(BaseRegistrationForm.Meta):
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'candidate'
        if commit:
            user.save()
        return user


class JobForm(forms.ModelForm):
    """
    Form for employers to create/edit job postings.
    """

    class Meta:
        model = Job
        fields = ['title', 'description', 'company_name', 'location', 'salary_min', 'salary_max', 'requirements', 'status']
        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'e.g., Senior Python Developer',
                'class': 'form-control'
            }),
            'description': forms.Textarea(attrs={
                'placeholder': 'Describe the role and responsibilities...',
                'rows': 5,
                'class': 'form-control'
            }),
            'company_name': forms.TextInput(attrs={
                'placeholder': 'Your company name',
                'class': 'form-control'
            }),
            'location': forms.TextInput(attrs={
                'placeholder': 'e.g., Remote, New York, London',
                'class': 'form-control'
            }),
            'salary_min': forms.NumberInput(attrs={
                'placeholder': 'Minimum salary',
                'class': 'form-control',
                'step': '0.01'
            }),
            'salary_max': forms.NumberInput(attrs={
                'placeholder': 'Maximum salary',
                'class': 'form-control',
                'step': '0.01'
            }),
            'requirements': forms.Textarea(attrs={
                'placeholder': 'List the requirements and qualifications...',
                'rows': 4,
                'class': 'form-control'
            }),
            'status': forms.Select(attrs={
                'class': 'form-control'
            })
        }


class JobApplicationForm(forms.ModelForm):
    """
    Form for candidates to apply for jobs.
    """

    class Meta:
        model = JobApplication
        fields = ['resume']
        widgets = {
            'resume': forms.FileInput(attrs={
                'accept': '.pdf,.doc,.docx',
                'class': 'form-control'
            })
        }


class UserProfileForm(forms.ModelForm):
    """
    Form for users to edit their profile and upload resume.
    """

    def clean_resume(self):
        resume = self.cleaned_data.get('resume')
        if resume:
            # Check file size (2MB limit for better performance)
            if resume.size > 2 * 1024 * 1024:
                raise ValidationError('Resume file size must be under 2MB for optimal performance.')

            # Check file extension
            import os
            ext = os.path.splitext(resume.name)[1].lower()
            valid_extensions = ['.pdf', '.doc', '.docx']
            if ext not in valid_extensions:
                raise ValidationError('Only PDF and DOCX files are allowed.')

        return resume

    class Meta:
        model = UserProfile
        fields = ['phone', 'location', 'linkedin_url', 'github_url',
                  'current_role', 'target_role', 'years_of_experience', 'resume']
        widgets = {
            'phone': forms.TextInput(attrs={
                'placeholder': 'e.g., +1 234 567 8900',
                'class': 'form-control'
            }),
            'location': forms.TextInput(attrs={
                'placeholder': 'e.g., San Francisco, CA',
                'class': 'form-control'
            }),
            'linkedin_url': forms.URLInput(attrs={
                'placeholder': 'https://linkedin.com/in/yourprofile',
                'class': 'form-control'
            }),
            'github_url': forms.URLInput(attrs={
                'placeholder': 'https://github.com/yourusername',
                'class': 'form-control'
            }),
            'current_role': forms.TextInput(attrs={
                'placeholder': 'e.g., Software Engineer',
                'class': 'form-control'
            }),
            'target_role': forms.TextInput(attrs={
                'placeholder': 'e.g., Senior Backend Engineer',
                'class': 'form-control'
            }),
            'years_of_experience': forms.NumberInput(attrs={
                'placeholder': 'e.g., 3.5',
                'class': 'form-control',
                'step': '0.1',
                'min': '0'
            }),
            'resume': forms.FileInput(attrs={
                'accept': '.pdf,.doc,.docx',
                'class': 'form-control'
            })
        }
