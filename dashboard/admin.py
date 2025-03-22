from django.contrib import admin
from .models import Notification, UserActivity, SiteSettings, FAQ

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'notification_type', 'title', 'is_read', 'created_at')
    search_fields = ('user__username', 'user__email', 'title')
    list_filter = ('notification_type', 'is_read', 'created_at')

@admin.register(UserActivity)
class UserActivityAdmin(admin.ModelAdmin):
    list_display = ('user', 'activity_type', 'ip_address', 'created_at')
    search_fields = ('user__username', 'user__email', 'ip_address')
    list_filter = ('activity_type', 'created_at')
    readonly_fields = ('user', 'activity_type', 'description', 'ip_address', 'user_agent', 'created_at')
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False

@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    list_display = ('site_name', 'maintenance_mode', 'updated_at')
    fieldsets = (
        ('General Settings', {
            'fields': ('site_name', 'site_description', 'maintenance_mode')
        }),
        ('Referral Settings', {
            'fields': ('referral_level1_percentage', 'referral_level2_percentage', 'referral_level3_percentage')
        }),
        ('Withdrawal Settings', {
            'fields': ('minimum_withdrawal', 'withdrawal_fee_percentage')
        }),
        ('Contact Information', {
            'fields': ('contact_email', 'support_phone', 'wallet_address')
        }),
    )
    
    def has_add_permission(self, request):
        # Check if any SiteSettings object exists
        if SiteSettings.objects.exists():
            return False
        return True
    
    def has_delete_permission(self, request, obj=None):
        return False

@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ('question', 'is_active', 'order', 'created_at')
    search_fields = ('question', 'answer')
    list_filter = ('is_active', 'created_at')
    list_editable = ('is_active', 'order')
