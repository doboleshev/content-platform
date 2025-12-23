from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model
from django.utils import timezone
from .models import Post, Subscription
from .serializers import (
    UserRegistrationSerializer,
    UserSerializer,
    PostSerializer,
    SubscriptionSerializer
)
import stripe
from django.conf import settings

User = get_user_model()
if settings.STRIPE_SECRET_KEY:
    stripe.api_key = settings.STRIPE_SECRET_KEY


class PostListCreateView(generics.ListCreateAPIView):
    """Список и создание записей"""
    queryset = Post.objects.all()
    serializer_class = PostSerializer

    def get_queryset(self):
        """Фильтрация записей в зависимости от подписки"""
        user = self.request.user
        if user.is_authenticated and user.is_subscribed:
            return Post.objects.all()
        return Post.objects.filter(access_type=Post.FREE)

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class PostDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Детали, обновление и удаление записи"""
    queryset = Post.objects.all()
    serializer_class = PostSerializer

    def get_queryset(self):
        """Фильтрация записей в зависимости от подписки"""
        user = self.request.user
        if user.is_authenticated and user.is_subscribed:
            return Post.objects.all()
        return Post.objects.filter(access_type=Post.FREE)


@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    """Регистрация пользователя по номеру телефона"""
    serializer = UserRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({
            'user': UserSerializer(user).data,
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def profile(request):
    """Профиль текущего пользователя"""
    serializer = UserSerializer(request.user)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_checkout_session(request):
    """Создание сессии оплаты Stripe"""
    if not settings.STRIPE_SECRET_KEY:
        return Response(
            {'error': 'Stripe не настроен'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

    try:
        # Создаем checkout session в Stripe
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'usd',
                    'product_data': {
                        'name': 'Подписка на платный контент',
                    },
                    'unit_amount': 1000,  # $10.00 в центах
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=request.build_absolute_uri('/payment/success?session_id={CHECKOUT_SESSION_ID}'),
            cancel_url=request.build_absolute_uri('/payment/cancel'),
            metadata={
                'user_id': str(request.user.id),
            },
        )

        return Response({
            'checkout_url': checkout_session.url,
            'session_id': checkout_session.id,
        })
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([AllowAny])
def stripe_webhook(request):
    """Webhook для обработки событий Stripe"""
    if not settings.STRIPE_WEBHOOK_SECRET:
        return Response(
            {'error': 'Stripe webhook secret not configured'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
    
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
    endpoint_secret = settings.STRIPE_WEBHOOK_SECRET

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, endpoint_secret
        )
    except ValueError:
        return Response({'error': 'Invalid payload'}, status=status.HTTP_400_BAD_REQUEST)
    except stripe.error.SignatureVerificationError:
        return Response({'error': 'Invalid signature'}, status=status.HTTP_400_BAD_REQUEST)

    # Обработка события
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        user_id = session['metadata'].get('user_id')
        
        if user_id:
            try:
                user = User.objects.get(id=user_id)
                # Активируем подписку на 30 дней
                from datetime import timedelta
                user.is_subscribed = True
                user.subscription_expires_at = timezone.now() + timedelta(days=30)
                user.save()

                # Создаем запись о подписке
                Subscription.objects.create(
                    user=user,
                    stripe_payment_intent_id=session.get('payment_intent', ''),
                    amount=session['amount_total'] / 100,  # Конвертируем из центов
                    currency=session['currency'],
                    status='completed',
                    expires_at=user.subscription_expires_at,
                )
            except User.DoesNotExist:
                pass

    return Response({'status': 'success'})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_subscriptions(request):
    """Список подписок пользователя"""
    subscriptions = Subscription.objects.filter(user=request.user)
    serializer = SubscriptionSerializer(subscriptions, many=True)
    return Response(serializer.data)

