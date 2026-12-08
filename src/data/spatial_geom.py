"""
Pure-Python geospatial geometry & spatial-operator engine for LM08 Spatial KGQA.
Zero external dependencies — supports Point, LineString/MultiLineString, Polygon/MultiPolygon
using WGS84 (lon, lat) coordinates with geodesic distance/bearing and local equirectangular
projection for city-scale area and intersection calculations.
"""

from __future__ import annotations

import math
from typing import Sequence

EARTH_RADIUS_KM = 6371.0088
KM_PER_DEG_LAT = 111.320


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2.0) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2.0) ** 2
    return 2.0 * EARTH_RADIUS_KM * math.atan2(math.sqrt(a), math.sqrt(max(0.0, 1.0 - a)))


def initial_bearing_deg(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dlam = math.radians(lon2 - lon1)
    y = math.sin(dlam) * math.cos(phi2)
    x = math.cos(phi1) * math.sin(phi2) - math.sin(phi1) * math.cos(phi2) * math.cos(dlam)
    return (math.degrees(math.atan2(y, x)) + 360.0) % 360.0


def angular_diff_deg(a: float, b: float) -> float:
    diff = abs(a - b) % 360.0
    return 360.0 - diff if diff > 180.0 else diff


def angle_to_direction(angle: float) -> tuple[str, str]:
    dirs = [
        ("Bắc", "north"),
        ("Đông Bắc", "northeast"),
        ("Đông", "east"),
        ("Đông Nam", "southeast"),
        ("Nam", "south"),
        ("Tây Nam", "southwest"),
        ("Tây", "west"),
        ("Tây Bắc", "northwest"),
    ]
    idx = int(((angle + 22.5) % 360.0) // 45.0)
    return dirs[idx]


def is_towards(
    anchor_lat: float,
    anchor_lon: float,
    dest_lat: float,
    dest_lon: float,
    cand_lat: float,
    cand_lon: float,
    half_angle_deg: float = 45.0,
) -> bool:
    """True if candidate lies in the forward cone (+/- half_angle_deg) from anchor toward destination."""
    b_target = initial_bearing_deg(anchor_lat, anchor_lon, dest_lat, dest_lon)
    b_cand = initial_bearing_deg(anchor_lat, anchor_lon, cand_lat, cand_lon)
    return angular_diff_deg(b_target, b_cand) <= half_angle_deg


def polyline_length_km(lines: Sequence[Sequence[Sequence[float]]]) -> float:
    """Compute total length in km of a MultiLineString: [[[lon, lat], ...], ...]."""
    total = 0.0
    for line in lines:
        for i in range(len(line) - 1):
            lon1, lat1 = line[i]
            lon2, lat2 = line[i + 1]
            total += haversine_km(lat1, lon1, lat2, lon2)
    return total


def ring_area_km2(ring: Sequence[Sequence[float]]) -> float:
    """Compute planar-projected Shoelace area in km^2 for a closed ring [[lon, lat], ...]."""
    if len(ring) < 3:
        return 0.0
    mean_lat = sum(pt[1] for pt in ring) / len(ring)
    km_per_deg_lon = KM_PER_DEG_LAT * math.cos(math.radians(mean_lat))
    area2 = 0.0
    n = len(ring)
    for i in range(n):
        x1 = ring[i][0] * km_per_deg_lon
        y1 = ring[i][1] * KM_PER_DEG_LAT
        x2 = ring[(i + 1) % n][0] * km_per_deg_lon
        y2 = ring[(i + 1) % n][1] * KM_PER_DEG_LAT
        area2 += x1 * y2 - x2 * y1
    return abs(area2) / 2.0


def multipolygon_area_km2(rings: Sequence[Sequence[Sequence[float]]]) -> float:
    return sum(ring_area_km2(r) for r in rings)


def ring_centroid(rings: Sequence[Sequence[Sequence[float]]]) -> tuple[float, float]:
    """Return (lat, lon) centroid approximated by largest outer ring average."""
    if not rings:
        return 0.0, 0.0
    largest = max(rings, key=ring_area_km2)
    pts = largest[:-1] if len(largest) > 1 and largest[0] == largest[-1] else largest
    lon = sum(p[0] for p in pts) / len(pts)
    lat = sum(p[1] for p in pts) / len(pts)
    return lat, lon


def bbox_of_coords(coord_lists: Sequence[Sequence[Sequence[float]]]) -> tuple[float, float, float, float]:
    lons = [p[0] for seg in coord_lists for p in seg]
    lats = [p[1] for seg in coord_lists for p in seg]
    return min(lons), min(lats), max(lons), max(lats)


def point_in_ring(lon: float, lat: float, ring: Sequence[Sequence[float]]) -> bool:
    """Ray-casting point-in-polygon test for a ring [[lon, lat], ...]."""
    inside = False
    n = len(ring)
    if n < 3:
        return False
    j = n - 1
    for i in range(n):
        xi, yi = ring[i]
        xj, yj = ring[j]
        if ((yi > lat) != (yj > lat)) and (lon < (xj - xi) * (lat - yi) / (yj - yi + 1e-15) + xi):
            inside = not inside
        j = i
    return inside


def point_in_multipolygon(lon: float, lat: float, rings: Sequence[Sequence[Sequence[float]]]) -> bool:
    return any(point_in_ring(lon, lat, r) for r in rings)


def _orient(ax: float, ay: float, bx: float, by: float, cx: float, cy: float) -> float:
    return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)


def _segments_intersect(
    p1: Sequence[float], p2: Sequence[float], q1: Sequence[float], q2: Sequence[float]
) -> bool:
    o1 = _orient(p1[0], p1[1], p2[0], p2[1], q1[0], q1[1])
    o2 = _orient(p1[0], p1[1], p2[0], p2[1], q2[0], q2[1])
    o3 = _orient(q1[0], q1[1], q2[0], q2[1], p1[0], p1[1])
    o4 = _orient(q1[0], q1[1], q2[0], q2[1], p2[0], p2[1])
    return (o1 * o2 < 0) and (o3 * o4 < 0)


def lines_intersect_multipolygon(
    lines: Sequence[Sequence[Sequence[float]]],
    rings: Sequence[Sequence[Sequence[float]]],
) -> bool:
    """True if any vertex of MultiLineString is inside polygon or any line segment crosses a ring edge."""
    if not lines or not rings:
        return False
    l_minx, l_miny, l_maxx, l_maxy = bbox_of_coords(lines)
    p_minx, p_miny, p_maxx, p_maxy = bbox_of_coords(rings)
    if l_maxx < p_minx or l_minx > p_maxx or l_maxy < p_miny or l_miny > p_maxy:
        return False

    # Fast vertex check first
    for line in lines:
        for pt in line:
            if p_minx <= pt[0] <= p_maxx and p_miny <= pt[1] <= p_maxy:
                if point_in_multipolygon(pt[0], pt[1], rings):
                    return True

    # Segment crossing fallback
    for line in lines:
        for i in range(len(line) - 1):
            a, b = line[i], line[i + 1]
            if max(a[0], b[0]) < p_minx or min(a[0], b[0]) > p_maxx:
                continue
            if max(a[1], b[1]) < p_miny or min(a[1], b[1]) > p_maxy:
                continue
            for ring in rings:
                for j in range(len(ring) - 1):
                    if _segments_intersect(a, b, ring[j], ring[j + 1]):
                        return True
    return False


def stitch_ways_to_rings(ways: list[list[list[float]]], tol: float = 1e-5) -> list[list[list[float]]]:
    """Stitch OSM outer way segments into closed polygon rings."""
    unused = [list(w) for w in ways if len(w) >= 2]
    rings: list[list[list[float]]] = []

    def close_enough(p1: list[float], p2: list[float]) -> bool:
        return abs(p1[0] - p2[0]) <= tol and abs(p1[1] - p2[1]) <= tol

    while unused:
        ring = unused.pop(0)
        changed = True
        while changed and not close_enough(ring[0], ring[-1]):
            changed = False
            for idx, seg in enumerate(unused):
                if close_enough(ring[-1], seg[0]):
                    ring.extend(seg[1:])
                    unused.pop(idx)
                    changed = True
                    break
                elif close_enough(ring[-1], seg[-1]):
                    ring.extend(list(reversed(seg))[1:])
                    unused.pop(idx)
                    changed = True
                    break
                elif close_enough(ring[0], seg[-1]):
                    ring = seg[:-1] + ring
                    unused.pop(idx)
                    changed = True
                    break
                elif close_enough(ring[0], seg[0]):
                    ring = list(reversed(seg))[:-1] + ring
                    unused.pop(idx)
                    changed = True
                    break
        if len(ring) >= 4:
            if not close_enough(ring[0], ring[-1]):
                ring.append(ring[0])
            rings.append(ring)
    return rings


def simplify_coords(coords: Sequence[Sequence[float]], max_points: int = 80) -> list[list[float]]:
    """Downsample dense OSM geometry deterministically while keeping endpoints intact."""
    pts = [[round(float(p[0]), 6), round(float(p[1]), 6)] for p in coords]
    if len(pts) <= max_points:
        return pts
    step = (len(pts) - 1) / (max_points - 1)
    sampled = [pts[int(round(i * step))] for i in range(max_points - 1)]
    sampled.append(pts[-1])
    return sampled
