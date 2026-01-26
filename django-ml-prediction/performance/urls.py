from django.urls import path
from .views import predict_performance, index

urlpatterns = [
    path('', index, name='index'),
    path('api/predict/', predict_performance, name='predict'),
]