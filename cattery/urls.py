from django.urls import path
from . import views
from . import admin_views


urlpatterns = [
    path('', views.home, name='home'),
    path('kat/<int:pk>/', views.cat_detail, name='cat_detail'),
    path('kat/<int:pk>/uitschrijven/', views.cat_unsubscribe, name='cat_unsubscribe'),
    path('account/profiel/', views.profile_view, name='profile'),
    path('account/inschrijvingen/', views.subscriptions_view, name='my_subscriptions'),
    path('admin/kat/<int:cat_id>/inschrijvingen/', admin_views.subscriptions_overview, name='admin_cat_subscriptions'),
]
