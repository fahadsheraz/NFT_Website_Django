from django.db import models
from django.contrib.auth.models import User

# Create your models here.

class Notification(models.Model):
    NOTIFICATION_TYPES = (
        ('INVESTMENT', 'Investment'),
        ('PROFIT', 'Profit'),
        ('WITHDRAWAL', 'Withdrawal'),
        ('NFT', 'NFT'),
        ('REFERRAL', 'Referral'),
        ('SYSTEM', 'System'),
    )
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=255)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.notification_type} - {self.title}"
    
    class Meta:
        ordering = ['-created_at']

class UserActivity(models.Model):
    ACTIVITY_TYPES = (
        ('LOGIN', 'Login'),
        ('LOGOUT', 'Logout'),
        ('INVESTMENT', 'Investment'),
        ('WITHDRAWAL', 'Withdrawal'),
        ('NFT_PURCHASE', 'NFT Purchase'),
        ('NFT_SALE', 'NFT Sale'),
        ('PROFILE_UPDATE', 'Profile Update'),
    )
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activities')
    activity_type = models.CharField(max_length=20, choices=ACTIVITY_TYPES)
    description = models.TextField(blank=True, null=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.activity_type} - {self.created_at}"
    
    class Meta:
        verbose_name_plural = "User Activities"
        ordering = ['-created_at']

class SiteSettings(models.Model):
    site_name = models.CharField(max_length=100, default="NFT Investment Platform")
    site_description = models.TextField(blank=True, null=True)
    maintenance_mode = models.BooleanField(default=False)
    referral_level1_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=10.00)
    referral_level2_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=5.00)
    referral_level3_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=2.00)
    minimum_withdrawal = models.DecimalField(max_digits=15, decimal_places=6, default=0.001)
    withdrawal_fee_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=1.00)
    contact_email = models.EmailField(blank=True, null=True)
    support_phone = models.CharField(max_length=20, blank=True, null=True)
    wallet_address = models.CharField(max_length=255, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.site_name
    
    class Meta:
        verbose_name_plural = "Site Settings"

class FAQ(models.Model):
    question = models.CharField(max_length=255)
    answer = models.TextField()
    is_active = models.BooleanField(default=True)
    order = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.question
    
    class Meta:
        verbose_name_plural = "FAQs"
        ordering = ['order']
