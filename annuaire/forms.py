import re
import uuid
from io import BytesIO
from itertools import groupby

from django import forms
from django.core.files.base import ContentFile
from PIL import Image, ImageOps, UnidentifiedImageError

from .models import ModeConsultation, Pays, Praticien
from .texte import capitaliser

OUI_NON = [("Oui", "Oui"), ("Non", "Non")]
TITRES = ["Docteur", "Docteure", "Professeur", "Professeure", "Monsieur", "Madame"]
PHOTO_TAILLE_MAX = 10 * 1024 * 1024
PHOTO_FORMATS = {"JPEG", "PNG", "WEBP"}
PHOTO_COTE = 512


def choix_pays(vide):
    """Pays regroupés par continent, pour des <optgroup>."""
    return [("", vide)] + [
        (continent, [(p.pk, p.nom) for p in membres])
        for continent, membres in groupby(Pays.objects.all(), key=lambda p: p.groupe)
    ]


def premiere_majuscule(s):
    s = re.sub(r"\s+", " ", str(s or "").strip())
    return s[:1].upper() + s[1:]


def portrait_carre(fichier):
    """Recadre l'image au centre en carré de 512 px, JPEG sur fond blanc."""
    with Image.open(fichier) as image:
        if image.format not in PHOTO_FORMATS:
            raise forms.ValidationError("Choisissez une image JPEG, PNG ou WebP.")
        image = ImageOps.exif_transpose(image)
        image = ImageOps.fit(image.convert("RGBA"), (PHOTO_COTE, PHOTO_COTE), Image.LANCZOS)
        fond = Image.new("RGB", image.size, "white")
        fond.paste(image, mask=image.split()[3])
        sortie = BytesIO()
        fond.save(sortie, "JPEG", quality=82, optimize=True)
    return ContentFile(sortie.getvalue(), name=f"{uuid.uuid4().hex}.jpg")


class OuiNonField(forms.TypedChoiceField):
    widget = forms.RadioSelect

    def __init__(self, **kwargs):
        super().__init__(choices=OUI_NON, coerce=lambda v: v == "Oui", empty_value=None, **kwargs)

    def prepare_value(self, value):
        return {True: "Oui", False: "Non"}.get(value, value)


class PraticienForm(forms.ModelForm):
    photo = forms.FileField(
        label="Photo de profil (facultatif)", required=False,
        widget=forms.FileInput(attrs={"accept": "image/jpeg,image/png,image/webp"}),
        help_text="JPEG, PNG ou WebP, 10 Mo maximum. Votre portrait sera recadré en carré "
                  "et publié avec votre fiche après validation.",
    )
    telephone_public = OuiNonField(
        label="J’autorise la publication de mon numéro de téléphone dans le répertoire des thérapeutes.",
        error_messages={"required": "Indiquez si votre numéro peut être publié."},
    )
    email_public = OuiNonField(
        label="J’autorise la publication de mon adresse e-mail dans le répertoire des thérapeutes.",
        required=False,
    )

    class Meta:
        model = Praticien
        fields = ["specialite", "titre", "nom", "prenom", "telephone", "pays", "commune",
                  "photo", "presentation", "mode_consultation", "langues", "email",
                  "telephone_public", "email_public"]
        labels = {
            "specialite": "Catégorie", "telephone": "Contact téléphonique",
            "pays": "Pays d’exercice", "commune": "Ville",
            "presentation": "Votre présentation (facultatif)",
            "mode_consultation": "Mode de consultation",
            "langues": "Langues de consultation", "email": "Adresse e-mail (facultatif)",
        }
        help_texts = {
            "specialite": "",
            "telephone": "Avec l’indicatif du pays, par exemple +225.",
            "presentation": "Ce texte apparaîtra dans l’annuaire après validation. 300 caractères maximum.",
            "email": "Vous choisissez ci-dessous si cette adresse peut être publiée. "
                     "Elle sert aussi à vous informer de la validation de votre fiche.",
        }
        widgets = {
            "specialite": forms.TextInput(attrs={"placeholder": "Profession, technique ou méthode"}),
            "titre": forms.TextInput(attrs={
                "list": "titres", "autocomplete": "honorific-prefix",
                "placeholder": "Docteur, Professeur, Monsieur, Madame…"}),
            "nom": forms.TextInput(attrs={"autocomplete": "family-name"}),
            "prenom": forms.TextInput(attrs={"autocomplete": "given-name"}),
            "telephone": forms.TextInput(attrs={"type": "tel", "autocomplete": "tel"}),
            "commune": forms.TextInput(attrs={"autocomplete": "address-level2", "placeholder": "Ex. Abidjan"}),
            "presentation": forms.Textarea(attrs={
                "rows": 6, "maxlength": 300, "placeholder": "Présentez votre approche en quelques mots."}),
            "langues": forms.TextInput(attrs={"placeholder": "Ex. Français, anglais, dioula"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
        }
        error_messages = {"email": {"invalid": "L’adresse e-mail semble incorrecte."}}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["pays"].choices = choix_pays("Choisir un pays ou territoire")
        self.fields["mode_consultation"].choices = [("", "Choisir un mode")] + ModeConsultation.choices

    def clean_telephone(self):
        tel = re.sub(r"\s+", " ", self.cleaned_data["telephone"].strip())
        chiffres = sum(c.isdigit() for c in tel)
        if not re.fullmatch(r"\+?[0-9 ().-]+", tel) or not 7 <= chiffres <= 15:
            raise forms.ValidationError("Vérifiez votre numéro de téléphone et son indicatif.")
        return tel

    def clean_photo(self):
        fichier = self.cleaned_data.get("photo")
        if not fichier:
            return None
        if fichier.size > PHOTO_TAILLE_MAX:
            raise forms.ValidationError("Choisissez une image de moins de 10 Mo.")
        try:
            return portrait_carre(fichier)
        except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
            raise forms.ValidationError("Cette image ne peut pas être lue. Choisissez une autre photo.")

    def clean_titre(self):
        return premiere_majuscule(self.cleaned_data["titre"])

    def clean_specialite(self):
        return premiere_majuscule(self.cleaned_data["specialite"])

    def clean_nom(self):
        return capitaliser(self.cleaned_data["nom"])

    def clean_prenom(self):
        return capitaliser(self.cleaned_data["prenom"])

    def clean_commune(self):
        return capitaliser(self.cleaned_data["commune"])

    def clean_presentation(self):
        return self.cleaned_data["presentation"].strip()

    def clean(self):
        cd = super().clean()
        if cd.get("email"):
            if cd.get("email_public") is None:
                self.add_error("email_public", "Indiquez si votre adresse e-mail peut être publiée.")
        else:
            cd["email_public"] = False
        return cd
