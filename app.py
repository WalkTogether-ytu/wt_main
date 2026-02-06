from flask import Flask
import os 

from routes.main import main_bp
from routes.admin import admin_bp
from routes.auth import auth_bp
from routes.events import events_bp
from routes.social import social_bp

app = Flask(__name__)
app.secret_key = 'cok_gizli_anahtar'

# --- YENİ: DOSYA YÜKLEME AYARLARI ---
UPLOAD_FOLDER = 'static/uploads/badges'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
# ------------------------------------

app.register_blueprint(main_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(events_bp)
app.register_blueprint(social_bp)

if __name__ == '__main__':
    app.run(debug=True)