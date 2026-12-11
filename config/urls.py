from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "Arts de santé & d'éveil – Coadministration"
admin.site.site_title = "Coadministration"
admin.site.index_title = "Gestion de la plateforme"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("annuaire.urls")),
]
