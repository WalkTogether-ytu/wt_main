from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from db import get_db_connection
import random
import string
import json
from datetime import datetime, timedelta

events_bp = Blueprint('events', __name__)

# --- YARDIMCI: QR KOD ÜRETİCİ ---
def qr_kod_uret():
    harfler = string.ascii_uppercase + string.digits
    kod = ''.join(random.choice(harfler) for _ in range(4))
    return f"WALK-{kod}"

# --- YARDIMCI: ZAMAN ÇAKIŞMASI KONTROLÜ ---
def check_time_conflict(user_id, new_date_str):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        target_date = datetime.strptime(new_date_str, '%Y-%m-%dT%H:%M')
    except ValueError:
        target_date = datetime.strptime(new_date_str, '%Y-%m-%d %H:%M:%S')

    start_window = target_date - timedelta(hours=2)
    end_window = target_date + timedelta(hours=2)

    cur.execute("""
        SELECT COUNT(*)
        FROM events e
        LEFT JOIN participants p ON e.event_id = p.event_id
        WHERE (e.organizer_id = %s OR p.user_id = %s)
          AND e.is_active = TRUE
          AND e.event_date BETWEEN %s AND %s
    """, (user_id, user_id, start_window, end_window))
    
    conflict_count = cur.fetchone()[0]
    cur.close()
    conn.close()
    return conflict_count > 0

# --- SAYFA: ETKİNLİK OLUŞTURMA FORMU ---
@events_bp.route('/etkinlik-formu')
def etkinlik_formu():
    if 'user_id' not in session: return redirect(url_for('main.index'))
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT route_id, route_name FROM routes WHERE is_shared = TRUE")
    hazir_rotalar = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('create_event.html', hazir_rotalar=hazir_rotalar)
# --- İŞLEM: ETKİNLİK KAYDETME  ---
@events_bp.route('/etkinlik-kaydet', methods=['POST'])
def etkinlik_kaydet():
    if 'user_id' not in session: return jsonify({'status': 'error', 'message': 'Giriş yapmalısınız'})

    data = request.get_json()
    user_id = session['user_id']

    if check_time_conflict(user_id, data['date']):
        return jsonify({'status': 'error', 'message': 'Bu saatte başka bir etkinliğiniz var!'})

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        route_id = None
        if data['type'] == 'custom':
            cur.execute("""
                INSERT INTO routes (creator_id, route_name, city, start_point, end_point, distance_km, difficulty_level, is_shared, map_data)
                VALUES (%s, %s, %s, %s, %s, %s, %s, FALSE, %s) RETURNING route_id
            """, (user_id, data['route_name'], data['city'], data['start'], data['end'], 
                  data['distance'], data['difficulty'], data['map_data']))
            route_id = cur.fetchone()[0]
            
            if 'waypoints' in data and data['waypoints']:
                waypoints_list = json.loads(data['waypoints'])
                for wp in waypoints_list:
                    cur.execute("INSERT INTO waypoints (route_id, name, order_no, latitude, longitude) VALUES (%s, %s, %s, %s, %s)",
                                (route_id, wp['name'], wp['order'], wp['lat'], wp['lng']))
        else:
            route_id = data['route_id']

        verification_code = qr_kod_uret()

        # Etkinliği Oluştur
        cur.execute("""
            INSERT INTO events (route_id, organizer_id, event_date, quota, is_active, verification_code)
            VALUES (%s, %s, %s, %s, TRUE, %s) RETURNING event_id
        """, (route_id, user_id, data['date'], data['quota'], verification_code))
        
        new_event_id = cur.fetchone()[0]
        
        # Organizatör de artık FALSE (Tamamlamadı) başlıyor! ---
        # Böylece bitirince TRUE olunca Trigger çalışacak.
        cur.execute("""
            INSERT INTO participants (user_id, event_id, is_completed) 
            VALUES (%s, %s, FALSE) 
        """, (user_id, new_event_id))
        
        conn.commit()
        return jsonify({'status': 'success'})

    except Exception as e:
        conn.rollback()
        print(f"HATA: {e}")
        return jsonify({'status': 'error', 'message': str(e)})
    finally:
        cur.close()
        conn.close()

# --- ETKİNLİĞE KATIL ---
@events_bp.route('/etkinlige-katil/<int:event_id>')
def katil(event_id):
    if 'user_id' not in session: return redirect(url_for('main.index'))
    user_id = session['user_id']
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT event_date, quota, (SELECT COUNT(*) FROM participants WHERE event_id=%s) FROM events WHERE event_id=%s", (event_id, event_id))
        res = cur.fetchone()
        
        event_date_str = str(res[0])
        if check_time_conflict(user_id, event_date_str):
            flash('Hata: Bu saatte zaten başka bir etkinliğiniz var!', 'danger')
            return redirect(url_for('main.index'))

        if res[2] >= res[1]:
            flash('Hata: Kontenjan dolu!', 'danger')
            return redirect(url_for('main.index'))

        cur.execute("INSERT INTO participants (user_id, event_id) VALUES (%s, %s)", (user_id, event_id))
        conn.commit()
        flash('Etkinliğe katıldınız!', 'success')
    except Exception as e:
        conn.rollback()
        flash(f'Hata: {e}', 'danger')
    finally:
        cur.close()
        conn.close()
    return redirect(url_for('main.index'))

# --- QR KOD GİRME ---
@events_bp.route('/qr-kod-gir', methods=['POST'])
def qr_kod_gir():
    if 'user_id' not in session: return jsonify({'status': 'error'})
    data = request.get_json()
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT verify_attendance_by_qr(%s, %s, %s)", (session['user_id'], data['event_id'], data['code']))
    sonuc = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    if "Başarılı" in sonuc: return jsonify({'status': 'success', 'message': sonuc})
    else: return jsonify({'status': 'error', 'message': sonuc})
# --- ETKİNLİĞİ BİTİR VE PUANLA  ---
@events_bp.route('/etkinlik-bitir/<int:event_id>')
def etkinlik_bitir(event_id):
    if 'user_id' not in session: return redirect(url_for('main.index'))
    user_id = session['user_id']
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        # 1. Mesafeyi Al
        cur.execute("SELECT r.distance_km FROM events e JOIN routes r ON e.route_id = r.route_id WHERE e.event_id = %s AND e.organizer_id = %s", (event_id, user_id))
        res = cur.fetchone()
        if not res: return redirect(url_for('main.index'))
        
        mesafe = float(res[0])
        adim = int((mesafe * 1000) / 0.8)
        puan = int(adim / 1000) * 10 

        # 2. Puanları Dağıt (Trigger hariç mesafe puanları)
        # A) Tikli Katılımcılar
        cur.execute("""
            UPDATE users SET total_steps = total_steps + %s, total_points = total_points + %s 
            WHERE user_id IN (SELECT user_id FROM participants WHERE event_id = %s AND is_completed = TRUE AND user_id != %s)
        """, (adim, puan, event_id, user_id))
        
        # B) Organizatör (Her türlü alır)
        cur.execute("""
            UPDATE users SET total_steps = total_steps + %s, total_points = total_points + %s WHERE user_id = %s
        """, (adim, puan, user_id))
        
        # 3. Organizatörü de TAMAMLANDI yap (Ki Trigger çalışsın ve +10 puan daha versin!)
        cur.execute("UPDATE participants SET is_completed = TRUE WHERE event_id = %s AND user_id = %s", (event_id, user_id))
        
        # 4. Etkinliği Kapat
        cur.execute("UPDATE events SET is_active = FALSE WHERE event_id = %s", (event_id,))
        
        conn.commit()
        flash(f'Etkinlik bitti! {adim} adım ve {puan} puan dağıtıldı.(triger tetiklendi etkinlik bittiği için bonus +10 puan <3)', 'success')
    except Exception as e:
        conn.rollback()
        flash(f'Hata: {e}', 'danger')
    finally:
        cur.close()
        conn.close()
    return redirect(url_for('main.index'))

# --- DAVET ET (ZATEN DAVETLİYSE KONTROLÜ) ---
@events_bp.route('/davet-et', methods=['POST'])
def davet_et():
    data = request.get_json()
    sender_id = session['user_id']
    friend_id = data['friend_id']
    event_id = data['event_id']

    conn = get_db_connection()
    cur = conn.cursor()
    try:
        # 1. Kontrol: Bu kişi zaten etkinlikte mi?
        cur.execute("SELECT 1 FROM participants WHERE user_id = %s AND event_id = %s", (friend_id, event_id))
        if cur.fetchone():
            return jsonify({'status': 'error', 'message': 'Arkadaşınız zaten bu etkinliğe katılmış.'})

        # 2. Kontrol: Daha önce davet edilmiş mi?
        cur.execute("SELECT invitation_id, status FROM event_invitations WHERE event_id = %s AND sender_id = %s AND receiver_id = %s", 
                    (event_id, sender_id, friend_id))
        existing_invite = cur.fetchone()

        if existing_invite:
            inv_id, status = existing_invite
            if status == 'pending':
                return jsonify({'status': 'error', 'message': 'Zaten bekleyen bir daveti var.'})
            else:
                # Reddetmişse veya eski davetse GÜNCELLE ve tekrar 'pending' yap
                cur.execute("UPDATE event_invitations SET status = 'pending', sent_at = NOW() WHERE invitation_id = %s", (inv_id,))
                msg = 'Davet tekrar gönderildi.'
        else:
            # Hiç davet edilmemişse EKLE
            cur.execute("INSERT INTO event_invitations (event_id, sender_id, receiver_id, status) VALUES (%s, %s, %s, 'pending')", 
                        (event_id, sender_id, friend_id))
            msg = 'Davet gönderildi.'

        conn.commit()
        return jsonify({'status': 'success', 'message': msg})
    except Exception as e:
        conn.rollback()
        return jsonify({'status': 'error', 'message': str(e)})
    finally:
        conn.close()


# ---  KATILIMCI ATMA (KICK) ---
@events_bp.route('/katilimci-at', methods=['POST'])
def katilimci_at():
    if 'user_id' not in session: 
        return jsonify({'message': 'Giriş yapmalısınız.'})

    data = request.get_json()
    
    # GÜVENLİK KONTROLÜ: Veriler gelmiş mi?
    evt_id = data.get('event_id')
    usr_id = data.get('user_id')

    if not evt_id or not usr_id:
        return jsonify({'message': 'Hata: Eksik veri gönderildi (ID yok).'})

    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # Gelen verileri int() ile sayıya çeviriyoruz (None değilse)
        cur.execute("SELECT remove_participant_by_owner(%s, %s, %s)", 
                    (session['user_id'], int(evt_id), int(usr_id)))
        
        sonuc = cur.fetchone()[0]
        conn.commit()
    except Exception as e:
        conn.rollback()
        sonuc = f"Sunucu Hatası: {str(e)}"
    finally:
        cur.close()
        conn.close()
        
    return jsonify({'message': sonuc})

# --- DAVET YANITLA ---
@events_bp.route('/davet-yanitla', methods=['POST'])
def davet_yanitla():
    # (Bu kısım öncekiyle aynı, çakışma ve participant kontrolü içeriyor)
    if 'user_id' not in session: return jsonify({'status':'error'})
    data = request.get_json()
    inv_id, action, user_id = data['invitation_id'], data['action'], session['user_id']
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT e.event_id, e.event_date FROM event_invitations i JOIN events e ON i.event_id = e.event_id WHERE i.invitation_id = %s", (inv_id,))
        res = cur.fetchone()
        if not res: return jsonify({'status': 'error'})
        event_id, event_date = res[0], str(res[1])

        if action == 'reject':
            cur.execute("UPDATE event_invitations SET status = 'rejected' WHERE invitation_id = %s", (inv_id,))
            msg = "Reddedildi"
        elif action == 'accept':
            cur.execute("SELECT 1 FROM participants WHERE user_id = %s AND event_id = %s", (user_id, event_id))
            if cur.fetchone():
                cur.execute("DELETE FROM event_invitations WHERE invitation_id = %s", (inv_id,))
                conn.commit(); return jsonify({'status': 'success', 'message': 'Zaten katılımcısınız.'})
            
            if check_time_conflict(user_id, event_date):
                return jsonify({'status': 'error', 'message': 'Zaman çakışması!'})

            cur.execute("INSERT INTO participants (user_id, event_id) VALUES (%s, %s)", (user_id, event_id))
            cur.execute("UPDATE event_invitations SET status = 'accepted' WHERE invitation_id = %s", (inv_id,))
            msg = "Kabul edildi"
        conn.commit()
        return jsonify({'status': 'success', 'message': msg})
    except Exception as e: conn.rollback(); return jsonify({'status': 'error', 'message': str(e)})
    finally: cur.close(); conn.close()

# ... Diğer API'ler ve Silme işlemleri ...
@events_bp.route('/etkinlik-sil/<int:event_id>')
def etkinlik_sil(event_id):
    user_id = session['user_id']
    conn = get_db_connection(); cur = conn.cursor()
    cur.execute("DELETE FROM events WHERE event_id = %s AND organizer_id = %s", (event_id, user_id))
    conn.commit(); cur.close(); conn.close()
    return redirect(url_for('main.index'))

@events_bp.route('/etkinlikten-ayril/<int:event_id>')
def etkinlikten_ayril(event_id):
    user_id = session['user_id']
    conn = get_db_connection(); cur = conn.cursor()
    cur.execute("DELETE FROM participants WHERE user_id = %s AND event_id = %s", (user_id, event_id))
    conn.commit(); cur.close(); conn.close()
    return redirect(url_for('main.index'))

@events_bp.route('/api/get-route-details/<int:route_id>')
def get_route_details(route_id):
    if 'user_id' not in session: return jsonify({'status': 'error'})
    conn = get_db_connection(); cur = conn.cursor()
    cur.execute("SELECT map_data, start_point, end_point, distance_km FROM routes WHERE route_id = %s", (route_id,))
    r = cur.fetchone()
    if not r: return jsonify({'status': 'error'})
    cur.execute("SELECT name, latitude, longitude FROM waypoints WHERE route_id = %s ORDER BY order_no", (route_id,))
    wp = cur.fetchall(); cur.close(); conn.close()
    return jsonify({'status':'success', 'map_data': r[0], 'start': r[1], 'end': r[2], 'distance': r[3], 'waypoints': [{'name':w[0], 'lat':w[1], 'lng':w[2]} for w in wp]})

@events_bp.route('/api/katilimcilar/<int:event_id>')
def get_event_participants(event_id):
    if 'user_id' not in session: return jsonify([])
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT u.user_id, u.username, u.total_points, p.is_completed FROM participants p JOIN users u ON p.user_id = u.user_id WHERE p.event_id = %s", (event_id,))
    users = cur.fetchall()
    cur.close(); conn.close()
    return jsonify([{'id': u[0], 'username': u[1], 'points': u[2], 'completed': u[3]} for u in users])