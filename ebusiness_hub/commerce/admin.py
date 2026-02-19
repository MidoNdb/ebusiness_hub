from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Entreprise, Licence, Document, Opportunite

# 1. Personnalisation de l'affichage de l'Utilisateur
class CustomUserAdmin(UserAdmin):
    # Ajoute les nouveaux champs (role, tel, nin) à l'affichage
    list_display = ('username', 'email', 'role', 'tel', 'nin', 'is_staff')
    fieldsets = UserAdmin.fieldsets + (
        ('Informations NationConnect', {'fields': ('role', 'tel', 'nin')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Informations NationConnect', {'fields': ('role', 'tel', 'nin')}),
    )

# 2. Configuration pour Entreprise
@admin.register(Entreprise)
class EntrepriseAdmin(admin.ModelAdmin):
    list_display = ('nom_social', 'numero_rc', 'statut', 'proprietaire', 'secteur_activite', 'date_creation')
    list_filter = ('statut', 'secteur_activite', 'forme_juridique')
    search_fields = ('nom_social', 'numero_rc', 'proprietaire__username')
    list_editable = ('statut',) # Permet de changer le statut directement depuis la liste

# 3. Configuration pour Licence
@admin.register(Licence)
class LicenceAdmin(admin.ModelAdmin):
    list_display = ('code_licence', 'type_licence', 'entreprise', 'date_expiration', 'est_active')
    list_filter = ('est_active', 'type_licence')
    search_fields = ('code_licence', 'entreprise__nom_social')

# 4. Configuration pour Document
@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ('titre', 'entreprise', 'date_upload')
    search_fields = ('titre', 'entreprise__nom_social')

# 5. Configuration pour Opportunité
@admin.register(Opportunite)
class OpportuniteAdmin(admin.ModelAdmin):
    list_display = ('titre_projet', 'entreprise', 'montant_recherche', 'statut_offre')
    list_filter = ('statut_offre',)
    search_fields = ('titre_projet', 'entreprise__nom_social')

# Enregistrement du modèle User personnalisé
admin.site.register(User, CustomUserAdmin)