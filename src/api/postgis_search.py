# PostGIS nearby search
# Finds reports within 200m radius of a given GPS location

import math
from typing import List, Dict, Optional
from dataclasses import dataclass

@dataclass
class ReportLocation:
    lat: float
    lng: float
    report_id: str

def haversine_distance_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """
    Calculate the Haversine distance between two points in kilometers.
    """
    R = 6371.0  # Earth radius in kilometers
    
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lng = math.radians(lng2 - lng1)
    
    a = math.sin(delta_lat / 2) ** 2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lng / 2) ** 2
    c = 2 * math.asin(math.sqrt(a))
    
    return R * c

def haversine_distance_m(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Calculate distance in meters."""
    return haversine_distance_km(lat1, lng1, lat2, lng2) * 1000

def find_nearby_reports(
    target_lat: float,
    target_lng: float,
    reports: List[Dict],
    radius_meters: float = 200.0
) -> List[Dict]:
    """
    Find reports within a given radius (default 200 meters) 
    of the target GPS location.
    Filters out reports outside the radius or with missing locations.
    """
    nearby = []
    
    for report in reports:
        loc = report.get("location")
        if not loc or "lat" not in loc or "lng" not in loc:
            continue  # Skip reports without GPS location
        
        report_lat = loc["lat"]
        report_lng = loc["lng"]
        
        distance = haversine_distance_m(target_lat, target_lng, report_lat, report_lng)
        
        if distance <= radius_meters:
            report_copy = dict(report)
            report_copy["distance_meters"] = round(distance, 1)
            nearby.append(report_copy)
    
    # Sort by distance (nearest first)
    nearby.sort(key=lambda r: r["distance_meters"])
    return nearby

def check_cluster_membership(
    reports: List[Dict],
    radius_meters: float = 200.0
) -> dict:
    """
    Determine which reports belong to the same local cluster.
    Reports outside the 200m radius are not included in the same cluster.
    Returns a mapping of cluster_id -> report_ids.
    """
    clusters = {}
    
    for i, report_a in enumerate(reports):
        for report_b in reports[i+1:]:
            loc_a = report_a.get("location")
            loc_b = report_b.get("location")
            
            if not loc_a or not loc_b:
                continue
            
            distance = haversine_distance_m(
                loc_a["lat"], loc_a["lng"],
                loc_b["lat"], loc_b["lng"]
            )
            
            if distance <= radius_meters:
                # Same cluster
                cluster_id = f"cluster_{int(distance // 50)}"
                if cluster_id not in clusters:
                    clusters[cluster_id] = []
                clusters[cluster_id].append(report_a["id"])
                clusters[cluster_id].append(report_b["id"])
    
    return clusters