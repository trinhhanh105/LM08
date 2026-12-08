"""
LM08 - Expanded Multi-Geometry Spatial Knowledge Graph Builder (VN-SpatialKG)
Giai doan 1: Thanh pho Ho Chi Minh (TP.HCM) — kien truc mo-dun de de dang mo rong sang Ha Noi & cac tinh khac.

Nguon du lieu mo, on dinh va duoc cache cuc bo:
  1. Wikidata SPARQL (wikibase:around) -> POIs kem toa do, nam thanh lap (P571), chieu cao (P2048), mo ta & link viwiki
  2. OpenStreetMap Nominatim (polygon_geojson=1) ->
       - Polygon / MultiPolygon that cua 14 Quan/TP. Thu Duc TP.HCM (+ dien tich km^2)
       - LineString / MultiLineString that cua Song Sai Gon, kenh & cac tuyen duong lon (+ chieu dai km)
       - Bo sung chinh xac cac POI bieu tuong (Landmark 81, BV Da khoa Sai Gon, Nha hat TP.HCM...)
  3. Wikipedia tieng Viet REST API -> tom tat ngu nghia tieng Viet cho cau hoi da nguon (multi-source)

Canh quan he khong gian duoc tinh tat dinh trong Spatial KG:
  - within      (POI -> Region Polygon)
  - intersects  (Road / Waterway LineString -> Region Polygon)
  - near        (POI <-> POI <= 1.5 km, kem distance_km, bearing_deg, direction_vi/en)
"""

from __future__ import annotations

import json
import pathlib
import re
import time
import unicodedata
import urllib.parse
import urllib.request
from typing import Any

from spatial_geom import (
    angle_to_direction,
    haversine_km,
    initial_bearing_deg,
    lines_intersect_multipolygon,
    multipolygon_area_km2,
    point_in_multipolygon,
    polyline_length_km,
    ring_centroid,
    simplify_coords,
)

USER_AGENT = "LM08-SpatialKGQA-NLP-Course/2.0 (+https://nlp.hcmus.edu.vn)"
CACHE_DIR = pathlib.Path("data/vn_spatial_kg/cache")

REGION_CONFIGS: dict[str, dict[str, Any]] = {
    "vn_hcmc": {
        "region_id": "vn_hcmc",
        "region_name_vi": "Thành phố Hồ Chí Minh",
        "region_name_en": "Ho Chi Minh City",
        "center": (10.7770, 106.6954),  # (lat, lon)
        "radius_km": 12,
        "districts": [
            "Quận 1, Thành phố Hồ Chí Minh, Vietnam",
            "Quận 3, Thành phố Hồ Chí Minh, Vietnam",
            "Quận 4, Thành phố Hồ Chí Minh, Vietnam",
            "Quận 5, Thành phố Hồ Chí Minh, Vietnam",
            "Quận 6, Thành phố Hồ Chí Minh, Vietnam",
            "Quận 7, Thành phố Hồ Chí Minh, Vietnam",
            "Quận 8, Thành phố Hồ Chí Minh, Vietnam",
            "Quận 10, Thành phố Hồ Chí Minh, Vietnam",
            "Quận 11, Thành phố Hồ Chí Minh, Vietnam",
            "Quận Bình Thạnh, Thành phố Hồ Chí Minh, Vietnam",
            "Quận Phú Nhuận, Thành phố Hồ Chí Minh, Vietnam",
            "Quận Tân Bình, Thành phố Hồ Chí Minh, Vietnam",
            "Quận Gò Vấp, Thành phố Hồ Chí Minh, Vietnam",
            "Thành phố Thủ Đức, Thành phố Hồ Chí Minh, Vietnam",
        ],
        "waterways": [
            ("Sông Sài Gòn", {"q": "Sông Sài Gòn, Thành phố Hồ Chí Minh, Vietnam"}),
            ("Kênh Nhiêu Lộc - Thị Nghè", {"q": "Kênh Nhiêu Lộc, Thành phố Hồ Chí Minh, Vietnam"}),
            ("Kênh Tàu Hủ", {"q": "Kênh Tàu Hủ, Thành phố Hồ Chí Minh, Vietnam"}),
            ("Kênh Tẻ", {"q": "Kênh Tẻ, Thành phố Hồ Chí Minh, Vietnam"}),
            ("Kênh Đôi", {"q": "Kênh Đôi, Thành phố Hồ Chí Minh, Vietnam"}),
        ],
        "roads": [
            ("Đường Nguyễn Huệ", {"street": "Nguyễn Huệ", "city": "Thành phố Hồ Chí Minh", "country": "Vietnam"}),
            ("Đường Lê Lợi", {"street": "Lê Lợi", "city": "Thành phố Hồ Chí Minh", "country": "Vietnam"}),
            ("Đường Đồng Khởi", {"street": "Đồng Khởi", "city": "Thành phố Hồ Chí Minh", "country": "Vietnam"}),
            ("Đường Lê Duẩn", {"street": "Lê Duẩn", "city": "Thành phố Hồ Chí Minh", "country": "Vietnam"}),
            ("Đường Lý Tự Trọng", {"street": "Lý Tự Trọng", "city": "Thành phố Hồ Chí Minh", "country": "Vietnam"}),
            ("Đường Tôn Đức Thắng", {"street": "Tôn Đức Thắng", "city": "Thành phố Hồ Chí Minh", "country": "Vietnam"}),
            ("Đường Nam Kỳ Khởi Nghĩa", {"street": "Nam Kỳ Khởi Nghĩa", "city": "Thành phố Hồ Chí Minh", "country": "Vietnam"}),
            ("Đường Điện Biên Phủ", {"street": "Điện Biên Phủ", "city": "Thành phố Hồ Chí Minh", "country": "Vietnam"}),
            ("Đường Võ Văn Kiệt", {"street": "Võ Văn Kiệt", "city": "Thành phố Hồ Chí Minh", "country": "Vietnam"}),
            ("Đường Nguyễn Thị Minh Khai", {"street": "Nguyễn Thị Minh Khai", "city": "Thành phố Hồ Chí Minh", "country": "Vietnam"}),
            ("Đường Cách Mạng Tháng 8", {"street": "Cách Mạng Tháng 8", "city": "Thành phố Hồ Chí Minh", "country": "Vietnam"}),
            ("Đường Hai Bà Trưng", {"street": "Hai Bà Trưng", "city": "Thành phố Hồ Chí Minh", "country": "Vietnam"}),
            ("Đường Pasteur", {"street": "Pasteur", "city": "Thành phố Hồ Chí Minh", "country": "Vietnam"}),
            ("Đường Phạm Văn Đồng", {"street": "Phạm Văn Đồng", "city": "Thành phố Hồ Chí Minh", "country": "Vietnam"}),
        ],
        # Viewbox noi thanh TP.HCM (left/west, top/north, right/east, bottom/south) de loc trung ten ngoai thanh
        "urban_viewbox": "106.625,10.840,106.750,10.720",
        # Quy tac lam sach du lieu minh bach (tai hien duoc & trinh bay trong muc Data Quality)
        "cleaning_rules": {
            "exclude_qids": [
                "Q5649323",    # Hanoi International American Hospital (ten gay nham lan / ngoai 13 quan)
                "Q7361013",    # Roller Coaster (tro choi trong cong vien, khong phai dia danh)
                "Q139945910",  # Benh vien tham my SIAM Thailand (tham my vien tu nhan)
                "Q7400069",    # Benh vien Co Doc Phuc Lam Sai Gon (lich su / khong con hoat dong)
                "Q7400088",    # Saigon Water Park (da dong cua tu 2006)
                "Q32176022",   # Cong Vien Nuoc Sai Gon (trung lap Q7400088)
                "Q5065626",    # PSB College (cao dang, khong phai dai hoc)
                "Q123717217",  # Prima Medical Center Saigon (phong kham mat tu nhan, ten tieng Anh)
                "Q140089350",  # Quang San Art Museum (ngoai 13 quan noi thanh)
                "Q141254344",  # No. 1 Ly Thai To Park (ten tieng Anh, muc nho)
                "Q943759",     # Dai hoc Quoc gia TP.HCM (toa do Wikidata tro vao van phong Q3, de nham truong thanh vien)
            ],
            "rename_vi_by_qid": {
                "Q5484481": "Bệnh viện FV",
                "Q7928535": "Bảo tàng Không quân phía Nam",
                "Q13447090": "Trung tâm Thương mại Vincom Đồng Khởi",
                "Q638512": "Tháp Tài chính Bitexco",
                "Q1949129": "Nhà hát Thành phố Hồ Chí Minh",
                "Q703871": "Bảo tàng Chứng tích Chiến tranh",
                "Q7913477": "Trường Đại học Văn Lang",
            },
            # Sua toa do Wikidata bi lam tron sai (RMIT Sai Gon thuc te o 702 Nguyen Van Linh, Quan 7)
            "coord_overrides_by_qid": {
                "Q7277005": (10.72941, 106.69390),
            },
            "require_within_regions": True,
        },
        # Bo sung chac chan cac dia danh quan trong (ke ca cac entity thieu tag o mini-prototype)
        "guaranteed_pois": [
            ("Landmark 81", "landmark", "Q20856862", "Landmark 81, Bình Thạnh, Thành phố Hồ Chí Minh, Vietnam", ["Landmark 81", "Vincom Landmark 81"]),
            ("Bệnh viện Đa khoa Sài Gòn", "hospital", "Q10743514", "Bệnh viện Đa khoa Sài Gòn, Quận 1, Thành phố Hồ Chí Minh, Vietnam", ["Bệnh viện Đa khoa Sài Gòn", "BV Đa khoa Sài Gòn"]),
            ("Nhà hát Thành phố Hồ Chí Minh", "landmark", "Q1334433", "Nhà hát Thành phố Hồ Chí Minh, Quận 1, Vietnam", ["Nhà hát Thành phố", "Nhà hát Lớn Sài Gòn", "Saigon Opera House"]),
            ("Tháp Tài chính Bitexco", "landmark", "Q638512", "Bitexco Financial Tower, Quận 1, Thành phố Hồ Chí Minh, Vietnam", ["Bitexco", "Bitexco Financial Tower"]),
            ("Chợ Bến Thành", "landmark", "Q3232879", "Chợ Bến Thành, Quận 1, Thành phố Hồ Chí Minh, Vietnam", ["Chợ Bến Thành", "Ben Thanh Market"]),
            ("Dinh Độc Lập", "landmark", "Q933384", "Dinh Độc Lập, Quận 1, Thành phố Hồ Chí Minh, Vietnam", ["Dinh Độc Lập", "Hội trường Thống Nhất"]),
            ("Nhà thờ Đức Bà Sài Gòn", "landmark", "Q428129", "Nhà thờ Đức Bà Sài Gòn, Quận 1, Thành phố Hồ Chí Minh, Vietnam", ["Nhà thờ Đức Bà", "Saigon Notre-Dame Cathedral"]),
            ("Bưu điện Trung tâm Sài Gòn", "landmark", "Q2227270", "Bưu điện Trung tâm Sài Gòn, Quận 1, Thành phố Hồ Chí Minh, Vietnam", ["Bưu điện Trung tâm Sài Gòn", "Bưu điện TP.HCM"]),
            ("Bảo tàng Chứng tích Chiến tranh", "museum", "Q703871", "Bảo tàng Chứng tích Chiến tranh, Quận 3, Thành phố Hồ Chí Minh, Vietnam", ["Bảo tàng Chứng tích Chiến tranh"]),
            ("Bảo tàng Lịch sử Thành phố Hồ Chí Minh", "museum", "Q6941045", "Bảo tàng Lịch sử Thành phố Hồ Chí Minh, Quận 1, Vietnam", ["Bảo tàng Lịch sử TP.HCM"]),
            ("Bảo tàng Mỹ thuật Thành phố Hồ Chí Minh", "museum", "Q2756351", "Bảo tàng Mỹ thuật Thành phố Hồ Chí Minh, Quận 1, Vietnam", ["Bảo tàng Mỹ thuật TP.HCM"]),
            ("Thảo Cầm Viên Sài Gòn", "park", "Q3162430", "Thảo Cầm Viên Sài Gòn, Quận 1, Thành phố Hồ Chí Minh, Vietnam", ["Thảo Cầm Viên", "Thảo Cầm Viên Sài Gòn"]),
            ("Công viên Tao Đàn", "park", "Q10752055", "Công viên Tao Đàn, Quận 1, Thành phố Hồ Chí Minh, Vietnam", ["Công viên Tao Đàn", "CV Tao Đàn"]),
            ("Công viên 23 tháng 9", "park", "Q10752046", "Công viên 23 tháng 9, Quận 1, Thành phố Hồ Chí Minh, Vietnam", ["Công viên 23/9", "Công viên 23 tháng 9"]),
        ],
    }
}


def strip_accents(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text.replace("đ", "d").replace("Đ", "D"))
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def norm_key(text: str) -> str:
    cleaned = strip_accents(text).lower()
    cleaned = re.sub(r"[^a-z0-9]+", "_", cleaned).strip("_")
    return cleaned[:48] or "entity"


def http_get_json(url: str, accept: str = "application/json", timeout: int = 30) -> Any:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": accept},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def cached_json(cache_name: str, fetcher) -> Any:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cpath = CACHE_DIR / f"{cache_name}.json"
    if cpath.exists():
        return json.loads(cpath.read_text(encoding="utf-8"))
    data = fetcher()
    cpath.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return data


def nominatim_search(
    query: str | dict[str, str],
    cache_key: str,
    limit: int = 3,
    viewbox: str | None = None,
    bounded: bool = False,
) -> list[dict[str, Any]]:
    def _fetch():
        params: dict[str, Any] = {
            "format": "jsonv2",
            "polygon_geojson": 1,
            "limit": limit,
            "accept-language": "vi",
            "countrycodes": "vn",
        }
        if isinstance(query, dict):
            params.update(query)
        else:
            params["q"] = query
        if viewbox:
            params["viewbox"] = viewbox
            if bounded:
                params["bounded"] = 1
        url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(params)
        time.sleep(1.05)  # Tuan thu chinh sach 1 req/s cua OSM Nominatim
        return http_get_json(url, timeout=20)

    return cached_json(f"nom_{cache_key}", _fetch)


def parse_wkt_point(wkt: str) -> tuple[float, float] | None:
    m = re.search(r"Point\(\s*([+-]?\d+(?:\.\d+)?)\s+([+-]?\d+(?:\.\d+)?)\s*\)", wkt, re.I)
    if not m:
        return None
    return float(m.group(2)), float(m.group(1))  # lat, lon


def fetch_wikidata_pois(cfg: dict[str, Any]) -> list[dict[str, Any]]:
    """Query Wikidata SPARQL for real HCMC POIs across 5 categories."""
    lat, lon = cfg["center"]
    radius = cfg["radius_km"]

    # Map category -> Wikidata class QIDs
    cat_queries = [
        ("hospital", "wd:Q16917"),
        ("university", "wd:Q3918 wd:Q875538"),
        ("museum", "wd:Q33506"),
        ("park", "wd:Q22698 wd:Q43501"),
        ("landmark", "wd:Q570116 wd:Q24354 wd:Q11303 wd:Q16970 wd:Q16560 wd:Q330284"),
    ]

    all_pois: list[dict[str, Any]] = []
    seen_qids: set[str] = set()

    for cat, qclasses in cat_queries:
        sparql = f"""
        SELECT DISTINCT ?item ?itemLabel ?itemDesc ?coord ?inception ?height ?viwiki WHERE {{
          SERVICE wikibase:around {{
            ?item wdt:P625 ?coord .
            bd:serviceParam wikibase:center "Point({lon} {lat})"^^geo:wktLiteral .
            bd:serviceParam wikibase:radius "{radius}" .
          }}
          VALUES ?cls {{ {qclasses} }}
          ?item wdt:P31/wdt:P279* ?cls .
          OPTIONAL {{ ?item wdt:P571 ?inception . }}
          OPTIONAL {{ ?item wdt:P2048 ?height . }}
          OPTIONAL {{
            ?viwiki schema:about ?item ;
                    schema:isPartOf <https://vi.wikipedia.org/> .
          }}
          SERVICE wikibase:label {{
            bd:serviceParam wikibase:language "vi,en" .
            ?item rdfs:label ?itemLabel .
            ?item schema:description ?itemDesc .
          }}
        }} LIMIT 60
        """
        def _run_sparql(q=sparql):
            url = "https://query.wikidata.org/sparql?" + urllib.parse.urlencode({"query": q, "format": "json"})
            time.sleep(0.5)
            return http_get_json(url, accept="application/sparql-results+json", timeout=35)

        res = cached_json(f"wd_{cfg['region_id']}_{cat}", _run_sparql)
        bindings = res.get("results", {}).get("bindings", [])
        added = 0
        for b in bindings:
            qid = b["item"]["value"].rsplit("/", 1)[-1]
            if qid in seen_qids:
                continue
            label = b.get("itemLabel", {}).get("value", "").strip()
            if not label or re.match(r"^Q\d+$", label):
                continue
            coords = parse_wkt_point(b["coord"]["value"])
            if not coords:
                continue
            p_lat, p_lon = coords

            inc_year = None
            if "inception" in b:
                try:
                    inc_year = int(b["inception"]["value"].lstrip("+").split("-")[0])
                except Exception:
                    pass
            height_m = None
            if "height" in b:
                try:
                    height_m = round(float(b["height"]["value"]), 1)
                except Exception:
                    pass
            vi_title = ""
            if "viwiki" in b:
                vi_title = urllib.parse.unquote(b["viwiki"]["value"].rsplit("/wiki/", 1)[-1]).replace("_", " ")

            seen_qids.add(qid)
            added += 1
            all_pois.append(
                {
                    "id": f"poi:{norm_key(label)}",
                    "entity_type": "poi",
                    "name": label,
                    "aliases": list(dict.fromkeys([label, strip_accents(label)])),
                    "category": cat,
                    "wikidata_id": qid,
                    "osm_type": "",
                    "osm_id": None,
                    "geometry": {
                        "type": "Point",
                        "lat": round(p_lat, 6),
                        "lon": round(p_lon, 6),
                        "wkt": f"POINT ({p_lon:.6f} {p_lat:.6f})",
                    },
                    "semantic_attributes": {
                        "inception_year": inc_year,
                        "height_m": height_m,
                        "wikidata_description_vi": b.get("itemDesc", {}).get("value", ""),
                        "wikipedia_vi_title": vi_title,
                        "wikipedia_summary_vi": "",
                    },
                }
            )
        print(f"[Wikidata:{cat:10s}] +{added} POIs", flush=True)

    # Dam bao co du cac dia danh bieu tuong (Landmark 81, BV Da khoa Sai Gon, Nha hat TP.HCM...)
    by_qid = {p["wikidata_id"]: p for p in all_pois if p.get("wikidata_id")}
    for name_vi, cat, qid, nom_q, extra_aliases in cfg["guaranteed_pois"]:
        if qid in by_qid:
            node = by_qid[qid]
            node["aliases"] = list(dict.fromkeys(node["aliases"] + extra_aliases + [strip_accents(a) for a in extra_aliases]))
            # Neu chua co osm_id, lay tu Nominatim
            continue
        results = nominatim_search(nom_q, f"poi_{norm_key(name_vi)}", limit=1)
        if results:
            r0 = results[0]
            p_lat, p_lon = float(r0["lat"]), float(r0["lon"])
            all_pois.append(
                {
                    "id": f"poi:{norm_key(name_vi)}",
                    "entity_type": "poi",
                    "name": name_vi,
                    "aliases": list(dict.fromkeys([name_vi, strip_accents(name_vi)] + extra_aliases + [strip_accents(a) for a in extra_aliases])),
                    "category": cat,
                    "wikidata_id": qid,
                    "osm_type": r0.get("osm_type", ""),
                    "osm_id": r0.get("osm_id"),
                    "geometry": {
                        "type": "Point",
                        "lat": round(p_lat, 6),
                        "lon": round(p_lon, 6),
                        "wkt": f"POINT ({p_lon:.6f} {p_lat:.6f})",
                    },
                    "semantic_attributes": {
                        "inception_year": None,
                        "height_m": None,
                        "wikidata_description_vi": "",
                        "wikipedia_vi_title": name_vi,
                        "wikipedia_summary_vi": "",
                    },
                }
            )
            print(f"[Guaranteed POI] Added via Nominatim: {name_vi} ({qid})", flush=True)

    # Deduplicate by id / very close proximity (< 40m de khong gop nham Buu dien & Nha tho Duc Ba)
    rules = cfg.get("cleaning_rules", {})
    exclude_qids = set(rules.get("exclude_qids", []))
    rename_map = rules.get("rename_vi_by_qid", {})
    coord_overrides = rules.get("coord_overrides_by_qid", {})

    deduped: list[dict[str, Any]] = []
    used_ids: set[str] = set()
    used_qids: set[str] = set()
    removed_noise = 0
    renamed_count = 0
    coord_fixed_count = 0

    for p in all_pois:
        qid = p.get("wikidata_id", "")
        if qid and qid in exclude_qids:
            removed_noise += 1
            continue
        if qid and qid in used_qids:
            continue
        if qid in rename_map:
            old_name = p["name"]
            new_name = rename_map[qid]
            if old_name != new_name:
                p["name"] = new_name
                p["id"] = f"poi:{norm_key(new_name)}"
                p["aliases"] = list(dict.fromkeys([new_name, strip_accents(new_name), old_name] + p["aliases"]))
                renamed_count += 1
        if qid in coord_overrides:
            lat_fix, lon_fix = coord_overrides[qid]
            p["geometry"]["lat"] = round(lat_fix, 6)
            p["geometry"]["lon"] = round(lon_fix, 6)
            p["geometry"]["wkt"] = f"POINT ({lon_fix:.6f} {lat_fix:.6f})"
            coord_fixed_count += 1

        if p["id"] in used_ids:
            continue
        dup = False
        for prev in deduped:
            if prev["category"] == p["category"] and haversine_km(
                p["geometry"]["lat"], p["geometry"]["lon"], prev["geometry"]["lat"], prev["geometry"]["lon"]
            ) < 0.04:
                dup = True
                break
        if dup:
            continue
        used_ids.add(p["id"])
        if qid:
            used_qids.add(qid)
        deduped.append(p)

    print(
        f"[POIs Cleaning] removed_noise={removed_noise}, renamed_vi={renamed_count}, coord_fixed={coord_fixed_count}, kept={len(deduped)}",
        flush=True,
    )

    # Enrich guaranteed POIs missing inception/height from Wikidata API in one batch
    need_wd = [p for p in deduped if p.get("wikidata_id") and p["semantic_attributes"].get("inception_year") is None]
    if need_wd:
        qids = [p["wikidata_id"] for p in need_wd][:45]
        def _fetch_wd_batch():
            url = "https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode(
                {
                    "action": "wbgetentities",
                    "ids": "|".join(qids),
                    "props": "descriptions|claims|sitelinks",
                    "languages": "vi|en",
                    "format": "json",
                }
            )
            return http_get_json(url, timeout=25)
        wd_res = cached_json(f"wd_batch_{cfg['region_id']}", _fetch_wd_batch).get("entities", {})
        for p in need_wd:
            ent = wd_res.get(p["wikidata_id"], {})
            claims = ent.get("claims", {})
            if "P571" in claims:
                try:
                    tval = claims["P571"][0]["mainsnak"]["datavalue"]["value"]["time"]
                    p["semantic_attributes"]["inception_year"] = int(tval.lstrip("+").split("-")[0])
                except Exception:
                    pass
            if "P2048" in claims and p["semantic_attributes"].get("height_m") is None:
                try:
                    hval = claims["P2048"][0]["mainsnak"]["datavalue"]["value"]["amount"]
                    p["semantic_attributes"]["height_m"] = round(float(hval.lstrip("+")), 1)
                except Exception:
                    pass
            if not p["semantic_attributes"].get("wikidata_description_vi"):
                p["semantic_attributes"]["wikidata_description_vi"] = ent.get("descriptions", {}).get("vi", {}).get("value", "")
            if not p["semantic_attributes"].get("wikipedia_vi_title"):
                p["semantic_attributes"]["wikipedia_vi_title"] = ent.get("sitelinks", {}).get("viwiki", {}).get("title", "")

    print(f"[POIs] Final deduplicated count: {len(deduped)}", flush=True)
    return deduped


def extract_polygon_rings(geojson: dict[str, Any]) -> list[list[list[float]]]:
    gtype = geojson.get("type")
    coords = geojson.get("coordinates") or []
    rings: list[list[list[float]]] = []
    if gtype == "Polygon" and coords:
        rings.append(coords[0])  # outer ring
    elif gtype == "MultiPolygon" and coords:
        for poly in coords:
            if poly and poly[0]:
                rings.append(poly[0])
    return rings


def extract_lines(geojson: dict[str, Any]) -> list[list[list[float]]]:
    gtype = geojson.get("type")
    coords = geojson.get("coordinates") or []
    if gtype == "LineString" and len(coords) >= 2:
        return [coords]
    if gtype == "MultiLineString" and coords:
        return [ln for ln in coords if len(ln) >= 2]
    return []


def fetch_regions_nominatim(cfg: dict[str, Any]) -> list[dict[str, Any]]:
    regions: list[dict[str, Any]] = []
    for q in cfg["districts"]:
        short_name = q.split(",")[0].strip()
        res = nominatim_search(q, f"reg_{norm_key(short_name)}", limit=3)
        chosen = None
        for r in res:
            gtype = r.get("geojson", {}).get("type")
            if r.get("osm_type") == "relation" and gtype in ("Polygon", "MultiPolygon"):
                chosen = r
                break
        if not chosen:
            print(f"  [Region MISS] {short_name}", flush=True)
            continue
        rings = extract_polygon_rings(chosen["geojson"])
        if not rings:
            continue
        area_km2 = multipolygon_area_km2(rings)
        if area_km2 < 0.5:
            print(f"  [Region SKIP small/invalid] {short_name} ({area_km2:.3f} km^2)", flush=True)
            continue
        c_lat, c_lon = ring_centroid(rings)
        simp_rings = [simplify_coords(rg, max_points=70) for rg in rings]
        regions.append(
            {
                "id": f"region:{norm_key(short_name)}",
                "entity_type": "region",
                "name": short_name,
                "aliases": list(dict.fromkeys([short_name, strip_accents(short_name)])),
                "category": "admin_region",
                "osm_type": chosen.get("osm_type", ""),
                "osm_id": chosen.get("osm_id"),
                "geometry": {
                    "type": "MultiPolygon",
                    "centroid_lat": round(c_lat, 6),
                    "centroid_lon": round(c_lon, 6),
                    "rings": simp_rings,
                },
                "area_km2": round(area_km2, 3),
                "semantic_attributes": {
                    "inception_year": None,
                    "height_m": None,
                    "wikidata_description_vi": f"Đơn vị hành chính tại {cfg['region_name_vi']}",
                    "wikipedia_vi_title": f"{short_name}, Thành phố Hồ Chí Minh" if short_name.startswith("Quận") else short_name,
                    "wikipedia_summary_vi": "",
                },
            }
        )
        print(f"  [Region OK] {short_name:22s} | area={area_km2:6.2f} km^2 | osm={chosen.get('osm_type')}/{chosen.get('osm_id')}", flush=True)
    return regions


def fetch_linear_nominatim(cfg: dict[str, Any]) -> list[dict[str, Any]]:
    features: list[dict[str, Any]] = []
    viewbox = cfg.get("urban_viewbox")
    items = [(name, q, "waterway") for name, q in cfg["waterways"]] + [(name, q, "road") for name, q in cfg["roads"]]

    for name, q, cat in items:
        # Dung cache_key v2 co viewbox bounded=1 cho tuyen duong & kenh noi thanh
        res = nominatim_search(
            q,
            f"line_v2_{cat}_{norm_key(name)}",
            limit=8,
            viewbox=viewbox,
            bounded=True,
        )
        all_lines: list[list[list[float]]] = []
        osm_ids: list[Any] = []
        seen_oid: set[Any] = set()
        for r in res:
            oid = r.get("osm_id")
            if oid in seen_oid:
                continue
            g = r.get("geojson", {})
            lns = extract_lines(g)
            if lns:
                seen_oid.add(oid)
                all_lines.extend([simplify_coords(ln, max_points=40) for ln in lns])
                osm_ids.append(oid)
        if not all_lines:
            print(f"  [Line MISS] {cat:8s} | {name}", flush=True)
            continue
        length_km = polyline_length_km(all_lines)
        if length_km < 0.2:
            continue
        all_pts = [pt for ln in all_lines for pt in ln]
        mid_pt = all_pts[len(all_pts) // 2]
        features.append(
            {
                "id": f"{cat}:{norm_key(name)}",
                "entity_type": cat,
                "name": name,
                "aliases": list(dict.fromkeys([name, strip_accents(name), name.replace("Đường ", "")])),
                "category": cat,
                "osm_type": "way_group",
                "osm_ids": osm_ids,
                "geometry": {
                    "type": "MultiLineString",
                    "mid_lat": round(mid_pt[1], 6),
                    "mid_lon": round(mid_pt[0], 6),
                    "lines": all_lines,
                },
                "length_km": round(length_km, 3),
                "num_segments": len(all_lines),
                "semantic_attributes": {
                    "inception_year": None,
                    "height_m": None,
                    "wikidata_description_vi": f"{'Sông/kênh' if cat == 'waterway' else 'Tuyến đường'} tại {cfg['region_name_vi']}",
                    "wikipedia_vi_title": name,
                    "wikipedia_summary_vi": "",
                },
            }
        )
        print(f"  [Line OK  ] {cat:8s} | {name:28s} | len={length_km:6.2f} km ({len(all_lines)} segs)", flush=True)
    return features


def enrich_vi_wikipedia(entities: list[dict[str, Any]], max_calls: int = 45) -> None:
    calls = 0
    for ent in entities:
        title = ent["semantic_attributes"].get("wikipedia_vi_title", "")
        if not title or calls >= max_calls:
            continue
        ckey = f"wiki_{norm_key(title)}"
        cpath = CACHE_DIR / f"{ckey}.json"
        try:
            if cpath.exists():
                wres = json.loads(cpath.read_text(encoding="utf-8"))
            else:
                encoded = urllib.parse.quote(title.replace(" ", "_"))
                wurl = f"https://vi.wikipedia.org/api/rest_v1/page/summary/{encoded}"
                wres = http_get_json(wurl, timeout=12)
                cpath.write_text(json.dumps(wres, ensure_ascii=False), encoding="utf-8")
                time.sleep(0.08)
            ent["semantic_attributes"]["wikipedia_summary_vi"] = (wres.get("extract") or "")[:360]
            calls += 1
        except Exception:
            pass
    print(f"[Wikipedia VI] Enriched {calls} summaries", flush=True)


def compute_spatial_edges(
    pois: list[dict[str, Any]],
    regions: list[dict[str, Any]],
    lines: list[dict[str, Any]],
    near_km: float = 1.5,
) -> list[dict[str, Any]]:
    edges: list[dict[str, Any]] = []

    within_cnt = 0
    for poi in pois:
        lon, lat = poi["geometry"]["lon"], poi["geometry"]["lat"]
        for reg in regions:
            if point_in_multipolygon(lon, lat, reg["geometry"]["rings"]):
                edges.append({"source": poi["id"], "target": reg["id"], "relation": "within"})
                within_cnt += 1

    inter_cnt = 0
    for feat in lines:
        for reg in regions:
            if lines_intersect_multipolygon(feat["geometry"]["lines"], reg["geometry"]["rings"]):
                edges.append({"source": feat["id"], "target": reg["id"], "relation": "intersects"})
                inter_cnt += 1

    near_cnt = 0
    for i, u in enumerate(pois):
        for j, v in enumerate(pois):
            if i == j:
                continue
            d = haversine_km(u["geometry"]["lat"], u["geometry"]["lon"], v["geometry"]["lat"], v["geometry"]["lon"])
            if d <= near_km:
                b = initial_bearing_deg(u["geometry"]["lat"], u["geometry"]["lon"], v["geometry"]["lat"], v["geometry"]["lon"])
                dir_vi, dir_en = angle_to_direction(b)
                edges.append(
                    {
                        "source": u["id"],
                        "target": v["id"],
                        "relation": "near",
                        "distance_km": round(d, 3),
                        "bearing_deg": round(b, 1),
                        "direction_vi": dir_vi,
                        "direction_en": dir_en,
                    }
                )
                near_cnt += 1

    print(f"[Edges] within={within_cnt}, intersects={inter_cnt}, near={near_cnt} (total={len(edges)})", flush=True)
    return edges


def build_region_kg(region_key: str = "vn_hcmc") -> None:
    cfg = REGION_CONFIGS[region_key]
    out_dir = pathlib.Path("data/vn_spatial_kg")
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"=== Building Expanded Multi-Geometry Spatial KG: {cfg['region_name_vi']} ===", flush=True)
    pois_raw = fetch_wikidata_pois(cfg)
    regions = fetch_regions_nominatim(cfg)
    lines = fetch_linear_nominatim(cfg)

    # Loc dong bo: chi giu POI nam ben trong 13 polygon quan noi thanh (tranh lech between within vs range)
    outside_removed = 0
    if cfg.get("cleaning_rules", {}).get("require_within_regions", False):
        pois = []
        for p in pois_raw:
            lon, lat = p["geometry"]["lon"], p["geometry"]["lat"]
            if any(point_in_multipolygon(lon, lat, r["geometry"]["rings"]) for r in regions):
                pois.append(p)
            else:
                outside_removed += 1
        print(f"[Spatial Consistency Filter] Removed {outside_removed} outer-district POIs; kept {len(pois)} inner-city POIs", flush=True)
    else:
        pois = pois_raw

    enrich_vi_wikipedia(pois, max_calls=55)
    edges = compute_spatial_edges(pois, regions, lines, near_km=1.5)

    poi_by_cat: dict[str, int] = {}
    for p in pois:
        poi_by_cat[p["category"]] = poi_by_cat.get(p["category"], 0) + 1

    line_by_cat: dict[str, int] = {}
    for ln in lines:
        line_by_cat[ln["category"]] = line_by_cat.get(ln["category"], 0) + 1

    all_entities = pois + regions + lines
    stats = {
        "region_id": cfg["region_id"],
        "region_name_vi": cfg["region_name_vi"],
        "num_pois": len(pois),
        "pois_by_category": poi_by_cat,
        "num_regions": len(regions),
        "num_lines": len(lines),
        "lines_by_category": line_by_cat,
        "num_entities_total": len(all_entities),
        "num_with_wikidata": sum(1 for e in pois if e.get("wikidata_id")),
        "num_with_inception_year": sum(1 for e in pois if e["semantic_attributes"].get("inception_year")),
        "num_with_wiki_summary_vi": sum(1 for e in pois if e["semantic_attributes"].get("wikipedia_summary_vi")),
        "edges_by_relation": {
            rel: sum(1 for ed in edges if ed["relation"] == rel)
            for rel in ("within", "intersects", "near")
        },
        "cleaning_summary": {
            "excluded_noise_qids": len(cfg.get("cleaning_rules", {}).get("exclude_qids", [])),
            "renamed_to_vi": len(cfg.get("cleaning_rules", {}).get("rename_vi_by_qid", {})),
            "coord_fixes": len(cfg.get("cleaning_rules", {}).get("coord_overrides_by_qid", {})),
            "removed_outside_13_districts": outside_removed,
        },
    }

    kg = {
        "metadata": {
            "region_id": cfg["region_id"],
            "region_name_vi": cfg["region_name_vi"],
            "region_name_en": cfg["region_name_en"],
            "sources": [
                "Wikidata SPARQL (wikibase:around)",
                "OpenStreetMap Nominatim (polygon_geojson=1)",
                "Wikipedia tiếng Việt REST API",
            ],
            "stats": stats,
        },
        "pois": pois,
        "regions": regions,
        "lines": lines,
        "edges": edges,
    }

    kg_path = out_dir / "hcmc_spatial_kg.json"
    stats_path = out_dir / "hcmc_kg_stats.json"
    kg_path.write_text(json.dumps(kg, ensure_ascii=False, indent=2), encoding="utf-8")
    stats_path.write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\n=== SUMMARY STATS ===", flush=True)
    print(json.dumps(stats, ensure_ascii=False, indent=2), flush=True)
    print(f"\n[SAVED] {kg_path}", flush=True)


if __name__ == "__main__":
    build_region_kg("vn_hcmc")
