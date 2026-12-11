from django.urls import path

from . import views

urlpatterns = [
    path("", views.accueil, name="accueil"),
    path("praticiens/", views.praticiens, name="praticiens"),
    path("inscription-praticiens/", views.inscription_praticien, name="inscription_praticien"),
    path("inscription-utilisateurs/", views.inscription_utilisateur, name="inscription_utilisateur"),
]
