from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Sum, Count
from django.db import connection
from rest_framework import generics, permissions
from .models import Notification, UserActivity, SiteSettings, FAQ
from .serializers import NotificationSerializer, UserActivitySerializer
from accounts.models import Transaction, UserProfile, Wallet, ReferralBonus, KYCVerification
from marketplace.models import NFT, NFTTransaction, NFTListing
from investments.models import Investment, Profit, WithdrawalRequest, InvestmentPlan
import uuid
from django.views.decorators.http import require_POST
from datetime import datetime, timedelta
import json
from django.views.generic import ListView
from decimal import Decimal

# Custom JSON encoder to handle Decimal types
class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super(DecimalEncoder, self).default(obj)

@login_required
def dashboard(request):
    """Dashboard view showing user's investments, profits, and statistics."""
    # Get user's wallet
    try:
        wallet = Wallet.objects.get(user=request.user)
        if not wallet.address:
            wallet.address = f"0x{uuid.uuid4().hex[:40]}"
            wallet.save()
    except Wallet.DoesNotExist:
        wallet = Wallet.objects.create(user=request.user, address=f"0x{uuid.uuid4().hex[:40]}")
    
    # Calculate wallet summary statistics
    total_deposited = Transaction.objects.filter(
        user=request.user, 
        transaction_type='DEPOSIT',
        status='COMPLETED'
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    total_withdrawn = Transaction.objects.filter(
        user=request.user, 
        transaction_type='WITHDRAWAL',
        status='COMPLETED'
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    total_regular_investments = Transaction.objects.filter(
        user=request.user, 
        transaction_type='INVESTMENT',
        status='COMPLETED'
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    # Get NFT purchases (investments) from transactions
    nft_investments = Transaction.objects.filter(
        user=request.user,
        transaction_type='INVESTMENT',
        description__contains='NFT',
        status='COMPLETED'
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    # Total invested is regular investments plus NFT investments
    total_invested = total_regular_investments + nft_investments
    
    # Calculate available balance
    available_balance = total_deposited - total_withdrawn - total_invested
    
    # Update wallet balance to match calculated balance
    if wallet.balance != available_balance:
        wallet.balance = available_balance
        wallet.save()
    
    # Get user's investments
    investments = Investment.objects.filter(user=request.user).order_by('-created_at')
    active_investments = investments.filter(status='active')
    
    # Get user's NFTs using raw SQL instead of ORM to avoid is_active column error
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT id, name, description, image, price, category_id, creator_id, owner_id, status, created_at 
            FROM marketplace_nft 
            WHERE owner_id = %s AND status = 'OWNED'
        """, [request.user.id])
        columns = [col[0] for col in cursor.description]
        owned_nfts_raw = [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    # Convert raw SQL results to a usable format for the template and calculate daily profit
    owned_nfts = []
    for nft_data in owned_nfts_raw:
        # Calculate daily profit as 0.5% of the NFT price
        nft_price = Decimal(nft_data['price'])
        daily_profit = nft_price * Decimal('0.005')  # 0.5% daily return
        
        # Get image path and ensure it doesn't already have 'media/' prefix
        image_path = nft_data['image']
        
        owned_nfts.append({
            'id': nft_data['id'],
            'name': nft_data['name'],
            'description': nft_data['description'],
            'image': image_path,
            'price': nft_price,
            'daily_profit': daily_profit,
            'status': nft_data['status'],
            'created_at': nft_data['created_at']
        })
    
    # Calculate total invested in traditional investments
    total_invested_traditional = active_investments.aggregate(Sum('amount'))['amount__sum'] or 0
    
    # Calculate total invested in NFTs
    total_invested_nft = sum(nft['price'] for nft in owned_nfts)
    
    # Calculate total portfolio value (traditional + NFT)
    total_portfolio_value = total_invested_traditional + total_invested_nft
    
    # Calculate total profit
    total_profit = Profit.objects.filter(user=request.user).aggregate(Sum('amount'))['amount__sum'] or 0
    
    # Calculate daily NFT profit
    daily_nft_profit = sum(nft['daily_profit'] for nft in owned_nfts)
    
    # Add daily NFT profit to context
    total_daily_earnings = daily_nft_profit
    
    # Get referral count
    referral_count = UserProfile.objects.filter(referred_by=request.user.profile).count()
    
    # Generate chart data for the last 30 days
    today = timezone.now().date()
    thirty_days_ago = today - timedelta(days=30)
    
    # Create date labels for the chart
    chart_labels = []
    chart_data = []
    
    # Generate data points for each day
    for i in range(31):  # 0 to 30 days
        date = thirty_days_ago + timedelta(days=i)
        chart_labels.append(date.strftime('%b %d'))
        
        # Calculate portfolio value for this date
        # This is a simplified example - you would need to adjust based on your actual data model
        investments_value = Investment.objects.filter(
            user=request.user, 
            created_at__date__lte=date,
            status='active'
        ).aggregate(Sum('amount'))['amount__sum'] or 0
        
        profits_value = Profit.objects.filter(
            user=request.user, 
            created_at__date__lte=date
        ).aggregate(Sum('amount'))['amount__sum'] or 0
        
        # Portfolio value = investments + profits
        portfolio_value = investments_value + profits_value
        chart_data.append(portfolio_value)
    
    # Generate referral link
    referral_link = f"{request.scheme}://{request.get_host()}/accounts/referral/{request.user.profile.referral_code}/"
    
    context = {
        'wallet': wallet,
        'active_investments': active_investments[:5],  # Show only 5 most recent
        'total_invested': total_portfolio_value,
        'total_profit': total_profit,
        'referral_count': referral_count,
        'chart_labels': json.dumps(chart_labels),
        'chart_data': json.dumps(chart_data, cls=DecimalEncoder),
        'referral_link': referral_link,
        'referral_earnings': request.user.profile.balance,  # You might want to replace this with actual referral earnings
        'owned_nfts': owned_nfts,  # Add the user's owned NFTs
        'total_daily_earnings': total_daily_earnings,
    }
    
    return render(request, 'dashboard/dashboard.html', context)

@login_required
def profile(request):
    """
    Display the user's profile information.
    """
    user_profile = request.user.profile
    
    context = {
        'user_profile': user_profile,
    }
    
    return render(request, 'dashboard/profile.html', context)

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
        return redirect('dashboard:profile')
    
    context = {
        'user_profile': user_profile,
    }
    
    return render(request, 'dashboard/edit_profile.html', context)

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
    recent_transactions = Transaction.objects.filter(user=request.user).order_by('-created_at')[:5]
    
    # Calculate wallet summary statistics
    total_deposited = Transaction.objects.filter(
        user=request.user, 
        transaction_type='DEPOSIT',
        status='COMPLETED'
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    total_withdrawn = Transaction.objects.filter(
        user=request.user, 
        transaction_type='WITHDRAWAL',
        status='COMPLETED'
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    total_invested = Transaction.objects.filter(
        user=request.user, 
        transaction_type='INVESTMENT',
        status='COMPLETED'
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    # Get NFT purchases (investments) from transactions
    nft_investments = Transaction.objects.filter(
        user=request.user,
        transaction_type='INVESTMENT',
        description__contains='NFT',
        status='COMPLETED'
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    # Add NFT investments to total invested
    total_invested += nft_investments
    
    # Calculate available balance based on deposits, withdrawals, and investments
    available_balance = total_deposited - total_withdrawn - total_invested
    
    # Update wallet balance to match calculated balance
    if wallet.balance != available_balance:
        wallet.balance = available_balance
        wallet.save()
    
    total_profit = Transaction.objects.filter(
        user=request.user, 
        transaction_type='PROFIT',
        status='COMPLETED'
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    # Get platform crypto addresses from site settings
    site_settings = SiteSettings.objects.first()
    
    # Generate placeholder addresses if needed
    bitcoin_address = getattr(site_settings, 'bitcoin_address', None) or "bc1qxy2kgdygjrsqtzq2n0yrf2493p83kkfjhx0wlh"
    ethereum_address = getattr(site_settings, 'ethereum_address', None) or "0x71C7656EC7ab88b098defB751B7401B5f6d8976F"
    usdt_address = getattr(site_settings, 'usdt_address', None) or "0x71C7656EC7ab88b098defB751B7401B5f6d8976F"
    
    context = {
        'wallet': wallet,
        'recent_transactions': recent_transactions,
        'total_deposited': total_deposited,
        'total_withdrawn': total_withdrawn,
        'total_invested': total_invested,
        'total_profit': total_profit,
        'bitcoin_address': bitcoin_address,
        'ethereum_address': ethereum_address,
        'usdt_address': usdt_address,
    }
    
    return render(request, 'dashboard/wallet.html', context)

@login_required
def transactions(request):
    """
    Display all transactions for the current user.
    """
    transactions = Transaction.objects.filter(user=request.user).order_by('-created_at')
    
    context = {
        'transactions': transactions,
    }
    
    return render(request, 'dashboard/transactions.html', context)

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
    total_earnings = referral_bonuses.aggregate(total=Sum('amount'))['total'] or 0
    
    # Get site settings for referral percentages
    site_settings = SiteSettings.objects.first()
    
    # Generate referral link
    referral_link = f"{request.scheme}://{request.get_host()}/accounts/referral/{user_profile.referral_code}/"
    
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
        'referral_link': referral_link,
    }
    
    return render(request, 'dashboard/referrals.html', context)

@login_required
def notifications(request):
    """
    Display all notifications for the current user.
    """
    notifications = Notification.objects.filter(user=request.user).order_by('-created_at')
    
    context = {
        'notifications': notifications,
    }
    
    return render(request, 'dashboard/notifications.html', context)

@login_required
def mark_notification_read(request, notification_id):
    """
    Mark a notification as read.
    """
    notification = get_object_or_404(Notification, id=notification_id, user=request.user)
    notification.is_read = True
    notification.save()
    
    return redirect('dashboard:notifications')

@login_required
def mark_all_notifications_read(request):
    """
    Mark all notifications as read.
    """
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    
    messages.success(request, "All notifications marked as read.")
    return redirect('dashboard:notifications')

def faq(request):
    """View for FAQ page."""
    faqs = FAQ.objects.filter(is_active=True)
    
    # If user is logged in, use dashboard template, otherwise use site template
    if request.user.is_authenticated:
        template = 'dashboard/faq.html'
    else:
        template = 'site/faq.html'
    
    context = {
        'faqs': faqs,
    }
    
    return render(request, template, context)

def contact(request):
    """View for contact page."""
    site_settings = SiteSettings.objects.first()
    
    # If user is logged in, use dashboard template, otherwise use site template
    if request.user.is_authenticated:
        template = 'dashboard/contact.html'
    else:
        template = 'site/contact.html'
    
    context = {
        'site_settings': site_settings,
    }
    
    return render(request, template, context)

@login_required
def support(request):
    """
    Display support information and contact form.
    """
    site_settings = SiteSettings.objects.first()
    
    context = {
        'contact_email': site_settings.contact_email if site_settings else '',
        'support_phone': site_settings.support_phone if site_settings else '',
    }
    
    return render(request, 'dashboard/support.html', context)

# Admin Dashboard Views
@staff_member_required
def admin_dashboard(request):
    """
    Admin dashboard view.
    """
    # Get statistics
    total_users = User.objects.count()
    total_investments = Investment.objects.count()
    
    # Use raw SQL to get total NFTs
    with connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM marketplace_nft")
        total_nfts = cursor.fetchone()[0]
    
    total_profit = Profit.objects.aggregate(Sum('amount'))['amount__sum'] or 0
    
    # Get recent users
    recent_users = User.objects.order_by('-date_joined')[:5]
    
    # Get recent investments
    recent_investments = Investment.objects.order_by('-created_at')[:5]
    
    context = {
        'total_users': total_users,
        'total_investments': total_investments,
        'total_nfts': total_nfts,
        'total_profit': total_profit,
        'recent_users': recent_users,
        'recent_investments': recent_investments,
    }
    
    return render(request, 'dashboard/admin/dashboard.html', context)

@staff_member_required
def admin_users(request):
    """
    Display all users for admin management.
    """
    users = User.objects.all().order_by('-date_joined')
    
    context = {
        'users': users,
    }
    
    return render(request, 'dashboard/admin/users.html', context)

@staff_member_required
def admin_user_detail(request, user_id):
    """
    Show a user's detailed information.
    """
    user = get_object_or_404(User, id=user_id)
    
    # Get all investments by the user
    investments = Investment.objects.filter(user=user)
    
    # Use raw SQL to get owned NFTs
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT id, name, description, image, price, category_id, creator_id, owner_id, status, created_at 
            FROM marketplace_nft 
            WHERE owner_id = %s
        """, [user.id])
        columns = [col[0] for col in cursor.description]
        owned_nfts_raw = [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    # Convert raw SQL results to a usable format for the template
    owned_nfts = []
    for nft_data in owned_nfts_raw:
        owned_nfts.append({
            'id': nft_data['id'],
            'name': nft_data['name'],
            'description': nft_data['description'],
            'image': nft_data['image'],
            'price': nft_data['price'],
            'status': nft_data['status'],
            'created_at': nft_data['created_at']
        })
    
    # Get transactions by the user
    transactions = Transaction.objects.filter(user=user)
    
    context = {
        'user': user,
        'investments': investments,
        'owned_nfts': owned_nfts,
        'transactions': transactions,
    }
    
    return render(request, 'dashboard/admin/user_detail.html', context)

@staff_member_required
def admin_investments(request):
    """
    Display all investments for admin management.
    """
    investments = Investment.objects.all().order_by('-created_at')
    
    context = {
        'investments': investments,
    }
    
    return render(request, 'dashboard/admin/investments.html', context)

@staff_member_required
def admin_investment_detail(request, investment_id):
    """
    Display detailed information about a specific investment for admin management.
    """
    investment = get_object_or_404(Investment, investment_id=investment_id)
    profits = Profit.objects.filter(investment=investment).order_by('-profit_date')
    
    context = {
        'investment': investment,
        'profits': profits,
    }
    
    return render(request, 'dashboard/admin/investment_detail.html', context)

@staff_member_required
def admin_approve_investment(request, investment_id):
    """
    Approve an investment.
    """
    investment = get_object_or_404(Investment, investment_id=investment_id)
    
    if investment.status != 'PENDING':
        messages.error(request, "This investment is not pending approval.")
        return redirect('dashboard:admin_investment_detail', investment_id=investment.investment_id)
    
    # Update investment status
    investment.status = 'ACTIVE'
    investment.start_date = timezone.now()
    investment.end_date = timezone.now() + timezone.timedelta(days=investment.plan.duration_days)
    investment.save()
    
    # Update transaction status
    transaction = Transaction.objects.filter(
        user=investment.user,
        transaction_type='INVESTMENT',
        amount=investment.amount,
        status='PENDING'
    ).first()
    
    if transaction:
        transaction.status = 'COMPLETED'
        transaction.save()
    
    # Create notification
    Notification.objects.create(
        user=investment.user,
        notification_type='INVESTMENT',
        title='Investment Approved',
        message=f'Your investment of {investment.amount} in {investment.plan.name} plan has been approved.'
    )
    
    # Process referral bonuses
    try:
        user_profile = investment.user.profile
        if user_profile.referred_by:
            # Level 1 referral bonus
            referrer = user_profile.referred_by.user
            site_settings = SiteSettings.objects.first()
            
            if site_settings:
                level1_percentage = site_settings.referral_level1_percentage
                level2_percentage = site_settings.referral_level2_percentage
                level3_percentage = site_settings.referral_level3_percentage
            else:
                level1_percentage = 10
                level2_percentage = 5
                level3_percentage = 2
            
            # Level 1 bonus
            level1_bonus_amount = investment.amount * (level1_percentage / 100)
            level1_bonus = ReferralBonus.objects.create(
                user=referrer,
                referred_user=investment.user,
                level=1,
                amount=level1_bonus_amount
            )
            
            # Update referrer's balance
            referrer.profile.balance += level1_bonus_amount
            referrer.profile.save()
            
            # Create transaction record
            level1_transaction = Transaction.objects.create(
                user=referrer,
                transaction_type='REFERRAL',
                amount=level1_bonus_amount,
                status='COMPLETED',
                description=f"Level 1 referral bonus from {investment.user.username}'s investment"
            )
            
            level1_bonus.transaction = level1_transaction
            level1_bonus.save()
            
            # Create notification
            Notification.objects.create(
                user=referrer,
                notification_type='REFERRAL',
                title='Referral Bonus Received',
                message=f'You received a level 1 referral bonus of {level1_bonus_amount} from {investment.user.username}\'s investment.'
            )
            
            # Level 2 referral bonus
            if user_profile.referred_by.referred_by:
                level2_referrer = user_profile.referred_by.referred_by.user
                level2_bonus_amount = investment.amount * (level2_percentage / 100)
                
                level2_bonus = ReferralBonus.objects.create(
                    user=level2_referrer,
                    referred_user=investment.user,
                    level=2,
                    amount=level2_bonus_amount
                )
                
                # Update referrer's balance
                level2_referrer.profile.balance += level2_bonus_amount
                level2_referrer.profile.save()
                
                # Create transaction record
                level2_transaction = Transaction.objects.create(
                    user=level2_referrer,
                    transaction_type='REFERRAL',
                    amount=level2_bonus_amount,
                    status='COMPLETED',
                    description=f"Level 2 referral bonus from {investment.user.username}'s investment"
                )
                
                level2_bonus.transaction = level2_transaction
                level2_bonus.save()
                
                # Create notification
                Notification.objects.create(
                    user=level2_referrer,
                    notification_type='REFERRAL',
                    title='Referral Bonus Received',
                    message=f'You received a level 2 referral bonus of {level2_bonus_amount} from {investment.user.username}\'s investment.'
                )
                
                # Level 3 referral bonus
                if user_profile.referred_by.referred_by.referred_by:
                    level3_referrer = user_profile.referred_by.referred_by.referred_by.user
                    level3_bonus_amount = investment.amount * (level3_percentage / 100)
                    
                    level3_bonus = ReferralBonus.objects.create(
                        user=level3_referrer,
                        referred_user=investment.user,
                        level=3,
                        amount=level3_bonus_amount
                    )
                    
                    # Update referrer's balance
                    level3_referrer.profile.balance += level3_bonus_amount
                    level3_referrer.profile.save()
                    
                    # Create transaction record
                    level3_transaction = Transaction.objects.create(
                        user=level3_referrer,
                        transaction_type='REFERRAL',
                        amount=level3_bonus_amount,
                        status='COMPLETED',
                        description=f"Level 3 referral bonus from {investment.user.username}'s investment"
                    )
                    
                    level3_bonus.transaction = level3_transaction
                    level3_bonus.save()
                    
                    # Create notification
                    Notification.objects.create(
                        user=level3_referrer,
                        notification_type='REFERRAL',
                        title='Referral Bonus Received',
                        message=f'You received a level 3 referral bonus of {level3_bonus_amount} from {investment.user.username}\'s investment.'
                    )
    except Exception as e:
        # Log the error but continue with the investment approval
        print(f"Error processing referral bonuses: {str(e)}")
    
    messages.success(request, f"Investment {investment.investment_id} has been approved successfully.")
    return redirect('dashboard:admin_investment_detail', investment_id=investment.investment_id)

@staff_member_required
def admin_reject_investment(request, investment_id):
    """
    Reject an investment.
    """
    investment = get_object_or_404(Investment, investment_id=investment_id)
    
    if investment.status != 'PENDING':
        messages.error(request, "This investment is not pending approval.")
        return redirect('dashboard:admin_investment_detail', investment_id=investment.investment_id)
    
    # Update investment status
    investment.status = 'CANCELLED'
    investment.save()
    
    # Update transaction status
    transaction = Transaction.objects.filter(
        user=investment.user,
        transaction_type='INVESTMENT',
        amount=investment.amount,
        status='PENDING'
    ).first()
    
    if transaction:
        transaction.status = 'FAILED'
        transaction.save()
    
    # Create notification
    Notification.objects.create(
        user=investment.user,
        notification_type='INVESTMENT',
        title='Investment Rejected',
        message=f'Your investment of {investment.amount} in {investment.plan.name} plan has been rejected.'
    )
    
    messages.success(request, f"Investment {investment.investment_id} has been rejected.")
    return redirect('dashboard:admin_investment_detail', investment_id=investment.investment_id)

@staff_member_required
def admin_withdrawals(request):
    """
    Display all withdrawal requests for admin management.
    """
    withdrawals = WithdrawalRequest.objects.all().order_by('-created_at')
    
    context = {
        'withdrawals': withdrawals,
    }
    
    return render(request, 'dashboard/admin/withdrawals.html', context)

@staff_member_required
def admin_approve_withdrawal(request, request_id):
    """
    Approve a withdrawal request.
    """
    withdrawal = get_object_or_404(WithdrawalRequest, request_id=request_id)
    
    if withdrawal.status != 'PENDING':
        messages.error(request, "This withdrawal request is not pending approval.")
        return redirect('dashboard:admin_withdrawals')
    
    if request.method == 'POST':
        transaction_hash = request.POST.get('transaction_hash', '')
        
        # Update withdrawal status
        withdrawal.status = 'COMPLETED'
        withdrawal.transaction_hash = transaction_hash
        withdrawal.save()
        
        # Update transaction status
        transaction = Transaction.objects.filter(
            user=withdrawal.user,
            transaction_type='WITHDRAWAL',
            amount=withdrawal.amount,
            status='PENDING'
        ).first()
        
        if transaction:
            transaction.status = 'COMPLETED'
            transaction.save()
        
        # Create notification
        Notification.objects.create(
            user=withdrawal.user,
            notification_type='WITHDRAWAL',
            title='Withdrawal Approved',
            message=f'Your withdrawal request for {withdrawal.amount} has been approved and processed.'
        )
        
        messages.success(request, f"Withdrawal request {withdrawal.request_id} has been approved and processed.")
        return redirect('dashboard:admin_withdrawals')
    
    context = {
        'withdrawal': withdrawal,
    }
    
    return render(request, 'dashboard/admin/approve_withdrawal.html', context)

@staff_member_required
def admin_reject_withdrawal(request, request_id):
    """
    Reject a withdrawal request.
    """
    withdrawal = get_object_or_404(WithdrawalRequest, request_id=request_id)
    
    if withdrawal.status != 'PENDING':
        messages.error(request, "This withdrawal request is not pending approval.")
        return redirect('dashboard:admin_withdrawals')
    
    if request.method == 'POST':
        notes = request.POST.get('notes', '')
        
        # Update withdrawal status
        withdrawal.status = 'REJECTED'
        withdrawal.notes = notes
        withdrawal.save()
        
        # Update transaction status
        transaction = Transaction.objects.filter(
            user=withdrawal.user,
            transaction_type='WITHDRAWAL',
            amount=withdrawal.amount,
            status='PENDING'
        ).first()
        
        if transaction:
            transaction.status = 'FAILED'
            transaction.save()
        
        # Refund the amount to user's balance
        withdrawal.user.profile.balance += withdrawal.amount
        withdrawal.user.profile.save()
        
        # Create notification
        Notification.objects.create(
            user=withdrawal.user,
            notification_type='WITHDRAWAL',
            title='Withdrawal Rejected',
            message=f'Your withdrawal request for {withdrawal.amount} has been rejected. Reason: {notes}'
        )
        
        messages.success(request, f"Withdrawal request {withdrawal.request_id} has been rejected.")
        return redirect('dashboard:admin_withdrawals')
    
    context = {
        'withdrawal': withdrawal,
    }
    
    return render(request, 'dashboard/admin/reject_withdrawal.html', context)

@staff_member_required
def admin_nfts(request):
    """
    Admin view for managing NFTs.
    """
    # Use raw SQL to get all NFTs ordered by created_at
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT id, name, description, image, price, category_id, creator_id, owner_id, status, created_at 
            FROM marketplace_nft 
            ORDER BY created_at DESC
        """)
        columns = [col[0] for col in cursor.description]
        nfts_raw = [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    # Convert raw SQL results to a usable format for the template
    nfts = []
    for nft_data in nfts_raw:
        nfts.append({
            'id': nft_data['id'],
            'name': nft_data['name'],
            'description': nft_data['description'],
            'image': nft_data['image'],
            'price': nft_data['price'],
            'status': nft_data['status'],
            'created_at': nft_data['created_at'],
            'category_id': nft_data['category_id'],
            'creator_id': nft_data['creator_id'],
            'owner_id': nft_data['owner_id']
        })
    
    context = {
        'nfts': nfts,
    }
    
    return render(request, 'dashboard/admin/nfts.html', context)

@staff_member_required
def admin_nft_detail(request, nft_id):
    """
    Display detailed information about a specific NFT for admin management.
    """
    nft = get_object_or_404(NFT, id=nft_id)
    transactions = NFTTransaction.objects.filter(nft=nft).order_by('-created_at')
    
    context = {
        'nft': nft,
        'transactions': transactions,
    }
    
    return render(request, 'dashboard/admin/nft_detail.html', context)

@staff_member_required
def admin_settings(request):
    """
    Allow admin to manage site settings.
    """
    site_settings, created = SiteSettings.objects.get_or_create(id=1)
    
    if request.method == 'POST':
        # Update site settings
        site_settings.site_name = request.POST.get('site_name', '')
        site_settings.site_description = request.POST.get('site_description', '')
        site_settings.maintenance_mode = 'maintenance_mode' in request.POST
        site_settings.referral_level1_percentage = float(request.POST.get('referral_level1_percentage', 10))
        site_settings.referral_level2_percentage = float(request.POST.get('referral_level2_percentage', 5))
        site_settings.referral_level3_percentage = float(request.POST.get('referral_level3_percentage', 2))
        site_settings.minimum_withdrawal = float(request.POST.get('minimum_withdrawal', 0.001))
        site_settings.withdrawal_fee_percentage = float(request.POST.get('withdrawal_fee_percentage', 1))
        site_settings.contact_email = request.POST.get('contact_email', '')
        site_settings.support_phone = request.POST.get('support_phone', '')
        site_settings.wallet_address = request.POST.get('wallet_address', '')
        site_settings.save()
        
        messages.success(request, "Site settings have been updated successfully.")
        return redirect('dashboard:admin_settings')
    
    context = {
        'site_settings': site_settings,
    }
    
    return render(request, 'dashboard/admin/settings.html', context)

# API Views
class DashboardStatsAPIView(generics.RetrieveAPIView):
    """
    API view for retrieving dashboard statistics.
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def retrieve(self, request, *args, **kwargs):
        user = request.user
        
        # Get user's wallet
        try:
            wallet = Wallet.objects.get(user=user)
        except Wallet.DoesNotExist:
            wallet = Wallet.objects.create(user=user, address=f"0x{uuid.uuid4().hex[:40]}")
        
        # Calculate investments
        total_invested = Investment.objects.filter(user=user, status='active').aggregate(Sum('amount'))['amount__sum'] or 0
        total_profit = Profit.objects.filter(user=user).aggregate(Sum('amount'))['amount__sum'] or 0
        
        # Get counts
        active_investments = Investment.objects.filter(user=user, status='active').count()
        
        # Use raw SQL to get owned NFTs count
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT COUNT(*) FROM marketplace_nft 
                WHERE owner_id = %s
            """, [user.id])
            owned_nfts = cursor.fetchone()[0]
        
        referral_count = UserProfile.objects.filter(referred_by=user.profile).count()
        
        data = {
            'wallet_balance': float(wallet.balance),
            'total_invested': float(total_invested),
            'total_profit': float(total_profit),
            'active_investments': active_investments,
            'owned_nfts': owned_nfts,
            'referral_count': referral_count,
        }
        
        return JsonResponse(data)

class NotificationListAPIView(generics.ListAPIView):
    """
    API endpoint for listing user notifications.
    """
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user).order_by('-created_at')

class TransactionListAPIView(generics.ListAPIView):
    """
    API endpoint for listing user activities.
    """
    serializer_class = UserActivitySerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return UserActivity.objects.filter(user=self.request.user).order_by('-created_at')

@login_required
@require_POST
def clear_new_registration(request):
    """Clear the new_registration flag from the session."""
    if 'new_registration' in request.session:
        del request.session['new_registration']
        request.session.modified = True
    return JsonResponse({'status': 'success'})

@login_required
def update_notifications(request):
    """
    Update user notification preferences.
    """
    if request.method == 'POST':
        user_profile = request.user.profile
        
        # Update notification preferences
        user_profile.email_notifications = 'email_notifications' in request.POST
        user_profile.push_notifications = 'push_notifications' in request.POST
        user_profile.sms_notifications = 'sms_notifications' in request.POST
        user_profile.investment_notifications = 'investment_notifications' in request.POST
        user_profile.marketing_notifications = 'marketing_notifications' in request.POST
        user_profile.save()
        
        # Record user activity
        UserActivity.objects.create(
            user=request.user,
            activity_type='SETTINGS_UPDATE',
            description='User updated notification preferences',
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT')
        )
        
        messages.success(request, "Notification preferences updated successfully!")
        return redirect('dashboard:edit_profile')
    
    return redirect('dashboard:edit_profile')

@login_required
def change_password(request):
    """
    Allow users to change their password.
    """
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Important to keep the user logged in
            
            # Record user activity
            UserActivity.objects.create(
                user=request.user,
                activity_type='PASSWORD_CHANGE',
                description='User changed their password',
                ip_address=request.META.get('REMOTE_ADDR'),
                user_agent=request.META.get('HTTP_USER_AGENT')
            )
            
            messages.success(request, 'Your password was successfully updated!')
            return redirect('dashboard:profile')
        else:
            messages.error(request, 'Please correct the error below.')
    else:
        form = PasswordChangeForm(request.user)
    
    return render(request, 'dashboard/change_password.html', {
        'form': form
    })

@login_required
def kyc_verification(request):
    """
    Display KYC verification form and handle submission.
    """
    # Check if user already has KYC verification
    try:
        kyc = KYCVerification.objects.get(user=request.user)
        context = {
            'kyc': kyc,
        }
        return render(request, 'dashboard/kyc_status.html', context)
    except KYCVerification.DoesNotExist:
        pass
    
    if request.method == 'POST':
        # Create new KYC verification
        kyc = KYCVerification(
            user=request.user,
            full_name=request.POST.get('full_name'),
            date_of_birth=request.POST.get('date_of_birth'),
            address=request.POST.get('address'),
            city=request.POST.get('city'),
            state=request.POST.get('state'),
            country=request.POST.get('country'),
            postal_code=request.POST.get('postal_code'),
            id_type=request.POST.get('id_type'),
            id_number=request.POST.get('id_number'),
        )
        
        # Handle file uploads
        if 'id_front_image' in request.FILES:
            kyc.id_front_image = request.FILES['id_front_image']
        
        if 'id_back_image' in request.FILES:
            kyc.id_back_image = request.FILES['id_back_image']
        
        if 'selfie_with_id' in request.FILES:
            kyc.selfie_with_id = request.FILES['selfie_with_id']
        
        kyc.save()
        
        # Record user activity
        UserActivity.objects.create(
            user=request.user,
            activity_type='KYC_SUBMISSION',
            description='User submitted KYC verification documents',
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT')
        )
        
        messages.success(request, "Your KYC verification documents have been submitted successfully. We will review them shortly.")
        return redirect('dashboard:kyc_status')
    
    return render(request, 'dashboard/kyc_verification.html')

@login_required
def kyc_status(request):
    """
    Display KYC verification status.
    """
    try:
        kyc = KYCVerification.objects.get(user=request.user)
    except KYCVerification.DoesNotExist:
        return redirect('dashboard:kyc_verification')
    
    context = {
        'kyc': kyc,
    }
    
    return render(request, 'dashboard/kyc_status.html', context)

@staff_member_required
def admin_kyc_verifications(request):
    """
    Display all KYC verifications for admin management.
    """
    kyc_verifications = KYCVerification.objects.all().order_by('-created_at')
    
    context = {
        'kyc_verifications': kyc_verifications,
    }
    
    return render(request, 'dashboard/admin/kyc_verifications.html', context)

@staff_member_required
def admin_kyc_detail(request, kyc_id):
    """
    Display detailed information about a specific KYC verification for admin management.
    """
    kyc = get_object_or_404(KYCVerification, id=kyc_id)
    
    context = {
        'kyc': kyc,
    }
    
    return render(request, 'dashboard/admin/kyc_detail.html', context)

@staff_member_required
def admin_approve_kyc(request, kyc_id):
    """
    Approve a KYC verification.
    """
    kyc = get_object_or_404(KYCVerification, id=kyc_id)
    
    if kyc.status != 'PENDING':
        messages.error(request, "This KYC verification is not pending approval.")
        return redirect('dashboard:admin_kyc_detail', kyc_id=kyc.id)
    
    # Update KYC status
    kyc.status = 'APPROVED'
    kyc.save()
    
    # Create notification
    Notification.objects.create(
        user=kyc.user,
        notification_type='KYC',
        title='KYC Verification Approved',
        message='Your KYC verification has been approved. You now have full access to all platform features.'
    )
    
    messages.success(request, f"KYC verification for {kyc.user.username} has been approved.")
    return redirect('dashboard:admin_kyc_detail', kyc_id=kyc.id)

@staff_member_required
def admin_reject_kyc(request, kyc_id):
    """
    Reject a KYC verification.
    """
    kyc = get_object_or_404(KYCVerification, id=kyc_id)
    
    if kyc.status != 'PENDING':
        messages.error(request, "This KYC verification is not pending approval.")
        return redirect('dashboard:admin_kyc_detail', kyc_id=kyc.id)
    
    if request.method == 'POST':
        rejection_reason = request.POST.get('rejection_reason', '')
        
        # Update KYC status
        kyc.status = 'REJECTED'
        kyc.rejection_reason = rejection_reason
        kyc.save()
        
        # Create notification
        Notification.objects.create(
            user=kyc.user,
            notification_type='KYC',
            title='KYC Verification Rejected',
            message=f'Your KYC verification has been rejected. Reason: {rejection_reason}'
        )
        
        messages.success(request, f"KYC verification for {kyc.user.username} has been rejected.")
        return redirect('dashboard:admin_kyc_detail', kyc_id=kyc.id)
    
    context = {
        'kyc': kyc,
    }
    
    return render(request, 'dashboard/admin/reject_kyc.html', context)
