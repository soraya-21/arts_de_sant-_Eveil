from django.db import models
from django.utils import timezone

from .texte import sans_accents


class Titre(models.TextChoices):
    DOCTEUR = "Docteur"
    PROFESSEUR = "Professeur"
    MADAME = "Madame"
    MONSIEUR = "Monsieur"


class Civilite(models.TextChoices):
    MADAME = "Madame"
    MONSIEUR = "Monsieur"


class Pays(models.Model):
    nom = models.CharField(max_length=80, unique=True)
    groupe = models.CharField("groupe de pays", max_length=80)
    indicatif = models.CharField("indicatif téléphonique", max_length=6)
    ordre = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["ordre", "nom"]
        verbose_name = "pays"
        verbose_name_plural = "pays"

    def __str__(self):
        return self.nom


class Ville(models.Model):
    pays = models.ForeignKey(Pays, on_delete=models.CASCADE, related_name="villes")
    nom = models.CharField(max_length=80)

    class Meta:
        ordering = ["pays", "nom"]
        verbose_name = "ville ou commune"
        verbose_name_plural = "villes ou communes"
        constraints = [
            models.UniqueConstraint(fields=["pays", "nom"], name="ville_unique_par_pays")
        ]

    def __str__(self):
        return f"{self.nom} ({self.pays})"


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
        return self.filter(publie=True)


class Praticien(models.Model):
    titre = models.CharField(max_length=12, choices=Titre.choices)
    nom = models.CharField(max_length=80)
    prenom = models.CharField("prénom", max_length=80)
    specialite = models.CharField("spécialité", max_length=120)
    telephone = models.CharField("contact téléphonique", max_length=30)
    pays = models.ForeignKey(Pays, on_delete=models.PROTECT, related_name="praticiens")
    # Texte libre : une ville de la liste ou une « autre ville » saisie à la main.
    commune = models.CharField("ville ou commune", max_length=80)

    publie = models.BooleanField(
        "publié", default=False,
        help_text="Visible dans le répertoire une fois validé par la coadministration.",
    )
    publie_le = models.DateTimeField("publié le", null=True, blank=True)
    cree_le = models.DateTimeField("inscrit le", auto_now_add=True)
    # Nom, spécialité, lieu… sans accents ni majuscules, pour la recherche.
    recherche = models.TextField(editable=False, default="")

    objects = PraticienQuerySet.as_manager()

    class Meta:
        ordering = ["nom", "prenom"]
        verbose_name = "praticien"
        verbose_name_plural = "praticiens"

    def __str__(self):
        return f"{self.titre} {self.nom.upper()} {self.prenom}"

    @property
    def telephone_lien(self):
        return "".join(c for c in self.telephone if c.isdigit() or c == "+")

    def save(self, *args, **kwargs):
        if self.publie and not self.publie_le:
            self.publie_le = timezone.now()
        elif not self.publie:
            self.publie_le = None
        self.recherche = sans_accents(" ".join([
            self.titre, self.nom, self.prenom, self.specialite, self.commune, self.pays.nom,
        ]))
        super().save(*args, **kwargs)


class Utilisateur(models.Model):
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
