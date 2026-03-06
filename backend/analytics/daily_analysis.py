from backend.models.utilization_model import UtilizationRecord
from backend.models.asset_model import Asset
from datetime import datetime, timedelta

def get_daily_utilization():
    now = datetime.now()
    yesterday = now - timedelta(days=1)
    
    records = UtilizationRecord.query.filter(UtilizationRecord.timestamp >= yesterday).all()
    assets = Asset.query.all()
    asset_map = {a.id: a for a in assets}
    
    data = []
    for r in records:
        asset = asset_map.get(r.asset_id)
        if asset:
            data.append({
                "asset_name": asset.name,
                "asset_type": asset.type,
                "timestamp": r.timestamp.isoformat(),
                "utilization": r.utilization,
                "status": r.status
            })
    return data
