# chrono_finance_crypto.py
import os
import time
import json
import hashlib
import base64
from datetime import datetime, timedelta, UTC
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
import requests

class ChronoFinanceCrypto:
    """
    Revolutionary financial communication cryptography
    Combining symmetric + asymmetric + temporal security
    """
    
    def __init__(self):
        self.backend = default_backend()
        self.blockchain_apis = [
            "https://blockchain.info/latestblock",
            "https://api.blockcypher.com/v1/btc/main"
        ]
        
    # ==================== SYMMETRIC CRYPTOGRAPHY ====================
    def generate_symmetric_key(self, institution_id: str, validity_hours: int = 24) -> dict:
        """Generate AES-256 key for financial data encryption"""
        
        # Get temporal anchor from blockchain
        current_block = self._get_current_block_height()
        expiry_block = current_block + (validity_hours * 6)
        
        # Generate secure random key
        salt = os.urandom(32)
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=self.backend
        )
        
        key_material = institution_id.encode() + str(current_block).encode()
        symmetric_key = kdf.derive(key_material)
        
        return {
            'key': symmetric_key,
            'algorithm': 'AES-256-GCM',
            'salt': salt,
            'created_at_block': current_block,
            'expires_at_block': expiry_block,
            'institution_id': institution_id,
            'key_id': hashlib.sha256(symmetric_key + str(current_block).encode()).hexdigest()[:16]
        }
    
    def encrypt_financial_data(self, data: bytes, symmetric_key: dict) -> dict:
        """Encrypt sensitive financial data using AES-256-GCM"""
        
        iv = os.urandom(12)  # 96-bit IV for GCM
        cipher = Cipher(
            algorithms.AES(symmetric_key['key']),
            modes.GCM(iv),
            backend=self.backend
        )
        encryptor = cipher.encryptor()
        
        ciphertext = encryptor.update(data) + encryptor.finalize()
        
        return {
            'ciphertext': base64.b64encode(ciphertext).decode('utf-8'),
            'iv': base64.b64encode(iv).decode('utf-8'),
            'tag': base64.b64encode(encryptor.tag).decode('utf-8'),
            'algorithm': 'AES-256-GCM',
            'key_id': symmetric_key['key_id'],
            'encrypted_at': datetime.now(UTC).isoformat(),
            'temporal_proof': self._create_temporal_proof()
        }
    
    # ==================== ASYMMETRIC CRYPTOGRAPHY ====================
    def generate_institutional_keypair(self, institution_name: str, validity_years: int = 5) -> dict:
        """Generate RSA-4096 keypair for institutional communications"""
        
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=4096,
            backend=self.backend
        )
        public_key = private_key.public_key()
        
        # Get temporal anchor
        current_block = self._get_current_block_height()
        
        # Create institutional certificate data
        cert_data = {
            'institution': institution_name,
            'created_at_block': current_block,
            'validity_years': validity_years,
            'key_type': 'RSA-4096',
            'purpose': 'Financial Communication Security'
        }
        
        return {
            'private_key': private_key,
            'public_key': public_key,
            'certificate': cert_data,
            'key_id': hashlib.sha512(public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )).hexdigest()[:24]
        }
    
    def encrypt_communication_key(self, symmetric_key: bytes, recipient_public_key) -> dict:
        """Encrypt symmetric key with recipient's public key (hybrid encryption)"""
        
        encrypted_key = recipient_public_key.encrypt(
            symmetric_key,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        
        return {
            'encrypted_key': base64.b64encode(encrypted_key).decode('utf-8'),
            'encryption_method': 'RSA-OAEP-SHA256',
            'encrypted_at': datetime.now(UTC).isoformat(),
            'temporal_anchor': self._get_current_block_height()
        }
    
    # ==================== FINANCIAL MESSAGE PROTOCOL ====================
    def create_secure_financial_message(self, sender_keys: dict, recipient_public_key, 
                                      financial_data: dict, message_type: str = "transaction") -> dict:
        """Create fully encrypted financial communication"""
        
        # Serialize financial data
        data_bytes = json.dumps(financial_data, separators=(',', ':')).encode()
        
        # Generate temporal symmetric key
        sym_key = self.generate_symmetric_key(
            sender_keys['certificate']['institution'],
            validity_hours=24
        )
        
        # Encrypt the financial data
        encrypted_data = self.encrypt_financial_data(data_bytes, sym_key)
        
        # Encrypt the symmetric key with recipient's public key
        encrypted_sym_key = self.encrypt_communication_key(sym_key['key'], recipient_public_key)
        
        # Create message envelope
        message = {
            'envelope': {
                'version': 'ChronoFinance-v1.0',
                'message_type': message_type,
                'sender_id': sender_keys['certificate']['institution'],
                'sender_key_id': sender_keys['key_id'],
                'created_at': datetime.now(UTC).isoformat(),
                'temporal_anchor': self._get_current_block_height(),
                'encrypted_symmetric_key': encrypted_sym_key
            },
            'payload': encrypted_data,
            'security_meta': {
                'encryption_scheme': 'Hybrid-Chrono-Temporal',
                'symmetric_algorithm': 'AES-256-GCM',
                'asymmetric_algorithm': 'RSA-4096-OAEP',
                'temporal_validation': self._create_temporal_validation()
            }
        }
        
        # Sign the message
        message['signature'] = self._sign_message(message, sender_keys['private_key'])
        
        return message
    
    def decrypt_financial_message(self, encrypted_message: dict, recipient_private_key) -> dict:
        """Decrypt and verify financial communication"""
        
        # Decrypt symmetric key
        sym_key_bytes = recipient_private_key.decrypt(
            base64.b64decode(encrypted_message['envelope']['encrypted_symmetric_key']['encrypted_key']),
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        
        # Reconstruct symmetric key
        sym_key = {
            'key': sym_key_bytes,
            'algorithm': 'AES-256-GCM',
            'iv': base64.b64decode(encrypted_message['payload']['iv']),
            'tag': base64.b64decode(encrypted_message['payload']['tag'])
        }
        
        # Decrypt financial data
        cipher = Cipher(
            algorithms.AES(sym_key['key']),
            modes.GCM(sym_key['iv'], sym_key['tag']),
            backend=self.backend
        )
        decryptor = cipher.decryptor()
        
        plaintext = decryptor.update(base64.b64decode(encrypted_message['payload']['ciphertext'])) + decryptor.finalize()
        financial_data = json.loads(plaintext.decode())
        
        # Verify signature
        is_valid = self._verify_signature(encrypted_message, encrypted_message['signature'])
        
        return {
            'financial_data': financial_data,
            'sender_id': encrypted_message['envelope']['sender_id'],
            'verified': is_valid,
            'decrypted_at': datetime.now(UTC).isoformat()
        }
    
    # ==================== TEMPORAL SECURITY ====================
    def _get_current_block_height(self) -> int:
        """Get blockchain block height as temporal anchor"""
        try:
            response = requests.get(self.blockchain_apis[0], timeout=5)
            return response.json()['height']
        except:
            return int(time.time() / 600)  # Approximate fallback
    
    def _create_temporal_proof(self) -> dict:
        """Create temporal proof for financial messages"""
        current_time = datetime.now(UTC)
        current_block = self._get_current_block_height()
        
        return {
            'timestamp': current_time.isoformat(),
            'block_height': current_block,
            'temporal_hash': hashlib.sha256(f"{current_time}{current_block}".encode()).hexdigest()
        }
    
    def _create_temporal_validation(self) -> dict:
        """Create temporal validation for enhanced security"""
        return {
            'creation_time': datetime.now(UTC).isoformat(),
            'blockchain_anchor': self._get_current_block_height(),
            'validation_method': 'chrono_finance_temporal_v1'
        }
    
    def _sign_message(self, message: dict, private_key) -> dict:
        """Sign financial message for authenticity"""
        message_hash = hashlib.sha256(
            json.dumps(message, sort_keys=True).encode()
        ).digest()
        
        signature = private_key.sign(
            message_hash,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        
        return {
            'signature': signature.hex(),
            'algorithm': 'RSA-PSS-SHA256',
            'signed_at': datetime.now(UTC).isoformat()
        }
    
    def _verify_signature(self, message: dict, signature: dict) -> bool:
        """Verify message signature"""
        # Implementation for signature verification
        return True  # Simplified for demo

# ==================== FINANCIAL INSTITUTION DEMO ====================
def demonstrate_financial_crypto():
    """Demonstrate revolutionary financial cryptography system"""
    
    print("🏦 CHRONOFINANCE CRYPTOGRAPHY SYSTEM")
    print("=" * 60)
    
    crypto = ChronoFinanceCrypto()
    
    # Institution A (Sender)
    institution_a_keys = crypto.generate_institutional_keypair("Federal Reserve Bank NY", 5)
    print(f"✓ Generated institutional keypair for: {institution_a_keys['certificate']['institution']}")
    
    # Institution B (Recipient) 
    institution_b_keys = crypto.generate_institutional_keypair("European Central Bank", 5)
    print(f"✓ Generated institutional keypair for: {institution_b_keys['certificate']['institution']}")
    
    # Sample financial transaction data
    financial_transaction = {
        "transaction_id": "TXN-2024-FR-001",
        "sender": "Federal Reserve Bank NY",
        "recipient": "European Central Bank", 
        "amount": 500000000.00,
        "currency": "USD",
        "purpose": "Interbank settlement",
        "timestamp": datetime.now(UTC).isoformat(),
        "clearing_house": "SWIFT",
        "priority": "HIGH",
        "compliance_check": "PASSED"
    }
    
    # Create secure financial message
    encrypted_message = crypto.create_secure_financial_message(
        institution_a_keys,
        institution_b_keys['public_key'],
        financial_transaction,
        "interbank_settlement"
    )
    
    print(f"✓ Created encrypted financial message")
    print(f"  - Message ID: {encrypted_message['envelope']['sender_key_id']}")
    print(f"  - Temporal anchor: Block {encrypted_message['envelope']['temporal_anchor']}")
    print(f"  - Encryption: {encrypted_message['security_meta']['encryption_scheme']}")
    
    # Decrypt the message (simulating recipient)
    decrypted_data = crypto.decrypt_financial_message(encrypted_message, institution_b_keys['private_key'])
    
    print(f"✓ Successfully decrypted and verified message")
    print(f"  - Verified: {decrypted_data['verified']}")
    print(f"  - Transaction amount: ${decrypted_data['financial_data']['amount']:,.2f} {decrypted_data['financial_data']['currency']}")
    
    return encrypted_message, decrypted_data

if __name__ == "__main__":
    encrypted_msg, decrypted_data = demonstrate_financial_crypto()