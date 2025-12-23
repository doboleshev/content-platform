from rest_framework import serializers
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import Post, Subscription
import phonenumbers

User = get_user_model()


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Кастомный сериализатор для JWT токенов с phone_number"""
    
    username_field = 'phone_number'

    def validate(self, attrs):
        # Переименовываем phone_number в username для базового класса
        if 'phone_number' in attrs:
            attrs['username'] = attrs.pop('phone_number')
        return super().validate(attrs)


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Сериализатор для регистрации пользователя"""
    password = serializers.CharField(write_only=True, min_length=8)
    phone_number = serializers.CharField()

    class Meta:
        model = User
        fields = ('phone_number', 'password', 'username', 'email')

    def validate_phone_number(self, value):
        """Валидация номера телефона"""
        try:
            parsed = phonenumbers.parse(value, 'RU')
            if not phonenumbers.is_valid_number(parsed):
                raise serializers.ValidationError("Неверный номер телефона")
            return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
        except phonenumbers.NumberParseException:
            raise serializers.ValidationError("Неверный формат номера телефона")

    def create(self, validated_data):
        user = User.objects.create_user(
            phone_number=validated_data['phone_number'],
            password=validated_data['password'],
            username=validated_data.get('username', validated_data['phone_number']),
            email=validated_data.get('email', ''),
        )
        return user


class UserSerializer(serializers.ModelSerializer):
    """Сериализатор для пользователя"""
    class Meta:
        model = User
        fields = ('id', 'phone_number', 'username', 'email', 'is_subscribed', 'subscription_expires_at')
        read_only_fields = ('id', 'is_subscribed', 'subscription_expires_at')


class PostSerializer(serializers.ModelSerializer):
    """Сериализатор для записи"""
    author = UserSerializer(read_only=True)
    can_access = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = ('id', 'author', 'title', 'content', 'access_type', 'created_at', 'updated_at', 'can_access')
        read_only_fields = ('id', 'author', 'created_at', 'updated_at')

    def get_can_access(self, obj):
        """Проверка доступа к записи"""
        request = self.context.get('request')
        if obj.access_type == Post.FREE:
            return True
        if request and request.user.is_authenticated:
            return request.user.is_subscribed
        return False

    def to_representation(self, instance):
        """Скрытие контента для платных записей без доступа"""
        representation = super().to_representation(instance)
        if not representation['can_access'] and instance.access_type == Post.PAID:
            representation['content'] = 'Для просмотра этого контента необходима подписка'
        return representation


class SubscriptionSerializer(serializers.ModelSerializer):
    """Сериализатор для подписки"""
    user = UserSerializer(read_only=True)

    class Meta:
        model = Subscription
        fields = ('id', 'user', 'amount', 'currency', 'status', 'created_at', 'expires_at')
        read_only_fields = ('id', 'user', 'created_at')
