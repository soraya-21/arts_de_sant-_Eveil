from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "Art de Santé & d’Éveil · Coadministration"
admin.site.site_title = "Coadministration"
admin.site.index_title = "Gestion de la plateforme"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("annuaire.urls")),
]
# En local : sert les photos de profil (en production, c'est le serveur web qui s'en charge).
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
