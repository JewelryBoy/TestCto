import uuid
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_http_methods
from .models import Room, Message


def index(request):
    return render(request, 'chat/index.html')


@require_http_methods(['POST'])
def create_room(request):
    room = Room.objects.create()
    return redirect('room', room_id=room.id)


def room(request, room_id):
    room_obj = get_object_or_404(Room, id=room_id)
    messages = room_obj.messages.all()
    return render(request, 'chat/room.html', {
        'room': room_obj,
        'messages': messages,
    })
