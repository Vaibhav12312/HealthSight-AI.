from django.contrib import admin
from .models import Department, Permission, Role, User
admin.site.register([User, Role, Permission, Department])
