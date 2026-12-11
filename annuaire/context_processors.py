from django.conf import settings

from .models import Praticien


def annuaire(request):
    """Chiffres affichés dans l'en-tête et sur l'accueil."""
    publies = Praticien.objects.publies()
    return {
        "nb_praticiens": publies.count(),
        "nb_pays": publies.values("pays").distinct().count(),
        "nb_specialites": publies.values("specialite").distinct().count(),
        "mode_demo": settings.ANNUAIRE_DEMO,
    }
