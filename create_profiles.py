#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'job_portal.settings')
django.setup()

from accounts.models import User, UserProfile

users = User.objects.all()
count = 0

for user in users:
    profile, created = UserProfile.objects.get_or_create(user=user)
    if created:
        count += 1
        print(f'Created profile for: {user.username}')

print(f'\nTotal profiles created: {count}')
