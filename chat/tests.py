from django.test import TestCase, Client
from django.urls import reverse
from channels.testing import WebsocketCommunicator
from channels.layers import get_channel_layer
from channels.db import database_sync_to_async
import json
from .models import Room, Message
from .consumers import ChatConsumer


class RoomModelTest(TestCase):
    def test_room_creation(self):
        room = Room.objects.create()
        self.assertIsNotNone(room.id)
        self.assertIsNotNone(room.created_at)

    def test_room_string_representation(self):
        room = Room.objects.create()
        self.assertEqual(str(room), str(room.id))


class MessageModelTest(TestCase):
    def setUp(self):
        self.room = Room.objects.create()

    def test_message_creation(self):
        message = Message.objects.create(
            room=self.room,
            nickname='TestUser',
            content='Test message'
        )
        self.assertEqual(message.room, self.room)
        self.assertEqual(message.nickname, 'TestUser')
        self.assertEqual(message.content, 'Test message')
        self.assertIsNotNone(message.created_at)

    def test_message_without_nickname(self):
        message = Message.objects.create(
            room=self.room,
            content='Anonymous message'
        )
        self.assertIsNone(message.nickname)

    def test_message_with_ip_hash(self):
        message = Message.objects.create(
            room=self.room,
            content='Message with IP',
            ip_hash='abcd1234'
        )
        self.assertEqual(message.ip_hash, 'abcd1234')


class ViewTest(TestCase):
    def setUp(self):
        self.client = Client()

    def test_index_view(self):
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'chat/index.html')

    def test_create_room(self):
        response = self.client.post(reverse('create_room'))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Room.objects.count(), 1)

    def test_room_view(self):
        room = Room.objects.create()
        response = self.client.get(reverse('room', kwargs={'room_id': room.id}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'chat/room.html')
        self.assertEqual(response.context['room'], room)

    def test_room_view_not_found(self):
        import uuid
        fake_id = uuid.uuid4()
        response = self.client.get(reverse('room', kwargs={'room_id': fake_id}))
        self.assertEqual(response.status_code, 404)


class ChatConsumerTest(TestCase):
    async def test_chat_consumer_connect(self):
        room = await database_sync_to_async(Room.objects.create)()
        communicator = WebsocketCommunicator(
            ChatConsumer.as_asgi(),
            f'/ws/chat/{room.id}/'
        )
        communicator.scope['url_route'] = {'kwargs': {'room_id': str(room.id)}}
        
        connected, _ = await communicator.connect()
        self.assertTrue(connected)
        
        await communicator.disconnect()

    async def test_chat_consumer_send_receive(self):
        room = await database_sync_to_async(Room.objects.create)()
        communicator = WebsocketCommunicator(
            ChatConsumer.as_asgi(),
            f'/ws/chat/{room.id}/'
        )
        communicator.scope['url_route'] = {'kwargs': {'room_id': str(room.id)}}
        
        connected, _ = await communicator.connect()
        self.assertTrue(connected)
        
        await communicator.send_json_to({
            'nickname': 'TestUser',
            'message': 'Hello, World!'
        })
        
        response = await communicator.receive_json_from()
        self.assertEqual(response['type'], 'message')
        self.assertEqual(response['nickname'], 'TestUser')
        self.assertIn('Hello, World!', response['message'])
        
        messages = await database_sync_to_async(list)(
            Message.objects.filter(room=room)
        )
        self.assertEqual(len(messages), 1)
        self.assertEqual(messages[0].nickname, 'TestUser')
        self.assertIn('Hello, World!', messages[0].content)
        
        await communicator.disconnect()

    async def test_chat_consumer_empty_message(self):
        room = await database_sync_to_async(Room.objects.create)()
        communicator = WebsocketCommunicator(
            ChatConsumer.as_asgi(),
            f'/ws/chat/{room.id}/'
        )
        communicator.scope['url_route'] = {'kwargs': {'room_id': str(room.id)}}
        
        connected, _ = await communicator.connect()
        self.assertTrue(connected)
        
        await communicator.send_json_to({
            'nickname': 'TestUser',
            'message': '   '
        })
        
        response = await communicator.receive_json_from()
        self.assertEqual(response['type'], 'error')
        
        await communicator.disconnect()

    async def test_chat_consumer_long_message(self):
        room = await database_sync_to_async(Room.objects.create)()
        communicator = WebsocketCommunicator(
            ChatConsumer.as_asgi(),
            f'/ws/chat/{room.id}/'
        )
        communicator.scope['url_route'] = {'kwargs': {'room_id': str(room.id)}}
        
        connected, _ = await communicator.connect()
        self.assertTrue(connected)
        
        await communicator.send_json_to({
            'nickname': 'TestUser',
            'message': 'a' * 501
        })
        
        response = await communicator.receive_json_from()
        self.assertEqual(response['type'], 'error')
        
        await communicator.disconnect()
