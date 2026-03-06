import sys
import os

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from flask import Flask
from flask_cors import CORS
from backend.app_config import Config
from backend.database import db
from backend.routes.asset_routes import asset_bp
from backend.routes.sensor_routes import sensor_bp
from backend.routes.analytics_routes import analytics_bp
from backend.utils.dummy_data_generator import init_db_with_dummy_data

app = Flask(__name__)
app.config.from_object(Config)
CORS(app)

db.init_app(app)

app.register_blueprint(asset_bp, url_prefix='/api/assets')
app.register_blueprint(sensor_bp, url_prefix='/api/sensors')
app.register_blueprint(analytics_bp, url_prefix='/api/analytics')

with app.app_context():
    db.create_all()
    init_db_with_dummy_data()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
