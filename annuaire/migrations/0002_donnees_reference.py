"""Pays (UEMOA, France, Canada, États-Unis), leurs principales villes, centres d'intérêt."""
from django.db import migrations

UEMOA = "Afrique de l'Ouest – UEMOA"
NORD = "Europe et Amérique du Nord"

PAYS = [
    (UEMOA, "Bénin", "+229", ["Cotonou", "Porto-Novo", "Abomey-Calavi", "Parakou", "Bohicon", "Abomey", "Ouidah", "Sèmè-Kpodji", "Djougou", "Natitingou", "Lokossa", "Kandi", "Malanville", "Allada", "Savalou", "Dassa-Zoumè"]),
    (UEMOA, "Burkina Faso", "+226", ["Ouagadougou", "Bobo-Dioulasso", "Koudougou", "Ouahigouya", "Banfora", "Kaya", "Tenkodogo", "Fada N'Gourma", "Dédougou", "Dori", "Ziniaré", "Gaoua"]),
    (UEMOA, "Côte d'Ivoire", "+225", ["Abidjan", "Yamoussoukro", "Bouaké", "Daloa", "San-Pédro", "Korhogo", "Man", "Gagnoa", "Divo", "Abengourou", "Grand-Bassam", "Bingerville", "Soubré", "Odienné"]),
    (UEMOA, "Guinée-Bissau", "+245", ["Bissau", "Bafatá", "Gabú", "Cacheu", "Bissorã", "Bolama", "Buba", "Canchungo", "Farim", "Mansôa", "Catió", "Quinhámel"]),
    (UEMOA, "Mali", "+223", ["Bamako", "Sikasso", "Ségou", "Mopti", "Kayes", "Koutiala", "Kati", "Koulikoro", "San", "Gao", "Tombouctou", "Kidal"]),
    (UEMOA, "Niger", "+227", ["Niamey", "Zinder", "Maradi", "Agadez", "Tahoua", "Dosso", "Tillabéri", "Diffa", "Arlit", "Birni-N'Konni"]),
    (UEMOA, "Sénégal", "+221", ["Dakar", "Pikine", "Guédiawaye", "Rufisque", "Thiès", "Touba", "Mbour", "Saint-Louis", "Kaolack", "Ziguinchor", "Diourbel", "Louga", "Tambacounda", "Kolda", "Fatick"]),
    (UEMOA, "Togo", "+228", ["Lomé", "Sokodé", "Kara", "Atakpamé", "Kpalimé", "Tsévié", "Aného", "Dapaong", "Bassar", "Mango", "Notsé", "Tabligbo", "Badou"]),
    (NORD, "France", "+33", ["Paris", "Marseille", "Lyon", "Toulouse", "Nice", "Nantes", "Montpellier", "Strasbourg", "Bordeaux", "Lille", "Rennes", "Reims", "Toulon", "Saint-Étienne", "Le Havre", "Grenoble", "Dijon", "Angers", "Nîmes", "Clermont-Ferrand"]),
    (NORD, "Canada", "+1", ["Montréal", "Québec", "Laval", "Gatineau", "Longueuil", "Sherbrooke", "Ottawa", "Toronto", "Vancouver", "Calgary", "Edmonton", "Winnipeg", "Halifax", "Moncton"]),
    (NORD, "États-Unis", "+1", ["New York", "Washington", "Atlanta", "Houston", "Chicago", "Los Angeles", "Boston", "Philadelphie", "Miami", "Dallas", "Baltimore", "Minneapolis", "Columbus", "Silver Spring"]),
]

INTERETS = [
    "Médecine générale", "Médecines traditionnelles", "Psychologie et bien-être mental",
    "Nutrition", "Massages et kinésithérapie", "Méditation et éveil",
    "Santé de la femme et de l'enfant", "Acupuncture", "Ostéopathie",
]


def charger(apps, schema_editor):
    Pays = apps.get_model("annuaire", "Pays")
    Ville = apps.get_model("annuaire", "Ville")
    CentreInteret = apps.get_model("annuaire", "CentreInteret")
    for ordre, (groupe, nom, indicatif, villes) in enumerate(PAYS):
        pays, _ = Pays.objects.update_or_create(
            nom=nom, defaults={"groupe": groupe, "indicatif": indicatif, "ordre": ordre}
        )
        for v in villes:
            Ville.objects.get_or_create(pays=pays, nom=v)
    for ordre, nom in enumerate(INTERETS):
        CentreInteret.objects.update_or_create(nom=nom, defaults={"ordre": ordre})


class Migration(migrations.Migration):
    dependencies = [("annuaire", "0001_initial")]
    operations = [migrations.RunPython(charger, migrations.RunPython.noop)]
