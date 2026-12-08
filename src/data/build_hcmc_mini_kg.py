"""
LM08 - Mini Spatial Knowledge Graph Prototype for Ho Chi Minh City (TP.HCM)
Thu thap du lieu that tu OpenStreetMap (Overpass API) + Wikipedia/Wikidata tieng Viet,
xay dung Spatial KG chuan hoa va tinh toan quan he khong gian (khoang cach geodesic, goc phuong vi, 8 huong),
dong thoi sinh bo cau hoi - dap an mau kiem chuan cho Slide Seminar (Slide 5 & Slide 10).

Thiet ke tong quat theo vung (region_config) de de dang mo rong sang Ha Noi hoac cac tinh/thanh khac sau nay.
"""

from __future__ import annotations

import json
import math
import pathlib
import time
import urllib.parse
import urllib.request
from typing import Any

# Cau hinh khu vuc - co the thay doi / them khu vuc moi (Ha Noi, Da Nang...) ma khong doi logic
REGION_CONFIG = {
    "region_id": "vn_hcmc",
    "region_name_vi": "Thành phố Hồ Chí Minh",
    "region_name_en": "Ho Chi Minh City",
    # Bounding box trung tam TP.HCM (Quan 1, 3, 4, 5, 10, Binh Thanh, Phu Nhuan)
    # south, west, north, east
    "bbox": (10.745, 106.650, 10.810, 106.725),
}

# Danh sach thuc the muc tieu noi tieng tai TP.HCM co ca OSM & Wikipedia/Wikidata de lam mini-prototype sach & truc quan
TARGET_SEED_QUERIES = [
    # Landmarks / Museums / Attractions
    {"key": "ben_thanh", "search_names": ["Chợ Bến Thành", "Ben Thanh Market"], "category": "landmark", "aliases": ["Chợ Bến Thành", "Ben Thanh Market"]},
    {"key": "dinh_doc_lap", "search_names": ["Dinh Độc Lập", "Hội trường Thống Nhất", "Independence Palace"], "category": "landmark", "aliases": ["Dinh Độc Lập", "Hội trường Thống Nhất", "Independence Palace"]},
    {"key": "nha_tho_duc_ba", "search_names": ["Nhà thờ chính tòa Đức Bà Sài Gòn", "Nhà thờ Đức Bà", "Notre-Dame Cathedral"], "category": "landmark", "aliases": ["Nhà thờ Đức Bà", "Nhà thờ Đức Bà Sài Gòn"]},
    {"key": "buu_dien_trung_tam", "search_names": ["Bưu điện Trung tâm Sài Gòn", "Bưu điện Thành phố"], "category": "landmark", "aliases": ["Bưu điện Trung tâm Sài Gòn", "Bưu điện TP.HCM"]},
    {"key": "nha_hat_tp", "search_names": ["Nhà hát Thành phố Hồ Chí Minh", "Nhà hát Lớn Thành phố"], "category": "landmark", "aliases": ["Nhà hát Thành phố", "Nhà hát Lớn Sài Gòn"]},
    {"key": "bao_tang_chung_tich", "search_names": ["Bảo tàng Chứng tích Chiến tranh", "War Remnants Museum"], "category": "museum", "aliases": ["Bảo tàng Chứng tích Chiến tranh"]},
    {"key": "bao_tang_lich_su", "search_names": ["Bảo tàng Lịch sử Thành phố Hồ Chí Minh", "Bảo tàng Lịch sử Việt Nam"], "category": "museum", "aliases": ["Bảo tàng Lịch sử TP.HCM"]},
    {"key": "bao_tang_my_thuat", "search_names": ["Bảo tàng Mỹ thuật Thành phố Hồ Chí Minh", "Bảo tàng Mỹ thuật"], "category": "museum", "aliases": ["Bảo tàng Mỹ thuật TP.HCM"]},
    {"key": "landmark_81", "search_names": ["Landmark 81", "Vincom Landmark 81"], "category": "landmark", "aliases": ["Landmark 81", "Tòa nhà Landmark 81"]},
    {"key": "bitexco", "search_names": ["Tháp Tài chính Bitexco", "Bitexco Financial Tower"], "category": "landmark", "aliases": ["Bitexco", "Tòa nhà Bitexco"]},
    # Hospitals
    {"key": "bv_da_khoa_sg", "search_names": ["Bệnh viện Đa khoa Sài Gòn"], "category": "hospital", "aliases": ["Bệnh viện Đa khoa Sài Gòn", "BV Đa khoa Sài Gòn"]},
    {"key": "bv_tu_du", "search_names": ["Bệnh viện Từ Dũ"], "category": "hospital", "aliases": ["Bệnh viện Từ Dũ", "BV Từ Dũ"]},
    {"key": "bv_cho_ray", "search_names": ["Bệnh viện Chợ Rẫy"], "category": "hospital", "aliases": ["Bệnh viện Chợ Rẫy", "BV Chợ Rẫy"]},
    {"key": "bv_nhi_dong_2", "search_names": ["Bệnh viện Nhi đồng 2", "Bệnh viện Nhi Đồng 2"], "category": "hospital", "aliases": ["Bệnh viện Nhi đồng 2", "BV Nhi đồng 2"]},
    # Universities
    {"key": "dh_khtn", "search_names": ["Trường Đại học Khoa học Tự nhiên", "Đại học Khoa học Tự nhiên"], "category": "university", "aliases": ["ĐH Khoa học Tự nhiên TP.HCM", "HCMUS", "Trường ĐH KHTN"]},
    {"key": "dh_khxhnv", "search_names": ["Trường Đại học Khoa học Xã hội và Nhân văn"], "category": "university", "aliases": ["ĐH KHXH&NV TP.HCM", "USSH"]},
    {"key": "dh_bach_khoa", "search_names": ["Trường Đại học Bách khoa", "Đại học Bách khoa"], "category": "university", "aliases": ["ĐH Bách khoa TP.HCM", "HCMUT"]},
    {"key": "dh_kinh_te", "search_names": ["Đại học Kinh tế Thành phố Hồ Chí Minh", "Trường Đại học Kinh tế"], "category": "university", "aliases": ["UEH", "ĐH Kinh tế TP.HCM"]},
    # Parks
    {"key": "cv_tao_dan", "search_names": ["Công viên Tao Đàn"], "category": "park", "aliases": ["Công viên Tao Đàn", "CV Tao Đàn"]},
    {"key": "thao_cam_vien", "search_names": ["Thảo Cầm Viên Sài Gòn", "Thảo Cầm Viên"], "category": "park", "aliases": ["Thảo Cầm Viên", "Thảo Cầm Viên Sài Gòn"]},
    {"key": "cv_23_9", "search_names": ["Công viên 23 tháng 9", "Công viên 23/9"], "category": "park", "aliases": ["Công viên 23/9", "Công viên 23 tháng 9"]},
]

USER_AGENT = "LM08-SpatialKGQA-StudentResearch/1.0 (Academic NLP Project)"


def http_get_json(url: str, data: bytes | None = None, timeout: int = 45) -> dict[str, Any]:
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_osm_hcmc_candidates(bbox: tuple[float, float, float, float]) -> list[dict[str, Any]]:
    """Query Overpass API once for POIs with wikidata/wikipedia or matching major categories in central HCMC."""
    s, w, n, e = bbox
    query = f"""
    [out:json][timeout:45];
    (
      nwr["name"]["wikidata"]({s},{w},{n},{e});
      nwr["name"]["wikipedia"]({s},{w},{n},{e});
      nwr["amenity"~"^(hospital|university)$"]["name"]({s},{w},{n},{e});
      nwr["tourism"~"^(museum|attraction)$"]["name"]({s},{w},{n},{e});
      nwr["leisure"="park"]["name"]({s},{w},{n},{e});
    );
    out center tags;
    """
    payload = urllib.parse.urlencode({"data": query}).encode("utf-8")
    endpoints = [
        "https://overpass-api.de/api/interpreter",
        "https://overpass.kumi.systems/api/interpreter",
    ]
    last_err = None
    for ep in endpoints:
        try:
            res = http_get_json(ep, data=payload, timeout=50)
            elements = res.get("elements", [])
            if elements:
                print(f"[OSM] Fetched {len(elements)} raw elements from {ep}")
                return elements
        except Exception as exc:
            last_err = exc
            print(f"[OSM] Endpoint {ep} failed: {exc}")
    raise RuntimeError(f"All Overpass endpoints failed: {last_err}")


def extract_lat_lon(el: dict[str, Any]) -> tuple[float, float] | None:
    if "lat" in el and "lon" in el:
        return float(el["lat"]), float(el["lon"])
    center = el.get("center")
    if center and "lat" in center and "lon" in center:
        return float(center["lat"]), float(center["lon"])
    return None


def match_seed_entities(elements: list[dict[str, Any]]) -> list[dict[str, Any]]:
    matched: list[dict[str, Any]] = []
    for seed in TARGET_SEED_QUERIES:
        best_el = None
        best_score = -1
        for el in elements:
            tags = el.get("tags", {})
            name = tags.get("name", "")
            name_vi = tags.get("name:vi", "")
            name_en = tags.get("name:en", "")
            all_names = f"{name} | {name_vi} | {name_en}".lower()
            coords = extract_lat_lon(el)
            if not coords:
                continue

            hit = False
            exact = False
            for sn in seed["search_names"]:
                sn_l = sn.lower()
                if name.lower() == sn_l or name_vi.lower() == sn_l:
                    hit = True
                    exact = True
                    break
                if sn_l in all_names:
                    hit = True
            if not hit:
                continue

            # Score: uu tien match chinh xac, co wikidata/wikipedia, va la way/relation (co hinh hoc day du)
            score = 0
            if exact:
                score += 50
            if "wikidata" in tags:
                score += 20
            if "wikipedia" in tags:
                score += 15
            if el.get("type") in ("way", "relation"):
                score += 5
            # Tranh match nham cua hang / tram xe buyt mang ten dia danh
            if tags.get("highway") == "bus_stop" or tags.get("public_transport") or tags.get("shop") == "convenience":
                score -= 40
            if seed["category"] == "hospital" and tags.get("amenity") == "hospital":
                score += 25
            if seed["category"] == "university" and tags.get("amenity") == "university":
                score += 25
            if seed["category"] == "museum" and tags.get("tourism") == "museum":
                score += 25
            if seed["category"] == "park" and tags.get("leisure") == "park":
                score += 25

            if score > best_score:
                best_score = score
                best_el = el

        if best_el and best_score >= 0:
            tags = best_el.get("tags", {})
            lat, lon = extract_lat_lon(best_el)  # type: ignore[misc]
            matched.append(
                {
                    "id": f"hcmc:{seed['key']}",
                    "name": tags.get("name:vi") or tags.get("name") or seed["search_names"][0],
                    "name_en": tags.get("name:en") or "",
                    "aliases": list(dict.fromkeys(seed["aliases"] + [tags.get("name", "")])),
                    "category": seed["category"],
                    "osm_type": best_el.get("type"),
                    "osm_id": best_el.get("id"),
                    "geometry": {
                        "type": "Point",
                        "lat": round(lat, 6),
                        "lon": round(lon, 6),
                        "wkt": f"POINT ({lon:.6f} {lat:.6f})",
                    },
                    "osm_tags": {
                        k: tags[k]
                        for k in ("amenity", "tourism", "leisure", "historic", "building", "addr:street", "addr:district", "addr:suburb", "website")
                        if k in tags
                    },
                    "wikidata_id": tags.get("wikidata", ""),
                    "wikipedia_tag": tags.get("wikipedia", ""),
                }
            )
            print(f"  [MATCH] {seed['key']:20s} -> {tags.get('name')} ({best_el.get('type')}/{best_el.get('id')}, wikidata={tags.get('wikidata', '-')})")
        else:
            print(f"  [MISS ] {seed['key']}")
    return matched


def fetch_wikidata_and_wiki_vi(nodes: list[dict[str, Any]]) -> None:
    """Enrich matched nodes with Wikidata inception year & Vietnamese Wikipedia summary."""
    qids = [n["wikidata_id"] for n in nodes if n.get("wikidata_id")]
    wd_map: dict[str, dict[str, Any]] = {}
    if qids:
        url = (
            "https://www.wikidata.org/w/api.php?"
            + urllib.parse.urlencode(
                {
                    "action": "wbgetentities",
                    "ids": "|".join(qids),
                    "props": "labels|descriptions|claims|sitelinks",
                    "languages": "vi|en",
                    "format": "json",
                }
            )
        )
        try:
            data = http_get_json(url, timeout=30)
            wd_map = data.get("entities", {})
            print(f"[Wikidata] Enriched {len(wd_map)} entities")
        except Exception as exc:
            print(f"[Wikidata] Failed: {exc}")

    for node in nodes:
        qid = node.get("wikidata_id", "")
        ent = wd_map.get(qid, {})
        claims = ent.get("claims", {})
        # P571 = inception (nam thanh lap / xay dung)
        inception_year = None
        if "P571" in claims:
            try:
                tval = claims["P571"][0]["mainsnak"]["datavalue"]["value"]["time"]
                # Format: "+1914-00-00T00:00:00Z"
                inception_year = int(tval.lstrip("+").split("-")[0])
            except Exception:
                pass

        vi_desc = ent.get("descriptions", {}).get("vi", {}).get("value", "")
        vi_title = ent.get("sitelinks", {}).get("viwiki", {}).get("title", "")
        if not vi_title and node.get("wikipedia_tag", "").startswith("vi:"):
            vi_title = node["wikipedia_tag"].split("vi:", 1)[1]

        wiki_summary = ""
        if vi_title:
            try:
                encoded = urllib.parse.quote(vi_title.replace(" ", "_"))
                wurl = f"https://vi.wikipedia.org/api/rest_v1/page/summary/{encoded}"
                wres = http_get_json(wurl, timeout=20)
                wiki_summary = (wres.get("extract") or "")[:360]
                time.sleep(0.15)
            except Exception:
                pass

        node["semantic_attributes"] = {
            "inception_year": inception_year,
            "wikidata_description_vi": vi_desc,
            "wikipedia_vi_title": vi_title,
            "wikipedia_summary_vi": wiki_summary,
        }


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0088  # Mean Earth radius (km)
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def initial_bearing_deg(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dlam = math.radians(lon2 - lon1)
    y = math.sin(dlam) * math.cos(phi2)
    x = math.cos(phi1) * math.sin(phi2) - math.sin(phi1) * math.cos(phi2) * math.cos(dlam)
    return (math.degrees(math.atan2(y, x)) + 360.0) % 360.0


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


def build_spatial_edges(nodes: list[dict[str, Any]], near_threshold_km: float = 1.5) -> list[dict[str, Any]]:
    edges: list[dict[str, Any]] = []
    for i, u in enumerate(nodes):
        for j, v in enumerate(nodes):
            if i == j:
                continue
            dist = haversine_km(
                u["geometry"]["lat"], u["geometry"]["lon"],
                v["geometry"]["lat"], v["geometry"]["lon"],
            )
            if dist <= near_threshold_km:
                bearing = initial_bearing_deg(
                    u["geometry"]["lat"], u["geometry"]["lon"],
                    v["geometry"]["lat"], v["geometry"]["lon"],
                )
                dir_vi, dir_en = angle_to_direction(bearing)
                edges.append(
                    {
                        "source": u["id"],
                        "target": v["id"],
                        "relation": "near",
                        "distance_km": round(dist, 3),
                        "bearing_deg": round(bearing, 1),
                        "direction_vi": dir_vi,
                        "direction_en": dir_en,
                    }
                )
    return edges


def generate_verified_sample_qa(nodes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Sinh 6 cau hoi mau dai dien cho 6 nhom truy van khong gian voi dap an tinh tat dinh tu Spatial KG."""
    by_id = {n["id"]: n for n in nodes}
    qa_pairs: list[dict[str, Any]] = []

    def dist_pair(a: dict[str, Any], b: dict[str, Any]) -> float:
        return haversine_km(a["geometry"]["lat"], a["geometry"]["lon"], b["geometry"]["lat"], b["geometry"]["lon"])

    def bearing_pair(a: dict[str, Any], b: dict[str, Any]) -> float:
        return initial_bearing_deg(a["geometry"]["lat"], a["geometry"]["lon"], b["geometry"]["lat"], b["geometry"]["lon"])

    # 1. KNN + Name (Gan nhat)
    if "hcmc:ben_thanh" in by_id:
        anchor = by_id["hcmc:ben_thanh"]
        hospitals = [n for n in nodes if n["category"] == "hospital"]
        if hospitals:
            nearest = min(hospitals, key=lambda h: dist_pair(anchor, h))
            d_km = round(dist_pair(anchor, nearest), 3)
            qa_pairs.append(
                {
                    "id": "vn_hcmc_01",
                    "type": "knn+name",
                    "answer_type": "name",
                    "question": f"Bệnh viện nào nằm gần {anchor['name']} nhất?",
                    "ground_truth": nearest["name"],
                    "supporting_facts": {
                        "anchor": anchor["id"],
                        "result": nearest["id"],
                        "distance_km": d_km,
                    },
                }
            )
            # 2. KNN + Distance
            qa_pairs.append(
                {
                    "id": "vn_hcmc_02",
                    "type": "knn+distance",
                    "answer_type": "distance",
                    "question": f"Khoảng cách đường chim bay từ {anchor['name']} đến bệnh viện gần nhất là bao nhiêu km?",
                    "ground_truth": d_km,
                    "unit": "km",
                    "supporting_facts": {
                        "anchor": anchor["id"],
                        "nearest_entity": nearest["name"],
                    },
                }
            )

    # 3. Range + Count
    if "hcmc:dinh_doc_lap" in by_id:
        anchor = by_id["hcmc:dinh_doc_lap"]
        radius_km = 1.5
        museums_in_range = [
            n for n in nodes
            if n["category"] == "museum" and dist_pair(anchor, n) <= radius_km
        ]
        qa_pairs.append(
            {
                "id": "vn_hcmc_03",
                "type": "range+count",
                "answer_type": "count",
                "question": f"Có bao nhiêu bảo tàng trong tập dữ liệu nằm trong bán kính {radius_km} km tính từ {anchor['name']}?",
                "ground_truth": len(museums_in_range),
                "supporting_facts": {
                    "anchor": anchor["id"],
                    "radius_km": radius_km,
                    "matched_entities": [
                        {"name": m["name"], "distance_km": round(dist_pair(anchor, m), 3)}
                        for m in sorted(museums_in_range, key=lambda x: dist_pair(anchor, x))
                    ],
                },
            }
        )

        # 4. Direction / Angle
        if "hcmc:landmark_81" in by_id:
            target = by_id["hcmc:landmark_81"]
            ang = round(bearing_pair(anchor, target), 1)
            dir_vi, dir_en = angle_to_direction(ang)
            qa_pairs.append(
                {
                    "id": "vn_hcmc_04",
                    "type": "pair+angle",
                    "answer_type": "angle",
                    "question": f"Từ {anchor['name']} đi theo hướng nào để đến {target['name']}?",
                    "ground_truth": {"direction_vi": dir_vi, "direction_en": dir_en, "bearing_deg": ang},
                    "supporting_facts": {
                        "source": anchor["id"],
                        "target": target["id"],
                        "distance_km": round(dist_pair(anchor, target), 3),
                    },
                }
            )

        # 5. Range + Direction + Name
        east_parks = [
            n for n in nodes
            if n["category"] == "park"
            and dist_pair(anchor, n) <= 3.0
            and angle_to_direction(bearing_pair(anchor, n))[1] in ("east", "northeast")
        ]
        if east_parks:
            qa_pairs.append(
                {
                    "id": "vn_hcmc_05",
                    "type": "range:direction+name",
                    "answer_type": "name",
                    "question": f"Công viên nào nằm trong bán kính 3 km về phía Đông hoặc Đông Bắc của {anchor['name']}?",
                    "ground_truth": [p["name"] for p in east_parks],
                    "supporting_facts": [
                        {
                            "name": p["name"],
                            "distance_km": round(dist_pair(anchor, p), 3),
                            "bearing_deg": round(bearing_pair(anchor, p), 1),
                            "direction_vi": angle_to_direction(bearing_pair(anchor, p))[0],
                        }
                        for p in east_parks
                    ],
                }
            )

    # 6. Multi-source (OSM Spatial + Wikidata/Wikipedia Inception Year — tuong tu T7 trong GS-QA!)
    if "hcmc:nha_tho_duc_ba" in by_id:
        anchor = by_id["hcmc:nha_tho_duc_ba"]
        museums_with_year = [
            n for n in nodes
            if n["category"] == "museum" and n["semantic_attributes"].get("inception_year")
        ]
        if museums_with_year:
            nearest_m = min(museums_with_year, key=lambda m: dist_pair(anchor, m))
            qa_pairs.append(
                {
                    "id": "vn_hcmc_06",
                    "type": "knn+name+multi_source1",
                    "answer_type": "multi_source_attribute",
                    "question": f"Bảo tàng gần {anchor['name']} nhất được thành lập vào năm nào?",
                    "ground_truth": str(nearest_m["semantic_attributes"]["inception_year"]),
                    "supporting_facts": {
                        "anchor": anchor["id"],
                        "nearest_museum": nearest_m["name"],
                        "distance_km": round(dist_pair(anchor, nearest_m), 3),
                        "wikidata_id": nearest_m["wikidata_id"],
                        "inception_year": nearest_m["semantic_attributes"]["inception_year"],
                    },
                }
            )

    return qa_pairs


def main() -> None:
    out_dir = pathlib.Path("data/vn_spatial_kg")
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"=== Building Mini Spatial KG for {REGION_CONFIG['region_name_vi']} ===")
    elements = fetch_osm_hcmc_candidates(REGION_CONFIG["bbox"])
    nodes = match_seed_entities(elements)
    fetch_wikidata_and_wiki_vi(nodes)
    edges = build_spatial_edges(nodes, near_threshold_km=1.5)
    qa_pairs = generate_verified_sample_qa(nodes)

    kg = {
        "metadata": {
            **REGION_CONFIG,
            "num_nodes": len(nodes),
            "num_edges": len(edges),
            "near_threshold_km": 1.5,
            "sources": ["OpenStreetMap (Overpass API)", "Wikidata API", "Wikipedia tiếng Việt REST API"],
        },
        "nodes": nodes,
        "edges": edges,
    }

    kg_path = out_dir / "hcmc_mini_kg.json"
    qa_path = out_dir / "hcmc_mini_qa.json"
    kg_path.write_text(json.dumps(kg, ensure_ascii=False, indent=2), encoding="utf-8")
    qa_path.write_text(json.dumps(qa_pairs, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"\n[DONE] Saved Spatial KG: {kg_path} ({len(nodes)} nodes, {len(edges)} near-edges)")
    print(f"[DONE] Saved Sample QA : {qa_path} ({len(qa_pairs)} verified Vietnamese QA pairs)")
    print("\n=== VERIFIED SAMPLE QA PAIRS ===")
    for qa in qa_pairs:
        print(f"- [{qa['type']}] Q: {qa['question']}")
        print(f"  -> GT: {qa['ground_truth']}")


if __name__ == "__main__":
    main()
