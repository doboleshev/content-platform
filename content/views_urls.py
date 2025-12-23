from django.urls import path
from django.views.generic import TemplateView
from . import views

urlpatterns = [
    path('', TemplateView.as_view(template_name='index.html'), name='home'),
    path('login/', TemplateView.as_view(template_name='login.html'), name='login'),
    path('register/', TemplateView.as_view(template_name='register.html'), name='register'),
    path('posts/', TemplateView.as_view(template_name='posts.html'), name='posts'),
    path('posts/create/', TemplateView.as_view(template_name='create_post.html'), name='create-post'),
    path('subscription/', TemplateView.as_view(template_name='subscription.html'), name='subscription'),
    path('payment/success/', TemplateView.as_view(template_name='payment_success.html'), name='payment-success'),
    path('payment/cancel/', TemplateView.as_view(template_name='payment_cancel.html'), name='payment-cancel'),
    path('profile/', TemplateView.as_view(template_name='profile.html'), name='profile'),
]


