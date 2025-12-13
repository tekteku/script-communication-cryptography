# ChronoFinance Dashboard - Revolutionary Cryptography Visualization
import os
import json
import hashlib
import base64
from datetime import datetime, UTC
from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
import threading
import time

# Import our crypto system
from finance import (
    ChronoFinanceCrypto, SecurityLevel, KeyType, 
    AsymmetricKeyPair, SymmetricKey, SecureMessage,
    BLOCKCHAIN_AVAILABLE, HE_AVAILABLE
)

app = Flask(__name__)
app.config['SECRET_KEY'] = os.urandom(32).hex()
socketio = SocketIO(app, cors_allowed_origins="*")

# Global crypto instance and state
crypto_system = ChronoFinanceCrypto(security_level=SecurityLevel.CRITICAL)
system_state = {
    'institutions': {},
    'messages': [],
    'operations': [],
    'stats': {
        'total_encryptions': 0,
        'total_decryptions': 0,
        'total_signatures': 0,
        'total_verifications': 0,
        'active_keys': 0,
        'blockchain_anchors': 0
    }
}

def log_operation(op_type, details, status='success'):
    """Log a cryptographic operation"""
    operation = {
        'id': hashlib.sha256(f"{time.time()}{op_type}".encode()).hexdigest()[:12],
        'type': op_type,
        'details': details,
        'status': status,
        'timestamp': datetime.now(UTC).isoformat()
    }
    system_state['operations'].insert(0, operation)
    if len(system_state['operations']) > 100:
        system_state['operations'] = system_state['operations'][:100]
    
    # Emit real-time update
    socketio.emit('operation_update', operation)
    return operation

@app.route('/')
def dashboard():
    """Main dashboard view"""
    return render_template('dashboard.html')

@app.route('/api/status')
def get_status():
    """Get system status"""
    return jsonify({
        'status': 'operational',
        'security_level': crypto_system.security_level.name,
        'blockchain_available': BLOCKCHAIN_AVAILABLE,
        'he_available': HE_AVAILABLE,
        'stats': system_state['stats'],
        'institutions_count': len(system_state['institutions']),
        'messages_count': len(system_state['messages']),
        'timestamp': datetime.now(UTC).isoformat()
    })

@app.route('/api/institutions', methods=['GET', 'POST'])
def institutions():
    """Manage institutions"""
    if request.method == 'POST':
        data = request.json
        name = data.get('name', f'Institution-{len(system_state["institutions"]) + 1}')
        key_type = data.get('key_type', 'ECDSA-P384')
        
        try:
            keypair = crypto_system.generate_asymmetric_keypair(name, 5, key_type)
            
            institution_data = {
                'name': name,
                'key_id': keypair.metadata.key_id,
                'algorithm': keypair.metadata.algorithm,
                'security_level': keypair.metadata.security_level.name,
                'created_at': keypair.metadata.created_at,
                'expires_at': keypair.metadata.expires_at,
                'keypair': keypair  # Store for operations
            }
            
            system_state['institutions'][keypair.metadata.key_id] = institution_data
            system_state['stats']['active_keys'] += 1
            
            log_operation('KEY_GENERATION', {
                'institution': name,
                'algorithm': key_type,
                'key_id': keypair.metadata.key_id
            })
            
            return jsonify({
                'success': True,
                'institution': {
                    'name': name,
                    'key_id': keypair.metadata.key_id,
                    'algorithm': keypair.metadata.algorithm,
                    'security_level': keypair.metadata.security_level.name
                }
            })
        except Exception as e:
            log_operation('KEY_GENERATION', {'error': str(e)}, 'error')
            return jsonify({'success': False, 'error': str(e)}), 400
    
    # GET request - return all institutions (without private keys)
    institutions_list = [{
        'name': inst['name'],
        'key_id': inst['key_id'],
        'algorithm': inst['algorithm'],
        'security_level': inst['security_level'],
        'created_at': inst['created_at']
    } for inst in system_state['institutions'].values()]
    
    return jsonify({'institutions': institutions_list})

@app.route('/api/encrypt', methods=['POST'])
def encrypt_message():
    """Encrypt a financial message"""
    data = request.json
    sender_id = data.get('sender_id')
    recipient_id = data.get('recipient_id')
    message_data = data.get('message', {})
    enable_zkp = data.get('enable_zkp', True)
    enable_threshold = data.get('enable_threshold', True)
    
    if sender_id not in system_state['institutions'] or recipient_id not in system_state['institutions']:
        return jsonify({'success': False, 'error': 'Invalid sender or recipient'}), 400
    
    try:
        sender = system_state['institutions'][sender_id]
        recipient = system_state['institutions'][recipient_id]
        
        # Add metadata to message
        message_data['timestamp'] = datetime.now(UTC).isoformat()
        message_data['sender'] = sender['name']
        message_data['recipient'] = recipient['name']
        
        encrypted_message = crypto_system.create_secure_financial_message(
            sender['keypair'],
            recipient['keypair'].public_key,
            message_data,
            "financial_transaction",
            enable_zkp=enable_zkp,
            enable_he=False,
            enable_threshold=enable_threshold
        )
        
        # Store message
        msg_id = hashlib.sha256(f"{time.time()}".encode()).hexdigest()[:16]
        stored_msg = {
            'id': msg_id,
            'sender': sender['name'],
            'sender_id': sender_id,
            'recipient': recipient['name'],
            'recipient_id': recipient_id,
            'encrypted_message': encrypted_message,
            'created_at': datetime.now(UTC).isoformat(),
            'zkp_enabled': enable_zkp,
            'threshold_enabled': enable_threshold
        }
        system_state['messages'].insert(0, stored_msg)
        
        # Update stats
        system_state['stats']['total_encryptions'] += 1
        system_state['stats']['total_signatures'] += 1
        if enable_zkp:
            system_state['stats']['blockchain_anchors'] += 1
        
        log_operation('ENCRYPTION', {
            'message_id': msg_id,
            'sender': sender['name'],
            'recipient': recipient['name'],
            'zkp': enable_zkp,
            'threshold': enable_threshold
        })
        
        return jsonify({
            'success': True,
            'message_id': msg_id,
            'envelope': {
                'sender_key_id': encrypted_message.envelope['sender_key_id'],
                'temporal_anchor': encrypted_message.envelope['temporal_anchor'],
                'created_at': encrypted_message.envelope['created_at']
            },
            'security': {
                'encryption_scheme': encrypted_message.security_meta['encryption_scheme'],
                'zkp_enabled': encrypted_message.security_meta['zkp_enabled'],
                'threshold_enabled': encrypted_message.security_meta['threshold_enabled']
            }
        })
    except Exception as e:
        log_operation('ENCRYPTION', {'error': str(e)}, 'error')
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/decrypt', methods=['POST'])
def decrypt_message():
    """Decrypt a financial message"""
    data = request.json
    message_id = data.get('message_id')
    
    # Find message
    stored_msg = None
    for msg in system_state['messages']:
        if msg['id'] == message_id:
            stored_msg = msg
            break
    
    if not stored_msg:
        return jsonify({'success': False, 'error': 'Message not found'}), 404
    
    try:
        recipient = system_state['institutions'][stored_msg['recipient_id']]
        sender = system_state['institutions'][stored_msg['sender_id']]
        
        decrypted = crypto_system.decrypt_financial_message(
            stored_msg['encrypted_message'],
            recipient['keypair'].private_key,
            sender['keypair'].public_key
        )
        
        # Update stats
        system_state['stats']['total_decryptions'] += 1
        system_state['stats']['total_verifications'] += 1
        
        log_operation('DECRYPTION', {
            'message_id': message_id,
            'verified': decrypted['verified'],
            'zkp_verified': decrypted.get('zkp_verified')
        })
        
        return jsonify({
            'success': True,
            'data': decrypted['financial_data'],
            'verification': {
                'signature_verified': decrypted['verified'],
                'zkp_verified': decrypted.get('zkp_verified'),
                'blockchain_verified': decrypted.get('blockchain_verified')
            },
            'sender': decrypted['sender_id'],
            'security_level': decrypted['security_level']
        })
    except Exception as e:
        log_operation('DECRYPTION', {'error': str(e)}, 'error')
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/messages')
def get_messages():
    """Get all messages"""
    messages = [{
        'id': msg['id'],
        'sender': msg['sender'],
        'recipient': msg['recipient'],
        'created_at': msg['created_at'],
        'zkp_enabled': msg['zkp_enabled'],
        'threshold_enabled': msg['threshold_enabled']
    } for msg in system_state['messages']]
    
    return jsonify({'messages': messages})

@app.route('/api/operations')
def get_operations():
    """Get recent operations"""
    return jsonify({'operations': system_state['operations'][:50]})

@app.route('/api/generate-symmetric-key', methods=['POST'])
def generate_symmetric_key():
    """Generate a symmetric key"""
    data = request.json
    institution_id = data.get('institution_id')
    validity_hours = data.get('validity_hours', 24)
    algorithm = data.get('algorithm', 'AES-256-GCM')
    
    if institution_id not in system_state['institutions']:
        return jsonify({'success': False, 'error': 'Invalid institution'}), 400
    
    try:
        institution = system_state['institutions'][institution_id]
        sym_key = crypto_system.generate_symmetric_key(
            institution['name'],
            validity_hours,
            algorithm
        )
        
        log_operation('SYMMETRIC_KEY_GEN', {
            'institution': institution['name'],
            'algorithm': algorithm,
            'validity_hours': validity_hours
        })
        
        return jsonify({
            'success': True,
            'key_id': sym_key.metadata.key_id,
            'algorithm': sym_key.metadata.algorithm,
            'created_at': sym_key.metadata.created_at,
            'expires_at': sym_key.metadata.expires_at
        })
    except Exception as e:
        log_operation('SYMMETRIC_KEY_GEN', {'error': str(e)}, 'error')
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/blockchain-status')
def blockchain_status():
    """Get blockchain status"""
    try:
        block_height = crypto_system._get_current_block_height()
        return jsonify({
            'available': True,
            'block_height': block_height,
            'timestamp': datetime.now(UTC).isoformat()
        })
    except:
        return jsonify({
            'available': False,
            'block_height': None,
            'timestamp': datetime.now(UTC).isoformat()
        })

@socketio.on('connect')
def handle_connect():
    """Handle WebSocket connection"""
    emit('connected', {'status': 'connected', 'timestamp': datetime.now(UTC).isoformat()})

@socketio.on('request_stats')
def handle_stats_request():
    """Handle stats request via WebSocket"""
    emit('stats_update', system_state['stats'])

def background_stats_emitter():
    """Emit stats periodically"""
    while True:
        time.sleep(5)
        socketio.emit('stats_update', system_state['stats'])

if __name__ == '__main__':
    # Start background thread for stats
    stats_thread = threading.Thread(target=background_stats_emitter, daemon=True)
    stats_thread.start()
    
    print("🚀 ChronoFinance Dashboard starting...")
    print("📊 Access the dashboard at: http://localhost:5000")
    socketio.run(app, debug=True, port=5000, allow_unsafe_werkzeug=True)
