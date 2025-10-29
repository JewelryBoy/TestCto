import json
import hashlib
import html
from datetime import datetime, timedelta
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.conf import settings
from .models import Room, Message


class ChatConsumer(AsyncWebsocketConsumer):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.room_id = None
        self.room_group_name = None
        self.message_timestamps = []

    async def connect(self):
        self.room_id = self.scope['url_route']['kwargs']['room_id']
        self.room_group_name = f'room_{self.room_id}'

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        try:
            data = json.loads(text_data)
            nickname = data.get('nickname', 'Anonymous')
            message = data.get('message', '').strip()

            if not message:
                await self.send(text_data=json.dumps({
                    'type': 'error',
                    'message': 'Message cannot be empty'
                }))
                return

            if len(message) > 500:
                await self.send(text_data=json.dumps({
                    'type': 'error',
                    'message': 'Message too long (max 500 characters)'
                }))
                return

            if not self.check_rate_limit():
                await self.send(text_data=json.dumps({
                    'type': 'error',
                    'message': 'Rate limit exceeded. Please slow down.'
                }))
                return

            nickname = nickname[:32]
            sanitized_message = html.escape(message)

            ip_hash = self.get_ip_hash()

            message_obj = await self.save_message(
                self.room_id,
                nickname,
                sanitized_message,
                ip_hash
            )

            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'chat_message',
                    'message': sanitized_message,
                    'nickname': nickname,
                    'timestamp': message_obj.created_at.isoformat(),
                    'message_id': message_obj.id
                }
            )

        except json.JSONDecodeError:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'Invalid JSON'
            }))
        except Exception as e:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'An error occurred'
            }))

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            'type': 'message',
            'message': event['message'],
            'nickname': event['nickname'],
            'timestamp': event['timestamp'],
            'message_id': event['message_id']
        }))

    def check_rate_limit(self):
        now = datetime.now()
        cutoff = now - timedelta(seconds=5)
        self.message_timestamps = [ts for ts in self.message_timestamps if ts > cutoff]
        
        if len(self.message_timestamps) >= 5:
            return False
        
        self.message_timestamps.append(now)
        return True

    def get_ip_hash(self):
        forwarded_for = self.scope.get('headers', {})
        ip_address = None
        
        for header_name, header_value in self.scope.get('headers', []):
            if header_name == b'x-forwarded-for':
                ip_address = header_value.decode('utf-8').split(',')[0].strip()
                break
        
        if not ip_address:
            client = self.scope.get('client')
            if client:
                ip_address = client[0]
        
        if ip_address:
            salt = getattr(settings, 'SECRET_KEY', '')
            return hashlib.sha256(f"{ip_address}{salt}".encode()).hexdigest()
        
        return None

    @database_sync_to_async
    def save_message(self, room_id, nickname, content, ip_hash):
        room = Room.objects.get(id=room_id)
        return Message.objects.create(
            room=room,
            nickname=nickname,
            content=content,
            ip_hash=ip_hash
        )
