
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import NFT, NFTTransaction
from accounts.models import Transaction
from investments.models import Investment, Profit
import decimal
from decimal import Decimal
from django.utils import timezone

@login_required
def buy_nft(request, nft_id):
    """
    Handle NFT purchase
    """
    nft = get_object_or_404(NFT, id=nft_id)
    
    # Check if NFT is available for purchase
    if nft.status != 'AVAILABLE':
        messages.error(request, "This NFT is not available for purchase.")
        return redirect('marketplace:nft_detail', nft_id=nft_id)
    
    # Check if user has enough balance
    if request.user.profile.balance < nft.price:
        messages.error(request, "You don't have enough balance to purchase this NFT.")
        return redirect('marketplace:nft_detail', nft_id=nft_id)
    
    if request.method == 'POST':
        try:
            # Record the previous owner
            previous_owner = nft.owner
            
            # Create transaction record
            transaction = NFTTransaction.objects.create(
                nft=nft,
                seller=nft.owner,
                buyer=request.user,
                transaction_type='BUY',
                price=nft.price,
                status='COMPLETED'
            )
            
            # Create a transaction in the user's account
            account_transaction = Transaction.objects.create(
                user=request.user,
                transaction_type='INVESTMENT',
                amount=nft.price,
                status='COMPLETED',
                description=f"Purchase of NFT: {nft.name}"
            )
            
            # Update user's balance
            request.user.profile.balance -= nft.price
            request.user.profile.save()
            
            # Update NFT ownership
            nft.previous_owner = previous_owner
            nft.owner = request.user
            nft.status = 'OWNED'
            nft.save()
            
            # Create investment record for this NFT
            investment = Investment.objects.create(
                user=request.user,
                amount=nft.price,
                status='ACTIVE',
                nft=nft,
                start_date=timezone.now(),
                end_date=timezone.now() + timezone.timedelta(days=30),  # 30-day investment period
                profit_rate=nft.profit_rate,
                description=f"Investment in NFT: {nft.name}"
            )
            
            # Calculate initial profit (if any)
            profit_amount = nft.price * (Decimal(nft.profit_rate) / Decimal(100))
            
            # Create initial profit record
            Profit.objects.create(
                user=request.user,
                investment=investment,
                amount=profit_amount,
                status='PENDING',
                description=f"Profit from NFT investment: {nft.name}",
                date=timezone.now() + timezone.timedelta(days=1)  # Profit available after 1 day
            )
            
            # Create notification for the user
            from dashboard.models import Notification
            Notification.objects.create(
                user=request.user,
                notification_type='INVESTMENT',
                title='NFT Purchase Successful',
                message=f'You have successfully purchased the NFT "{nft.name}" for ${nft.price}. You will earn {nft.profit_rate}% profit from this investment.'
            )
            
            # Record user activity
            from dashboard.models import UserActivity
            UserActivity.objects.create(
                user=request.user,
                activity_type='PURCHASE',
                description=f'Purchased NFT: {nft.name} for ${nft.price}'
            )
            
            messages.success(request, f"You have successfully purchased the NFT '{nft.name}' for ${nft.price}. You will earn {nft.profit_rate}% profit from this investment.")
            return redirect('marketplace:my_nfts')
        
        except Exception as e:
            messages.error(request, f"An error occurred during the purchase: {str(e)}")
            return redirect('marketplace:nft_detail', nft_id=nft_id)
    
    # GET request - show confirmation page
    context = {
        'nft': nft,
        'user_balance': request.user.profile.balance
    }
    
    return render(request, 'marketplace/buy_nft.html', context)
