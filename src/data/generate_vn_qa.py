"""
LM08 - Deterministic Vietnamese Benchmark Generator: VN-SpatialKGQA v1 (TP. Ho Chi Minh)
Sinh bo cau hoi - dap an tieng Viet da dang vi tu khong gian (tuong duong GS-QA + Spatial KG)
tu do thi da hinh hoc `data/vn_spatial_kg/hcmc_spatial_kg.json`, co chia tap dev/test phan tang
theo nhom template de phuc vu danh gia Baseline va Phuong phap de xuat.
"""

from __future__ import annotations

import json
import pathlib
import random
from typing import Any

from spatial_geom import (
    angle_to_direction,
    haversine_km,
    initial_bearing_deg,
    is_towards,
)

SEED = 42

CAT_LABEL_VI = {
    "hospital": "bệnh viện",
    "university": "trường đại học",
    "museum": "bảo tàng",
    "park": "công viên",
    "landmark": "địa danh nổi bật",
}

DIR_VI_TO_EN = {
    "Bắc": "north",
    "Đông Bắc": "northeast",
    "Đông": "east",
    "Đông Nam": "southeast",
    "Nam": "south",
    "Tây Nam": "southwest",
    "Tây": "west",
    "Tây Bắc": "northwest",
}


def dist_poi(a: dict[str, Any], b: dict[str, Any]) -> float:
    return haversine_km(a["geometry"]["lat"], a["geometry"]["lon"], b["geometry"]["lat"], b["geometry"]["lon"])


def bear_poi(a: dict[str, Any], b: dict[str, Any]) -> float:
    return initial_bearing_deg(a["geometry"]["lat"], a["geometry"]["lon"], b["geometry"]["lat"], b["geometry"]["lon"])


def is_clean_vi_name(name: str) -> bool:
    """Uu tien cac ten thuc the ro rang, de doc bang tieng Viet/pho bien."""
    if len(name) < 4 or len(name) > 85:
        return False
    bad_sub = ("Category:", "List of", "Q")
    if name.startswith(bad_sub):
        return False
    return True


def generate_dataset(kg: dict[str, Any]) -> list[dict[str, Any]]:
    rng = random.Random(SEED)
    pois = [p for p in kg["pois"] if is_clean_vi_name(p["name"])]
    regions = kg["regions"]
    lines = kg["lines"]
    edges = kg["edges"]

    pois_by_id = {p["id"]: p for p in pois}
    regs_by_id = {r["id"]: r for r in regions}
    lines_by_id = {l["id"]: l for l in lines}

    # Index edges
    within_by_reg: dict[str, list[dict[str, Any]]] = {r["id"]: [] for r in regions}
    for ed in edges:
        if ed["relation"] == "within" and ed["source"] in pois_by_id and ed["target"] in within_by_reg:
            within_by_reg[ed["target"]].append(pois_by_id[ed["source"]])

    inter_by_reg: dict[str, list[dict[str, Any]]] = {r["id"]: [] for r in regions}
    for ed in edges:
        if ed["relation"] == "intersects" and ed["source"] in lines_by_id and ed["target"] in inter_by_reg:
            inter_by_reg[ed["target"]].append(lines_by_id[ed["source"]])

    by_cat: dict[str, list[dict[str, Any]]] = {}
    for p in pois:
        by_cat.setdefault(p["category"], []).append(p)

    # Uu tien cac anchor noi tieng (co wikipedia summary hoac landmark/museum/hospital/university)
    anchors = [p for p in pois if p["semantic_attributes"].get("wikipedia_summary_vi") or p["category"] == "landmark"]
    rng.shuffle(anchors)

    dataset: list[dict[str, Any]] = []
    qid_counter = 1

    def add_item(
        qtype: str,
        answer_type: str,
        question: str,
        ground_truth: Any,
        supporting_facts: Any,
        unit: str | None = None,
    ) -> None:
        nonlocal qid_counter
        item: dict[str, Any] = {
            "id": f"vn_hcmc_{qid_counter:03d}",
            "type": qtype,
            "answer_type": answer_type,
            "question": question,
            "ground_truth": ground_truth,
            "supporting_facts": supporting_facts,
        }
        if unit:
            item["unit"] = unit
        dataset.append(item)
        qid_counter += 1

    # 1. knn+name (20 cau)
    target_cats = ["hospital", "university", "museum", "park"]
    cnt = 0
    seen_pairs: set[tuple[str, str]] = set()
    for anc in anchors:
        if cnt >= 20:
            break
        cat = target_cats[cnt % len(target_cats)]
        if (anc["id"], cat) in seen_pairs:
            continue
        cands = [p for p in by_cat.get(cat, []) if p["id"] != anc["id"]]
        if not cands:
            continue
        nearest = min(cands, key=lambda c: dist_poi(anc, c))
        d = round(dist_poi(anc, nearest), 3)
        if d < 0.05:
            continue
        seen_pairs.add((anc["id"], cat))
        add_item(
            "knn+name",
            "name",
            f"{CAT_LABEL_VI[cat].capitalize()} nào nằm gần {anc['name']} nhất?",
            nearest["name"],
            {"anchor_id": anc["id"], "target_category": cat, "result_id": nearest["id"], "distance_km": d},
        )
        cnt += 1

    # 2. knn+distance (20 cau)
    cnt = 0
    for anc in reversed(anchors):
        if cnt >= 20:
            break
        cat = target_cats[cnt % len(target_cats)]
        cands = [p for p in by_cat.get(cat, []) if p["id"] != anc["id"]]
        if not cands:
            continue
        nearest = min(cands, key=lambda c: dist_poi(anc, c))
        d = round(dist_poi(anc, nearest), 3)
        if d < 0.1:
            continue
        add_item(
            "knn+distance",
            "distance",
            f"Khoảng cách đường chim bay từ {anc['name']} đến {CAT_LABEL_VI[cat]} gần nhất là bao nhiêu km?",
            d,
            {"anchor_id": anc["id"], "target_category": cat, "nearest_name": nearest["name"], "nearest_id": nearest["id"]},
            unit="km",
        )
        cnt += 1

    # 3. knn:direction+name (20 cau)
    cnt = 0
    dir_list = list(DIR_VI_TO_EN.keys())
    for anc in anchors:
        if cnt >= 20:
            break
        cat = target_cats[cnt % len(target_cats)]
        cands = [p for p in by_cat.get(cat, []) if p["id"] != anc["id"]]
        rng.shuffle(dir_list)
        chosen_dir = None
        nearest = None
        for d_vi in dir_list:
            d_en = DIR_VI_TO_EN[d_vi]
            matched = [c for c in cands if angle_to_direction(bear_poi(anc, c))[1] == d_en and dist_poi(anc, c) >= 0.15]
            if matched:
                chosen_dir = d_vi
                nearest = min(matched, key=lambda c: dist_poi(anc, c))
                break
        if not chosen_dir or not nearest:
            continue
        add_item(
            "knn:direction+name",
            "name",
            f"{CAT_LABEL_VI[cat].capitalize()} nào nằm gần {anc['name']} nhất về phía {chosen_dir}?",
            nearest["name"],
            {
                "anchor_id": anc["id"],
                "direction_vi": chosen_dir,
                "result_id": nearest["id"],
                "distance_km": round(dist_poi(anc, nearest), 3),
                "bearing_deg": round(bear_poi(anc, nearest), 1),
            },
        )
        cnt += 1

    # 4. knn:towards+name (20 cau — vi tu 'towards' kho nhat trong GS-QA!)
    cnt = 0
    pool_dest = list(anchors)
    rng.shuffle(pool_dest)
    for i, anc in enumerate(anchors):
        if cnt >= 20:
            break
        dest = pool_dest[(i * 3 + 7) % len(pool_dest)]
        if dest["id"] == anc["id"] or dist_poi(anc, dest) < 1.5:
            continue
        cat = target_cats[cnt % len(target_cats)]
        cands = [
            p for p in by_cat.get(cat, [])
            if p["id"] not in (anc["id"], dest["id"])
            and dist_poi(anc, p) >= 0.2
            and is_towards(
                anc["geometry"]["lat"], anc["geometry"]["lon"],
                dest["geometry"]["lat"], dest["geometry"]["lon"],
                p["geometry"]["lat"], p["geometry"]["lon"],
                half_angle_deg=45.0,
            )
        ]
        if not cands:
            continue
        nearest = min(cands, key=lambda c: dist_poi(anc, c))
        add_item(
            "knn:towards+name",
            "name",
            f"Khi di chuyển từ {anc['name']} hướng về {dest['name']}, {CAT_LABEL_VI[cat]} nào nằm gần điểm xuất phát nhất?",
            nearest["name"],
            {
                "anchor_id": anc["id"],
                "destination_id": dest["id"],
                "target_category": cat,
                "result_id": nearest["id"],
                "distance_km": round(dist_poi(anc, nearest), 3),
                "target_bearing_deg": round(bear_poi(anc, dest), 1),
                "result_bearing_deg": round(bear_poi(anc, nearest), 1),
            },
        )
        cnt += 1

    # 5. range+name (20 cau)
    cnt = 0
    for anc in anchors:
        if cnt >= 20:
            break
        cat = target_cats[cnt % len(target_cats)]
        radius = 1.5 if cat in ("hospital", "university", "park") else 2.0
        matched = [p for p in by_cat.get(cat, []) if p["id"] != anc["id"] and dist_poi(anc, p) <= radius]
        if not (1 <= len(matched) <= 6):
            continue
        matched.sort(key=lambda c: dist_poi(anc, c))
        add_item(
            "range+name",
            "name",
            f"Liệt kê các {CAT_LABEL_VI[cat]} nằm trong bán kính {radius} km tính từ {anc['name']}.",
            [m["name"] for m in matched],
            {
                "anchor_id": anc["id"],
                "radius_km": radius,
                "matched": [{"id": m["id"], "name": m["name"], "distance_km": round(dist_poi(anc, m), 3)} for m in matched],
            },
        )
        cnt += 1

    # 6. range+count (20 cau)
    cnt = 0
    for anc in reversed(anchors):
        if cnt >= 20:
            break
        cat = target_cats[cnt % len(target_cats)]
        radius = 2.0 if cat != "museum" else 3.0
        matched = [p for p in by_cat.get(cat, []) if p["id"] != anc["id"] and dist_poi(anc, p) <= radius]
        if len(matched) < 1:
            continue
        add_item(
            "range+count",
            "count",
            f"Có bao nhiêu {CAT_LABEL_VI[cat]} nằm trong bán kính {radius} km tính từ {anc['name']}?",
            len(matched),
            {"anchor_id": anc["id"], "radius_km": radius, "matched_names": [m["name"] for m in matched]},
        )
        cnt += 1

    # 7. range:direction+name (20 cau)
    cnt = 0
    for anc in anchors:
        if cnt >= 20:
            break
        cat = target_cats[cnt % len(target_cats)]
        radius = 3.0
        found = None
        for d_vi, d_en in DIR_VI_TO_EN.items():
            matched = [
                p for p in by_cat.get(cat, [])
                if p["id"] != anc["id"]
                and 0.15 <= dist_poi(anc, p) <= radius
                and angle_to_direction(bear_poi(anc, p))[1] == d_en
            ]
            if 1 <= len(matched) <= 4:
                found = (d_vi, matched)
                break
        if not found:
            continue
        d_vi, matched = found
        add_item(
            "range:direction+name",
            "name",
            f"Những {CAT_LABEL_VI[cat]} nào nằm trong bán kính {radius} km về phía {d_vi} của {anc['name']}?",
            [m["name"] for m in matched],
            {
                "anchor_id": anc["id"],
                "radius_km": radius,
                "direction_vi": d_vi,
                "matched": [{"name": m["name"], "distance_km": round(dist_poi(anc, m), 3), "bearing_deg": round(bear_poi(anc, m), 1)} for m in matched],
            },
        )
        cnt += 1

    # 8. within+count (20 cau — dung Polygon Quan that!)
    cnt = 0
    for reg in regions:
        in_pois = within_by_reg.get(reg["id"], [])
        if not in_pois:
            continue
        for cat in ("hospital", "university", "museum", "park", "landmark"):
            if cnt >= 20:
                break
            cat_in = [p for p in in_pois if p["category"] == cat]
            if len(cat_in) >= 1:
                add_item(
                    "within+count",
                    "count",
                    f"Có bao nhiêu {CAT_LABEL_VI[cat]} nằm bên trong địa phận {reg['name']}?",
                    len(cat_in),
                    {"region_id": reg["id"], "category": cat, "matched_names": [p["name"] for p in cat_in]},
                )
                cnt += 1

    # 9. Polygon area queries: intersects:area_max+name & intersects:area_total+area (10 cau)
    if len(regions) >= 5:
        reg_sorted = sorted(regions, key=lambda r: r["area_km2"], reverse=True)
        add_item(
            "area_max+name",
            "name",
            "Trong danh sách các quận nội thành TP.HCM thuộc tập dữ liệu, quận nào có diện tích lớn nhất?",
            reg_sorted[0]["name"],
            {"top3": [{"name": r["name"], "area_km2": r["area_km2"]} for r in reg_sorted[:3]]},
        )
        add_item(
            "area_min+name",
            "name",
            "Trong danh sách các quận nội thành TP.HCM thuộc tập dữ liệu, quận nào có diện tích nhỏ nhất?",
            reg_sorted[-1]["name"],
            {"bottom3": [{"name": r["name"], "area_km2": r["area_km2"]} for r in reg_sorted[-3:]]},
        )
        # 4 cau so sanh nhom 3-4 quan
        for k in range(4):
            sub = rng.sample(regions, 4)
            biggest = max(sub, key=lambda r: r["area_km2"])
            names_str = ", ".join(r["name"] for r in sub)
            add_item(
                "area_max+name",
                "name",
                f"Trong các quận {names_str}, quận nào có diện tích lớn nhất?",
                biggest["name"],
                {"candidates": [{"name": r["name"], "area_km2": r["area_km2"]} for r in sub]},
            )
        # 4 cau tong dien tich nhom quan
        for k in range(4):
            sub = rng.sample(regions, 3)
            tot = round(sum(r["area_km2"] for r in sub), 3)
            names_str = ", ".join(r["name"] for r in sub)
            add_item(
                "area_total+area",
                "area",
                f"Tổng diện tích của {names_str} là bao nhiêu km²?",
                tot,
                {"regions": [{"name": r["name"], "area_km2": r["area_km2"]} for r in sub]},
                unit="km^2",
            )

    # 10. LineString + Polygon intersects queries (12 cau)
    for reg in regions:
        crossing = inter_by_reg.get(reg["id"], [])
        if len(crossing) >= 2:
            longest = max(crossing, key=lambda l: l["length_km"])
            add_item(
                "intersects:length_max+name",
                "name",
                f"Trong các tuyến đường và sông/kênh đi qua {reg['name']}, tuyến nào có chiều dài lớn nhất trong tập dữ liệu?",
                longest["name"],
                {"region_id": reg["id"], "crossing": [{"name": l["name"], "length_km": l["length_km"]} for l in crossing]},
            )
            tot_len = round(sum(l["length_km"] for l in crossing), 3)
            add_item(
                "intersects:length_total+length",
                "length",
                f"Tổng chiều dài các tuyến đường và sông/kênh trong tập dữ liệu có đi qua {reg['name']} là bao nhiêu km?",
                tot_len,
                {"region_id": reg["id"], "crossing": [{"name": l["name"], "length_km": l["length_km"]} for l in crossing]},
                unit="km",
            )

    # 11. pair+angle (20 cau)
    cnt = 0
    for i, anc in enumerate(anchors):
        if cnt >= 20:
            break
        dest = pool_dest[(i * 5 + 3) % len(pool_dest)]
        if anc["id"] == dest["id"] or dist_poi(anc, dest) < 0.8:
            continue
        ang = round(bear_poi(anc, dest), 1)
        dir_vi, dir_en = angle_to_direction(ang)
        add_item(
            "pair+angle",
            "angle",
            f"Từ {anc['name']} di chuyển theo hướng nào để đến {dest['name']}?",
            {"direction_vi": dir_vi, "direction_en": dir_en, "bearing_deg": ang},
            {"source_id": anc["id"], "target_id": dest["id"], "distance_km": round(dist_poi(anc, dest), 3)},
        )
        cnt += 1

    # 12. Multi-source OSM + Wikidata/Wikipedia (24 cau — tuong tu T7 & T8 trong GS-QA!)
    pois_with_year = [p for p in pois if p["semantic_attributes"].get("inception_year")]
    # 12a. knn+name+multi_source1 (14 cau): "Nam thanh lap cua [cat] gan X nhat?"
    cnt = 0
    for anc in anchors:
        if cnt >= 14:
            break
        cat = target_cats[cnt % len(target_cats)]
        cands = [p for p in pois_with_year if p["category"] == cat and p["id"] != anc["id"]]
        if not cands:
            continue
        nearest = min(cands, key=lambda c: dist_poi(anc, c))
        year = nearest["semantic_attributes"]["inception_year"]
        add_item(
            "knn+name+multi_source1",
            "multi_source_attribute",
            f"{CAT_LABEL_VI[cat].capitalize()} gần {anc['name']} nhất (có thông tin lịch sử) được thành lập vào năm nào?",
            str(year),
            {
                "anchor_id": anc["id"],
                "nearest_id": nearest["id"],
                "nearest_name": nearest["name"],
                "distance_km": round(dist_poi(anc, nearest), 3),
                "wikidata_id": nearest["wikidata_id"],
                "inception_year": year,
            },
        )
        cnt += 1

    # 12b. range+multi_source_filter (10 cau): Loc theo ban kinh + nam thanh lap < threshold
    cnt = 0
    for anc in reversed(anchors):
        if cnt >= 10:
            break
        threshold = 1975 if cnt % 2 == 0 else 1950
        matched = [
            p for p in pois_with_year
            if p["id"] != anc["id"]
            and dist_poi(anc, p) <= 2.5
            and int(p["semantic_attributes"]["inception_year"]) < threshold
        ]
        if not (1 <= len(matched) <= 5):
            continue
        matched.sort(key=lambda c: dist_poi(anc, c))
        add_item(
            "range+multi_source_filter",
            "name",
            f"Những địa điểm nào trong bán kính 2.5 km từ {anc['name']} được thành lập hoặc xây dựng trước năm {threshold}?",
            [m["name"] for m in matched],
            {
                "anchor_id": anc["id"],
                "radius_km": 2.5,
                "year_before": threshold,
                "matched": [
                    {
                        "name": m["name"],
                        "distance_km": round(dist_poi(anc, m), 3),
                        "inception_year": m["semantic_attributes"]["inception_year"],
                    }
                    for m in matched
                ],
            },
        )
        cnt += 1

    return dataset


def stratified_split(items: list[dict[str, Any]], dev_ratio: float = 0.25) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    rng = random.Random(SEED)
    by_type: dict[str, list[dict[str, Any]]] = {}
    for it in items:
        by_type.setdefault(it["type"], []).append(it)

    dev, test = [], []
    for qtype, grp in sorted(by_type.items()):
        grp_copy = list(grp)
        rng.shuffle(grp_copy)
        n_dev = max(1, int(round(len(grp_copy) * dev_ratio))) if len(grp_copy) >= 2 else 0
        dev.extend(grp_copy[:n_dev])
        test.extend(grp_copy[n_dev:])
    return dev, test


def main() -> None:
    kg_path = pathlib.Path("data/vn_spatial_kg/hcmc_spatial_kg.json")
    kg = json.loads(kg_path.read_text(encoding="utf-8"))

    all_qa = generate_dataset(kg)
    dev_qa, test_qa = stratified_split(all_qa, dev_ratio=0.25)

    out_dir = pathlib.Path("data/vn_spatial_kg")
    (out_dir / "vn_hcmc_qa_v1.json").write_text(json.dumps(all_qa, ensure_ascii=False, indent=2), encoding="utf-8")
    (out_dir / "vn_hcmc_qa_v1_dev.json").write_text(json.dumps(dev_qa, ensure_ascii=False, indent=2), encoding="utf-8")
    (out_dir / "vn_hcmc_qa_v1_test.json").write_text(json.dumps(test_qa, ensure_ascii=False, indent=2), encoding="utf-8")

    by_type: dict[str, int] = {}
    for q in all_qa:
        by_type[q["type"]] = by_type.get(q["type"], 0) + 1

    print(f"=== VN-SpatialKGQA v1 (TP.HCM) GENERATED ===")
    print(f"Total QA pairs: {len(all_qa)} (dev={len(dev_qa)}, test={len(test_qa)})")
    print("\nBreakdown by template type:")
    for t, c in sorted(by_type.items()):
        print(f"  - {t:28s}: {c}")

    print("\nSample verified questions (1 per key family):")
    shown: set[str] = set()
    for q in all_qa:
        if q["type"] not in shown:
            shown.add(q["type"])
            print(f"  [{q['type']}] Q: {q['question']}")
            print(f"     -> GT: {q['ground_truth']}")


if __name__ == "__main__":
    main()
