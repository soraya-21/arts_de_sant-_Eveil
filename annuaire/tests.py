import shutil
import tempfile
from io import BytesIO
from unittest import mock

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from . import moderation as mod
from .models import Pays, Praticien, Statut
from .texte import capitaliser, sans_accents

MEDIA_TEST = tempfile.mkdtemp()


def image(format="PNG", taille=(800, 400), couleur="teal"):
    sortie = BytesIO()
    Image.new("RGBA" if format == "PNG" else "RGB", taille, couleur).save(sortie, format)
    types = {"PNG": "image/png", "JPEG": "image/jpeg", "GIF": "image/gif", "WEBP": "image/webp"}
    return SimpleUploadedFile(f"portrait.{format.lower()}", sortie.getvalue(), content_type=types[format])


class TexteTests(TestCase):
    def test_capitaliser(self):
        self.assertEqual(capitaliser("  jean-marc   dupont "), "Jean-Marc Dupont")

    def test_sans_accents(self):
        self.assertEqual(sans_accents("Côte d’Ivoire"), "cote d’ivoire")


class DonneesReferenceTests(TestCase):
    def test_pays_du_monde_par_continent(self):
        self.assertEqual(Pays.objects.count(), 250)
        self.assertEqual(Pays.objects.get(nom="Côte d’Ivoire").groupe, "Afrique")
        self.assertEqual(Pays.objects.get(nom="Canada").groupe, "Amérique du Nord, Amérique centrale et Caraïbes")
        self.assertEqual(Pays.objects.first().nom, "Afrique du Sud")


class PagesTests(TestCase):
    def test_accueil(self):
        r = self.client.get(reverse("accueil"))
        self.assertContains(r, "Bienvenue dans l’annuaire des thérapeutes")
        self.assertContains(r, "Découvrir l’annuaire")
        self.assertContains(r, 'id="support-dialog"')

    def test_icone_d_onglet(self):
        self.assertContains(self.client.get(reverse("accueil")), 'rel="icon" href="/static/annuaire/favicon.ico"')
        self.assertRedirects(self.client.get("/favicon.ico"), "/static/annuaire/favicon.ico",
                             status_code=301, fetch_redirect_response=False)

    def test_anciennes_adresses_redirigees(self):
        self.assertRedirects(self.client.get("/praticiens/?pays=3"), "/repertoire/?pays=3",
                             status_code=301, fetch_redirect_response=False)
        self.assertRedirects(self.client.get("/inscription-praticiens/"), "/inscription/",
                             status_code=301, fetch_redirect_response=False)


class RepertoireTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("charger_demo", verbosity=0)
        cls.url = reverse("repertoire")

    def test_liste_et_fiche(self):
        r = self.client.get(self.url)
        self.assertContains(r, "12 praticiens")
        self.assertContains(r, "Docteure Mireille ADJOVI")
        self.assertContains(r, "Cotonou, Bénin")
        self.assertContains(r, 'href="tel:+2290100000011"')

    def test_telephone_non_publie(self):
        r = self.client.get(self.url, {"specialite": "psychologie"})
        self.assertContains(r, "1 praticien")
        self.assertContains(r, "Non renseigné")
        self.assertNotContains(r, "90 00 00 13")

    def test_recherche_specialite_sans_accents(self):
        r = self.client.get(self.url, {"specialite": "medecine"})
        self.assertContains(r, "2 praticiens")

    def test_filtre_pays_et_ville(self):
        benin = Pays.objects.get(nom="Bénin")
        self.assertContains(self.client.get(self.url, {"pays": benin.pk}), "2 praticiens")
        self.assertContains(self.client.get(self.url, {"pays": benin.pk, "commune": "abomey"}), "1 praticien")
        self.assertContains(self.client.get(self.url, {"commune": "montreal"}), "Patrice GBAGUIDI")

    def test_aucun_resultat(self):
        r = self.client.get(self.url, {"specialite": "zzz"})
        self.assertContains(r, "Aucun praticien ne correspond à votre recherche.")

    def test_pagination_garde_les_filtres(self):
        france = Pays.objects.get(nom="France")
        for i in range(12):
            Praticien.objects.create(titre="Madame", nom=f"Zed{i:02}", prenom="Test", specialite="Yoga",
                                     telephone="+33 6 00 00 00 00", pays=france, commune="Lyon",
                                     statut=Statut.VALIDE)
        r = self.client.get(self.url, {"specialite": "yoga"})
        self.assertContains(r, "12 praticiens")
        self.assertContains(r, "Page 1")
        self.assertContains(r, "?specialite=yoga&amp;page=2")
        r = self.client.get(self.url, {"specialite": "yoga", "page": 2})
        self.assertContains(r, "ZED11")
        self.assertNotContains(r, "ZED00")


@override_settings(MEDIA_ROOT=MEDIA_TEST)
class InscriptionTests(TestCase):
    url = reverse("inscription")

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_TEST, ignore_errors=True)

    def donnees(self, **extra):
        d = {"specialite": "réflexologie plantaire", "titre": "docteure", "nom": "  da silva",
             "prenom": "anne-marie", "telephone": "+225 07 12 34 56 78",
             "pays": Pays.objects.get(nom="Côte d’Ivoire").pk, "commune": "grand-bassam",
             "presentation": "  Une approche douce. ", "mode_consultation": "À distance",
             "langues": "Français", "email": "", "telephone_public": "Non"}
        d.update(extra)
        return d

    def test_inscription_en_attente(self):
        r = self.client.post(self.url, self.donnees(), follow=True)
        self.assertContains(r, "Votre inscription est en cours de validation.")
        self.assertContains(r, "Votre numéro de téléphone restera privé.")
        p = Praticien.objects.get()
        self.assertEqual(
            (p.titre, p.nom, p.prenom, p.specialite, p.commune, p.presentation),
            ("Docteure", "Da Silva", "Anne-Marie", "Réflexologie plantaire", "Grand-Bassam", "Une approche douce."),
        )
        self.assertEqual(p.statut, Statut.EN_ATTENTE)
        self.assertFalse(p.telephone_public)
        self.assertNotContains(self.client.get(reverse("repertoire")), "DA SILVA")
        # Le message de confirmation ne s'affiche qu'une fois.
        self.assertContains(self.client.get(self.url), "Soumettre mon inscription")

    def test_choix_publication_telephone_obligatoire(self):
        d = self.donnees()
        del d["telephone_public"]
        r = self.client.post(self.url, d)
        self.assertContains(r, "Indiquez si votre numéro peut être publié.")
        self.assertFalse(Praticien.objects.exists())

    def test_email_demande_un_choix_de_publication(self):
        r = self.client.post(self.url, self.donnees(email="anne@example.org"))
        self.assertContains(r, "Indiquez si votre adresse e-mail peut être publiée.")
        self.client.post(self.url, self.donnees(email="anne@example.org", email_public="Oui"))
        self.assertTrue(Praticien.objects.get().email_public)

    def test_sans_email_jamais_publie(self):
        self.client.post(self.url, self.donnees(email_public="Oui"))
        self.assertFalse(Praticien.objects.get().email_public)

    def test_telephone_invalide(self):
        for tel in ["+225 12", "+225 0712345678901234", "appelez-moi"]:
            r = self.client.post(self.url, self.donnees(telephone=tel))
            self.assertContains(r, "Vérifiez votre numéro de téléphone et son indicatif.")

    def test_presentation_limitee_a_300(self):
        r = self.client.post(self.url, self.donnees(presentation="x" * 301))
        self.assertContains(r, "300 caractères")
        self.assertFalse(Praticien.objects.exists())

    def test_photo_recadree_en_carre(self):
        self.client.post(self.url, self.donnees(photo=image("PNG", (800, 400))))
        p = Praticien.objects.get()
        with Image.open(p.photo.path) as im:
            self.assertEqual((im.format, im.size), ("JPEG", (512, 512)))

    def test_photo_format_refuse(self):
        r = self.client.post(self.url, self.donnees(photo=image("GIF")))
        self.assertContains(r, "Choisissez une image JPEG, PNG ou WebP.")
        self.assertContains(r, "sélectionnez à nouveau votre photo")
        self.assertFalse(Praticien.objects.exists())

    def test_photo_illisible(self):
        faux = SimpleUploadedFile("photo.jpg", b"pas une image", content_type="image/jpeg")
        r = self.client.post(self.url, self.donnees(photo=faux))
        self.assertContains(r, "Cette image ne peut pas être lue.")

    def test_photo_trop_lourde(self):
        with mock.patch("annuaire.forms.PHOTO_TAILLE_MAX", 10):
            r = self.client.post(self.url, self.donnees(photo=image("JPEG")))
        self.assertContains(r, "moins de 10 Mo")


@override_settings(ANNUAIRE_COADMINS=["equipe@example.org"], MEDIA_ROOT=MEDIA_TEST)
class ModerationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        get_user_model().objects.create_user("coadmin", "coadmin@example.org", "x", is_staff=True)
        get_user_model().objects.create_user("sans-mail", "", "x", is_staff=True)
        get_user_model().objects.create_user("membre", "membre@example.org", "x")  # pas staff

    def inscrire(self, nom="Lawson", prenom="Afi", email="afi@example.org"):
        self.client.post(reverse("inscription"), {
            "specialite": "Réflexologie", "titre": "Madame", "nom": nom, "prenom": prenom,
            "telephone": "+228 90 12 34 56", "pays": Pays.objects.get(nom="Togo").pk,
            "commune": "Kara", "email": email, "email_public": "Non", "telephone_public": "Oui",
        })
        return Praticien.objects.get(nom=nom)

    def lien(self, p):
        return reverse("moderation", args=[mod.jeton(p)])

    def test_coadmins_prevenus_a_l_inscription(self):
        p = self.inscrire()
        self.assertEqual(len(mail.outbox), 1)
        m = mail.outbox[0]
        self.assertEqual(sorted(m.to), ["coadmin@example.org", "equipe@example.org"])
        self.assertIn("Madame Afi LAWSON", m.subject)
        self.assertIn("http://testserver" + self.lien(p), m.body)
        self.assertIn("Kara, Togo", m.body)
        self.assertIn("publication autorisée", m.body)

    def test_page_de_validation_montre_la_fiche_sans_decider(self):
        p = self.inscrire()
        r = self.client.get(self.lien(p) + "?decision=valider")
        self.assertContains(r, "Accepter et publier")
        self.assertContains(r, 'class="profile-card"')
        self.assertContains(r, "afi@example.org")
        p.refresh_from_db()
        self.assertEqual(p.statut, Statut.EN_ATTENTE)

    def test_accepter(self):
        p = self.inscrire()
        mail.outbox.clear()
        r = self.client.post(self.lien(p), {"decision": "valider"}, follow=True)
        self.assertContains(r, "validé·e et publié·e")
        p.refresh_from_db()
        self.assertEqual(p.statut, Statut.VALIDE)
        self.assertIsNotNone(p.decide_le)
        self.assertEqual(mail.outbox[0].to, ["afi@example.org"])
        self.assertIn("validée", mail.outbox[0].subject)
        self.assertIn("http://testserver/repertoire/", mail.outbox[0].body)
        self.assertContains(self.client.get(reverse("repertoire")), "LAWSON")

    def test_refuser_avec_motif(self):
        p = self.inscrire()
        mail.outbox.clear()
        self.client.post(self.lien(p), {"decision": "refuser", "motif": "Merci d’indiquer votre diplôme."})
        p.refresh_from_db()
        self.assertEqual(p.statut, Statut.REFUSE)
        self.assertEqual(mail.outbox[0].to, ["afi@example.org"])
        self.assertIn("Motif : Merci d’indiquer votre diplôme.", mail.outbox[0].body)
        self.assertNotContains(self.client.get(reverse("repertoire")), "LAWSON")

    def test_sans_email_pas_de_notification_au_praticien(self):
        p = self.inscrire(email="")
        mail.outbox.clear()
        self.assertContains(self.client.get(self.lien(p)), "ne sera pas prévenu automatiquement")
        self.client.post(self.lien(p), {"decision": "valider"})
        self.assertEqual(mail.outbox, [])

    def test_decision_unique(self):
        p = self.inscrire()
        self.client.post(self.lien(p), {"decision": "valider"})
        mail.outbox.clear()
        r = self.client.post(self.lien(p), {"decision": "refuser"}, follow=True)
        self.assertContains(r, "déjà été traitée")
        p.refresh_from_db()
        self.assertEqual(p.statut, Statut.VALIDE)
        self.assertEqual(mail.outbox, [])

    def test_lien_falsifie(self):
        self.assertEqual(self.client.get(reverse("moderation", args=["faux"])).status_code, 404)

    def test_lien_expire(self):
        p = self.inscrire()
        with mock.patch.object(mod, "DUREE_LIEN", -1):
            r = self.client.get(self.lien(p))
        self.assertContains(r, "Ce lien a expiré", status_code=410)

    def test_panne_d_email_n_empeche_pas_l_inscription(self):
        with mock.patch("annuaire.moderation.send_mail", side_effect=OSError("SMTP indisponible")):
            with self.assertLogs("annuaire.moderation", "ERROR"):
                p = self.inscrire()
        self.assertEqual(p.statut, Statut.EN_ATTENTE)

    def test_actions_admin(self):
        self.client.force_login(get_user_model().objects.create_superuser("admin", "a@example.org", "x"))
        p = self.inscrire()
        autre = self.inscrire(nom="Mensah", prenom="Kofi", email="kofi@example.org")
        mail.outbox.clear()
        url = reverse("admin:annuaire_praticien_changelist")
        self.client.post(url, {"action": "valider", "_selected_action": [p.pk]})
        self.client.post(url, {"action": "refuser", "_selected_action": [autre.pk]})
        p.refresh_from_db()
        autre.refresh_from_db()
        self.assertEqual((p.statut, autre.statut), (Statut.VALIDE, Statut.REFUSE))
        self.assertEqual([m.to for m in mail.outbox], [["afi@example.org"], ["kofi@example.org"]])

        self.client.post(url, {"action": "retirer", "_selected_action": [p.pk]})
        p.refresh_from_db()
        self.assertEqual(p.statut, Statut.RETIRE)
        self.assertEqual(len(mail.outbox), 2)  # retrait : pas d'e-mail

    def test_pages_admin_s_affichent(self):
        self.client.force_login(get_user_model().objects.create_superuser("admin", "a@example.org", "x"))
        p = self.inscrire()
        self.assertContains(self.client.get(reverse("admin:annuaire_praticien_change", args=[p.pk])),
                            "Ouvrir la page de validation")
