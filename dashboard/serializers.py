from rest_framework import serializers
from .models import Notification, UserActivity, SiteSettings, FAQ
from accounts.models import Transaction, UserProfile, Wallet, ReferralBonus
from django.contrib.auth.models import User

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
    
    class Meta:
        model = UserProfile
        fields = ['id', 'user', 'profile_picture', 'wallet_address', 'balance', 'referred_by', 'referral_code']
        read_only_fields = ['id', 'user', 'balance', 'referral_code']

class NotificationSerializer(serializers.ModelSerializer):
    """
    Serializer for Notification model.
    """
    class Meta:
        model = Notification
        fields = ['id', 'user', 'notification_type', 'title', 'message', 'is_read', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']

class UserActivitySerializer(serializers.ModelSerializer):
    """
    Serializer for UserActivity model.
    """
    username = serializers.SerializerMethodField()
    
    class Meta:
        model = UserActivity
        fields = ['id', 'user', 'username', 'activity_type', 'description', 'ip_address', 'user_agent', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']
    
    def get_username(self, obj):
        return obj.user.username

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

class SiteSettingsSerializer(serializers.ModelSerializer):
    """
    Serializer for SiteSettings model.
    """
    class Meta:
        model = SiteSettings
        fields = [
            'id', 'site_name', 'site_description', 'maintenance_mode', 
            'referral_level1_percentage', 'referral_level2_percentage', 'referral_level3_percentage',
            'minimum_withdrawal', 'withdrawal_fee_percentage', 'contact_email', 'support_phone',
            'wallet_address', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

class FAQSerializer(serializers.ModelSerializer):
    """
    Serializer for FAQ model.
    """
    class Meta:
        model = FAQ
        fields = ['id', 'question', 'answer', 'order', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at'] 