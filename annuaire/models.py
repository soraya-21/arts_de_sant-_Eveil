from django.db import models

from .texte import sans_accents


class Statut(models.TextChoices):
    EN_ATTENTE = "en_attente", "En attente de validation"
    VALIDE = "valide", "Validé"
    REFUSE = "refuse", "Refusé"
    RETIRE = "retire", "Retiré du répertoire"


class ModeConsultation(models.TextChoices):
    CABINET = "En cabinet"
    DISTANCE = "À distance"
    LES_DEUX = "En cabinet et à distance"


class Civilite(models.TextChoices):
    MADAME = "Madame"
    MONSIEUR = "Monsieur"


class Pays(models.Model):
    nom = models.CharField(max_length=80, unique=True)
    groupe = models.CharField("continent", max_length=80)
    ordre = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["ordre", "nom"]
        verbose_name = "pays"
        verbose_name_plural = "pays"

    def __str__(self):
        return self.nom


class CentreInteret(models.Model):
    nom = models.CharField(max_length=80, unique=True)
    ordre = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["ordre", "nom"]
        verbose_name = "centre d'intérêt"
        verbose_name_plural = "centres d'intérêt"

    def __str__(self):
        return self.nom


class PraticienQuerySet(models.QuerySet):
    def publies(self):
        return self.filter(statut=Statut.VALIDE)


class Praticien(models.Model):
    specialite = models.CharField("catégorie", max_length=160,
                                  help_text="Profession, technique ou méthode.")
    titre = models.CharField(max_length=60)
    nom = models.CharField(max_length=100)
    prenom = models.CharField("prénom", max_length=100)
    telephone = models.CharField("contact téléphonique", max_length=40)
    telephone_public = models.BooleanField("téléphone publié", default=False)
    pays = models.ForeignKey(Pays, on_delete=models.PROTECT, related_name="praticiens",
                             verbose_name="pays d'exercice")
    commune = models.CharField("ville", max_length=120)
    photo = models.ImageField("photo de profil", upload_to="portraits/", blank=True)
    presentation = models.TextField("présentation", max_length=300, blank=True)
    mode_consultation = models.CharField("mode de consultation", max_length=30, blank=True,
                                         choices=ModeConsultation.choices)
    langues = models.CharField("langues de consultation", max_length=160, blank=True)
    # Sert aussi à prévenir le praticien de la décision, publié ou non.
    email = models.EmailField("adresse e-mail", blank=True)
    email_public = models.BooleanField("e-mail publié", default=False)

    statut = models.CharField(
        max_length=12, choices=Statut.choices, default=Statut.EN_ATTENTE,
        help_text="Seuls les praticiens validés apparaissent dans le répertoire.",
    )
    decide_le = models.DateTimeField("décision le", null=True, blank=True)
    motif_refus = models.TextField("motif du refus", blank=True)
    cree_le = models.DateTimeField("inscrit le", auto_now_add=True)
    # Versions sans accents ni majuscules, pour la recherche.
    specialite_norm = models.CharField(max_length=160, editable=False, default="")
    commune_norm = models.CharField(max_length=120, editable=False, default="")

    objects = PraticienQuerySet.as_manager()

    class Meta:
        ordering = ["nom", "prenom"]
        verbose_name = "praticien"
        verbose_name_plural = "praticiens"

    def __str__(self):
        return self.nom_complet

    @property
    def nom_complet(self):
        """« Docteure Awa KONÉ », comme sur la fiche."""
        return " ".join(x for x in [self.titre, self.prenom, self.nom.upper()] if x)

    @property
    def telephone_lien(self):
        return "".join(c for c in self.telephone if c.isdigit() or c == "+")

    def save(self, *args, **kwargs):
        self.specialite_norm = sans_accents(self.specialite)
        self.commune_norm = sans_accents(self.commune)
        if not self.email:
            self.email_public = False
        super().save(*args, **kwargs)


class Utilisateur(models.Model):
    """Inscriptions de l'ancienne page « Inscription utilisateurs » (conservées dans l'admin)."""
    civilite = models.CharField("civilité", max_length=10, choices=Civilite.choices)
    nom = models.CharField(max_length=80)
    prenom = models.CharField("prénom", max_length=80)
    telephone = models.CharField("contact téléphonique", max_length=30)
    email = models.EmailField("e-mail", blank=True)
    pays = models.ForeignKey(Pays, on_delete=models.PROTECT, related_name="utilisateurs")
    commune = models.CharField("ville ou commune", max_length=80)
    interets = models.ManyToManyField(
        CentreInteret, blank=True, related_name="utilisateurs", verbose_name="centres d'intérêt"
    )
    cree_le = models.DateTimeField("inscrit le", auto_now_add=True)

    class Meta:
        ordering = ["-cree_le"]
        verbose_name = "utilisateur"
        verbose_name_plural = "utilisateurs"

    def __str__(self):
        return f"{self.civilite} {self.nom.upper()} {self.prenom}"
