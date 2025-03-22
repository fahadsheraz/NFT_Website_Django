from rest_framework import serializers
from django.contrib.auth.models import User
from .models import UserProfile, Transaction, Wallet, ReferralBonus

class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for User model.
    """
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'date_joined', 'last_login']
        read_only_fields = ['id', 'date_joined', 'last_login']

class UserProfileSerializer(serializers.ModelSerializer):
    """
    Serializer for UserProfile model.
    """
    user = UserSerializer(read_only=True)
    referred_by_username = serializers.SerializerMethodField()
    
    class Meta:
        model = UserProfile
        fields = ['id', 'user', 'profile_picture', 'wallet_address', 'balance', 'referred_by', 'referred_by_username', 'referral_code', 'created_at', 'updated_at']
        read_only_fields = ['id', 'user', 'balance', 'referral_code', 'created_at', 'updated_at']
    
    def get_referred_by_username(self, obj):
        if obj.referred_by:
            return obj.referred_by.user.username
        return None

class TransactionSerializer(serializers.ModelSerializer):
    """
    Serializer for Transaction model.
    """
    username = serializers.SerializerMethodField()
    
    class Meta:
        model = Transaction
        fields = ['id', 'transaction_id', 'user', 'username', 'transaction_type', 'amount', 'status', 'description', 'created_at']
        read_only_fields = ['id', 'transaction_id', 'user', 'created_at']
    
    def get_username(self, obj):
        return obj.user.username

class WalletSerializer(serializers.ModelSerializer):
    """
    Serializer for Wallet model.
    """
    username = serializers.SerializerMethodField()
    
    class Meta:
        model = Wallet
        fields = ['id', 'user', 'username', 'wallet_address', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']
    
    def get_username(self, obj):
        return obj.user.username

class ReferralBonusSerializer(serializers.ModelSerializer):
    """
    Serializer for ReferralBonus model.
    """
    username = serializers.SerializerMethodField()
    referred_username = serializers.SerializerMethodField()
    
    class Meta:
        model = ReferralBonus
        fields = ['id', 'user', 'username', 'referred_user', 'referred_username', 'level', 'amount', 'transaction', 'created_at']
        read_only_fields = ['id', 'user', 'referred_user', 'created_at']
    
    def get_username(self, obj):
        return obj.user.username
    
    def get_referred_username(self, obj):
        return obj.referred_user.username

class UserRegistrationSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration.
    """
    password = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'})
    password2 = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'})
    referral_code = serializers.CharField(write_only=True, required=False, allow_blank=True)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password2', 'first_name', 'last_name', 'referral_code']
    
    def validate(self, data):
        if data['password'] != data['password2']:
            raise serializers.ValidationError({"password2": "Password fields didn't match."})
        return data
    
    def create(self, validated_data):
        referral_code = validated_data.pop('referral_code', None)
        validated_data.pop('password2')
        
        user = User.objects.create(
            username=validated_data['username'],
            email=validated_data['email'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', '')
        )
        user.set_password(validated_data['password'])
        user.save()
        
        # Create user profile
        profile = UserProfile.objects.create(user=user)
        
        # Process referral if provided
        if referral_code:
            try:
                referrer_profile = UserProfile.objects.get(referral_code=referral_code)
                profile.referred_by = referrer_profile
                profile.save()
            except UserProfile.DoesNotExist:
                pass
        
        return user

class PasswordChangeSerializer(serializers.Serializer):
    """
    Serializer for password change.
    """
    old_password = serializers.CharField(required=True, style={'input_type': 'password'})
    new_password = serializers.CharField(required=True, style={'input_type': 'password'})
    new_password2 = serializers.CharField(required=True, style={'input_type': 'password'})
    
    def validate(self, data):
        if data['new_password'] != data['new_password2']:
            raise serializers.ValidationError({"new_password2": "Password fields didn't match."})
        return data 