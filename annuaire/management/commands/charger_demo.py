"""Ajoute des praticiens fictifs (déjà publiés) pour la démonstration."""
from django.core.management.base import BaseCommand

from annuaire.models import Pays, Praticien

DEMO = [
    ("Docteur", "Adjovi", "Mireille", "Médecine générale", "+229 01 00 00 00 11", "Cotonou", "Bénin"),
    ("Monsieur", "Houngbo", "Firmin", "Kinésithérapie", "+229 01 00 00 00 12", "Abomey-Calavi", "Bénin"),
    ("Madame", "Agbéko", "Clarisse", "Psychologie", "+228 90 00 00 13", "Lomé", "Togo"),
    ("Professeur", "Koné", "Raoul", "Cardiologie", "+225 07 00 00 00 14", "Abidjan", "Côte d'Ivoire"),
    ("Madame", "Diop", "Estelle", "Nutrition", "+221 77 000 00 15", "Dakar", "Sénégal"),
    ("Monsieur", "Ouédraogo", "Gérard", "Médecine traditionnelle", "+226 70 00 00 16", "Ouagadougou", "Burkina Faso"),
    ("Docteur", "Traoré", "Sylvie", "Pédiatrie", "+223 70 00 00 17", "Bamako", "Mali"),
    ("Madame", "Issoufou", "Bernadette", "Sage-femme", "+227 90 00 00 18", "Niamey", "Niger"),
    ("Monsieur", "Tchibozo", "Wilfried", "Ostéopathie", "+33 6 00 00 00 19", "Montpellier", "France"),
    ("Docteur", "Gbaguidi", "Patrice", "Acupuncture", "+1 514 000 0020", "Montréal", "Canada"),
    ("Madame", "Mendes", "Aïssatou", "Soins infirmiers", "+245 95 000 0021", "Bissau", "Guinée-Bissau"),
    ("Docteur", "Mensah", "Nadège", "Psychiatrie", "+1 202 000 0022", "Washington", "États-Unis"),
]


class Command(BaseCommand):
    help = "Charge les praticiens fictifs de démonstration (idempotent)."

    def handle(self, *args, **options):
        crees = 0
        for titre, nom, prenom, spec, tel, commune, pays in DEMO:
            _, cree = Praticien.objects.get_or_create(
                nom=nom, prenom=prenom, pays=Pays.objects.get(nom=pays),
                defaults={"titre": titre, "specialite": spec, "telephone": tel,
                          "commune": commune, "publie": True},
            )
            crees += cree
        if options["verbosity"]:
            self.stdout.write(self.style.SUCCESS(f"{crees} praticien(s) de démonstration ajouté(s)."))
