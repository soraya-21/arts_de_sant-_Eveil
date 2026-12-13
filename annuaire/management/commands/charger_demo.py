"""Ajoute des praticiens fictifs (déjà publiés) pour la démonstration en local."""
from django.core.management.base import BaseCommand

from annuaire.models import ModeConsultation as M
from annuaire.models import Pays, Praticien, Statut

# titre, prénom, nom, catégorie, téléphone, publié ?, ville, pays, mode, langues, présentation
DEMO = [
    ("Docteure", "Mireille", "Adjovi", "Médecine générale", "+229 01 00 00 00 11", True, "Cotonou", "Bénin",
     M.CABINET, "Français, fon", "Médecine de famille et prévention, avec une attention particulière à l’hygiène de vie."),
    ("Monsieur", "Firmin", "Houngbo", "Kinésithérapie", "+229 01 00 00 00 12", True, "Abomey-Calavi", "Bénin",
     M.CABINET, "Français", ""),
    ("Madame", "Clarisse", "Agbéko", "Psychologie", "+228 90 00 00 13", False, "Lomé", "Togo",
     M.LES_DEUX, "Français, éwé", "Accompagnement des adultes et des adolescents : anxiété, deuil, confiance en soi."),
    ("Professeur", "Raoul", "Koné", "Cardiologie", "+225 07 00 00 00 14", True, "Abidjan", "Côte d’Ivoire",
     M.CABINET, "Français, dioula", ""),
    ("Madame", "Estelle", "Diop", "Naturopathie", "+221 77 000 00 15", True, "Dakar", "Sénégal",
     M.DISTANCE, "Français, wolof", "Conseils en alimentation, plantes et rythmes de vie pour retrouver de l’énergie."),
    ("Monsieur", "Gérard", "Ouédraogo", "Médecine traditionnelle", "+226 70 00 00 16", True, "Ouagadougou", "Burkina Faso",
     M.CABINET, "Français, mooré", ""),
    ("Docteure", "Sylvie", "Traoré", "Pédiatrie", "+223 70 00 00 17", True, "Bamako", "Mali",
     M.CABINET, "Français, bambara", ""),
    ("Madame", "Bernadette", "Issoufou", "Sage-femme", "+227 90 00 00 18", False, "Niamey", "Niger",
     M.LES_DEUX, "Français, haoussa", "Suivi de grossesse, préparation à la naissance et accompagnement post-natal."),
    ("Monsieur", "Wilfried", "Tchibozo", "Ostéopathie", "+33 6 00 00 00 19", True, "Montpellier", "France",
     M.CABINET, "Français, anglais", ""),
    ("Docteur", "Patrice", "Gbaguidi", "Acupuncture", "+1 514 000 0020", True, "Montréal", "Canada",
     M.LES_DEUX, "Français, anglais", "Médecine traditionnelle chinoise : acupuncture, gestion du stress et du sommeil."),
    ("Madame", "Aïssatou", "Mendes", "Soins infirmiers", "+245 95 000 0021", True, "Bissau", "Guinée-Bissau",
     M.CABINET, "Portugais, français", ""),
    ("Docteure", "Nadège", "Mensah", "Psychiatrie", "+1 202 000 0022", True, "Washington", "États-Unis",
     M.DISTANCE, "Anglais, français", ""),
]


class Command(BaseCommand):
    help = "Charge les praticiens fictifs de démonstration (idempotent)."

    def handle(self, *args, **options):
        crees = 0
        for titre, prenom, nom, spec, tel, tel_pub, ville, pays, mode, langues, pres in DEMO:
            _, cree = Praticien.objects.get_or_create(
                nom=nom, prenom=prenom, pays=Pays.objects.get(nom=pays),
                defaults={"titre": titre, "specialite": spec, "telephone": tel,
                          "telephone_public": tel_pub, "commune": ville, "mode_consultation": mode,
                          "langues": langues, "presentation": pres, "statut": Statut.VALIDE},
            )
            crees += cree
        if options["verbosity"]:
            self.stdout.write(self.style.SUCCESS(f"{crees} praticien(s) de démonstration ajouté(s)."))
