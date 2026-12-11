import re
from itertools import groupby

from django import forms

from .models import CentreInteret, Civilite, Pays, Praticien, Titre, Utilisateur, Ville
from .texte import capitaliser, cle_fr

AUTRE = "__autre"
CONSENTEMENT_ERREUR = "Merci de cocher la case de consentement."


def choix_pays(vide):
    """Pays regroupés (UEMOA, Europe et Amérique du Nord) pour des <optgroup>."""
    pays = Pays.objects.all()
    return [("", vide)] + [
        (groupe, [(p.pk, p.nom) for p in membres])
        for groupe, membres in groupby(pays, key=lambda p: p.groupe)
    ]


class LieuMixin:
    """Pays → ville ou commune, avec une saisie libre « autre ville »."""

    def init_lieu(self):
        self.fields["pays"].choices = choix_pays("Choisir un pays…")
        self.fields["ville"] = forms.CharField(label="Ville ou commune", widget=forms.Select)
        self.fields["ville_autre"] = forms.CharField(
            label="Précisez la ville ou la commune", required=False, max_length=80,
            widget=forms.TextInput(attrs={"autocomplete": "address-level2"}),
        )
        pays = self._pays_saisi()
        if pays:
            villes = sorted(pays.villes.values_list("nom", flat=True), key=cle_fr)
            self.fields["ville"].widget.choices = (
                [("", "Choisir une ville…")]
                + [(v, v) for v in villes]
                + [(AUTRE, "Autre ville ou commune…")]
            )
        else:
            self.fields["ville"].widget.choices = [("", "Choisir d'abord un pays")]
            self.fields["ville"].widget.attrs["disabled"] = True

    def _pays_saisi(self):
        pk = self.data.get(self.add_prefix("pays")) if self.is_bound else None
        if pk and str(pk).isdigit():
            return Pays.objects.filter(pk=pk).first()
        return None

    @property
    def ville_autre_visible(self):
        return self["ville"].value() == AUTRE

    def clean_lieu(self, cd):
        pays, ville = cd.get("pays"), cd.get("ville")
        if not (pays and ville):
            return
        if ville == AUTRE:
            autre = capitaliser(cd.get("ville_autre"))
            if not autre:
                self.add_error("ville_autre", "Précisez la ville ou la commune.")
                return
            self.instance.commune = autre
        elif Ville.objects.filter(pays=pays, nom=ville).exists():
            self.instance.commune = ville
        else:
            self.add_error("ville", "Choisissez une ville de ce pays.")

    def clean_telephone(self):
        tel = re.sub(r"\s+", " ", self.cleaned_data["telephone"].strip())
        if not re.fullmatch(r"\+?[\d ().-]+", tel) or sum(c.isdigit() for c in tel) < 8:
            raise forms.ValidationError("Indiquez un numéro de téléphone complet, avec l'indicatif.")
        return tel

    def clean_nom(self):
        return capitaliser(self.cleaned_data["nom"])

    def clean_prenom(self):
        return capitaliser(self.cleaned_data["prenom"])


TEL_ATTRS = {"autocomplete": "tel", "placeholder": "Indicatif puis numéro"}


class PraticienForm(LieuMixin, forms.ModelForm):
    consentement = forms.BooleanField(
        label="J'accepte que ces informations soient visibles par les membres de la plateforme "
        "et je peux demander leur retrait à tout moment.",
        error_messages={"required": CONSENTEMENT_ERREUR},
    )

    class Meta:
        model = Praticien
        fields = ["pays", "titre", "nom", "prenom", "specialite", "telephone"]
        widgets = {
            "nom": forms.TextInput(attrs={"autocomplete": "family-name"}),
            "prenom": forms.TextInput(attrs={"autocomplete": "given-name"}),
            "specialite": forms.TextInput(attrs={"list": "dl-s", "placeholder": "Ex. Kinésithérapie"}),
            "telephone": forms.TextInput(attrs={"type": "tel", **TEL_ATTRS}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.init_lieu()
        self.fields["titre"].choices = [("", "Choisir…")] + Titre.choices
        self.order_fields(["pays", "ville", "ville_autre"])

    def clean_specialite(self):
        return capitaliser(self.cleaned_data["specialite"])

    def clean(self):
        cd = super().clean()
        self.clean_lieu(cd)
        return cd


class UtilisateurForm(LieuMixin, forms.ModelForm):
    interets = forms.ModelMultipleChoiceField(
        label="Vos centres d'intérêt", queryset=CentreInteret.objects.all(),
        required=False, widget=forms.CheckboxSelectMultiple,
    )
    consentement = forms.BooleanField(
        label="J'accepte que ces informations soient conservées par les coadministrateurs pour "
        "la gestion de la plateforme, et je peux demander leur suppression à tout moment.",
        error_messages={"required": CONSENTEMENT_ERREUR},
    )

    class Meta:
        model = Utilisateur
        fields = ["pays", "civilite", "nom", "prenom", "telephone", "email", "interets"]
        widgets = {
            "nom": forms.TextInput(attrs={"autocomplete": "family-name"}),
            "prenom": forms.TextInput(attrs={"autocomplete": "given-name"}),
            "telephone": forms.TextInput(attrs={"type": "tel", **TEL_ATTRS}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
        }
        error_messages = {"email": {"invalid": "L'adresse e-mail semble incorrecte."}}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.init_lieu()
        self.fields["civilite"].choices = [("", "Choisir…")] + Civilite.choices
        self.order_fields(["pays", "ville", "ville_autre"])

    def clean(self):
        cd = super().clean()
        self.clean_lieu(cd)
        return cd
