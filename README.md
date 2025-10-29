# Anonymous Real-Time Chat Application

A Django-based anonymous real-time chat application using Django Channels for WebSocket support. No registration required - just create or join a room and start chatting!

## Features

- **Anonymous by Design**: No user accounts or registration required
- **Real-Time Messaging**: Powered by Django Channels and WebSockets
- **Random Nicknames**: Auto-generated nicknames (e.g., "blue-otter", "swift-eagle")
- **Room-Based**: Create rooms with unique UUIDs and share them with others
- **Rate Limiting**: Server-side rate limiting (5 messages per 5 seconds)
- **Message Validation**: Max 500 characters per message, HTML sanitization for XSS prevention
- **Auto-Reconnection**: Client-side reconnection logic with exponential backoff
- **Responsive UI**: Clean, modern interface that works on all devices

## Tech Stack

- Python 3.11+
- Django 5.0
- Django Channels 4.0
- Daphne (ASGI server)
- Redis (optional, for production channel layer)
- SQLite (default) or any Django-supported database

## Setup Instructions

### Prerequisites

- Python 3.11 or higher
- pip
- (Optional) Redis server for production

### Development Setup

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd <repository-directory>
   ```

2. **Create and activate a virtual environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Create environment file** (optional):
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

   Environment variables:
   - `DEBUG`: Set to `True` for development, `False` for production (default: `True`)
   - `SECRET_KEY`: Django secret key (default: auto-generated insecure key)
   - `REDIS_URL`: Redis connection URL for production (default: `None`, uses in-memory channel layer)
   - `ALLOWED_HOSTS`: Comma-separated list of allowed hosts (default: empty list)

5. **Run migrations**:
   ```bash
   python manage.py migrate
   ```

6. **Create a superuser** (optional, for admin access):
   ```bash
   python manage.py createsuperuser
   ```

7. **Run the development server**:
   ```bash
   python manage.py runserver
   ```

8. **Access the application**:
   - Main page: http://localhost:8000/
   - Admin panel: http://localhost:8000/admin/

## Usage

1. **Create a Room**: Visit the homepage and click "Create Room"
2. **Share the Room ID**: Copy the room ID from the URL and share it with others
3. **Start Chatting**: Messages are sent in real-time via WebSocket
4. **Change Nickname**: Edit your nickname in the input field (stored in session)

## WebSocket Notes

### Development
- Uses `InMemoryChannelLayer` by default
- WebSocket URL format: `ws://localhost:8000/ws/chat/<room_id>/`
- Suitable for single-server development

### Production
- Configure Redis for the channel layer by setting `REDIS_URL` environment variable
- Example: `REDIS_URL=redis://localhost:6379/0`
- Allows horizontal scaling with multiple Daphne workers

## Production Deployment

### Using Daphne

1. **Install production dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set environment variables**:
   ```bash
   export DEBUG=False
   export SECRET_KEY="your-secret-key-here"
   export REDIS_URL="redis://localhost:6379/0"
   export ALLOWED_HOSTS="yourdomain.com,www.yourdomain.com"
   ```

3. **Run migrations**:
   ```bash
   python manage.py migrate
   ```

4. **Collect static files**:
   ```bash
   python manage.py collectstatic
   ```

5. **Run Daphne**:
   ```bash
   daphne -b 0.0.0.0 -p 8000 chatproject.asgi:application
   ```

### Using Docker (Optional)

1. **Build the Docker image**:
   ```bash
   docker build -t chat-app .
   ```

2. **Run with docker-compose**:
   ```bash
   docker-compose up -d
   ```

   This will start:
   - The Django application (Daphne)
   - Redis server

## Management Commands

### Purge Old Rooms

Delete rooms and their messages older than N days:

```bash
python manage.py purge_old_rooms --days 30
```

This helps maintain database size by removing inactive rooms.

## Testing

Run the test suite:

```bash
python manage.py test
```

The test suite includes:
- Model tests (Room, Message)
- View tests (index, create_room, room)
- WebSocket consumer tests (connect, send/receive, validation)

## Security Features

- **No Personal Data**: No user accounts, emails, or personal information stored
- **IP Hashing**: Optional IP address hashing (SHA256 with salt) for moderation
- **Rate Limiting**: Server-side rate limiting to prevent spam
- **XSS Prevention**: HTML sanitization on all user input
- **CSRF Protection**: Django CSRF protection on HTTP endpoints
- **Message Size Limits**: Max 500 characters per message
- **Nickname Limits**: Max 32 characters for nicknames

## Architecture

### Models

- **Room**: UUID-based rooms with creation timestamp
- **Message**: Messages with nickname, content, timestamp, and optional IP hash

### WebSocket Consumer

- **ChatConsumer**: Async WebSocket consumer handling:
  - Connection management (join/leave room groups)
  - Message validation and sanitization
  - Rate limiting per session
  - Persistence to database
  - Broadcasting to room participants

### Views

- **index**: Landing page to create or join rooms
- **create_room**: POST endpoint to create a new room
- **room**: Chat room page with message history

## Project Structure

```
chatproject/
├── chat/
│   ├── management/
│   │   └── commands/
│   │       └── purge_old_rooms.py
│   ├── migrations/
│   ├── templates/
│   │   └── chat/
│   │       ├── base.html
│   │       ├── index.html
│   │       └── room.html
│   ├── admin.py
│   ├── consumers.py
│   ├── models.py
│   ├── routing.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── chatproject/
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── manage.py
├── requirements.txt
└── README.md
```

## Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests to ensure everything works
5. Submit a pull request

## License

This project is provided as-is for educational and demonstration purposes.

## Troubleshooting

### WebSocket Connection Issues

- Ensure Daphne is running (not Django's runserver for production)
- Check that WebSocket URL uses correct protocol (`ws://` or `wss://`)
- Verify firewall/proxy settings allow WebSocket connections

### Redis Connection Issues

- Ensure Redis is running: `redis-cli ping` should return `PONG`
- Check `REDIS_URL` environment variable is set correctly
- For development, you can use in-memory channel layer (default)

### Database Issues

- Run migrations: `python manage.py migrate`
- For database errors, try deleting `db.sqlite3` and running migrations again

## Support

For issues, questions, or contributions, please open an issue on the repository.
