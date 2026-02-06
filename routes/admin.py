import os
from flask import Blueprint, render_template, request, session, redirect, url_for, flash, jsonify, current_app
from werkzeug.utils import secure_filename
from db import get_db_connection

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/admin/panel', methods=['GET'])
def panel():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Yetkisiz Giriş!', 'danger')
        return redirect(url_for('main.index'))

    conn = get_db_connection()
    cur = conn.cursor()

    # 1. Mevcut Rozetleri Çek
    cur.execute("SELECT badge_id, name, description, image_url, required_steps FROM badges ORDER BY required_steps ASC")
    rozetler = cur.fetchall()

    cur.close()
    conn.close()

    return render_template('admin_panel.html', rozetler=rozetler)

# --- ROZET İŞLEMLERİ ---
@admin_bp.route('/admin/rozet-ekle', methods=['POST'])
def rozet_ekle():
    # ... (Eski kodun aynısı) ...
    if session.get('role') != 'admin': return redirect(url_for('main.index'))
    name = request.form['name']; desc = request.form['description']; steps = request.form['required_steps']
    if 'image' not in request.files: flash('Resim yok', 'danger'); return redirect(url_for('admin.panel'))
    file = request.files['image']
    if file:
        filename = secure_filename(file.filename)
        os.makedirs(current_app.config['UPLOAD_FOLDER'], exist_ok=True)
        file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
        db_image_path = f"uploads/badges/{filename}"
        conn = get_db_connection(); cur = conn.cursor()
        cur.execute("INSERT INTO badges (name, description, image_url, required_steps) VALUES (%s, %s, %s, %s)", (name, desc, db_image_path, steps))
        conn.commit(); cur.close(); conn.close()
        flash('Rozet eklendi!', 'success')
    return redirect(url_for('admin.panel'))

@admin_bp.route('/admin/rozet-sil/<int:badge_id>')
def rozet_sil(badge_id):
    if session.get('role') != 'admin': return redirect(url_for('main.index'))
    conn = get_db_connection(); cur = conn.cursor()
    cur.execute("DELETE FROM badges WHERE badge_id = %s", (badge_id,)); conn.commit(); cur.close(); conn.close()
    flash('Silindi.', 'info'); return redirect(url_for('admin.panel'))

@admin_bp.route('/admin/rozet-guncelle', methods=['POST'])
def rozet_guncelle():
    if session.get('role') != 'admin': return redirect(url_for('main.index'))
    badge_id = request.form['badge_id']; name = request.form['name']; desc = request.form['description']; steps = request.form['required_steps']
    conn = get_db_connection(); cur = conn.cursor()
    cur.execute("UPDATE badges SET name=%s, description=%s, required_steps=%s WHERE badge_id=%s", (name, desc, steps, badge_id))
    conn.commit(); cur.close(); conn.close()
    flash('Güncellendi.', 'success'); return redirect(url_for('admin.panel'))

# --- ROTA İŞLEMLERİ ---
@admin_bp.route('/admin/hazir-rota-ciz')
def hazir_rota_ciz():
    if session.get('role') != 'admin': return redirect(url_for('main.index'))
    conn = get_db_connection(); cur = conn.cursor()
    cur.execute("SELECT route_id, route_name, city, distance_km FROM routes WHERE is_shared = TRUE ORDER BY route_id DESC")
    mevcut_rotalar = cur.fetchall(); cur.close(); conn.close()
    return render_template('admin_create_route.html', mevcut_rotalar=mevcut_rotalar)

@admin_bp.route('/admin/rota-kaydet-api', methods=['POST'])
def rota_kaydet_api():
    if session.get('role') != 'admin': return jsonify({'status': 'error'})
    data = request.get_json(); conn = get_db_connection(); cur = conn.cursor()
    try: cur.execute("INSERT INTO routes (creator_id, route_name, city, start_point, end_point, distance_km, difficulty_level, is_shared, map_data) VALUES (%s, %s, %s, %s, %s, %s, %s, TRUE, %s)", (session['user_id'], data['route_name'], data['city'], data['start'], data['end'], data['distance'], data['difficulty'], data['map_data'])); conn.commit(); return jsonify({'status': 'success'})
    except Exception as e: conn.rollback(); return jsonify({'status': 'error', 'message': str(e)})
    finally: cur.close(); conn.close()

@admin_bp.route('/admin/rota-sil/<int:route_id>')
def rota_sil(route_id):
    if session.get('role') != 'admin': return redirect(url_for('main.index'))
    conn = get_db_connection(); cur = conn.cursor()
    cur.execute("DELETE FROM routes WHERE route_id = %s", (route_id,)); conn.commit(); cur.close(); conn.close()
    flash('Rota silindi.', 'success'); return redirect(url_for('admin.hazir_rota_ciz'))