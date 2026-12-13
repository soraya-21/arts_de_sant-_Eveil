from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.templatetags.static import static as static_url
from django.urls import include, path
from django.views.generic import RedirectView

admin.site.site_header = "Art de Santé & d’Éveil · Coadministration"
admin.site.site_title = "Coadministration"
admin.site.index_title = "Gestion de la plateforme"

urlpatterns = [
    # Les navigateurs demandent /favicon.ico même sur les pages de l'admin.
    path("favicon.ico", RedirectView.as_view(url=static_url("annuaire/favicon.ico"), permanent=True)),
    path("admin/", admin.site.urls),
    path("", include("annuaire.urls")),
]
# En local : sert les photos de profil (en production, c'est le serveur web qui s'en charge).
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
