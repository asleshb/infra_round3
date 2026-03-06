from backend.database import db

class UtilizationRecord(db.Model):
    __tablename__ = 'utilization_records'
    id = db.Column(db.Integer, primary_key=True)
    asset_id = db.Column(db.Integer, db.ForeignKey('assets.id'), nullable=False)
    timestamp = db.Column(db.DateTime, nullable=False)
    utilization = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(50), nullable=False)
