from django.contrib import admin, messages
from django.urls import reverse
from django.utils.html import format_html

from . import moderation as mod
from .models import CentreInteret, Pays, Praticien, Statut, Utilisateur


@admin.register(Pays)
class PaysAdmin(admin.ModelAdmin):
    list_display = ["nom", "groupe", "ordre"]
    list_filter = ["groupe"]
    search_fields = ["nom"]


@admin.register(CentreInteret)
class CentreInteretAdmin(admin.ModelAdmin):
    list_display = ["nom", "ordre"]
    list_editable = ["ordre"]


@admin.register(Praticien)
class PraticienAdmin(admin.ModelAdmin):
    list_display = ["nom", "prenom", "titre", "specialite", "commune", "pays", "statut", "cree_le"]
    list_filter = ["statut", "mode_consultation", "pays__groupe", "pays"]
    search_fields = ["nom", "prenom", "specialite", "commune", "telephone", "email"]
    # Le statut ne change que par les actions ci-dessous, pour que les e-mails partent toujours.
    readonly_fields = ["statut", "decide_le", "motif_refus", "cree_le", "page_de_validation"]
    fieldsets = [
        ("Fiche", {"fields": ["titre", "prenom", "nom", "specialite", "pays", "commune", "photo",
                              "presentation", "mode_consultation", "langues"]}),
        ("Coordonnées", {"fields": ["telephone", "telephone_public", "email", "email_public"]}),
        ("Validation", {"fields": ["statut", "decide_le", "motif_refus", "cree_le",
                                   "page_de_validation"]}),
    ]
    actions = ["valider", "refuser", "retirer"]

    @admin.display(description="Accepter ou refuser avec un motif")
    def page_de_validation(self, obj):
        if not obj.pk or obj.statut != Statut.EN_ATTENTE:
            return "-"
        return format_html('<a href="{}" target="_blank">Ouvrir la page de validation</a>',
                           reverse("moderation", args=[mod.jeton(obj)]))

    def _appliquer(self, request, queryset, action, texte):
        n = sum(1 for p in queryset if action(p))
        self.message_user(request, texte.format(n=n), messages.SUCCESS)

    @admin.action(description="Valider et publier (e-mail au praticien)")
    def valider(self, request, queryset):
        self._appliquer(request, queryset, lambda p: mod.valider(p, request),
                        "{n} praticien(s) validé(s) et prévenu(s).")

    @admin.action(description="Refuser la demande (e-mail au praticien)")
    def refuser(self, request, queryset):
        self._appliquer(request, queryset, lambda p: mod.refuser(p, request),
                        "{n} demande(s) refusée(s), praticien(s) prévenu(s).")

    @admin.action(description="Retirer du répertoire (sans e-mail)")
    def retirer(self, request, queryset):
        self._appliquer(request, queryset, mod.retirer, "{n} praticien(s) retiré(s) du répertoire.")


@admin.register(Utilisateur)
class UtilisateurAdmin(admin.ModelAdmin):
    list_display = ["nom", "prenom", "civilite", "telephone", "email", "commune", "pays", "cree_le"]
    list_filter = ["pays", "interets"]
    search_fields = ["nom", "prenom", "email", "telephone", "commune"]
    filter_horizontal = ["interets"]
    readonly_fields = ["cree_le"]
