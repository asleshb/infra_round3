from backend.models.utilization_model import UtilizationRecord
from backend.models.asset_model import Asset
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

def get_future_analysis():
    assets = Asset.query.all()
    results = {}
    
    current_time = datetime.now()
    # Snap to the current top of the hour for standard predictions
    base_target_t = current_time.replace(minute=0, second=0, microsecond=0)
    # If the current time is exactly on the hour, prediction starts at next hour
    if current_time > base_target_t:
        base_target_t += timedelta(hours=1)
    else:
        # edge case if exactly on the hour
        base_target_t += timedelta(hours=0)
    
    for asset in assets:
        # Get last 20 readings for a better sliding window and smoother moving average
        records = UtilizationRecord.query.filter_by(asset_id=asset.id).order_by(UtilizationRecord.timestamp.desc()).limit(20).all()
        records.reverse()  # Oldest to newest in the window
        
        if len(records) < 5:
            results[asset.id] = {
                "asset_name": asset.name,
                "asset_type": asset.type,
                "status": "waiting",
                "message": f"Collecting data for prediction... ({len(records)}/20 readings currently available)",
                "historical": [],
                "future": []
            }
            continue
            
        timestamps = [r.timestamp for r in records]
        utils = [r.utilization for r in records]
        
        # 1. Apply moving average smoothing
        smoothed_utils = pd.Series(utils).rolling(window=5, min_periods=1).mean().values
        
        # Convert timestamps to numeric (seconds since first record in window)
        t0 = timestamps[0]
        X = np.array([(t - t0).total_seconds() for t in timestamps])
        Y = np.array(smoothed_utils)
        
        # 2. Fit linear regression Y = mX + c
        # (This is a trend-based forecast based on smoothed data)
        m, c = np.polyfit(X, Y, 1)
        
        # Since sensor simulator adds data every 5 seconds, extrapolating pure seconds to hours 
        # causes massive spikes (e.g. 2000%). We must dampen the rate of change 'm' realistically.
        # Max change of 15% per hour -> 15 / 3600 seconds -> approx 0.004 per second limit.
        max_slope = 0.005
        m = np.clip(m, -max_slope, max_slope)
        
        # 3. Predict dynamically moving forward from CURRENT time
        future_preds = []
        last_smoothed_Y = smoothed_utils[-1]
        
        for i in range(1, 7):
            target_t = base_target_t + timedelta(hours=i-1)
            # Extrapolate based on time difference from the last recorded actual timestamp
            delta_seconds = (target_t - timestamps[-1]).total_seconds()
            
            # Predict
            pred_Y = last_smoothed_Y + (m * delta_seconds)
            
            # 4. Clamp within realistic bounds [0, 120]
            pred_Y = max(0, min(120, pred_Y))
            
            future_preds.append({
                "timestamp": target_t.isoformat(),
                "hour": target_t.strftime("%I %p"),
                "predicted": round(pred_Y, 2)
            })
            
        results[asset.id] = {
            "asset_name": asset.name,
            "asset_type": asset.type,
            "status": "ready",
            "historical": [
                {"timestamp": r.timestamp.isoformat(), "utilization": round(Y[idx], 2)} for idx, r in enumerate(records)
            ],
            "future": future_preds
        }
        
    return results
