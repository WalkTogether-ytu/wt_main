-- ==========================================================
-- PROJE VERİTABANI OLUŞTURMA SENARYOSU 
-- ==========================================================

-- ==========================================
-- 1. BÖLÜM: KULLANICILAR (USERS)
-- ==========================================
CREATE SEQUENCE users_user_id_seq INCREMENT 1 START 1 MINVALUE 1 MAXVALUE 2147483647 CACHE 1;

CREATE TABLE users (
    user_id INTEGER NOT NULL DEFAULT nextval('users_user_id_seq'),
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'user',
    city VARCHAR(50) DEFAULT 'İstanbul',
    total_points INTEGER NOT NULL DEFAULT 0,
    total_steps INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- PRIMARY KEY
    CONSTRAINT pk_users PRIMARY KEY (user_id)
);
ALTER SEQUENCE users_user_id_seq OWNED BY users.user_id;
CREATE INDEX idx_user_city ON users(city);


-- ==========================================
-- 2. BÖLÜM: ROZETLER (BADGES)
-- ==========================================
CREATE SEQUENCE badges_badge_id_seq INCREMENT 1 START 1 MINVALUE 1 MAXVALUE 2147483647 CACHE 1;

CREATE TABLE badges (
    badge_id INTEGER NOT NULL DEFAULT nextval('badges_badge_id_seq'),
    name VARCHAR(50) NOT NULL,
    description VARCHAR(255),
    image_url VARCHAR(255),
    required_steps INTEGER NOT NULL CHECK (required_steps > 0),
    
    -- PRIMARY KEY
    CONSTRAINT pk_badges PRIMARY KEY (badge_id)
);
ALTER SEQUENCE badges_badge_id_seq OWNED BY badges.badge_id;


-- ==========================================
-- 3. BÖLÜM: KULLANICI ROZETLERİ (USER BADGES)
-- ==========================================
CREATE SEQUENCE user_badges_id_seq INCREMENT 1 START 1 MINVALUE 1 MAXVALUE 2147483647 CACHE 1;

CREATE TABLE user_badges (
    id INTEGER NOT NULL DEFAULT nextval('user_badges_id_seq'),
    user_id INTEGER NOT NULL,
    badge_id INTEGER NOT NULL,
    earned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- KISITLAMALAR (CONSTRAINTS)
    CONSTRAINT pk_user_badges PRIMARY KEY (id),
    CONSTRAINT uq_user_badge UNIQUE (user_id, badge_id),
    
    -- FOREIGN KEYS (İLİŞKİLER)
    CONSTRAINT fk_ub_user FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    CONSTRAINT fk_ub_badge FOREIGN KEY (badge_id) REFERENCES badges(badge_id) ON DELETE CASCADE
);
ALTER SEQUENCE user_badges_id_seq OWNED BY user_badges.id;


-- ==========================================
-- 4. BÖLÜM: ROTALAR (ROUTES)
-- ==========================================
CREATE SEQUENCE routes_route_id_seq INCREMENT 1 START 1 MINVALUE 1 MAXVALUE 2147483647 CACHE 1;

CREATE TABLE routes (
    route_id INTEGER NOT NULL DEFAULT nextval('routes_route_id_seq'),
    creator_id INTEGER NOT NULL,
    route_name VARCHAR(100) NOT NULL,
    city VARCHAR(50) NOT NULL,
    start_point VARCHAR(100) NOT NULL,
    end_point VARCHAR(100) NOT NULL,
    distance_km NUMERIC(5,2) NOT NULL CHECK (distance_km > 0),
    difficulty_level INTEGER NOT NULL CHECK (difficulty_level BETWEEN 1 AND 5),
    is_shared BOOLEAN DEFAULT FALSE,
    map_data TEXT,
    
    -- KISITLAMALAR
    CONSTRAINT pk_routes PRIMARY KEY (route_id),
    
    -- FOREIGN KEYS
    CONSTRAINT fk_routes_creator FOREIGN KEY (creator_id) REFERENCES users(user_id) ON DELETE CASCADE
);
ALTER SEQUENCE routes_route_id_seq OWNED BY routes.route_id;


-- ==========================================
-- 5. BÖLÜM: YOL NOKTALARI (WAYPOINTS)
-- ==========================================
CREATE SEQUENCE waypoints_waypoint_id_seq INCREMENT 1 START 1 MINVALUE 1 MAXVALUE 2147483647 CACHE 1;

CREATE TABLE waypoints (
    waypoint_id INTEGER NOT NULL DEFAULT nextval('waypoints_waypoint_id_seq'),
    route_id INTEGER NOT NULL,
    name VARCHAR(100) NOT NULL,
    order_no INTEGER NOT NULL CHECK (order_no > 0),
    latitude NUMERIC(9,6),
    longitude NUMERIC(9,6),
    
    -- KISITLAMALAR
    CONSTRAINT pk_waypoints PRIMARY KEY (waypoint_id),
    
    -- FOREIGN KEYS
    CONSTRAINT fk_waypoints_route FOREIGN KEY (route_id) REFERENCES routes(route_id) ON DELETE CASCADE
);
ALTER SEQUENCE waypoints_waypoint_id_seq OWNED BY waypoints.waypoint_id;


-- ==========================================
-- 6. BÖLÜM: ETKİNLİKLER (EVENTS)
-- ==========================================
CREATE SEQUENCE events_event_id_seq INCREMENT 1 START 1 MINVALUE 1 MAXVALUE 2147483647 CACHE 1;

CREATE TABLE events (
    event_id INTEGER NOT NULL DEFAULT nextval('events_event_id_seq'),
    route_id INTEGER NOT NULL,
    organizer_id INTEGER NOT NULL,
    event_date TIMESTAMP NOT NULL,
    quota INTEGER NOT NULL CHECK (quota > 0),
    is_active BOOLEAN DEFAULT TRUE,
    verification_code VARCHAR(20) UNIQUE,
    
    -- KISITLAMALAR
    CONSTRAINT pk_events PRIMARY KEY (event_id),
    
    -- FOREIGN KEYS
    CONSTRAINT fk_events_route FOREIGN KEY (route_id) REFERENCES routes(route_id) ON DELETE CASCADE,
    CONSTRAINT fk_events_organizer FOREIGN KEY (organizer_id) REFERENCES users(user_id) ON DELETE CASCADE
);
ALTER SEQUENCE events_event_id_seq OWNED BY events.event_id;
CREATE INDEX idx_event_date ON events(event_date);


-- ==========================================
-- 7. BÖLÜM: KATILIMCILAR (PARTICIPANTS)
-- ==========================================
CREATE SEQUENCE participants_participation_id_seq INCREMENT 1 START 1 MINVALUE 1 MAXVALUE 2147483647 CACHE 1;

CREATE TABLE participants (
    participation_id INTEGER NOT NULL DEFAULT nextval('participants_participation_id_seq'),
    user_id INTEGER NOT NULL,
    event_id INTEGER NOT NULL,
    joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_completed BOOLEAN DEFAULT FALSE,
    
    -- KISITLAMALAR
    CONSTRAINT pk_participants PRIMARY KEY (participation_id),
    CONSTRAINT uq_participant_event UNIQUE (user_id, event_id),
    
    -- FOREIGN KEYS
    CONSTRAINT fk_part_user FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    CONSTRAINT fk_part_event FOREIGN KEY (event_id) REFERENCES events(event_id) ON DELETE CASCADE
);
ALTER SEQUENCE participants_participation_id_seq OWNED BY participants.participation_id;


-- ==========================================
-- 8. BÖLÜM: DAVETLER (INVITATIONS)
-- ==========================================
CREATE SEQUENCE event_invitations_invitation_id_seq INCREMENT 1 START 1 MINVALUE 1 MAXVALUE 2147483647 CACHE 1;

CREATE TABLE event_invitations (
    invitation_id INTEGER NOT NULL DEFAULT nextval('event_invitations_invitation_id_seq'),
    event_id INTEGER NOT NULL,
    sender_id INTEGER NOT NULL,
    receiver_id INTEGER NOT NULL,
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'accepted', 'rejected')),
    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- KISITLAMALAR
    CONSTRAINT pk_invitations PRIMARY KEY (invitation_id),
    CONSTRAINT uq_invitation UNIQUE (event_id, sender_id, receiver_id),
    
    -- FOREIGN KEYS
    CONSTRAINT fk_inv_event FOREIGN KEY (event_id) REFERENCES events(event_id) ON DELETE CASCADE,
    CONSTRAINT fk_inv_sender FOREIGN KEY (sender_id) REFERENCES users(user_id) ON DELETE CASCADE,
    CONSTRAINT fk_inv_receiver FOREIGN KEY (receiver_id) REFERENCES users(user_id) ON DELETE CASCADE
);
ALTER SEQUENCE event_invitations_invitation_id_seq OWNED BY event_invitations.invitation_id;


-- ==========================================
-- 9. BÖLÜM: ARKADAŞLIKLAR (FRIENDSHIPS)
-- ==========================================
CREATE SEQUENCE friendships_friendship_id_seq INCREMENT 1 START 1 MINVALUE 1 MAXVALUE 2147483647 CACHE 1;

CREATE TABLE friendships (
    friendship_id INTEGER NOT NULL DEFAULT nextval('friendships_friendship_id_seq'),
    requester_id INTEGER NOT NULL,
    addressee_id INTEGER NOT NULL,
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'accepted', 'blocked')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- KISITLAMALAR
    CONSTRAINT pk_friendships PRIMARY KEY (friendship_id),
    CONSTRAINT uq_friendship UNIQUE (requester_id, addressee_id),
    CONSTRAINT chk_no_self_friend CHECK (requester_id != addressee_id),
    
    -- FOREIGN KEYS
    CONSTRAINT fk_friend_requester FOREIGN KEY (requester_id) REFERENCES users(user_id) ON DELETE CASCADE,
    CONSTRAINT fk_friend_addressee FOREIGN KEY (addressee_id) REFERENCES users(user_id) ON DELETE CASCADE
);
ALTER SEQUENCE friendships_friendship_id_seq OWNED BY friendships.friendship_id;


-- ==========================================
-- 10. BÖLÜM: VIEW (GÖRÜNÜM)
-- ==========================================
CREATE OR REPLACE VIEW view_city_routes AS
SELECT 
    route_id,
    city,
    route_name,
    distance_km,
    difficulty_level
FROM routes
WHERE is_shared = TRUE;


-- ==========================================
-- 11. BÖLÜM: FONKSİYONLAR (FUNCTIONS)
-- ==========================================

-- A. Puan Ekleme Fonksiyonu
CREATE OR REPLACE FUNCTION trg_add_points_func()
RETURNS trigger AS $$
BEGIN
    IF OLD.is_completed = FALSE AND NEW.is_completed = TRUE THEN
        UPDATE users 
        SET total_points = total_points + 10 
        WHERE user_id = NEW.user_id;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- B. Kota Kontrol Fonksiyonu
CREATE OR REPLACE FUNCTION trg_check_quota_func()
RETURNS trigger AS $$
DECLARE
    event_quota INTEGER;
    current_count INTEGER;
BEGIN
    SELECT quota INTO event_quota FROM events WHERE event_id = NEW.event_id;
    SELECT COUNT(*) INTO current_count FROM participants WHERE event_id = NEW.event_id;
    IF current_count >= event_quota THEN 
        RAISE EXCEPTION 'Hata: Bu etkinliğin kontenjanı dolmuştur, kayıt yapılamaz.'; 
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- C. Liderlik Tablosu Fonksiyonu
CREATE OR REPLACE FUNCTION get_city_leaderboard(p_city_name VARCHAR)
RETURNS TABLE(siralama INTEGER, kullanici_adi VARCHAR, toplam_adim INTEGER, seviye VARCHAR) AS $$
DECLARE
    rec_user RECORD;
    v_rank_counter INTEGER := 0;
    v_level_name VARCHAR;
BEGIN
    FOR rec_user IN 
        SELECT username, total_steps FROM users WHERE city = p_city_name ORDER BY total_steps DESC
    LOOP
        v_rank_counter := v_rank_counter + 1;
        IF rec_user.total_steps >= 100000 THEN v_level_name := 'Efsane';
        ELSIF rec_user.total_steps >= 50000 THEN v_level_name := 'Pro';
        ELSE v_level_name := 'Çaylak';
        END IF;
        siralama := v_rank_counter;
        kullanici_adi := rec_user.username;
        toplam_adim := rec_user.total_steps;
        seviye := v_level_name;
        RETURN NEXT;
    END LOOP;
END;
$$ LANGUAGE plpgsql;

-- D. Katılımcı Silme Fonksiyonu
CREATE OR REPLACE FUNCTION remove_participant_by_owner(p_org_id INTEGER, p_evt_id INTEGER, p_tgt_id INTEGER) 
RETURNS TEXT AS $$
DECLARE
    v_real_organizer_id INTEGER;
BEGIN
    IF p_org_id = p_tgt_id THEN RETURN 'Hata: Kendinizi etkinlikten atamazsınız!'; END IF;
    SELECT organizer_id INTO v_real_organizer_id FROM events WHERE event_id = p_evt_id;
    IF NOT FOUND THEN RETURN 'Hata: Böyle bir etkinlik bulunamadı.'; END IF;
    IF v_real_organizer_id != p_org_id THEN RETURN 'Hata: Yetkisiz işlem.'; END IF;
    DELETE FROM participants WHERE event_id = p_evt_id AND user_id = p_tgt_id;
    IF FOUND THEN RETURN 'Başarılı: Kullanıcı etkinlikten çıkarıldı.';
    ELSE RETURN 'Hata: Kullanıcı zaten bu etkinlikte kayıtlı değil.'; END IF;
END;
$$ LANGUAGE plpgsql;

-- E. QR Yoklama Fonksiyonu
CREATE OR REPLACE FUNCTION verify_attendance_by_qr(p_user_id INTEGER, p_event_id INTEGER, p_input_code VARCHAR) 
RETURNS TEXT AS $$
DECLARE
    real_event_code VARCHAR;
    is_participant BOOLEAN;
BEGIN
    SELECT verification_code INTO real_event_code FROM events WHERE event_id = p_event_id;
    IF NOT FOUND THEN RETURN 'Hata: Etkinlik bulunamadı.'; END IF;
    SELECT EXISTS(SELECT 1 FROM participants WHERE event_id = p_event_id AND user_id = p_user_id) INTO is_participant;
    IF is_participant = FALSE THEN RETURN 'Hata: Kayıtlı değilsiniz.'; END IF;
    IF real_event_code = p_input_code THEN
        UPDATE participants SET is_completed = TRUE WHERE event_id = p_event_id AND user_id = p_user_id;
        RETURN 'Başarılı: Yoklama alındı!';
    ELSE RETURN 'Hata: Geçersiz QR kodu!'; END IF;
END;
$$ LANGUAGE plpgsql;


-- ==========================================
-- 12. BÖLÜM: TRIGGERLAR (TETİKLEYİCİLER)
-- ==========================================



-- Kota Kontrolü Trigger'ı
CREATE TRIGGER trg_check_quota
BEFORE INSERT ON participants
FOR EACH ROW
EXECUTE FUNCTION trg_check_quota_func();

-- Puan Ekleme Trigger'ı
CREATE TRIGGER trg_add_points
AFTER UPDATE ON participants
FOR EACH ROW
EXECUTE FUNCTION trg_add_points_func();


