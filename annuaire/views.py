from urllib.parse import urlencode

from django.contrib import messages
from django.core import signing
from django.core.paginator import Paginator
from django.http import Http404
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from . import moderation as mod
from .forms import TITRES, PraticienForm, choix_pays
from .models import Praticien
from .texte import cle_fr, sans_accents

PAR_PAGE = 10


def accueil(request):
    return render(request, "annuaire/accueil.html", {"onglet": "accueil"})


def repertoire(request):
    g = request.GET
    f = {
        "specialite": g.get("specialite", "").strip(),
        "pays": g.get("pays", "") if g.get("pays", "").isdigit() else "",
        "commune": g.get("commune", "").strip(),
    }
    liste = Praticien.objects.publies().select_related("pays")
    for mot in sans_accents(f["specialite"]).split():
        liste = liste.filter(specialite_norm__contains=mot)
    if f["commune"]:
        liste = liste.filter(commune_norm__contains=sans_accents(f["commune"]))
    if f["pays"]:
        liste = liste.filter(pays_id=f["pays"])
    liste = sorted(liste, key=lambda p: (cle_fr(p.nom), cle_fr(p.prenom)))
    page = Paginator(liste, PAR_PAGE).get_page(g.get("page"))

    return render(request, "annuaire/repertoire.html", {
        "onglet": "repertoire",
        "page": page,
        "f": f,
        "pays_choisi": int(f["pays"]) if f["pays"] else None,
        "filtre_actif": any(f.values()),
        "filtres_url": urlencode({k: v for k, v in f.items() if v}),
        "choix_pays": choix_pays("Tous les pays"),
    })


def inscription(request):
    # Confirmation affichée une seule fois, juste après l'envoi (jamais à la place d'un POST).
    envoyee = request.session.pop("inscription_envoyee", None)
    if envoyee is not None and request.method == "GET":
        return render(request, "annuaire/inscription.html", {"onglet": "inscription", "envoyee": envoyee})

    form = PraticienForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        p = form.save()
        mod.notifier_nouvelle_demande(p, request)
        request.session["inscription_envoyee"] = {
            "telephone_public": p.telephone_public, "email": p.email,
        }
        return redirect("inscription")
    return render(request, "annuaire/inscription.html", {
        "onglet": "inscription", "form": form, "titres": TITRES,
        "photo_a_refaire": bool(form.errors and request.FILES.get("photo")),
    })


@require_http_methods(["GET", "POST"])
def moderation(request, jeton):
    """Page ouverte depuis l'e-mail envoyé aux coadmins : accepter ou refuser.

    Le lien signé suffit (pas de connexion requise), mais la décision passe par un
    formulaire POST : un simple clic, ou l'aperçu automatique d'une messagerie,
    ne déclenche rien.
    """
    try:
        p = mod.praticien_du_jeton(jeton)
    except signing.SignatureExpired:
        return render(request, "annuaire/moderation.html", {"expire": True}, status=410)
    except (signing.BadSignature, Praticien.DoesNotExist):
        raise Http404("Lien de validation invalide.")

    if request.method == "POST":
        decision = request.POST.get("decision")
        if decision == "valider" and mod.valider(p, request):
            messages.success(request, f"{p} est validé·e et publié·e. Un e-mail l’en informe.")
        elif decision == "refuser" and mod.refuser(p, request, request.POST.get("motif", "")[:500]):
            messages.success(request, f"La demande de {p} est refusée. Un e-mail l’en informe.")
        else:
            messages.info(request, "Cette demande avait déjà été traitée.")
        return redirect("moderation", jeton=jeton)

    return render(request, "annuaire/moderation.html", {
        "p": p, "decision": request.GET.get("decision"),
    })
