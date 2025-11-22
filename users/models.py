from django.db import models
from django.contrib.auth.models import AbstractUser
from datetime import datetime, timedelta
from django.utils import timezone
import uuid

# Create your models here.
class User(AbstractUser):
    ROLES = (
        ('admin', 'Admin'),
        ('storekeeper', 'Storekeeper'),
        ('pharmacist', 'Pharmacist'),
    )
    first_name = models.CharField(max_length=30)
    last_name = models.CharField(max_length=30)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=15, unique=True)
    role = models.CharField(max_length=20, choices=ROLES, default='pharmacist')
    is_active = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False)
    verification_token = models.CharField(max_length=100, blank=True, null=True)
    verification_token_expiry = models.DateTimeField(blank=True, null=True)
    password_reset_token = models.CharField(max_length=100, blank=True, null=True)
    password_reset_token_expiry = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):  
        return self.email
    
    def save(self, *args, **kwargs):
        if self.role == 'admin':
            self.is_storekeeper = True
            self.is_pharmacist = True
        elif self.role == 'storekeeper':
            self.is_storekeeper = True
            self.is_pharmacist = False
        else:
            self.is_storekeeper = False
            self.is_pharmacist = True
        super().save(*args, **kwargs)
        
    def generate_verification_token(self):
        token = str(uuid.uuid4())
        self.verification_token = token
        self.verification_token_expiry = timezone.now() + timedelta(hours=24)
        self.save()
        return token
    
    def send_verification_email(self):
        # Logic to send verification email with the token
        token = self.generate_verification_token()
        verification_link = f"http://yourdomain.com/verify-email/{token}/"
        subject = "Verify your email"
        message = f"Click the link to verify your email: {verification_link}"
        
    def generate_password_reset_token(self):
        token = str(uuid.uuid4())
        self.password_reset_token = token
        self.password_reset_token_expiry = timezone.now() + timedelta(hours=1)
        self.save()
        return token
    
    def send_password_reset_email(self):
        # Logic to send password reset email with the token
        token = self.generate_password_reset_token()
        reset_link = f"http://yourdomain.com/reset-password/{token}/"
        subject = "Reset your password"
        message = f"Click the link to reset your password: {reset_link}"
        
class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Notification for {self.user.email}"
    