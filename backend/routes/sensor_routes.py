from flask import Blueprint, request, jsonify
from backend.database import db
from backend.models.sensor_model import SensorData
from backend.models.asset_model import Asset
from backend.models.utilization_model import UtilizationRecord
from backend.services.utilization_engine import calculate_utilization
from backend.services.classification_service import classify
import datetime

sensor_bp = Blueprint('sensor_bp', __name__)

@sensor_bp.route('/data', methods=['POST'])
def add_sensor_data():
    data = request.json
    asset_id = data.get('asset_id')
    usage = data.get('usage')
    
    asset = Asset.query.get_or_404(asset_id)
    now = datetime.datetime.now()
    
    sd = SensorData(asset_id=asset.id, timestamp=now, usage=usage)
    utilization = calculate_utilization(usage, asset.capacity)
    status = classify(asset.type, utilization)
    
    ur = UtilizationRecord(asset_id=asset.id, timestamp=now, utilization=utilization, status=status)
    
    db.session.add(sd)
    db.session.add(ur)
    db.session.commit()
    
    return jsonify({"message": "Data recorded successfully", "status": status, "utilization": utilization}), 201
