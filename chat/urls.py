from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('rooms', views.create_room, name='create_room'),
    path('r/<uuid:room_id>/', views.room, name='room'),
]
