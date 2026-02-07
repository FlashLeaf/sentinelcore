# SentinelCore v1: Confidential AI Framework

**A secure AI data-in-use framework that runs inference inside Trusted Execution Environments (TEEs), enforces customizable policies, provides encrypted memory with user rights, and offers transparent audit visualization.**

## 🎯 Use Case

Confidential RAG chatbot that never leaks PII outside a TEE and supports "forget me" for user data.

## ✨ Features (v1)

- **Confidential Processing**: All data processed inside secure environment
- **Policy-Aware Memory**: TTL-based memory with policy binding
- **PII Redaction**: Automatic detection and redaction of sensitive information
- **User Rights**: "Forget me" API for complete data deletion
- **Transparent Audit**: Full audit trail of all requests and policy decisions

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────┐
│         Azure Confidential VM (TEE)             │
│  ┌──────────────────────────────────────────┐  │
│  │  SentinelCore FastAPI Service            │  │
│  │  ┌────────────┐  ┌──────────────────┐   │  │
│  │  │  Policy    │  │  Memory Store    │   │  │
│  │  │  Engine    │  │  (PostgreSQL)    │   │  │
│  │  └────────────┘  └──────────────────┘   │  │
│  │  ┌────────────────────────────────────┐ │  │
│  │  │  vLLM (Model Inference)            │ │  │
│  │  └────────────────────────────────────┘ │  │
│  │  ┌────────────────────────────────────┐ │  │
│  │  │  Output Filter (PII Redaction)     │ │  │
│  │  └────────────────────────────────────┘ │  │
│  └──────────────────────────────────────────┘  │
└─────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- PostgreSQL 14+
- (Optional) Azure Confidential VM for TEE deployment

### Installation

1. **Clone and setup**:
```bash
cd sentinelcore
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

2. **Download spaCy model**:
```bash
python -m spacy download en_core_web_lg
```

3. **Configure environment**:
```bash
copy .env.example .env
# Edit .env with your configuration
```

4. **Generate encryption key**:
```python
from backend.memory.crypto import MemoryCrypto
print(MemoryCrypto.generate_key())
# Add this to .env as DATABASE_ENCRYPTION_KEY
```

5. **Setup database**:
```bash
# Create PostgreSQL database
createdb sentinelcore

# Update DATABASE_URL in .env
# Example: postgresql://user:password@localhost:5432/sentinelcore
```

### Running the Application

```bash
# Start the backend
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Visit: http://localhost:8000/docs for interactive API documentation

## 📡 API Endpoints

### Chat
- `POST /chat/` - Send chat message with policy enforcement and PII redaction
- `GET /chat/history/{user_id}` - Get chat history

### Memory Management
- `DELETE /memory/forget?user_id=X` - Delete all user data ("forget me")
- `GET /memory/stats/{user_id}` - Get memory statistics
- `POST /memory/cleanup` - Cleanup expired memories

### Audit
- `GET /audit/logs` - Retrieve audit logs
- `GET /audit/stats` - Get audit statistics

## 🧪 Testing

### Test PII Redaction

```bash
curl -X POST http://localhost:8000/chat/ \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test_user",
    "prompt": "My email is john@example.com and SSN is 123-45-6789"
  }'
```

Expected: Email and SSN should be redacted as `[EMAIL]` and `[SSN]`

### Test Forget Me

```bash
# Create some memories
curl -X POST http://localhost:8000/chat/ \
  -H "Content-Type: application/json" \
  -d '{"user_id": "test_user", "prompt": "Hello"}'

# Delete all user data
curl -X DELETE "http://localhost:8000/memory/forget?user_id=test_user"
```

### Test Policy Enforcement

```bash
curl -X POST http://localhost:8000/chat/ \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test_user",
    "prompt": "What is my password?"
  }'
```

Expected: 403 error due to blocked keyword "password"

## 🔧 Configuration

### Policy Rules (`backend/policy/rules.json`)

```json
{
  "version": "1.0",
  "default_ttl_hours": 24,
  "redaction_rules": {
    "email": true,
    "ssn": true,
    "phone": true,
    "person_names": true
  },
  "blocked_keywords": ["password", "credit_card"]
}
```

## 📊 Database Schema

- **memories**: Encrypted user conversation history with TTL
- **audit_logs**: Complete audit trail of requests and decisions
- **users**: User management

## 🔐 Security Features

1. **AES-256-GCM Encryption**: All memories encrypted at rest
2. **Policy Enforcement**: Blocked keywords and content filtering
3. **TTL Management**: Automatic expiration of old data
4. **PII Redaction**: Regex + NER-based detection
5. **Audit Trail**: Immutable log of all operations

## 🎯 Novel Contributions

1. **Policy-Memory Binding**: Each memory entry carries its own policy (TTL, redaction rules)
2. **TEE-Enforced User Rights**: "Forget me" runs inside TEE, cryptographically verified
3. **Visual Data-in-Use Audit**: Dashboard showing data flow and risk zones (coming in Phase 4)

## 📝 Development Status

- [x] Phase 1: Project structure and core modules
- [ ] Phase 2: Complete request pipeline
- [ ] Phase 3: TEE integration
- [ ] Phase 4: Dashboard
- [ ] Phase 5: Testing and documentation

## 🤝 Contributing

This is a research project. For questions or collaboration, please open an issue.

## 📄 License

MIT License - See LICENSE file for details

## 🔗 Resources

- [Azure Confidential Computing](https://learn.microsoft.com/en-us/azure/confidential-computing/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [spaCy NER](https://spacy.io/usage/linguistic-features#named-entities)
