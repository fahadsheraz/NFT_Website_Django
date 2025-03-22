from django.urls import path
from . import views

app_name = 'investments'

urlpatterns = [
    path('', views.investment_plans, name='plans'),
    path('plan/<int:plan_id>/', views.plan_detail, name='plan_detail'),
    path('plan/<int:plan_id>/invest/', views.invest, name='invest'),
    path('my-investments/', views.my_investments, name='my_investments'),
    path('investment/<str:investment_id>/', views.investment_detail, name='investment_detail'),
    path('profits/', views.my_profits, name='profits'),
    path('withdraw/', views.withdraw, name='withdraw'),
    path('withdrawal-history/', views.withdrawal_history, name='withdrawal_history'),
    path('api/plans/', views.InvestmentPlanListAPIView.as_view(), name='api_plans'),
    path('api/investments/', views.InvestmentListAPIView.as_view(), name='api_investments'),
    path('api/profits/', views.ProfitListAPIView.as_view(), name='api_profits'),
] 