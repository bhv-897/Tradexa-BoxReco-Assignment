"""
URL configuration for box_recommender_project project.
"""
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path("", RedirectView.as_view(url="/api/", permanent=False), name="root-redirect"),
    path("admin/", admin.site.urls),
    path("api/", include("packing.urls")),
]
