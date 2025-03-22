from django.urls import path
from . import views
from rest_framework.authtoken.views import obtain_auth_token

app_name = 'accounts'

urlpatterns = [
    # Authentication URLs
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('change-password/', views.change_password, name='change_password'),
    
    # Profile and Wallet URLs
    path('profile/', views.profile, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('wallet/', views.wallet, name='wallet'),
    path('wallet/deposit/', views.deposit, name='deposit'),
    path('wallet/withdraw/', views.withdraw, name='withdraw'),
    path('transactions/', views.transactions, name='transactions'),
    path('transaction/<str:transaction_id>/', views.transaction_detail, name='transaction_detail'),
    
    # Referral URLs
    path('referrals/', views.referrals, name='referrals'),
    path('referral/<str:referral_code>/', views.referral_signup, name='referral_signup'),
    
    # API URLs
    path('api/register/', views.UserRegistrationAPIView.as_view(), name='api_register'),
    path('api/token/', views.CustomAuthToken.as_view(), name='api_token'),
    path('api/profile/', views.UserProfileAPIView.as_view(), name='api_profile'),
    path('api/change-password/', views.PasswordChangeAPIView.as_view(), name='api_change_password'),
    path('api/wallet/', views.WalletAPIView.as_view(), name='api_wallet'),
    path('api/transactions/', views.TransactionListAPIView.as_view(), name='api_transactions'),
    path('api/referrals/', views.ReferralListAPIView.as_view(), name='api_referrals'),
    path('api/referral-bonuses/', views.ReferralBonusListAPIView.as_view(), name='api_referral_bonuses'),
] 