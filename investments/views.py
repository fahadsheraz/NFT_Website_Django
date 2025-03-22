from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from rest_framework import generics, permissions
from .models import InvestmentPlan, Investment, Profit, WithdrawalRequest
from .serializers import InvestmentPlanSerializer, InvestmentSerializer, ProfitSerializer
from accounts.models import Transaction

def investment_plans(request):
    """
    Display all available investment plans.
    """
    plans = InvestmentPlan.objects.filter(is_active=True)
    
    context = {
        'plans': plans,
    }
    
    return render(request, 'investments/plans.html', context)

def plan_detail(request, plan_id):
    """
    Display detailed information about a specific investment plan.
    """
    plan = get_object_or_404(InvestmentPlan, id=plan_id, is_active=True)
    
    context = {
        'plan': plan,
    }
    
    return render(request, 'investments/plan_detail.html', context)

@login_required
def invest(request, plan_id):
    """
    Allow users to invest in a plan.
    """
    plan = get_object_or_404(InvestmentPlan, id=plan_id, is_active=True)
    
    if request.method == 'POST':
        amount = float(request.POST.get('amount', 0))
        
        # Validate investment amount
        if amount < plan.minimum_amount:
            messages.error(request, f"Minimum investment amount is {plan.minimum_amount}.")
            return redirect('investments:plan_detail', plan_id=plan.id)
        
        if amount > plan.maximum_amount:
            messages.error(request, f"Maximum investment amount is {plan.maximum_amount}.")
            return redirect('investments:plan_detail', plan_id=plan.id)
        
        # Create investment
        investment = Investment.objects.create(
            user=request.user,
            plan=plan,
            amount=amount,
            status='PENDING'
        )
        
        # Handle payment proof upload
        if 'payment_proof' in request.FILES:
            investment.payment_proof = request.FILES['payment_proof']
            investment.save()
        
        # Create transaction record
        Transaction.objects.create(
            user=request.user,
            transaction_type='INVESTMENT',
            amount=amount,
            status='PENDING',
            description=f"Investment in {plan.name} plan"
        )
        
        messages.success(request, f"Your investment of {amount} in {plan.name} plan has been submitted for approval.")
        return redirect('investments:investment_detail', investment_id=investment.investment_id)
    
    context = {
        'plan': plan,
    }
    
    return render(request, 'investments/invest.html', context)

@login_required
def my_investments(request):
    """
    Display all investments made by the current user.
    """
    investments = Investment.objects.filter(user=request.user).order_by('-created_at')
    
    context = {
        'investments': investments,
    }
    
    return render(request, 'investments/my_investments.html', context)

@login_required
def investment_detail(request, investment_id):
    """
    Display detailed information about a specific investment.
    """
    investment = get_object_or_404(Investment, investment_id=investment_id, user=request.user)
    profits = Profit.objects.filter(investment=investment).order_by('-profit_date')
    
    context = {
        'investment': investment,
        'profits': profits,
    }
    
    return render(request, 'investments/investment_detail.html', context)

@login_required
def my_profits(request):
    """
    Display all profits earned by the current user.
    """
    profits = Profit.objects.filter(user=request.user).order_by('-profit_date')
    
    # Calculate total profits
    total_profits = sum(profit.amount for profit in profits)
    
    context = {
        'profits': profits,
        'total_profits': total_profits,
    }
    
    return render(request, 'investments/profits.html', context)

@login_required
def withdraw(request):
    """
    Allow users to request a withdrawal.
    """
    if request.method == 'POST':
        amount = float(request.POST.get('amount', 0))
        wallet_address = request.POST.get('wallet_address', '')
        
        # Validate withdrawal amount
        if amount <= 0:
            messages.error(request, "Withdrawal amount must be greater than zero.")
            return redirect('investments:withdraw')
        
        # Check if user has enough balance
        if request.user.profile.balance < amount:
            messages.error(request, "You don't have enough balance for this withdrawal.")
            return redirect('investments:withdraw')
        
        # Create withdrawal request
        withdrawal = WithdrawalRequest.objects.create(
            user=request.user,
            amount=amount,
            wallet_address=wallet_address,
            status='PENDING'
        )
        
        # Create transaction record
        Transaction.objects.create(
            user=request.user,
            transaction_type='WITHDRAWAL',
            amount=amount,
            status='PENDING',
            description=f"Withdrawal request to {wallet_address}"
        )
        
        messages.success(request, f"Your withdrawal request for {amount} has been submitted for approval.")
        return redirect('investments:withdrawal_history')
    
    context = {
        'balance': request.user.profile.balance,
    }
    
    return render(request, 'investments/withdraw.html', context)

@login_required
def withdrawal_history(request):
    """
    Display all withdrawal requests made by the current user.
    """
    withdrawals = WithdrawalRequest.objects.filter(user=request.user).order_by('-created_at')
    
    context = {
        'withdrawals': withdrawals,
    }
    
    return render(request, 'investments/withdrawal_history.html', context)

# API Views
class InvestmentPlanListAPIView(generics.ListAPIView):
    """
    API endpoint for listing investment plans.
    """
    queryset = InvestmentPlan.objects.filter(is_active=True)
    serializer_class = InvestmentPlanSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class InvestmentListAPIView(generics.ListAPIView):
    """
    API endpoint for listing user investments.
    """
    serializer_class = InvestmentSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Investment.objects.filter(user=self.request.user)

class ProfitListAPIView(generics.ListAPIView):
    """
    API endpoint for listing user profits.
    """
    serializer_class = ProfitSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Profit.objects.filter(user=self.request.user)
