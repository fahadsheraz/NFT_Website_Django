from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.utils.crypto import get_random_string
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from .models import UserProfile, Transaction, Wallet, ReferralBonus
from .forms import RegistrationForm
from .serializers import (
    UserSerializer, UserProfileSerializer, TransactionSerializer,
    WalletSerializer, ReferralBonusSerializer, UserRegistrationSerializer,
    PasswordChangeSerializer
)
from dashboard.models import Notification, UserActivity
import uuid

def get_client_ip(request):
    """Get client IP address from request"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip

def register(request):
    """
    Handle user registration.
    """
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            
            # Get or update the user profile (it's already created by the post_save signal)
            profile = UserProfile.objects.get(user=user)
            profile.referral_code = get_random_string(10).upper()
            profile.save()
            
            # Handle referral
            if 'referral_code' in request.POST and request.POST['referral_code']:
                referral_code = request.POST['referral_code']
                try:
                    referrer_profile = UserProfile.objects.get(referral_code=referral_code)
                    profile.referred_by = referrer_profile
                    profile.save()
                    
                    # Create notification for referrer
                    Notification.objects.create(
                        user=referrer_profile.user,
                        notification_type='REFERRAL',
                        title='New Referral',
                        message=f'User {user.username} has registered using your referral code.'
                    )
                except UserProfile.DoesNotExist:
                    pass
            
            # Log the user in
            authenticated_user = authenticate(username=form.cleaned_data['username'], password=form.cleaned_data['password1'])
            login(request, authenticated_user)
            
            # Mark as new registration for dashboard intro
            request.session['new_registration'] = True
            
            # Get or create wallet for user
            wallet, created = Wallet.objects.get_or_create(user=user)
            if created:
                # Create notification about wallet creation
                Notification.objects.create(
                    user=user,
                    notification_type='WALLET',
                    title='Wallet Created',
                    message=f'Your wallet has been created successfully. Your wallet address is {wallet.address}. You can view and manage your wallet from the dashboard.'
                )
            
            # Record user activity
            UserActivity.objects.create(
                user=user,
                activity_type='REGISTRATION',
                description='User registered an account',
                ip_address=get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT')
            )
            
            # Record user activity
            UserActivity.objects.create(
                user=user,
                activity_type='LOGIN',
                description='User logged in',
                ip_address=get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT')
            )
            
            messages.success(request, 'Registration successful! Welcome to NFTVest.')
            return redirect('dashboard:dashboard')
        else:
            # Form is not valid, collect errors to display
            error_message = "Please correct the errors below:"
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = RegistrationForm()
        # Check if referral code is in the URL
        referral_code = request.GET.get('ref', '')
        if referral_code:
            form.initial['referral_code'] = referral_code
    
    return render(request, 'accounts/register.html', {'form': form})

def user_login(request):
    """
    Handle user login.
    """
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            
            # Record user activity
            UserActivity.objects.create(
                user=user,
                activity_type='LOGIN',
                description='User logged in',
                ip_address=get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT')
            )
            
            messages.success(request, "Login successful.")
            return redirect('dashboard:dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    
    return render(request, 'accounts/login.html')

@login_required
def user_logout(request):
    """
    Handle user logout.
    """
    # Record user activity
    UserActivity.objects.create(
        user=request.user,
        activity_type='LOGOUT',
        description='User logged out',
        ip_address=request.META.get('REMOTE_ADDR'),
        user_agent=request.META.get('HTTP_USER_AGENT')
    )
    
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('accounts:login')

@login_required
def profile(request):
    """
    Display the user's profile information.
    """
    user_profile = request.user.profile
    
    context = {
        'user_profile': user_profile,
    }
    
    return render(request, 'accounts/profile.html', context)

@login_required
def edit_profile(request):
    """
    Allow users to edit their profile information.
    """
    user_profile = request.user.profile
    
    if request.method == 'POST':
        # Update user information
        request.user.first_name = request.POST.get('first_name', '')
        request.user.last_name = request.POST.get('last_name', '')
        request.user.email = request.POST.get('email', '')
        request.user.save()
        
        # Update profile information
        user_profile.wallet_address = request.POST.get('wallet_address', '')
        
        # Handle profile picture upload
        if 'profile_picture' in request.FILES:
            user_profile.profile_picture = request.FILES['profile_picture']
        
        user_profile.save()
        
        # Record user activity
        UserActivity.objects.create(
            user=request.user,
            activity_type='PROFILE_UPDATE',
            description='User updated profile information',
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT')
        )
        
        messages.success(request, "Your profile has been updated successfully!")
        return redirect('accounts:profile')
    
    context = {
        'user_profile': user_profile,
    }
    
    return render(request, 'accounts/edit_profile.html', context)

@login_required
def wallet(request):
    """
    Display the user's wallet information and transaction history.
    """
    # Get user's wallet
    try:
        wallet = request.user.wallet
        # Ensure wallet has an address
        if not wallet.address:
            wallet.address = f"0x{uuid.uuid4().hex}"
            wallet.save()
    except Wallet.DoesNotExist:
        wallet = Wallet.objects.create(user=request.user)
    
    # Get recent transactions
    transactions = Transaction.objects.filter(user=request.user).order_by('-created_at')[:10]
    
    # Calculate total deposited and withdrawn
    from django.db.models import Sum
    completed_deposits = Transaction.objects.filter(
        user=request.user, 
        transaction_type='DEPOSIT', 
        status='COMPLETED'
    ).aggregate(total=Sum('amount'))
    
    completed_withdrawals = Transaction.objects.filter(
        user=request.user, 
        transaction_type='WITHDRAWAL', 
        status='COMPLETED'
    ).aggregate(total=Sum('amount'))
    
    total_deposited = completed_deposits['total'] or 0
    total_withdrawn = completed_withdrawals['total'] or 0
    
    # Add these totals to the wallet object temporarily
    wallet.total_deposited = total_deposited
    wallet.total_withdrawn = total_withdrawn
    
    # Get site settings for wallet address
    from dashboard.models import SiteSettings
    site_settings = SiteSettings.objects.first()
    
    # Ensure site wallet address exists
    if site_settings and not site_settings.wallet_address:
        site_settings.wallet_address = f"0x{uuid.uuid4().hex}"
        site_settings.save()
    
    context = {
        'wallet': wallet,
        'transactions': transactions,
        'site_wallet_address': site_settings.wallet_address if site_settings else '',
    }
    
    return render(request, 'accounts/wallet.html', context)

@login_required
def deposit(request):
    """
    Handle user deposit requests
    """
    if request.method == 'POST':
        # Get form data
        amount = request.POST.get('amount')
        payment_method = request.POST.get('payment_method')
        transaction_id = request.POST.get('transaction_id')
        
        # Handle file upload
        proof_screenshot = None
        if 'proof_screenshot' in request.FILES:
            proof_screenshot = request.FILES['proof_screenshot']
        
        # Validate required fields
        if not amount or not payment_method or not transaction_id or not proof_screenshot:
            messages.error(request, "All fields are required. Please fill in all information and upload payment proof.")
            return redirect('accounts:deposit')
        
        try:
            # Create deposit transaction
            deposit = Transaction.objects.create(
                user=request.user,
                amount=amount,
                transaction_type='DEPOSIT',
                payment_method=payment_method,
                transaction_id=transaction_id,
                status='PENDING'
            )
            
            # Save proof screenshot
            if proof_screenshot:
                deposit.proof_screenshot = proof_screenshot
                deposit.save()
            
            # Create notification
            from dashboard.models import Notification
            Notification.objects.create(
                user=request.user,
                notification_type='DEPOSIT',
                title='Deposit Submitted',
                message=f'Your deposit of ${amount} has been submitted and is pending approval.'
            )
            
            # Record user activity
            from dashboard.models import UserActivity
            UserActivity.objects.create(
                user=request.user,
                activity_type='DEPOSIT',
                description=f'Submitted a deposit request of ${amount}',
                ip_address=get_client_ip(request)
            )
            
            messages.success(request, 'Your deposit request has been submitted and is pending approval.')
            return redirect('accounts:transactions')
        except Exception as e:
            messages.error(request, f'An error occurred: {str(e)}')
    
    # Get recent deposits for this user
    recent_deposits = Transaction.objects.filter(
        user=request.user,
        transaction_type='DEPOSIT'
    ).order_by('-created_at')[:5]
    
    # Get platform wallet addresses from site settings
    from dashboard.models import SiteSettings
    site_settings = SiteSettings.objects.first()
    
    # Default wallet addresses if not set in settings
    btc_address = "bc1qxy2kgdygjrsqtzq2n0yrf2493p83kkfjhx0wlh"
    eth_address = "0x742d35Cc6634C0532925a3b844Bc454e4438f44e"
    usdt_address = "TExt13mMkn87ySUhG6z8wJXY9qdEMpMN5x"
    
    if site_settings:
        if hasattr(site_settings, 'btc_wallet_address') and site_settings.btc_wallet_address:
            btc_address = site_settings.btc_wallet_address
        if hasattr(site_settings, 'eth_wallet_address') and site_settings.eth_wallet_address:
            eth_address = site_settings.eth_wallet_address
        if hasattr(site_settings, 'usdt_wallet_address') and site_settings.usdt_wallet_address:
            usdt_address = site_settings.usdt_wallet_address
    
    return render(request, 'accounts/deposit.html', {
        'recent_deposits': recent_deposits,
        'btc_address': btc_address,
        'eth_address': eth_address,
        'usdt_address': usdt_address
    })

@login_required
def withdraw(request):
    """
    Handle user withdrawal.
    """
    from dashboard.models import SiteSettings
    site_settings = SiteSettings.objects.first()
    minimum_withdrawal = site_settings.minimum_withdrawal if site_settings else 0.001
    withdrawal_fee_percentage = site_settings.withdrawal_fee_percentage if site_settings else 1
    
    if request.method == 'POST':
        amount = float(request.POST.get('amount', 0))
        wallet_address = request.POST.get('wallet_address', '')
        
        if amount <= 0:
            messages.error(request, "Amount must be greater than zero.")
            return redirect('accounts:withdraw')
        
        if amount < minimum_withdrawal:
            messages.error(request, f"Minimum withdrawal amount is {minimum_withdrawal}.")
            return redirect('accounts:withdraw')
        
        if not wallet_address:
            messages.error(request, "Wallet address is required.")
            return redirect('accounts:withdraw')
        
        # Check if user has enough balance
        if request.user.profile.balance < amount:
            messages.error(request, "Insufficient balance.")
            return redirect('accounts:withdraw')
        
        # Calculate fee
        fee = amount * (withdrawal_fee_percentage / 100)
        net_amount = amount - fee
        
        # Create withdrawal request
        from investments.models import WithdrawalRequest
        withdrawal = WithdrawalRequest.objects.create(
            user=request.user,
            amount=amount,
            wallet_address=wallet_address,
            status='PENDING'
        )
        
        # Create transaction record
        transaction = Transaction.objects.create(
            user=request.user,
            transaction_type='WITHDRAWAL',
            amount=amount,
            status='PENDING',
            description=f"Withdrawal of {amount} (Fee: {fee}, Net: {net_amount}) to {wallet_address}"
        )
        
        # Deduct amount from user's balance
        request.user.profile.balance -= amount
        request.user.profile.save()
        
        # Record user activity
        UserActivity.objects.create(
            user=request.user,
            activity_type='WITHDRAWAL',
            description=f'User initiated withdrawal of {amount}',
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT')
        )
        
        # Create notification
        Notification.objects.create(
            user=request.user,
            notification_type='WITHDRAWAL',
            title='Withdrawal Initiated',
            message=f'Your withdrawal of {amount} has been initiated and is pending approval.'
        )
        
        messages.success(request, "Your withdrawal has been initiated and is pending approval.")
        return redirect('accounts:transactions')
    
    context = {
        'minimum_withdrawal': minimum_withdrawal,
        'withdrawal_fee_percentage': withdrawal_fee_percentage,
        'balance': request.user.profile.balance,
    }
    
    return render(request, 'accounts/withdraw.html', context)

@login_required
def transactions(request):
    """
    Display all transactions for the current user.
    """
    transactions = Transaction.objects.filter(user=request.user).order_by('-created_at')
    
    context = {
        'transactions': transactions,
    }
    
    return render(request, 'accounts/transactions.html', context)

@login_required
def transaction_detail(request, transaction_id):
    """
    Display detailed information about a specific transaction.
    """
    # Find transaction by ID instead of transaction_id field
    transaction = get_object_or_404(Transaction, id=transaction_id, user=request.user)
    
    context = {
        'transaction': transaction,
    }
    
    return render(request, 'accounts/transaction_detail.html', context)

@login_required
def referrals(request):
    """
    Display the user's referral information and referred users.
    """
    user_profile = request.user.profile
    
    # Get direct referrals (level 1)
    direct_referrals = UserProfile.objects.filter(referred_by=user_profile)
    
    # Get level 2 referrals
    level2_referrals = UserProfile.objects.filter(referred_by__in=direct_referrals)
    
    # Get level 3 referrals
    level3_referrals = UserProfile.objects.filter(referred_by__in=level2_referrals)
    
    # Get referral bonuses
    referral_bonuses = ReferralBonus.objects.filter(user=request.user).order_by('-created_at')
    
    # Calculate total referral earnings
    from django.db.models import Sum
    total_earnings = referral_bonuses.aggregate(total=Sum('amount'))['total'] or 0
    
    # Get site settings for referral percentages
    from dashboard.models import SiteSettings
    site_settings = SiteSettings.objects.first()
    
    context = {
        'user_profile': user_profile,
        'direct_referrals': direct_referrals,
        'level2_referrals': level2_referrals,
        'level3_referrals': level3_referrals,
        'referral_bonuses': referral_bonuses,
        'total_earnings': total_earnings,
        'level1_percentage': site_settings.referral_level1_percentage if site_settings else 10,
        'level2_percentage': site_settings.referral_level2_percentage if site_settings else 5,
        'level3_percentage': site_settings.referral_level3_percentage if site_settings else 2,
    }
    
    return render(request, 'accounts/referrals.html', context)

def referral_signup(request, referral_code):
    """
    Handle user registration with a referral code.
    """
    # Check if referral code exists
    try:
        referrer_profile = UserProfile.objects.get(referral_code=referral_code)
    except UserProfile.DoesNotExist:
        messages.error(request, "Invalid referral code.")
        return redirect('accounts:register')
    
    # Pre-fill referral code in registration form
    context = {
        'referral_code': referral_code,
        'referrer': referrer_profile.user.username,
    }
    
    return render(request, 'accounts/register.html', context)

@login_required
def change_password(request):
    """
    Handle password change.
    """
    if request.method == 'POST':
        old_password = request.POST.get('old_password')
        new_password = request.POST.get('new_password')
        new_password2 = request.POST.get('new_password2')
        
        # Validate form data
        if not request.user.check_password(old_password):
            messages.error(request, "Current password is incorrect.")
            return redirect('accounts:change_password')
        
        if new_password != new_password2:
            messages.error(request, "New passwords do not match.")
            return redirect('accounts:change_password')
        
        # Change password
        request.user.set_password(new_password)
        request.user.save()
        
        # Record user activity
        UserActivity.objects.create(
            user=request.user,
            activity_type='PASSWORD_CHANGE',
            description='User changed password',
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT')
        )
        
        # Create notification
        Notification.objects.create(
            user=request.user,
            notification_type='SECURITY',
            title='Password Changed',
            message='Your password has been changed successfully.'
        )
        
        # Re-authenticate the user
        user = authenticate(request, username=request.user.username, password=new_password)
        login(request, user)
        
        messages.success(request, "Your password has been changed successfully.")
        return redirect('dashboard:profile')
    
    return render(request, 'accounts/change_password.html')

# API Views
class UserRegistrationAPIView(generics.CreateAPIView):
    """
    API endpoint for user registration.
    """
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]
    
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            token, created = Token.objects.get_or_create(user=user)
            
            # Record user activity
            UserActivity.objects.create(
                user=user,
                activity_type='REGISTRATION',
                description='User registered an account via API',
                ip_address=request.META.get('REMOTE_ADDR'),
                user_agent=request.META.get('HTTP_USER_AGENT')
            )
            
            return Response({
                'token': token.key,
                'user_id': user.id,
                'username': user.username,
                'email': user.email
            }, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class CustomAuthToken(ObtainAuthToken):
    """
    Custom token authentication for API.
    """
    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        token, created = Token.objects.get_or_create(user=user)
        
        # Record user activity
        UserActivity.objects.create(
            user=user,
            activity_type='LOGIN',
            description='User logged in via API',
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT')
        )
        
        return Response({
            'token': token.key,
            'user_id': user.id,
            'username': user.username,
            'email': user.email
        })

class UserProfileAPIView(generics.RetrieveUpdateAPIView):
    """
    API endpoint for retrieving and updating user profile.
    """
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        return self.request.user.profile

class PasswordChangeAPIView(APIView):
    """
    API endpoint for changing password.
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, *args, **kwargs):
        serializer = PasswordChangeSerializer(data=request.data)
        if serializer.is_valid():
            user = request.user
            
            # Check old password
            if not user.check_password(serializer.validated_data['old_password']):
                return Response({'old_password': ['Wrong password.']}, status=status.HTTP_400_BAD_REQUEST)
            
            # Set new password
            user.set_password(serializer.validated_data['new_password'])
            user.save()
            
            # Record user activity
            UserActivity.objects.create(
                user=user,
                activity_type='PASSWORD_CHANGE',
                description='User changed password via API',
                ip_address=request.META.get('REMOTE_ADDR'),
                user_agent=request.META.get('HTTP_USER_AGENT')
            )
            
            # Create notification
            Notification.objects.create(
                user=user,
                notification_type='SECURITY',
                title='Password Changed',
                message='Your password has been changed successfully.'
            )
            
            return Response({'status': 'password set'}, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class TransactionListAPIView(generics.ListAPIView):
    """
    API endpoint for listing user transactions.
    """
    serializer_class = TransactionSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user).order_by('-created_at')

class WalletAPIView(generics.RetrieveUpdateAPIView):
    """
    API endpoint for retrieving and updating user wallet.
    """
    serializer_class = WalletSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        try:
            return self.request.user.wallet
        except Wallet.DoesNotExist:
            return Wallet.objects.create(user=self.request.user)

class ReferralListAPIView(generics.ListAPIView):
    """
    API endpoint for listing user referrals.
    """
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return UserProfile.objects.filter(referred_by__user=self.request.user)

class ReferralBonusListAPIView(generics.ListAPIView):
    """
    API endpoint for listing user referral bonuses.
    """
    serializer_class = ReferralBonusSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return ReferralBonus.objects.filter(user=self.request.user).order_by('-created_at')
