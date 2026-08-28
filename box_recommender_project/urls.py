"""
URL configuration for box_recommender_project project.
"""
from django.contrib import admin
from django.urls import include, path

from packing.views import dashboard_view

urlpatterns = [
    path("", dashboard_view, name="dashboard"),
    path("admin/", admin.site.urls),
    path("api/", include("packing.urls")),
]
