# 🏦 ChronoFinance Cryptography System

![Security Level](https://img.shields.io/badge/Security-CRITICAL-red)
![Python](https://img.shields.io/badge/Python-3.10+-blue)
![License](https://img.shields.io/badge/License-MIT-green)

## Revolutionary Financial Communication Cryptography

ChronoFinance is a cutting-edge cryptographic system designed for secure financial communications between institutions. It combines multiple advanced cryptographic techniques to provide unparalleled security.

![Dashboard Preview](https://via.placeholder.com/800x400/0a0e17/3b82f6?text=ChronoFinance+Dashboard)

## ✨ Features

### 🔐 Multi-Algorithm Encryption
- **AES-256-GCM** - Military-grade symmetric encryption
- **RSA-4096** - Traditional asymmetric encryption
- **ECDSA-P384** - Elliptic curve digital signatures
- **X25519** - Modern key exchange
- **Ed25519** - Fast digital signatures
- **ChaCha20-Poly1305** - High-performance encryption

### 🛡️ Advanced Security Features
- **Zero-Knowledge Proofs** - Verify data without revealing it
- **Threshold Cryptography** - Shamir's Secret Sharing (3-of-5)
- **Temporal Security** - Time-bound encryption with blockchain anchors
- **Hybrid Encryption** - Combined symmetric + asymmetric security

### ⛓️ Blockchain Integration
- Real-time block height anchoring
- Transaction proof of existence
- Temporal validation

### 📊 Revolutionary Dashboard
- Real-time operation monitoring
- Interactive encryption/decryption
- Institution management
- Beautiful animated UI with particles.js

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/tekteku/script-communication-cryptography.git
cd script-communication-cryptography

# Install dependencies
pip install -r requirements.txt

# Run the dashboard
python app.py
```

### Access the Dashboard
Open your browser and navigate to: `http://localhost:5000`

## 📁 Project Structure

```
├── finance.py          # Core cryptography system
├── app.py              # Flask dashboard server
├── requirements.txt    # Python dependencies
├── templates/
│   └── dashboard.html  # Dashboard UI
└── static/
    ├── css/
    │   └── dashboard.css   # Styling
    └── js/
        └── dashboard.js    # Frontend logic
```

## 🔧 Usage

### Command Line
```python
from finance import ChronoFinanceCrypto, SecurityLevel

# Initialize the crypto system
crypto = ChronoFinanceCrypto(security_level=SecurityLevel.CRITICAL)

# Generate institutional keypairs
fed_keys = crypto.generate_asymmetric_keypair("Federal Reserve Bank NY", 5, "ECDSA-P384")
ecb_keys = crypto.generate_asymmetric_keypair("European Central Bank", 5, "X25519")

# Create encrypted message
message = crypto.create_secure_financial_message(
    fed_keys,
    ecb_keys.public_key,
    {"amount": 500000000, "currency": "USD"},
    enable_zkp=True,
    enable_threshold=True
)

# Decrypt message
decrypted = crypto.decrypt_financial_message(
    message,
    ecb_keys.private_key,
    fed_keys.public_key
)
```

### Dashboard API

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/status` | GET | System status |
| `/api/institutions` | GET/POST | Manage institutions |
| `/api/encrypt` | POST | Encrypt messages |
| `/api/decrypt` | POST | Decrypt messages |
| `/api/messages` | GET | List messages |
| `/api/operations` | GET | Operation history |
| `/api/blockchain-status` | GET | Blockchain info |

## 🔒 Security Levels

| Level | Description |
|-------|-------------|
| STANDARD | Basic encryption |
| HIGH | Enhanced key derivation |
| CRITICAL | Maximum security + monitoring |
| QUANTUM_RESISTANT | Post-quantum ready |

## 📈 Dashboard Features

- **Real-time Statistics** - Track encryptions, decryptions, signatures
- **Institution Management** - Add and manage financial institutions
- **Secure Messaging** - Create and decrypt secure messages
- **Operation Feed** - Live cryptographic operation monitoring
- **Interactive Charts** - Visualize system activity
- **WebSocket Updates** - Real-time dashboard updates

## 🧪 Testing

```bash
# Run the demo
python finance.py
```

Expected output:
```
🏦 CHRONOFINANCE CRYPTOGRAPHY SYSTEM v2.0
============================================================
✓ Generated institutional keypair for: Federal Reserve Bank NY
✓ Generated institutional keypair for: European Central Bank
✓ Created encrypted financial message
✓ Successfully decrypted and verified message
  - Verified: True
  - ZKP Verified: True
  - Transaction amount: $500,000,000.00 USD
✓ Demonstrating threshold key recovery
  - Successfully reconstructed key from 3 out of 5 shares
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

MIT License - see LICENSE file for details.

## 🔗 Links

- [Documentation](https://github.com/tekteku/script-communication-cryptography/wiki)
- [Issues](https://github.com/tekteku/script-communication-cryptography/issues)
- [Releases](https://github.com/tekteku/script-communication-cryptography/releases)

---

<p align="center">
  <strong>🏦 ChronoFinance - Securing the Future of Financial Communication</strong>
</p>

<img width="1318" height="629" alt="image" src="https://github.com/user-attachments/assets/807da83d-5980-45d8-a867-47d8450fcb85" />
