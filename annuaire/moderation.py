"""Validation des praticiens et e-mails associés."""
import logging

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core import signing
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone

from .models import Praticien, Statut

log = logging.getLogger(__name__)

SEL = "annuaire.moderation"
DUREE_LIEN = 60 * 60 * 24 * 30  # 30 jours


def jeton(praticien):
    return signing.dumps(praticien.pk, salt=SEL)


def praticien_du_jeton(valeur):
    """Lève signing.BadSignature (ou SignatureExpired) ou Praticien.DoesNotExist."""
    return Praticien.objects.select_related("pays").get(
        pk=signing.loads(valeur, salt=SEL, max_age=DUREE_LIEN)
    )


def emails_coadmins():
    """Comptes d'administration actifs ayant une adresse, plus ANNUAIRE_COADMINS."""
    comptes = get_user_model().objects.filter(is_active=True, is_staff=True).exclude(email="")
    return sorted(set(comptes.values_list("email", flat=True)) | set(settings.ANNUAIRE_COADMINS))


def _envoyer(sujet, gabarit, contexte, destinataires):
    if not destinataires:
        log.warning("Aucun destinataire pour l'e-mail « %s ».", sujet)
        return False
    try:
        send_mail(sujet, render_to_string(gabarit, contexte), None, destinataires)
        return True
    except Exception:
        # Une panne d'e-mail ne doit pas faire échouer l'inscription ni la décision.
        log.exception("Échec de l'envoi de l'e-mail « %s ».", sujet)
        return False


def notifier_nouvelle_demande(praticien, request):
    lien = request.build_absolute_uri(reverse("moderation", args=[jeton(praticien)]))
    return _envoyer(
        f"Nouvelle inscription à valider : {praticien}",
        "annuaire/emails/nouvelle_demande.txt",
        {"p": praticien, "lien": lien, "jours": DUREE_LIEN // 86400,
         "lien_admin": request.build_absolute_uri(
             reverse("admin:annuaire_praticien_change", args=[praticien.pk]))},
        emails_coadmins(),
    )


def _decider(praticien, statut, motif=""):
    praticien.statut = statut
    praticien.motif_refus = motif
    praticien.decide_le = timezone.now()
    praticien.save()


def valider(praticien, request):
    """Publie le praticien et le prévient. Renvoie False si c'était déjà fait."""
    if praticien.statut == Statut.VALIDE:
        return False
    _decider(praticien, Statut.VALIDE)
    if praticien.email:
        _envoyer(
            "Votre inscription est validée (Art de Santé & d’Éveil)",
            "annuaire/emails/praticien_valide.txt",
            {"p": praticien, "lien": request.build_absolute_uri(reverse("repertoire")),
             "support": settings.ANNUAIRE_SUPPORT_EMAIL},
            [praticien.email],
        )
    return True


def refuser(praticien, request, motif=""):
    """Refuse une demande en attente et prévient le praticien."""
    if praticien.statut != Statut.EN_ATTENTE:
        return False
    _decider(praticien, Statut.REFUSE, motif.strip())
    if praticien.email:
        _envoyer(
            "Votre demande d'inscription (Art de Santé & d’Éveil)",
            "annuaire/emails/praticien_refuse.txt",
            {"p": praticien, "lien": request.build_absolute_uri(reverse("accueil")),
             "support": settings.ANNUAIRE_SUPPORT_EMAIL},
            [praticien.email],
        )
    return True


def retirer(praticien):
    """Retire un praticien validé du répertoire (à sa demande, par exemple), sans e-mail."""
    if praticien.statut != Statut.VALIDE:
        return False
    _decider(praticien, Statut.RETIRE)
    return True
