from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .forms import AUTRE
from .models import CentreInteret, Pays, Praticien, Utilisateur
from .texte import capitaliser, sans_accents


class TexteTests(TestCase):
    def test_capitaliser(self):
        self.assertEqual(capitaliser("  jean-marc   dupont "), "Jean-Marc Dupont")

    def test_sans_accents(self):
        self.assertEqual(sans_accents("Côte d'Ivoire"), "cote d'ivoire")


class DonneesReferenceTests(TestCase):
    def test_pays_et_villes_charges(self):
        self.assertEqual(Pays.objects.count(), 11)
        self.assertEqual(Pays.objects.get(nom="Bénin").indicatif, "+229")
        self.assertTrue(Pays.objects.get(nom="Togo").villes.filter(nom="Lomé").exists())
        self.assertEqual(CentreInteret.objects.count(), 9)


class RepertoireTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("charger_demo", verbosity=0)
        cls.url = reverse("praticiens")

    def test_liste_complete(self):
        r = self.client.get(self.url)
        self.assertContains(r, "12 praticiens inscrits")
        self.assertContains(r, "ADJOVI")

    def test_recherche_sans_accents(self):
        r = self.client.get(self.url, {"q": "agbeko"})
        self.assertContains(r, "1 sur 12 praticiens")
        self.assertContains(r, "AGBÉKO")

    def test_recherche_plusieurs_mots(self):
        r = self.client.get(self.url, {"q": "docteur benin"})
        self.assertContains(r, "1 sur 12 praticiens")

    def test_filtre_pays_et_ville(self):
        benin = Pays.objects.get(nom="Bénin")
        r = self.client.get(self.url, {"pays": benin.pk, "ville": "Cotonou"})
        self.assertContains(r, "1 sur 12 praticiens")
        self.assertContains(r, "Toutes les villes (Bénin)")

    def test_ville_ignoree_sans_pays(self):
        r = self.client.get(self.url, {"ville": "Cotonou"})
        self.assertContains(r, "12 praticiens inscrits")

    def test_partiel_pour_le_filtrage_en_direct(self):
        r = self.client.get(self.url, {"titre": "Professeur"}, headers={"X-Requested-With": "fetch"})
        self.assertNotContains(r, "<header>")
        self.assertContains(r, "KONÉ")

    def test_aucun_resultat(self):
        r = self.client.get(self.url, {"q": "zzz"})
        self.assertContains(r, "Aucun praticien ne correspond")


class InscriptionPraticienTests(TestCase):
    url = reverse("inscription_praticien")

    def donnees(self, **extra):
        d = {"pays": Pays.objects.get(nom="Togo").pk, "ville": "Kara", "titre": "Docteur",
             "nom": "  da silva", "prenom": "anne-marie", "specialite": "réflexologie",
             "telephone": "+228 90 12 34 56", "consentement": "on"}
        d.update(extra)
        return d

    def test_inscription_en_attente_de_validation(self):
        r = self.client.post(self.url, self.donnees(), follow=True)
        self.assertContains(r, "votre inscription est enregistrée")
        p = Praticien.objects.get()
        self.assertEqual((p.nom, p.prenom, p.specialite, p.commune), ("Da Silva", "Anne-Marie", "Réflexologie", "Kara"))
        self.assertFalse(p.publie)
        self.assertNotContains(self.client.get(reverse("praticiens")), "DA SILVA")

        p.publie = True
        p.save()
        self.assertContains(self.client.get(reverse("praticiens")), "DA SILVA")

    def test_autre_ville(self):
        self.client.post(self.url, self.donnees(ville=AUTRE, ville_autre="petit  village"))
        self.assertEqual(Praticien.objects.get().commune, "Petit Village")

    def test_autre_ville_obligatoire(self):
        r = self.client.post(self.url, self.donnees(ville=AUTRE))
        self.assertContains(r, "Précisez la ville ou la commune.")
        self.assertFalse(Praticien.objects.exists())

    def test_ville_d_un_autre_pays_refusee(self):
        r = self.client.post(self.url, self.donnees(ville="Dakar"))
        self.assertContains(r, "Choisissez une ville de ce pays.")

    def test_telephone_trop_court(self):
        r = self.client.post(self.url, self.donnees(telephone="+228 12"))
        self.assertContains(r, "numéro de téléphone complet")

    def test_consentement_obligatoire(self):
        d = self.donnees()
        del d["consentement"]
        r = self.client.post(self.url, d)
        self.assertContains(r, "Merci de cocher la case de consentement.")
        self.assertFalse(Praticien.objects.exists())


class InscriptionUtilisateurTests(TestCase):
    url = reverse("inscription_utilisateur")

    def test_inscription_avec_interets(self):
        interets = list(CentreInteret.objects.values_list("pk", flat=True)[:2])
        r = self.client.post(self.url, {
            "pays": Pays.objects.get(nom="France").pk, "ville": "Lyon", "civilite": "Madame",
            "nom": "martin", "prenom": "léa", "telephone": "+33 6 12 34 56 78",
            "email": "", "interets": interets, "consentement": "on",
        }, follow=True)
        self.assertContains(r, "Bienvenue Madame Martin")
        u = Utilisateur.objects.get()
        self.assertEqual(u.interets.count(), 2)
        self.assertEqual(u.commune, "Lyon")

    def test_email_invalide(self):
        r = self.client.post(self.url, {
            "pays": Pays.objects.get(nom="France").pk, "ville": "Lyon", "civilite": "Madame",
            "nom": "Martin", "prenom": "Léa", "telephone": "+33 6 12 34 56 78",
            "email": "pas-un-mail", "consentement": "on",
        })
        self.assertContains(r, "L&#x27;adresse e-mail semble incorrecte.")


class PagesTests(TestCase):
    def test_accueil(self):
        call_command("charger_demo", verbosity=0)
        r = self.client.get(reverse("accueil"))
        self.assertContains(r, "Plateforme des thérapeutes")
        self.assertContains(r, 'aria-current="page"')
        self.assertContains(r, "<b>12</b>")
        self.assertContains(r, "<b>11</b>")
