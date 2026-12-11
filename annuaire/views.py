from django.contrib import messages
from django.shortcuts import redirect, render

from .forms import AUTRE, PraticienForm, UtilisateurForm, choix_pays
from .models import Pays, Praticien, Titre
from .texte import cle_fr, sans_accents


def accueil(request):
    return render(request, "annuaire/accueil.html", {"onglet": "accueil"})


def _villes_par_pays(publies):
    """{pk du pays: [villes]} : liste de référence + communes saisies par les praticiens."""
    villes = {p.pk: {v.nom for v in p.villes.all()} for p in Pays.objects.prefetch_related("villes")}
    for pays_id, commune in publies.values_list("pays_id", "commune"):
        villes.setdefault(pays_id, set()).add(commune)
    return {pk: sorted(noms, key=cle_fr) for pk, noms in villes.items()}


def praticiens(request):
    publies = Praticien.objects.publies().select_related("pays")
    g = request.GET
    villes = _villes_par_pays(publies)

    pays_id = int(g["pays"]) if g.get("pays", "").isdigit() else None
    pays = Pays.objects.filter(pk=pays_id).first() if pays_id else None
    ville = g.get("ville", "") if pays and g.get("ville") in villes.get(pays.pk, []) else ""
    specialite = g.get("specialite", "")
    titre = g.get("titre", "")
    q = g.get("q", "").strip()

    liste = publies
    if pays:
        liste = liste.filter(pays=pays)
    if ville:
        liste = liste.filter(commune=ville)
    if specialite:
        liste = liste.filter(specialite=specialite)
    if titre:
        liste = liste.filter(titre=titre)
    if q:
        for mot in sans_accents(q).split():
            liste = liste.filter(recherche__contains=mot)
    liste = sorted(liste, key=lambda p: (cle_fr(p.nom), cle_fr(p.prenom)))

    ctx = {
        "onglet": "praticiens",
        "liste": liste,
        "total": publies.count(),
        "f": {"q": q, "pays": pays.pk if pays else "", "ville": ville,
              "specialite": specialite, "titre": titre},
        "pays": pays,
        "choix_pays": choix_pays("Tous les pays"),
        "villes_du_pays": villes.get(pays.pk, []) if pays else [],
        "specialites": sorted(set(publies.values_list("specialite", flat=True)), key=cle_fr),
        "titres": Titre.values,
        "donnees_pays": {str(pk): {"villes": v} for pk, v in villes.items()},
    }
    # Requête du filtrage en direct (site.js) : seulement le tableau.
    if request.headers.get("X-Requested-With") == "fetch":
        return render(request, "annuaire/_resultats.html", ctx)
    return render(request, "annuaire/praticiens.html", ctx)


def _donnees_formulaire():
    return {
        str(p.pk): {
            "indicatif": p.indicatif,
            "villes": sorted((v.nom for v in p.villes.all()), key=cle_fr),
        }
        for p in Pays.objects.prefetch_related("villes")
    }


def inscription_praticien(request):
    form = PraticienForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        p = form.save()
        messages.success(
            request,
            f"Merci {p.titre} {p.nom}, votre inscription est enregistrée. Elle apparaîtra dans "
            "le répertoire dès qu'une coadministratrice ou un coadministrateur l'aura validée.",
        )
        return redirect("inscription_praticien")
    specialites = sorted(
        set(Praticien.objects.publies().values_list("specialite", flat=True)), key=cle_fr
    )
    return render(request, "annuaire/inscription_praticien.html", {
        "onglet": "inscription_praticien", "form": form, "AUTRE": AUTRE,
        "specialites": specialites, "donnees_pays": _donnees_formulaire(),
    })


def inscription_utilisateur(request):
    form = UtilisateurForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        u = form.save()
        messages.success(
            request,
            f"Bienvenue {u.civilite} {u.nom} ! Votre inscription est enregistrée. "
            "Vous pouvez dès maintenant consulter l'onglet Praticiens.",
        )
        return redirect("inscription_utilisateur")
    return render(request, "annuaire/inscription_utilisateur.html", {
        "onglet": "inscription_utilisateur", "form": form, "AUTRE": AUTRE,
        "donnees_pays": _donnees_formulaire(),
    })
