from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from db import get_db_connection
# YENİ EKLENEN: Şifreleme kütüphanesi
from werkzeug.security import generate_password_hash, check_password_hash

auth_bp = Blueprint('auth', __name__)

# --- KAYIT OL ---


@auth_bp.route('/kayit', methods=['POST'])
def kayit():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        raw_password = request.form['password']
        city = request.form['city'] # YENİ: Şehri al
        
        hashed_password = generate_password_hash(raw_password)
        
        conn = get_db_connection()
        cur = conn.cursor()
        
        try:
            # SQL GÜNCELLENDİ: city sütunu eklendi
            cur.execute("""
                INSERT INTO users (username, email, password, city, role, total_points, total_steps) 
                VALUES (%s, %s, %s, %s, 'user', 0, 0)
            """, (username, email, hashed_password, city))
            
            conn.commit()
            flash('Kayıt başarılı! Şimdi giriş yapabilirsiniz.', 'success')
        except Exception as e:
            conn.rollback()
            flash(f'Hata: Kullanıcı adı veya Email zaten var! ({e})', 'danger')
        finally:
            cur.close()
            conn.close()

    return redirect(url_for('main.index'))

# --- GİRİŞ YAP ---
@auth_bp.route('/giris', methods=['POST'])
def giris():
    if request.method == 'POST':
        username = request.form['username']
        password_input = request.form['password'] # Giriş formuna yazılan şifre
        
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Kullanıcıyı veritabanından çek (Şifresi hashli gelecek)
        cur.execute("SELECT user_id, username, role, password FROM users WHERE username = %s", (username,))
        user = cur.fetchone()
        
        cur.close()
        conn.close()
        
        # GÜVENLİK ADIMI 2: Şifre Kontrolü
        # check_password_hash(veritabanındaki_hash, girilen_saf_sifre)
        if user and check_password_hash(user[3], password_input):
            session['user_id'] = user[0]
            session['username'] = user[1]
            session['role'] = user[2]
            flash(f'Hoşgeldin {user[1]}!', 'success')
            return redirect(url_for('main.index')) 
        else:
            flash('Hata: Kullanıcı adı veya şifre yanlış!', 'danger')
            return redirect(url_for('main.index'))

    return redirect(url_for('main.index'))

# --- ÇIKIŞ YAP ---
@auth_bp.route('/cikis')
def cikis():
    session.clear()
    flash('Çıkış yapıldı.', 'info')
    return redirect(url_for('main.index'))