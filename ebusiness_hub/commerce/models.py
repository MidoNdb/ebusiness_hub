from django.db import models
from django.contrib.auth.models import AbstractUser
from django.db.models.signals import post_save
from django.dispatch import receiver


class User(AbstractUser):
    ROLE_CHOICES = (
        ('ENTREPRENEUR', 'Entrepreneur'),
        ('INVESTISSEUR', 'Investisseur'),
        ('AGENT', 'Agent Public'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='ENTREPRENEUR')
    tel = models.CharField(max_length=20, blank=True, null=True)
    nin = models.CharField(
        max_length=50,
        unique=True,
        null=True,
        blank=True,
        help_text="Numero d'Identite National pour gRPC"
    )

    def __str__(self):
        return f"{self.username} ({self.role})"


class Entreprise(models.Model):
    STATUT_CHOICES = (
        ('EN_ATTENTE', 'En attente'),
        ('VALIDEE', 'Validee'),
        ('REJETEE', 'Rejetee'),
    )
    numero_rc = models.CharField(max_length=50, unique=True)
    nom_social = models.CharField(max_length=255)
    forme_juridique = models.CharField(max_length=100)
    capital = models.DecimalField(max_digits=15, decimal_places=2)
    secteur_activite = models.CharField(max_length=100)
    adresse_siege = models.TextField()
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='EN_ATTENTE')
    date_creation = models.DateTimeField(auto_now_add=True)
    proprietaire = models.ForeignKey(User, on_delete=models.CASCADE, related_name='entreprises')

    def __str__(self):
        return self.nom_social


class Licence(models.Model):
    type_licence = models.CharField(max_length=100)
    date_emission = models.DateField()
    date_expiration = models.DateField()
    code_licence = models.CharField(max_length=100, unique=True)
    est_active = models.BooleanField(default=True)
    entreprise = models.ForeignKey(Entreprise, on_delete=models.CASCADE, related_name='licences')

    def __str__(self):
        return f"{self.code_licence} - {self.entreprise.nom_social}"


class Document(models.Model):
    titre = models.CharField(max_length=100)
    fichier_url = models.FileField(upload_to='documents_entreprises/')
    date_upload = models.DateTimeField(auto_now_add=True)
    entreprise = models.ForeignKey(Entreprise, on_delete=models.CASCADE, related_name='documents')

    def __str__(self):
        return self.titre


class Opportunite(models.Model):
    STATUT_CHOICES = (
        ('OUVERTE', 'Ouverte'),
        ('FERMEE', 'Fermee'),
        ('EN_NEGOCIATION', 'En Negociation'),
    )
    titre_projet = models.CharField(max_length=200)
    description = models.TextField()
    montant_recherche = models.DecimalField(max_digits=15, decimal_places=2)
    statut_offre = models.CharField(max_length=20, choices=STATUT_CHOICES, default='OUVERTE')
    date_creation = models.DateTimeField(auto_now_add=True)
    entreprise = models.ForeignKey(Entreprise, on_delete=models.CASCADE, related_name='opportunites')

    def __str__(self):
        return self.titre_projet


class Evenement(models.Model):
    TYPE_CHOICES = (
        ('ENTREPRISE_CREEE', 'Entreprise Creee'),
        ('ENTREPRISE_VALIDEE', 'Entreprise Validee'),
        ('ENTREPRISE_REJETEE', 'Entreprise Rejetee'),
        ('LICENCE_EMISE', 'Licence Emise'),
        ('OPPORTUNITE_OUVERTE', 'Opportunite Ouverte'),
    )
    type_evenement = models.CharField(max_length=50, choices=TYPE_CHOICES)
    payload = models.JSONField()
    publie_le = models.DateTimeField(auto_now_add=True)
    est_traite = models.BooleanField(default=False)
    nin_acteur = models.CharField(max_length=50, blank=True, null=True)

    def __str__(self):
        return f"{self.type_evenement} - {self.publie_le}"


# --- Signals EDA ---

@receiver(post_save, sender=Entreprise)
def publier_evenement_entreprise(sender, instance, created, **kwargs):
    if created:
        Evenement.objects.create(
            type_evenement='ENTREPRISE_CREEE',
            nin_acteur=instance.proprietaire.nin,
            payload={
                'entreprise_id': instance.id,
                'nom_social': instance.nom_social,
                'numero_rc': instance.numero_rc,
                'proprietaire': instance.proprietaire.username,
            }
        )
    elif instance.statut == 'VALIDEE':
        Evenement.objects.create(
            type_evenement='ENTREPRISE_VALIDEE',
            nin_acteur=instance.proprietaire.nin,
            payload={
                'entreprise_id': instance.id,
                'nom_social': instance.nom_social,
                'numero_rc': instance.numero_rc,
            }
        )
    elif instance.statut == 'REJETEE':
        Evenement.objects.create(
            type_evenement='ENTREPRISE_REJETEE',
            nin_acteur=instance.proprietaire.nin,
            payload={
                'entreprise_id': instance.id,
                'nom_social': instance.nom_social,
            }
        )


@receiver(post_save, sender=Licence)
def publier_evenement_licence(sender, instance, created, **kwargs):
    if created:
        Evenement.objects.create(
            type_evenement='LICENCE_EMISE',
            nin_acteur=instance.entreprise.proprietaire.nin,
            payload={
                'licence_id': instance.id,
                'code_licence': instance.code_licence,
                'type_licence': instance.type_licence,
                'entreprise': instance.entreprise.nom_social,
            }
        )

        




# from django.db import models

# # Create your models here.

# from django.db import models
# from django.contrib.auth.models import AbstractUser

# # 1. Modèle Utilisateur Étendu
# class User(AbstractUser):
#     ROLE_CHOICES = (
#         ('ENTREPRENEUR', 'Entrepreneur'),
#         ('INVESTISSEUR', 'Investisseur'),
#         ('AGENT', 'Agent Public'),
#     )
#     role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='ENTREPRENEUR')
#     tel = models.CharField(max_length=20, blank=True, null=True)
#     nin = models.CharField(max_length=50, unique=True, help_text="Numéro d'Identité National pour gRPC")

#     def __str__(self):
#         return f"{self.username} ({self.role})"

# # 2. Modèle Entreprise
# class Entreprise(models.Model):
#     STATUT_CHOICES = (
#         ('EN_ATTENTE', 'En attente'),
#         ('VALIDEE', 'Validée'),
#         ('REJETEE', 'Rejetée'),
#     )
#     numero_rc = models.CharField(max_length=50, unique=True)
#     nom_social = models.CharField(max_length=255)
#     forme_juridique = models.CharField(max_length=100)
#     capital = models.DecimalField(max_digits=15, decimal_places=2)
#     secteur_activite = models.CharField(max_length=100)
#     adresse_siege = models.TextField()
#     statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='EN_ATTENTE')
#     date_creation = models.DateTimeField(auto_now_add=True)
    
#     # Relation : Une entreprise appartient à un entrepreneur
#     proprietaire = models.ForeignKey(User, on_delete=models.CASCADE, related_name='entreprises')

#     def __str__(self):
#         return self.nom_social

# # 3. Modèle Licence
# class Licence(models.Model):
#     type_licence = models.CharField(max_length=100)
#     date_emission = models.DateField()
#     date_expiration = models.DateField()
#     code_licence = models.CharField(max_length=100, unique=True)
#     est_active = models.BooleanField(default=True)
    
#     entreprise = models.ForeignKey(Entreprise, on_delete=models.CASCADE, related_name='licences')

# # 4. Modèle Document
# class Document(models.Model):
#     titre = models.CharField(max_length=100)
#     fichier_url = models.FileField(upload_to='documents_entreprises/')
#     date_upload = models.DateTimeField(auto_now_add=True)
    
#     entreprise = models.ForeignKey(Entreprise, on_delete=models.CASCADE, related_name='documents')

# # 5. Modèle Opportunité d'Investissement
# class Opportunite(models.Model):
#     titre_projet = models.CharField(max_length=200)
#     description = models.TextField()
#     montant_recherche = models.DecimalField(max_digits=15, decimal_places=2)
#     statut_offre = models.CharField(max_length=20, default='OUVERTE')
    
#     entreprise = models.ForeignKey(Entreprise, on_delete=models.CASCADE, related_name='opportunites')
