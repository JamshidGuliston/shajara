from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import User


class UserRegisterSerializer(serializers.ModelSerializer):
    # Angular "confirmPassword" yoki "password2" ikkalasini ham qabul qiladi
    password        = serializers.CharField(write_only=True, min_length=8)
    password2       = serializers.CharField(write_only=True, required=False)
    confirmPassword = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = User
        fields = (
            'username', 'first_name', 'last_name',
            'email', 'phone',
            'password', 'password2', 'confirmPassword',
        )
        extra_kwargs = {
            'first_name': {'required': False},
            'last_name':  {'required': False},
            'email':      {'required': False},
            'phone':      {'required': False},
        }

    def validate(self, attrs):
        # password2 yoki confirmPassword - ikkalasini ham qabul qilamiz
        confirm = attrs.pop('password2', None) or attrs.pop('confirmPassword', None)
        if confirm and attrs['password'] != confirm:
            raise serializers.ValidationError({'password': 'Parollar mos kelmadi'})
        # @ belgisi va katta harflarni normallashtirish
        username = attrs.get('username', '')
        if username.startswith('@'):
            username = username[1:]
        attrs['username'] = username.lower().strip()
        return attrs

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()

    class Meta:
        model = User
        fields = ('id', 'username', 'first_name', 'last_name', 'full_name', 'email', 'phone', 'date_joined')
        read_only_fields = ('id', 'date_joined')


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        data['user'] = UserSerializer(self.user).data
        return data
