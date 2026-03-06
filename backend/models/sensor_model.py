from backend.database import db
from datetime import datetime

class SensorData(db.Model):
    __tablename__ = 'sensor_data'
    id = db.Column(db.Integer, primary_key=True)
    asset_id = db.Column(db.Integer, db.ForeignKey('assets.id'), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    usage = db.Column(db.Float, nullable=False)
