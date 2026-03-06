from backend.database import db

class Asset(db.Model):
    __tablename__ = 'assets'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(50), nullable=False)
    capacity = db.Column(db.Float, nullable=False)
    unit = db.Column(db.String(50), nullable=False)
    
    sensor_data = db.relationship('SensorData', backref='asset', lazy=True)
    utilizations = db.relationship('UtilizationRecord', backref='asset', lazy=True)
