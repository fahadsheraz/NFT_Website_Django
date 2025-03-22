from rest_framework import serializers
from .models import NFT, NFTCategory, NFTListing, NFTOffer, NFTTransaction

class NFTCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = NFTCategory
        fields = ['id', 'name', 'description']

class NFTSerializer(serializers.ModelSerializer):
    category_name = serializers.ReadOnlyField(source='category.name')
    creator_username = serializers.ReadOnlyField(source='creator.username')
    owner_username = serializers.ReadOnlyField(source='owner.username')
    
    class Meta:
        model = NFT
        fields = [
            'id', 'name', 'description', 'image', 'price', 
            'category', 'category_name', 'creator_username', 
            'owner_username', 'status', 'token_id', 'blockchain', 
            'created_at'
        ]

class NFTDetailSerializer(serializers.ModelSerializer):
    category = NFTCategorySerializer(read_only=True)
    creator_username = serializers.ReadOnlyField(source='creator.username')
    owner_username = serializers.ReadOnlyField(source='owner.username')
    
    class Meta:
        model = NFT
        fields = [
            'id', 'name', 'description', 'image', 'price', 
            'category', 'creator', 'creator_username', 'owner', 
            'owner_username', 'status', 'token_id', 'blockchain', 
            'created_at', 'updated_at'
        ]

class NFTTransactionSerializer(serializers.ModelSerializer):
    nft_name = serializers.ReadOnlyField(source='nft.name')
    seller_username = serializers.ReadOnlyField(source='seller.username')
    buyer_username = serializers.ReadOnlyField(source='buyer.username')
    
    class Meta:
        model = NFTTransaction
        fields = [
            'id', 'nft', 'nft_name', 'seller', 'seller_username', 
            'buyer', 'buyer_username', 'transaction_type', 'price', 
            'status', 'transaction_hash', 'created_at'
        ]

class NFTListingSerializer(serializers.ModelSerializer):
    nft = NFTSerializer(read_only=True)
    seller_username = serializers.ReadOnlyField(source='seller.username')
    
    class Meta:
        model = NFTListing
        fields = [
            'id', 'nft', 'seller', 'seller_username', 'price', 
            'status', 'created_at', 'updated_at'
        ]

class NFTOfferSerializer(serializers.ModelSerializer):
    nft = NFTSerializer(read_only=True)
    buyer_username = serializers.ReadOnlyField(source='buyer.username')
    
    class Meta:
        model = NFTOffer
        fields = [
            'id', 'nft', 'buyer', 'buyer_username', 'price', 
            'status', 'expiration_date', 'created_at', 'updated_at'
        ] 