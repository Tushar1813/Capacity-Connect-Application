"""
URL configuration for capacity_connect project.

Routes requests to:
- Admin site (/admin/)
- Capacity Connect Core LMS application (/)
"""

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core_lms.urls')),
]

# Admin Site Header Customization for academic presentation
admin.site.site_header = "Capacity Connect - Enterprise Administration"
admin.site.site_title = "Capacity Connect Admin Portal"
admin.site.index_title = "LMS Data Architecture & Evaluation Management"
