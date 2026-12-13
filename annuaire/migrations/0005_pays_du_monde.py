"""Tous les pays et territoires, regroupés par continent (liste de l'interface Wix)."""
import unicodedata

from django.db import migrations

CONTINENTS = [
    ('Afrique', [
        'Afrique du Sud', 'Algérie', 'Angola', 'Bénin', 'Botswana', 'Burkina Faso',
        'Burundi', 'Cameroun', 'Cap-Vert', 'Comores', 'Congo-Brazzaville', 'Congo-Kinshasa',
        'Côte d’Ivoire', 'Djibouti', 'Égypte', 'Érythrée', 'Eswatini', 'Éthiopie',
        'Gabon', 'Gambie', 'Ghana', 'Guinée', 'Guinée équatoriale', 'Guinée-Bissau',
        'Kenya', 'La Réunion', 'Lesotho', 'Liberia', 'Libye', 'Madagascar',
        'Malawi', 'Mali', 'Maroc', 'Maurice', 'Mauritanie', 'Mayotte',
        'Mozambique', 'Namibie', 'Niger', 'Nigeria', 'Ouganda', 'République centrafricaine',
        'Rwanda', 'Sahara occidental', 'Sainte-Hélène', 'Sao Tomé-et-Principe', 'Sénégal', 'Seychelles',
        'Sierra Leone', 'Somalie', 'Soudan', 'Soudan du Sud', 'Tanzanie', 'Tchad',
        'Terres australes françaises', 'Territoire britannique de l’océan Indien', 'Togo', 'Tunisie', 'Zambie', 'Zimbabwe',
    ]),
    ('Amérique du Nord, Amérique centrale et Caraïbes', [
        'Anguilla', 'Antigua-et-Barbuda', 'Aruba', 'Bahamas', 'Barbade', 'Belize',
        'Bermudes', 'Canada', 'Costa Rica', 'Cuba', 'Curaçao', 'Dominique',
        'États-Unis', 'Grenade', 'Groenland', 'Guadeloupe', 'Guatemala', 'Haïti',
        'Honduras', 'Îles Caïmans', 'Îles Turques-et-Caïques', 'Îles Vierges britanniques', 'Îles Vierges des États-Unis', 'Jamaïque',
        'Martinique', 'Mexique', 'Montserrat', 'Nicaragua', 'Panama', 'Pays-Bas caribéens',
        'Porto Rico', 'République dominicaine', 'Saint-Barthélemy', 'Saint-Christophe-et-Niévès', 'Saint-Martin', 'Saint-Martin (partie néerlandaise)',
        'Saint-Pierre-et-Miquelon', 'Saint-Vincent-et-les Grenadines', 'Sainte-Lucie', 'Salvador', 'Trinité-et-Tobago',
    ]),
    ('Amérique du Sud', [
        'Argentine', 'Bolivie', 'Brésil', 'Chili', 'Colombie', 'Équateur',
        'Géorgie du Sud-et-les Îles Sandwich du Sud', 'Guyana', 'Guyane française', 'Île Bouvet', 'Îles Malouines', 'Paraguay',
        'Pérou', 'Suriname', 'Uruguay', 'Venezuela',
    ]),
    ('Asie', [
        'Afghanistan', 'Arabie saoudite', 'Arménie', 'Azerbaïdjan', 'Bahreïn', 'Bangladesh',
        'Bhoutan', 'Brunei', 'Cambodge', 'Chine', 'Chypre', 'Corée du Nord',
        'Corée du Sud', 'Émirats arabes unis', 'Géorgie', 'Inde', 'Indonésie', 'Irak',
        'Iran', 'Israël', 'Japon', 'Jordanie', 'Kazakhstan', 'Kirghizstan',
        'Koweït', 'Laos', 'Liban', 'Malaisie', 'Maldives', 'Mongolie',
        'Myanmar (Birmanie)', 'Népal', 'Oman', 'Ouzbékistan', 'Pakistan', 'Philippines',
        'Qatar', 'R.A.S. chinoise de Hong Kong', 'R.A.S. chinoise de Macao', 'Singapour', 'Sri Lanka', 'Syrie',
        'Tadjikistan', 'Taïwan', 'Territoires palestiniens', 'Thaïlande', 'Timor oriental', 'Turkménistan',
        'Turquie', 'Viêt Nam', 'Yémen',
    ]),
    ('Europe', [
        'Albanie', 'Allemagne', 'Andorre', 'Autriche', 'Belgique', 'Biélorussie',
        'Bosnie-Herzégovine', 'Bulgarie', 'Croatie', 'Danemark', 'Espagne', 'Estonie',
        'État de la Cité du Vatican', 'Finlande', 'France', 'Gibraltar', 'Grèce', 'Guernesey',
        'Hongrie', 'Île de Man', 'Îles Åland', 'Îles Féroé', 'Irlande', 'Islande',
        'Italie', 'Jersey', 'Kosovo', 'Lettonie', 'Liechtenstein', 'Lituanie',
        'Luxembourg', 'Macédoine du Nord', 'Malte', 'Moldavie', 'Monaco', 'Monténégro',
        'Norvège', 'Pays-Bas', 'Pologne', 'Portugal', 'Roumanie', 'Royaume-Uni',
        'Russie', 'Saint-Marin', 'Serbie', 'Slovaquie', 'Slovénie', 'Suède',
        'Suisse', 'Svalbard et Jan Mayen', 'Tchéquie', 'Ukraine',
    ]),
    ('Océanie', [
        'Australie', 'Fidji', 'Guam', 'Île Christmas', 'Île Norfolk', 'Îles Cocos',
        'Îles Cook', 'Îles Heard-et-MacDonald', 'Îles Mariannes du Nord', 'Îles Marshall', 'Îles mineures éloignées des États-Unis', 'Îles Pitcairn',
        'Îles Salomon', 'Kiribati', 'Micronésie', 'Nauru', 'Niue', 'Nouvelle-Calédonie',
        'Nouvelle-Zélande', 'Palaos', 'Papouasie-Nouvelle-Guinée', 'Polynésie française', 'Samoa', 'Samoa américaines',
        'Tokelau', 'Tonga', 'Tuvalu', 'Vanuatu', 'Wallis-et-Futuna',
    ]),
    ('Antarctique', [
        'Antarctique',
    ]),
]

RENOMMES = {"Côte d'Ivoire": "Côte d’Ivoire"}


def sans_accents(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c)).lower()


def charger(apps, schema_editor):
    Pays = apps.get_model("annuaire", "Pays")
    Praticien = apps.get_model("annuaire", "Praticien")
    for ancien, nouveau in RENOMMES.items():
        Pays.objects.filter(nom=ancien).update(nom=nouveau)
    ordre = 0
    for continent, noms in CONTINENTS:
        for nom in noms:
            Pays.objects.update_or_create(nom=nom, defaults={"groupe": continent, "ordre": ordre})
            ordre += 1
    # Les fiches existantes affichaient déjà leur téléphone : on garde ce choix.
    for p in Praticien.objects.all():
        p.telephone_public = True
        p.specialite_norm = sans_accents(p.specialite)
        p.commune_norm = sans_accents(p.commune)
        p.save(update_fields=["telephone_public", "specialite_norm", "commune_norm"])


class Migration(migrations.Migration):
    dependencies = [("annuaire", "0004_interface_wix")]
    operations = [migrations.RunPython(charger, migrations.RunPython.noop)]
