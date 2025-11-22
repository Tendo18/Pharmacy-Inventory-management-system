from rest_framework import serializers
from .models import User
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from datetime import datetime
from django.utils import timezone
from django.core.exceptions import ValidationError

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        fields = [
            'id', 'first_name', 'last_name', 'email', 'phone_number', 'role', 
        ]
        extra_kwargs = {
            'password' : {'write_only' :True},
            'role' : {'write_only': True},
            'email': {'required' : True},
            'first_name': {'required': False},
            'last_name': {'required': False},
        }
        
        def create(self, validated_data):
            user = User.objects.create_user(**validated_data)
            user.send_verification_email()
            return user
        
        def update(self, instance, validated_data):
            password = validated_data.pop('password', None)
            if password:
                instance.set_password(password)
            for attr, value in validated_data.items():
                setattr(instance, attr, value)
            instance.save()
            return instance
        
class CustomTokenObtainPairSerializer(serializers.ModelSerializer):
    #Use email has the default field instead of username
    def __init__(self, *args, **Kwargs):
        super().__init__(*args, **Kwargs)
        #remove the default username field
        self.fields.pop('username', None)
        #add email and password field
        self.fields['email'] = serializers.EmailField()
        self.fields['password'] = serializers.CharField(write_only=True)
        
    @classmethod   
    def get_token(cls, user):
        return super().get_token(user)
    
    def validate(self, attrs):
        email = attrs.get('email')
        password = attrs.get('password')
        
        if not email or not password:
            raise ValidationError("Email and Password required")

        #Authenticate user using email
        user = User.objects.filter(email=email).first()
        if user and user.check_password(password):
            if not user.is_verified:
                raise ValidationError('Email not verified')
            self.user = user   
        else:
            raise ValidationError('Invalid email or password')
        
        #Generate tokens
        data = {}
        refresh = self.get_token(self.user)
        data['refresh'] = str(refresh)
        data['access'] = str(refresh.access_token)
        data['user'] = UserSerializer(self.user).data
        return data
    
class VerifyEmailSerializer(serializers.Serializer):     
        token = serializers.CharField()
        def validate_token(self,value):
            user = User.objects.get(verification_token=value)
            if user.is_verified:
                raise ValidationError("Email already verified")
            else:
                raise ValidationError("Invalid token")
            return value
        
        def save(self):
            user = User.objects.get(verification_token=self.validated_data['token'])
            user.is_verified = True
            user.verification_token = None
            user.save()
            return user

class ForgotPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()
    
    def validate_email(self, value):
        try:
            user = User.objects.get(email=value)
        except User.DoesNotExist:
            raise ValidationError("User with this email does not exist")
        return value
    def save(self):
        user = User.objects.get(email=self.validated_data['email'])
        user.send_password_reset_email()
        return user
    
    def save(self):
        user = User.objects.get(email=self.validated_data['email'])
        user.send_password_reset_email()
        return user 
       
class PasswordResetSerializer(serializers.Serializer):
    token = serializers.CharField()
    password = serializers.CharField(write_only=True)
    
    def validate_token(self, value):
        try:
            user = User.objects.get(password_reset_token=value)
        except User.DoesNotExist:
            raise ValidationError("Invalid token")
        
        if user.password_reset_token_expiry < timezone.now():
            raise ValidationError("Token has expired")
        return value
    
    def save(self):
        user = User.objects.get(password_reset_token=self.validated_data['token'])
        user.set_password(self.validated_data['password'])
        user.password_reset_token = None
        user.password_reset_token_expiry = None
        user.save()
        return user