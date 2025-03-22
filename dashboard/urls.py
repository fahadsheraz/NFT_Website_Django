from django.urls import path
from django.views.generic import RedirectView
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('profile/', views.profile, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('profile/change-password/', views.change_password, name='change_password'),
    path('profile/update-notifications/', views.update_notifications, name='update_notifications'),
    path('kyc/', views.kyc_verification, name='kyc_verification'),
    path('kyc/status/', views.kyc_status, name='kyc_status'),
    path('wallet/', RedirectView.as_view(pattern_name='accounts:wallet', permanent=True), name='wallet'),
    path('transactions/', views.transactions, name='transactions'),
    path('referrals/', views.referrals, name='referrals'),
    path('notifications/', views.notifications, name='notifications'),
    path('notification/<int:notification_id>/mark-read/', views.mark_notification_read, name='mark_notification_read'),
    path('notifications/mark-all-read/', views.mark_all_notifications_read, name='mark_all_notifications_read'),
    path('faq/', views.faq, name='faq'),
    path('contact/', views.contact, name='contact'),
    path('support/', views.support, name='support'),
    
    # Admin dashboard URLs
    path('admin/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/users/', views.admin_users, name='admin_users'),
    path('admin/user/<int:user_id>/', views.admin_user_detail, name='admin_user_detail'),
    path('admin/investments/', views.admin_investments, name='admin_investments'),
    path('admin/investment/<str:investment_id>/', views.admin_investment_detail, name='admin_investment_detail'),
    path('admin/investment/<str:investment_id>/approve/', views.admin_approve_investment, name='admin_approve_investment'),
    path('admin/investment/<str:investment_id>/reject/', views.admin_reject_investment, name='admin_reject_investment'),
    path('admin/withdrawals/', views.admin_withdrawals, name='admin_withdrawals'),
    path('admin/withdrawal/<str:request_id>/approve/', views.admin_approve_withdrawal, name='admin_approve_withdrawal'),
    path('admin/withdrawal/<str:request_id>/reject/', views.admin_reject_withdrawal, name='admin_reject_withdrawal'),
    path('admin/nfts/', views.admin_nfts, name='admin_nfts'),
    path('admin/nft/<int:nft_id>/', views.admin_nft_detail, name='admin_nft_detail'),
    path('admin/settings/', views.admin_settings, name='admin_settings'),
    path('admin/kyc/', views.admin_kyc_verifications, name='admin_kyc_verifications'),
    path('admin/kyc/<int:kyc_id>/', views.admin_kyc_detail, name='admin_kyc_detail'),
    path('admin/kyc/<int:kyc_id>/approve/', views.admin_approve_kyc, name='admin_approve_kyc'),
    path('admin/kyc/<int:kyc_id>/reject/', views.admin_reject_kyc, name='admin_reject_kyc'),
    
    # API endpoints
    path('api/dashboard-stats/', views.DashboardStatsAPIView.as_view(), name='api_dashboard_stats'),
    path('api/notifications/', views.NotificationListAPIView.as_view(), name='api_notifications'),
    path('api/transactions/', views.TransactionListAPIView.as_view(), name='api_transactions'),
    path('clear-new-registration/', views.clear_new_registration, name='clear_new_registration'),
] 