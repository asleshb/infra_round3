from backend.database import db
from backend.models.asset_model import Asset
from backend.models.sensor_model import SensorData
from backend.models.utilization_model import UtilizationRecord
from backend.services.utilization_engine import calculate_utilization
from backend.services.classification_service import classify
import datetime
import random

def init_db_with_dummy_data():
    if Asset.query.first():
        return
    
    # Create assets
    assets = [
        Asset(name='Road A', type='road', capacity=500, unit='vehicles/hour'),
        Asset(name='Bridge B', type='bridge', capacity=100, unit='tons'),
        Asset(name='Pipeline C', type='pipeline', capacity=10000, unit='liters/hour'),
        Asset(name='EV Station D', type='ev_station', capacity=20, unit='ports')
    ]
    db.session.add_all(assets)
    db.session.commit()
    
    # Dummy data generator
    now = datetime.datetime.now()
    records = []
    util_records = []
    
    for asset in assets:
        for i in range(24):
            # Generate 24 hours of data
            time = now - datetime.timedelta(hours=23 - i)
            # Create a nice wave pattern with some randomness
            hour = time.hour
            base_usage = asset.capacity * (0.3 + 0.5 * (1 - abs(hour - 12)/12))
            usage = base_usage + random.uniform(-0.2, 0.4) * asset.capacity
            
            if usage > asset.capacity * 1.15:
                usage = asset.capacity * 1.15
                
            sd = SensorData(asset_id=asset.id, timestamp=time, usage=usage)
            records.append(sd)
            
            utilization = calculate_utilization(usage, asset.capacity)
            status = classify(asset.type, utilization)
            
            ur = UtilizationRecord(asset_id=asset.id, timestamp=time, utilization=utilization, status=status)
            util_records.append(ur)

    db.session.add_all(records)
    db.session.add_all(util_records)
    db.session.commit()
