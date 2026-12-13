from django.conf import settings


def annuaire(request):
    return {"email_support": settings.ANNUAIRE_SUPPORT_EMAIL}
