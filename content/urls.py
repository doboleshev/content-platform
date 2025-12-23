from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import views
from .serializers import CustomTokenObtainPairSerializer

urlpatterns = [
    # Аутентификация
    path('auth/register/', views.register, name='register'),
    path('auth/token/', TokenObtainPairView.as_view(serializer_class=CustomTokenObtainPairSerializer), name='token_obtain_pair'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/profile/', views.profile, name='profile'),

    # Записи
    path('posts/', views.PostListCreateView.as_view(), name='post-list-create'),
    path('posts/<int:pk>/', views.PostDetailView.as_view(), name='post-detail'),

    # Подписки
    path('subscriptions/checkout/', views.create_checkout_session, name='create-checkout'),
    path('subscriptions/my/', views.my_subscriptions, name='my-subscriptions'),
    path('subscriptions/webhook/', views.stripe_webhook, name='stripe-webhook'),
]

