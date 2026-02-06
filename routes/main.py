from flask import Blueprint, render_template, session, request
from db import get_db_connection

main_bp = Blueprint('main', __name__)

@main_bp.route('/', methods=['GET'])
def index():
    if 'user_id' not in session: return render_template('landing.html')

    user_id = session['user_id']
    user_city = session.get('city', 'İstanbul')
    
    conn = get_db_connection()
    cur = conn.cursor()

    # KULLANICI BİLGİSİ
    cur.execute("SELECT username, email, city, total_points, total_steps, created_at FROM users WHERE user_id = %s", (user_id,))
    user_info = cur.fetchone()

    # --- LİSTE 1: LİDERLİK İÇİN ŞEHİRLER (Tüm Kullanıcı Şehirleri) ---
    cur.execute("SELECT DISTINCT city FROM users ORDER BY city")
    sehirler_liderlik = [s[0] for s in cur.fetchall()]

    # --- LİSTE 2: KEŞFET İÇİN ŞEHİRLER (Sadece Aktif Etkinlik Olanlar) ---
    cur.execute("""
        SELECT DISTINCT r.city 
        FROM routes r 
        JOIN events e ON r.route_id = e.route_id
        WHERE e.is_active = TRUE AND e.event_date > NOW()
        ORDER BY r.city
    """)
    sehirler_kesfet = [s[0] for s in cur.fetchall()]

    # --- SEÇİLİ ŞEHİR MANTIĞI ---
    # Kullanıcı sayfayı yenilediğinde veya filtre seçtiğinde hangi şehir aktif olacak?
    url_city = request.args.get('city')

    if url_city:
        secilen_sehir = url_city
    elif user_city in sehirler_liderlik:
        secilen_sehir = user_city
    else:
        secilen_sehir = 'İstanbul'

    # LİDERLİK TABLOSU (Seçilen Şehre Göre)
    cur.callproc('get_city_leaderboard', [secilen_sehir])
    liderler = cur.fetchall()

    # 1. YÖNETTİĞİM
    cur.execute("""
        SELECT e.event_id, e.event_date, e.quota, e.verification_code, 
               r.route_name, r.start_point, r.end_point, r.difficulty_level, r.distance_km, r.map_data
        FROM events e JOIN routes r ON e.route_id = r.route_id
        WHERE e.organizer_id = %s AND e.is_active = TRUE
    """, (user_id,))
    aktif_etkinlik = cur.fetchone()

    # 2. KATILDIĞIM
    cur.execute("""
        SELECT e.event_id, r.route_name, e.event_date, e.quota, u.username, 
               r.distance_km, r.difficulty_level,
               (SELECT COUNT(*) FROM participants WHERE event_id=e.event_id),
               r.start_point, r.end_point, r.map_data,
               p.is_completed
        FROM participants p
        JOIN events e ON p.event_id = e.event_id JOIN routes r ON e.route_id = r.route_id JOIN users u ON e.organizer_id = u.user_id
        WHERE p.user_id = %s AND e.is_active = TRUE AND e.organizer_id != %s
        ORDER BY e.event_date ASC
    """, (user_id, user_id))
    katildigim_etkinlikler = cur.fetchall()

    # 3. GEÇMİŞ
    cur.execute("""
        SELECT e.event_id, r.route_name, e.event_date, r.distance_km, 
               CASE WHEN e.organizer_id = %s THEN 'Yönetici' ELSE 'Katılımcı' END as rol, p.is_completed
        FROM events e JOIN routes r ON e.route_id = r.route_id LEFT JOIN participants p ON e.event_id = p.event_id AND p.user_id = %s
        WHERE (e.organizer_id = %s OR p.user_id = %s) AND e.is_active = FALSE
        ORDER BY e.event_date DESC
    """, (user_id, user_id, user_id, user_id))
    gecmis_etkinlikler = cur.fetchall()

    # 4. KEŞFET (Seçilen şehre göre - Eğer o şehirde etkinlik yoksa boş gelir)
    cur.execute("""
        SELECT e.event_id, e.event_date, e.quota, r.route_name, r.distance_km, u.username, r.difficulty_level,
               (SELECT COUNT(*) FROM participants WHERE event_id=e.event_id), r.start_point, r.end_point, r.map_data
        FROM events e JOIN routes r ON e.route_id = r.route_id JOIN users u ON e.organizer_id = u.user_id
        WHERE r.city = %s AND e.is_active = TRUE AND e.event_date > NOW()
          AND e.organizer_id != %s 
          AND e.event_id NOT IN (SELECT event_id FROM participants WHERE user_id = %s)
        ORDER BY e.event_date ASC
    """, (secilen_sehir, user_id, user_id))
    kesfet_etkinlikler = cur.fetchall()

    # SOSYAL
    cur.execute("SELECT u.user_id, u.username, u.total_points FROM friendships f JOIN users u ON (f.requester_id = u.user_id OR f.addressee_id = u.user_id) WHERE (f.requester_id = %s OR f.addressee_id = %s) AND f.status = 'accepted' AND u.user_id != %s", (user_id, user_id, user_id))
    arkadaslar = cur.fetchall()
    cur.execute("SELECT f.friendship_id, u.username FROM friendships f JOIN users u ON f.requester_id = u.user_id WHERE f.addressee_id = %s AND f.status = 'pending'", (user_id,))
    istekler = cur.fetchall()
    cur.execute("SELECT i.invitation_id, u.username, r.route_name, e.event_date FROM event_invitations i JOIN users u ON i.sender_id = u.user_id JOIN events e ON i.event_id = e.event_id JOIN routes r ON e.route_id = r.route_id WHERE i.receiver_id = %s AND i.status = 'pending' AND e.event_date > NOW()", (user_id,))
    etkinlik_davetleri = cur.fetchall()
    
    # ROZETLER
    cur.execute("SELECT total_steps FROM users WHERE user_id = %s", (user_id,)); my_steps = cur.fetchone()[0]
    cur.execute("INSERT INTO user_badges (user_id, badge_id) SELECT %s, b.badge_id FROM badges b WHERE b.required_steps <= %s AND b.badge_id NOT IN (SELECT badge_id FROM user_badges WHERE user_id = %s)", (user_id, my_steps, user_id)); conn.commit()
    cur.execute("SELECT b.name, b.description, b.image_url FROM user_badges ub JOIN badges b ON ub.badge_id = b.badge_id WHERE ub.user_id = %s", (user_id,))
    kazanilan_rozetler = cur.fetchall()

    cur.close()
    conn.close()

    return render_template('dashboard.html', 
                           u=user_info, arkadaslar=arkadaslar, istekler=istekler,
                           yonettigim=aktif_etkinlik, katildiklarim=katildigim_etkinlikler, 
                           gecmis=gecmis_etkinlikler, kesfet=kesfet_etkinlikler,
                           # İki ayrı şehir listesi gönderiyoruz
                           sehirler_liderlik=sehirler_liderlik,
                           sehirler_kesfet=sehirler_kesfet,
                           secilen_sehir=secilen_sehir, 
                           etkinlik_davetleri=etkinlik_davetleri,
                           liderler=liderler, rozetler=kazanilan_rozetler)