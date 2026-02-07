<div align="center">

# 🛡️ SentinelCore

### Confidential AI Framework with Policy-Aware Memory
**Built for Azure Confidential VMs with AMD SEV-SNP**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109.0-009688.svg)](https://fastapi.tiangolo.com)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED.svg)](https://www.docker.com/)
[![Status](https://img.shields.io/badge/Status-Stable-success.svg)]()

[**Live Demo**](http://localhost:8000) | [**Documentation**](docs/) | [**Research Paper**](docs/ACADEMIC_GUIDE.md)

</div>

---

## 📖 Overview

**SentinelCore** is a production-ready confidential AI framework designed to solve the privacy-utility paradox in GenAI. It enables organizations to run LLM workloads on sensitive data while maintaining:

1. **Confidentiality**: Data never leaves the Trusted Execution Environment (TEE) unencrypted.
2. **Control**: Fine-grained policies bound to individual memory objects.
3. **Transparency**: Complete, immutable audit trail of all AI decisions.
4. **Compliance**: Cryptographically verifiable "Right to be Forgotten" (GDPR).

---

## ✨ Key Features

| Feature | Description |
|---------|-------------|
| 🔒 **Confidential Computing** | Runs entirely inside TEE (Azure Confidential VMs) with AMD SEV-SNP attestation. |
| 🛡️ **Policy-Aware Memory** | Each memory entry carries its own policy (TTL, redaction rules), enabling fine-grained governance. |
| 🕵️ **PII Redaction** | Automated detection and redaction of Email, SSN, Phone, Credit Cards using Regex + NER. |
| 🧠 **Encrypted RAG** | Retrieval-Augmented Generation from AES-256-GCM encrypted memory. |
| 🗑️ **User Rights** | "Forget Me" API executes deletion inside TEE, verified cryptographically. |
| 👁️ **Transparent Audit** | Logs *decisions* (why a request was blocked/allowed), not just outcomes. |
| 📊 **Visual Dashboard** | Real-time monitoring of data flow, PII redactions, and policy violations. |

---

## 🏗️ Architecture

```mermaid
graph TD
    User[User Request] -->|HTTPS| API[FastAPI Gateway]
    
    subgraph TEE [Trusted Execution Environment]
        API --> Policy[Policy Engine]
        Policy -->|Allowed| RAG[RAG Retriever]
        RAG -->|Fetch Encrypted| DB[(Encrypted Memory)]
        DB -->|Return| RAG
        RAG -->|Context + Prompt| LLM[LLM Service]
        LLM -->|Raw Response| Filter[PII Redaction]
        Filter -->|Redacted Response| Audit[Audit Logger]
    end
    
    Audit -->|Log| LogDB[(Audit Logs)]
    Filter -->|Response| User
    
    style TEE fill:#f9f9f9,stroke:#333,stroke-width:2px
    style DB fill:#e1f5fe
    style LogDB fill:#e1f5fe
```

---

## 🚀 Quick Start

### 1. Installation

```bash
# Clone repository
git clone https://github.com/FlashLeaf/sentinelcore.git
cd sentinelcore

# Setup environment
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
# source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
python -m spacy download en_core_web_lg
```

### 2. Configuration

```bash
# Create .env file
copy .env.example .env

# Generate encryption key
python generate_key.py
# Copy the key to .env
```

### 3. Run Application

**Option A: Local Development**
```bash
# Start server
start.bat
# Or: python -m uvicorn backend.main:app --reload
```

**Option B: Docker (Recommended)**
```bash
docker-compose up -d
```

### 4. Access Dashboard

Visit **[http://localhost:8000](http://localhost:8000)** to see the visual dashboard.
API Documentation: **[http://localhost:8000/docs](http://localhost:8000/docs)**

---

## 🧪 Testing

We provide a comprehensive test suite (41+ tests).

```bash
# Run all tests
pytest tests/ -v

# Run 15-minute demo script
demo_quick.bat
```

See [Testing Guide](tests/README.md) for more details.

---

## 🎓 Novel Contributions

SentinelCore introduces three novel concepts for confidential AI:

1.  **Policy-Memory Binding**: Unlike global policies, we bind lifecycle rules (TTL, redaction) to *individual* data objects. This allows a "Strict" policy for financial data and "Open" policy for chat in the same system.
2.  **TEE-Enforced User Rights**: The "Forget Me" command is executed inside the secure enclave. The deletion is cryptographically verifiable, ensuring true GDPR compliance.
3.  **Transparent Data-in-Use Audit**: Most audit logs show "request succeded". SentinelCore logs *why* a policy was applied, enabling transparency without compromising privacy.

---

## 📚 Documentation

- [**Academic Guide**](docs/ACADEMIC_GUIDE.md): For researchers and professors.
- [**Azure Deployment**](docs/AZURE_DEPLOYMENT.md): Deploying to Confidential VMs.
- [**Dashboard Guide**](docs/DASHBOARD_GUIDE.md): Using the visual interface.
- [**Research Notebook**](docs/research_notebook.md): Design decisions and trade-offs.

---

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for details.

1. Fork the repo
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.

---

<div align="center">
  <sub>Built with ❤️ by SentinelCore Team</sub>
</div>
