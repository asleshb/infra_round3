def generate_recommendations(status, asset_type):
    result = {
        "priority": "Low Priority",
        "actions": ["Continue standard operations"],
        "resources": ["No additional resources required"]
    }
    
    if status == "Overload":
        result["priority"] = "Critical"
        if asset_type == "road":
            result["actions"] = ["Redirect traffic to alternate routes", "Broadcast overload warnings to navigation apps"]
            result["resources"] = ["Deploy traffic police", "Activate emergency electronic road signs"]
        elif asset_type == "bridge":
            result["actions"] = ["Restrict heavy vehicle access immediately", "Initiate structural inspection protocol", "Suggest diverting trucks to alternative bridges"]
            result["resources"] = ["Dispatch structural inspection teams", "Deploy traffic control units"]
        elif asset_type == "pipeline":
            result["actions"] = ["Reduce pump pressure immediately", "Check for acute blockages or leaks"]
            result["resources"] = ["Dispatch emergency maintenance teams", "Redistribute water flow to other pipelines"]
        elif asset_type == "ev_station":
            result["actions"] = ["Alert users of severe wait times", "Implement surge pricing to deter incoming vehicles"]
            result["resources"] = ["Redirect vehicles to nearby stations", "Deploy mobile charging units if available"]
            
    elif status in ["Congestion", "Warning", "High Pressure"]:
        result["priority"] = "High Priority"
        if asset_type == "road":
            result["actions"] = ["Suggest adjusting traffic signal timing", "Suggest alternate routes to incoming traffic"]
            result["resources"] = ["Deploy traffic police to key intersections"]
        elif asset_type == "bridge":
            result["actions"] = ["Monitor weight limits strictly", "Suggest diverting trucks to alternative bridges"]
            result["resources"] = ["Standby inspection teams", "Automated weight enforcement units"]
        elif asset_type == "pipeline":
            result["actions"] = ["Monitor pressure trends carefully"]
            result["resources"] = ["Suggest redistributing water flow to other pipelines", "Standby maintenance teams"]
        elif asset_type == "ev_station":
            result["actions"] = ["Suggest redirecting vehicles to nearby stations"]
            result["resources"] = ["Recommend increasing charging capacity in that zone (long-term)"]
            
    elif status == "Underuse":
        result["priority"] = "Low Priority"
        result["actions"] = ["Consider scheduling maintenance window"]
        result["resources"] = ["Reassign monitoring resources to higher-priority regions"]
        
    else: # Normal
        result["priority"] = "Medium Priority"
        result["actions"] = ["Operate normally and continue monitoring"]
        result["resources"] = ["Standard operational teams"]

    return result
