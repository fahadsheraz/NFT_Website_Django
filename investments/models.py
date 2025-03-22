from django.db import models
from django.contrib.auth.models import User
import uuid

class InvestmentPlan(models.Model):
    DURATION_CHOICES = (
        ('DAILY', 'Daily'),
        ('WEEKLY', 'Weekly'),
        ('MONTHLY', 'Monthly'),
    )
    
    name = models.CharField(max_length=100)
    description = models.TextField()
    minimum_amount = models.DecimalField(max_digits=15, decimal_places=6)
    maximum_amount = models.DecimalField(max_digits=15, decimal_places=6)
    roi_percentage = models.DecimalField(max_digits=5, decimal_places=2)  # Return on Investment percentage
    duration = models.CharField(max_length=20, choices=DURATION_CHOICES)
    duration_days = models.IntegerField()  # Actual number of days
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.name} - {self.roi_percentage}% {self.get_duration_display()}"

class Investment(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('ACTIVE', 'Active'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    )
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='investments')
    plan = models.ForeignKey(InvestmentPlan, on_delete=models.CASCADE, related_name='investments', null=True, blank=True)
    nft = models.ForeignKey('marketplace.NFT', on_delete=models.SET_NULL, null=True, blank=True, related_name='investments')
    amount = models.DecimalField(max_digits=15, decimal_places=2)
    profit_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Manual profit rate, used for NFT investments")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    payment_proof = models.ImageField(upload_to='payment_proofs/', blank=True, null=True)
    investment_id = models.CharField(max_length=100, unique=True, blank=True)
    start_date = models.DateTimeField(blank=True, null=True)
    end_date = models.DateTimeField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        if self.plan:
            return f"{self.user.username} - {self.plan.name} - {self.amount}"
        elif self.nft:
            return f"{self.user.username} - NFT: {self.nft.name} - {self.amount}"
        else:
            return f"{self.user.username} - {self.amount}"
    
    def save(self, *args, **kwargs):
        if not self.investment_id:
            self.investment_id = str(uuid.uuid4())
        super().save(*args, **kwargs)

class Profit(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('PAID', 'Paid'),
        ('FAILED', 'Failed'),
    )
    
    investment = models.ForeignKey(Investment, on_delete=models.CASCADE, related_name='profits')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='profits')
    amount = models.DecimalField(max_digits=15, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    date = models.DateField()
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        if self.investment.plan:
            return f"{self.user.username} - {self.investment.plan.name} - {self.amount}"
        elif self.investment.nft:
            return f"{self.user.username} - NFT: {self.investment.nft.name} - {self.amount}"
        else:
            return f"{self.user.username} - {self.amount}"

class WithdrawalRequest(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
        ('COMPLETED', 'Completed'),
    )
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='withdrawal_requests')
    amount = models.DecimalField(max_digits=15, decimal_places=2)
    wallet_address = models.CharField(max_length=255)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    transaction_hash = models.CharField(max_length=100, blank=True, null=True)
    request_id = models.CharField(max_length=100, unique=True, blank=True)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.amount} - {self.status}"
    
    def save(self, *args, **kwargs):
        if not self.request_id:
            self.request_id = str(uuid.uuid4())
        super().save(*args, **kwargs)
