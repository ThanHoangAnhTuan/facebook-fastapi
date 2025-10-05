# Facebook Clone - Microservices Architecture

## Overview

FastAPI-based Facebook clone with microservices architecture for billion-user scale.

## Tech Stack

**Core**: FastAPI, MongoDB (Motor/uMongo), Redis, Kafka (FastStream)
**Background**: TaskIQ, RabbitMQ, Redis
**Observability**: OpenTelemetry, Elasticsearch, Prometheus, Jaeger
**Quality**: Black, isort, Ruff, mypy, pre-commit
**Config**: Poetry, Pydantic v2
**Deploy**: Docker, Kubernetes, CI/CD

## Structure

```
facebook-clone/
├── core/                    # Shared components
│   ├── config/             # DB, Redis, Kafka, TaskIQ configs
│   ├── exceptions/         # ApiException
│   ├── responses/          # ApiResponse
│   ├── models/             # Base models
│   └── utils/              # Common utilities
├── services/               # Microservices
│   ├── api_gateway/        # Request routing
│   ├── auth_service/       # Authentication
│   ├── user_service/       # User profiles
│   ├── post_service/       # Posts
│   ├── comment_service/    # Comments
│   ├── reaction_service/   # Likes/reactions
│   ├── friend_service/     # Social connections
│   ├── chat_service/       # Messaging
│   ├── media_service/      # File uploads
│   ├── notification_service/ # Alerts
│   ├── feed_service/       # News feeds
│   └── search_service/     # Search
└── infrastructure/         # Docker, K8s, CI/CD
```

**Service Template**: FastAPI app with models/, schemas/, routers/, tasks/

## Services (IDs 00-13)

| ID | Service | Domain | Routes |
|----|---------|--------|---------|
| 02 | API Gateway | Infrastructure | Request routing, auth, rate limiting |
| 03 | Auth | Security | `/auth/*` - Login, JWT, MFA, OAuth |
| 04 | User | Identity | `/users/*` - Profiles, settings, privacy |
| 05 | Post | Content | `/posts/*` - CRUD, drafts, sharing |
| 06 | Comment | Interaction | `/comments/*` - Threading, moderation |
| 07 | Reaction | Engagement | `/reactions/*` - Likes, emotions |
| 08 | Friend | Social | `/friends/*` - Connections, blocking |
| 09 | Chat | Communication | `/chat/*` - Messaging, groups |
| 10 | Media | Files | `/media/*` - Upload, processing, CDN |
| 11 | Notification | Alerts | `/notifications/*` - Push, email, SMS |
| 12 | Feed | Discovery | `/feed/*` - Personalized feeds |
| 13 | Search | Discovery | `/search/*` - Global search |

**Dependencies**: Auth → all services, User → most services, Media → Post/Chat/User

## Key Services Detail

### Search Service (ID: 13)

**Features**: Universal search, semantic/fuzzy/boolean matching, real-time indexing
**APIs**: `/search`, `/search/users`, `/search/posts`, `/search/hashtags`
**Models**: SearchIndex, SearchQuery, SearchResult, SearchAnalytics

### Auth Service (ID: 03)

**Features**: JWT, OAuth, MFA, sessions, RBAC
**APIs**: `/auth/login`, `/auth/register`, `/oauth/{provider}`, `/sessions`
**Security**: Brute force protection, device recognition, password policies
**Models**: User, Role, Permission, Session, Token, OAuthAccount

### Chat Service (ID: 09)

**Features**: Real-time messaging, WebSocket, E2E encryption, groups, attachments
**APIs**: `/conversations`, `/messages`, `/chat/ws`
**Security**: AES-256, perfect forward secrecy, message deletion
**Models**: ChatConversation, ChatMessage, ChatParticipant, ChatAttachment

## Additional Services

### Post Service (ID: 05)

**Features**: CRUD, drafts, media integration, hashtags, sharing, moderation
**APIs**: `/posts`, `/posts/drafts`, `/posts/{id}/share`
**Models**: Post, Comment, Media, Mention, Tag

### User Service (ID: 04)

**Features**: Profiles, settings, privacy controls, verification, analytics
**APIs**: `/users`, `/users/{id}/profile`, `/users/{id}/settings`
**Models**: User, Profile, Settings, Privacy, Block

### Other Services

- **Comment (06)**: Threading, moderation, mentions, media attachments
- **Reaction (07)**: Likes, emotions, engagement tracking
- **Friend (08)**: Requests, following, AI suggestions, blocking
- **Media (10)**: Upload, processing, CDN, thumbnails
- **Notification (11)**: Multi-channel (push/email/SMS/WebSocket), templates
- **Feed (12)**: Personalization, ML recommendations, trending

## Architecture

### Response Handling

**ApiResponse**: Standardized success format, metadata inclusion
**ApiException**: Error codes `[HTTP][ServiceID][ErrorSeq]` (e.g., `40103001`)

### Performance

**Latency**: <100ms API, <50ms DB, <5ms cache
**Throughput**: 100K+ RPS, 1M+ concurrent users
**Availability**: 99.9% uptime, <5min RTO, circuit breakers

### Database

**MongoDB**: Master-slave replication, read/write separation, sharding by user_id
**Indexing**: Primary (IDs), secondary (search), composite, text, TTL
**Cache**: Redis multi-level caching

### Design Patterns

**SOLID**, **DRY**, **KISS** principles
**Patterns**: Factory, Observer, Strategy, Repository, Circuit Breaker
**Architecture**: Clean Architecture, DDD, Event-Driven (Kafka), CQRS

### Implementation

**Code**: Type annotations, comprehensive docs, error handling
**Config**: Environment-specific, centralized, secret management
**Observability**: OpenTelemetry tracing, structured logging, metrics
**Security**: JWT, rate limiting, input sanitization, HTTPS, encryption

### CI/CD Pipeline

1. Source (Git) → 2. Build → 3. Test (>90% coverage) → 4. Security scan → 5. Package (Docker) → 6. Deploy (K8s) → 7. Monitor

### Testing Strategy

Unit (business logic), Integration (service interaction), Load (performance), Security (vulnerability assessment)
