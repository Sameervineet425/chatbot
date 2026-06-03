from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('specific/', views.specific, name='specific'),
    path('getResponse/', views.getResponse, name='getResponse'),
    path('accuracy/', views.accuracy_view, name='accuracy_view'),  # ✅ Accuracy view
]
