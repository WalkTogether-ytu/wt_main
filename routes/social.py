from flask import Blueprint, request, session, jsonify, flash, redirect, url_for
from db import get_db_connection

social_bp = Blueprint('social', __name__)

# --- ARKADAŞ ARAMA VE EKLEME ---
@social_bp.route('/arkadas-ekle', methods=['POST'])
def arkadas_ekle():
    if 'user_id' not in session: return jsonify({'status': 'error', 'message': 'Giriş yapmalısınız'})
    
    target_username = request.form.get('username')
    sender_id = session['user_id']
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # 1. Kullanıcı var mı?
        cur.execute("SELECT user_id FROM users WHERE username = %s", (target_username,))
        target = cur.fetchone()
        
        if not target:
            return jsonify({'status': 'error', 'message': 'Kullanıcı bulunamadı.'})
        
        target_id = target[0]
        
        if target_id == sender_id:
            return jsonify({'status': 'error', 'message': 'Kendinizi ekleyemezsiniz.'})

        # 2. Zaten arkadaş mı veya istek var mı?
        cur.execute("""
            SELECT status FROM friendships 
            WHERE (requester_id = %s AND addressee_id = %s) 
               OR (requester_id = %s AND addressee_id = %s)
        """, (sender_id, target_id, target_id, sender_id))
        existing = cur.fetchone()
        
        if existing:
            return jsonify({'status': 'error', 'message': f'Zaten ilişki var: {existing[0]}'})

        # 3. İstek Gönder
        cur.execute("INSERT INTO friendships (requester_id, addressee_id, status) VALUES (%s, %s, 'pending')", (sender_id, target_id))
        conn.commit()
        return jsonify({'status': 'success', 'message': 'İstek gönderildi!'})
        
    except Exception as e:
        conn.rollback()
        return jsonify({'status': 'error', 'message': str(e)})
    finally:
        cur.close()
        conn.close()

# --- İSTEK KABUL ET / REDDET ---
@social_bp.route('/istek-yanitla', methods=['POST'])
def istek_yanitla():
    if 'user_id' not in session: return jsonify({'status': 'error'})
    
    data = request.get_json()
    friendship_id = data.get('id')
    action = data.get('action') # 'accept' veya 'reject'
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        if action == 'accept':
            cur.execute("UPDATE friendships SET status = 'accepted' WHERE friendship_id = %s", (friendship_id,))
        elif action == 'reject':
            cur.execute("DELETE FROM friendships WHERE friendship_id = %s", (friendship_id,))
            
        conn.commit()
        return jsonify({'status': 'success'})
    except Exception as e:
        conn.rollback()
        return jsonify({'status': 'error', 'message': str(e)})
    finally:
        cur.close()
        conn.close()