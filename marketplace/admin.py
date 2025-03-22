from django.contrib import admin
from .models import Category, NFTCategory, NFT, NFTTransaction, NFTListing, NFTOffer

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name']

@admin.register(NFTCategory)
class NFTCategoryAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']

@admin.register(NFT)
class NFTAdmin(admin.ModelAdmin):
    list_display = ['name', 'price', 'category', 'creator', 'owner', 'status', 'created_at']
    list_filter = ['status', 'category', 'is_featured', 'is_active']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(NFTTransaction)
class NFTTransactionAdmin(admin.ModelAdmin):
    list_display = ['nft', 'transaction_type', 'seller', 'buyer', 'price', 'status', 'created_at']
    list_filter = ['transaction_type', 'status']
    search_fields = ['nft__name']
    readonly_fields = ['created_at']

@admin.register(NFTListing)
class NFTListingAdmin(admin.ModelAdmin):
    list_display = ['nft', 'seller', 'price', 'status', 'created_at']
    list_filter = ['status']
    search_fields = ['nft__name']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(NFTOffer)
class NFTOfferAdmin(admin.ModelAdmin):
    list_display = ['nft', 'buyer', 'price', 'status', 'created_at']
    list_filter = ['status']
    search_fields = ['nft__name', 'buyer__username']
    readonly_fields = ['created_at', 'updated_at']
