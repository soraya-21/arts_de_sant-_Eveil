from django.contrib import admin, messages
from django.utils import timezone

from .models import CentreInteret, Pays, Praticien, Utilisateur, Ville


class VilleInline(admin.TabularInline):
    model = Ville
    extra = 1


@admin.register(Pays)
class PaysAdmin(admin.ModelAdmin):
    list_display = ["nom", "groupe", "indicatif", "ordre"]
    list_editable = ["ordre"]
    inlines = [VilleInline]


@admin.register(CentreInteret)
class CentreInteretAdmin(admin.ModelAdmin):
    list_display = ["nom", "ordre"]
    list_editable = ["ordre"]


@admin.register(Praticien)
class PraticienAdmin(admin.ModelAdmin):
    list_display = ["nom", "prenom", "titre", "specialite", "telephone", "commune", "pays",
                    "publie", "cree_le"]
    list_filter = ["publie", "pays", "titre"]
    search_fields = ["nom", "prenom", "specialite", "commune", "telephone"]
    readonly_fields = ["publie_le", "cree_le"]
    actions = ["publier", "depublier"]

    @admin.action(description="Valider et publier dans le répertoire")
    def publier(self, request, queryset):
        n = 0
        for p in queryset.filter(publie=False):
            p.publie = True
            p.publie_le = timezone.now()
            p.save()
            n += 1
        self.message_user(request, f"{n} praticien(s) publié(s).", messages.SUCCESS)

    @admin.action(description="Retirer du répertoire")
    def depublier(self, request, queryset):
        n = 0
        for p in queryset.filter(publie=True):
            p.publie = False
            p.save()
            n += 1
        self.message_user(request, f"{n} praticien(s) retiré(s) du répertoire.", messages.SUCCESS)


@admin.register(Utilisateur)
class UtilisateurAdmin(admin.ModelAdmin):
    list_display = ["nom", "prenom", "civilite", "telephone", "email", "commune", "pays", "cree_le"]
    list_filter = ["pays", "interets"]
    search_fields = ["nom", "prenom", "email", "telephone", "commune"]
    filter_horizontal = ["interets"]
    readonly_fields = ["cree_le"]
