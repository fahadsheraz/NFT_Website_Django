from django.db import models
from django.contrib.auth import get_user_model
from django.utils.text import slugify
import uuid

User = get_user_model()

class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True, help_text="Font Awesome icon class")
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name_plural = "Categories"

class NFTCategory(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name_plural = "NFT Categories"

class NFT(models.Model):
    STATUS_CHOICES = (
        ('AVAILABLE', 'Available'),
        ('SOLD', 'Sold'),
        ('OWNED', 'Owned'),
    )
    
    name = models.CharField(max_length=255)
    description = models.TextField()
    image = models.ImageField(upload_to='nft_images/')
    price = models.DecimalField(max_digits=15, decimal_places=2)
    profit_rate = models.DecimalField(max_digits=5, decimal_places=2, default=5.0, help_text="Profit percentage for this NFT")
    category = models.ForeignKey(NFTCategory, on_delete=models.CASCADE, related_name='nfts')
    creator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_nfts')
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='owned_nfts')
    previous_owner = models.ForeignKey(User, on_delete=models.SET_NULL, related_name='previously_owned_nfts', null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='AVAILABLE')
    token_id = models.CharField(max_length=100, unique=True, blank=True)
    blockchain = models.CharField(max_length=50, default='Ethereum')
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.token_id:
            self.token_id = str(uuid.uuid4())
        super().save(*args, **kwargs)
    
    class Meta:
        ordering = ['-created_at']

class NFTTransaction(models.Model):
    TRANSACTION_TYPES = (
        ('MINT', 'Mint'),
        ('BUY', 'Buy'),
        ('SELL', 'Sell'),
        ('TRANSFER', 'Transfer'),
    )
    
    TRANSACTION_STATUS = (
        ('PENDING', 'Pending'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
        ('CANCELLED', 'Cancelled'),
    )
    
    nft = models.ForeignKey(NFT, on_delete=models.CASCADE, related_name='transactions')
    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sold_nfts')
    buyer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bought_nfts')
    transaction_type = models.CharField(max_length=10, choices=TRANSACTION_TYPES)
    price = models.DecimalField(max_digits=15, decimal_places=6)
    transaction_hash = models.CharField(max_length=100, blank=True, null=True)
    status = models.CharField(max_length=10, choices=TRANSACTION_STATUS, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.transaction_type} - {self.nft.name} - {self.status}"

class NFTListing(models.Model):
    LISTING_STATUS = (
        ('ACTIVE', 'Active'),
        ('SOLD', 'Sold'),
        ('CANCELLED', 'Cancelled'),
        ('EXPIRED', 'Expired'),
    )
    
    nft = models.ForeignKey(NFT, on_delete=models.CASCADE, related_name='listings')
    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name='listings')
    price = models.DecimalField(max_digits=15, decimal_places=6)
    status = models.CharField(max_length=10, choices=LISTING_STATUS, default='ACTIVE')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.nft.name} - {self.price} - {self.status}"

class NFTOffer(models.Model):
    OFFER_STATUS = (
        ('PENDING', 'Pending'),
        ('ACCEPTED', 'Accepted'),
        ('REJECTED', 'Rejected'),
        ('CANCELLED', 'Cancelled'),
        ('EXPIRED', 'Expired'),
    )
    
    nft = models.ForeignKey(NFT, on_delete=models.CASCADE, related_name='offers')
    buyer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='offers')
    price = models.DecimalField(max_digits=15, decimal_places=6)
    status = models.CharField(max_length=10, choices=OFFER_STATUS, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.nft.name} - {self.price} - {self.status}"
