from django.urls import path
from django.views.generic import RedirectView

from . import views

urlpatterns = [
    path("", views.accueil, name="accueil"),
    path("repertoire/", views.repertoire, name="repertoire"),
    path("inscription/", views.inscription, name="inscription"),
    path("validation/<str:jeton>/", views.moderation, name="moderation"),
    # Anciennes adresses
    path("praticiens/", RedirectView.as_view(pattern_name="repertoire", query_string=True, permanent=True)),
    path("inscription-praticiens/", RedirectView.as_view(pattern_name="inscription", permanent=True)),
    path("inscription-utilisateurs/", RedirectView.as_view(pattern_name="accueil", permanent=True)),
]
