from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from .models import User, Entreprise, Licence, Document, Opportunite, Evenement
from .grpc_client import verifier_identite


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True)
    password2 = serializers.CharField(write_only=True, required=True, label='Confirmer mot de passe')

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password2', 'tel', 'role', 'nin']

    def validate_nin(self, value):
        resultat = verifier_identite(value)
        if not resultat['valide']:
            raise serializers.ValidationError(
                f"NIN invalide : {resultat['message']}"
            )
        return value

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({'password': 'Les mots de passe ne correspondent pas.'})
        return attrs

    def create(self, validated_data):
        validated_data.pop('password2')
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'tel', 'role', 'nin']


class LicenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Licence
        fields = '__all__'


class DocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = '__all__'


class EntrepriseSerializer(serializers.ModelSerializer):
    licences = LicenceSerializer(many=True, read_only=True)
    documents = DocumentSerializer(many=True, read_only=True)
    proprietaire_nom = serializers.ReadOnlyField(source='proprietaire.username')

    class Meta:
        model = Entreprise
        fields = '__all__'
        extra_kwargs = {'proprietaire': {'read_only': True}}


class OpportuniteSerializer(serializers.ModelSerializer):
    entreprise_nom = serializers.ReadOnlyField(source='entreprise.nom_social')

    class Meta:
        model = Opportunite
        fields = '__all__'


class EvenementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Evenement
        fields = '__all__'
        read_only_fields = ['publie_le']