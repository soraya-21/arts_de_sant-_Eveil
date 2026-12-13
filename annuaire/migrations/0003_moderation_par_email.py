"""Remplace « publié oui/non » par un statut de modération et ajoute l'e-mail du praticien."""
from django.db import migrations, models


def publie_vers_statut(apps, schema_editor):
    Praticien = apps.get_model("annuaire", "Praticien")
    for p in Praticien.objects.filter(publie=True):
        p.statut = "valide"
        p.decide_le = p.publie_le
        p.save(update_fields=["statut", "decide_le"])


def statut_vers_publie(apps, schema_editor):
    Praticien = apps.get_model("annuaire", "Praticien")
    Praticien.objects.filter(statut="valide").update(publie=True)


class Migration(migrations.Migration):
    dependencies = [("annuaire", "0002_donnees_reference")]

    operations = [
        migrations.AddField(
            model_name="praticien", name="email",
            field=models.EmailField(blank=True, max_length=254, verbose_name="e-mail"),
        ),
        migrations.AddField(
            model_name="praticien", name="statut",
            field=models.CharField(
                choices=[("en_attente", "En attente de validation"), ("valide", "Validé"),
                         ("refuse", "Refusé"), ("retire", "Retiré du répertoire")],
                default="en_attente", max_length=12,
                help_text="Seuls les praticiens validés apparaissent dans le répertoire.",
            ),
        ),
        migrations.AddField(
            model_name="praticien", name="decide_le",
            field=models.DateTimeField(blank=True, null=True, verbose_name="décision le"),
        ),
        migrations.AddField(
            model_name="praticien", name="motif_refus",
            field=models.TextField(blank=True, verbose_name="motif du refus"),
        ),
        migrations.RunPython(publie_vers_statut, statut_vers_publie),
        migrations.RemoveField(model_name="praticien", name="publie"),
        migrations.RemoveField(model_name="praticien", name="publie_le"),
    ]
