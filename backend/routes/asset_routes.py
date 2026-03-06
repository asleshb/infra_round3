from flask import Blueprint, jsonify
from backend.models.asset_model import Asset

asset_bp = Blueprint('asset_bp', __name__)

@asset_bp.route('/', methods=['GET'])
def get_assets():
    assets = Asset.query.all()
    return jsonify([
        {
            "id": a.id,
            "name": a.name,
            "type": a.type,
            "capacity": a.capacity,
            "unit": a.unit
        } for a in assets
    ])
