"""
Generate 4 publication-grade 300-DPI figures for LM08 Seminar Slides
directly from real project data (`hcmc_spatial_kg.json`, `vn_hcmc_qa_v1.json`, and GS-QA CSV numbers).
"""

from __future__ import annotations

import json
import pathlib
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, Polygon as MplPolygon
import numpy as np

# Cohesive academic palette (Navy / Teal / Amber / Slate)
NAVY = "#0F2A47"
TEAL = "#0E7C7B"
BLUE = "#2563EB"
AMBER = "#D97706"
CORAL = "#DC2626"
PURPLE = "#7C3AED"
GREEN = "#15803D"
SLATE = "#475569"
LIGHT_BG = "#F8FAFC"
BORDER = "#CBD5E1"

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Segoe UI", "Arial", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

OUT_DIR = pathlib.Path("slides/figures")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def build_fig1_hcmc_map() -> None:
    kg = json.loads(pathlib.Path("data/vn_spatial_kg/hcmc_spatial_kg.json").read_text(encoding="utf-8"))
    pois = kg["pois"]
    regions = kg["regions"]
    lines = kg["lines"]
    edges = kg["edges"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.6, 6.2), gridspec_kw={"width_ratios": [1.15, 1.0]})
    fig.patch.set_facecolor("white")

    cat_style = {
        "hospital": (CORAL, "o", "Bệnh viện (23)"),
        "university": (BLUE, "^", "Trường đại học (16)"),
        "museum": (PURPLE, "s", "Bảo tàng (8)"),
        "park": (GREEN, "D", "Công viên (13)"),
        "landmark": (AMBER, "*", "Địa danh / Di tích (35)"),
    }

    # --- LEFT PANEL: Full 13-district HCMC Spatial KG ---
    ax1.set_facecolor("#F1F5F9")
    for reg in regions:
        is_q1 = reg["name"] == "Quận 1"
        fc = "#DBEAFE" if is_q1 else "#FFFFFF"
        ec = BLUE if is_q1 else "#94A3B8"
        lw = 1.8 if is_q1 else 0.9
        for ring in reg["geometry"]["rings"]:
            poly = MplPolygon(ring, closed=True, facecolor=fc, edgecolor=ec, linewidth=lw, alpha=0.85, zorder=1)
            ax1.add_patch(poly)
        short_lbl = reg["name"].replace("Quận ", "Q.")
        ax1.text(
            reg["geometry"]["centroid_lon"],
            reg["geometry"]["centroid_lat"],
            short_lbl,
            fontsize=7.5,
            fontweight="bold" if is_q1 else "normal",
            color=NAVY if is_q1 else "#64748B",
            ha="center",
            va="center",
            zorder=2,
        )

    # Waterways & roads
    for ln in lines:
        is_water = ln["category"] == "waterway"
        color = "#0284C7" if is_water else "#64748B"
        lw = 2.0 if is_water else 1.0
        alpha = 0.85 if is_water else 0.65
        for seg in ln["geometry"]["lines"]:
            xs = [pt[0] for pt in seg]
            ys = [pt[1] for pt in seg]
            ax1.plot(xs, ys, color=color, linewidth=lw, alpha=alpha, zorder=3)

    # POIs
    for cat, (col, mk, lbl) in cat_style.items():
        pts = [p for p in pois if p["category"] == cat]
        xs = [p["geometry"]["lon"] for p in pts]
        ys = [p["geometry"]["lat"] for p in pts]
        sz = 58 if mk == "*" else 26
        ax1.scatter(xs, ys, c=col, marker=mk, s=sz, edgecolors="white", linewidths=0.4, label=lbl, zorder=5)

    # Highlight Zoom Box for District 1
    zx0, zx1, zy0, zy1 = 106.687, 106.710, 10.765, 10.790
    rect = patches.Rectangle((zx0, zy0), zx1 - zx0, zy1 - zy0, linewidth=1.8, edgecolor=NAVY, facecolor="none", linestyle="--", zorder=6)
    ax1.add_patch(rect)

    ax1.set_xlim(106.615, 106.762)
    ax1.set_ylim(10.690, 10.858)
    ax1.set_aspect("equal", adjustable="box")
    ax1.set_title("A. Spatial KG TP.HCM (13 Quận, 19 Sông/Đường, 95 POI)", fontsize=11.5, fontweight="bold", color=NAVY, pad=10)
    ax1.set_xlabel("Kinh độ (Longitude)", fontsize=9, color=SLATE)
    ax1.set_ylabel("Vĩ độ (Latitude)", fontsize=9, color=SLATE)
    ax1.tick_params(labelsize=8, colors=SLATE)
    ax1.grid(True, linestyle=":", alpha=0.35, color="#94A3B8")

    # Add line legend entries
    ax1.plot([], [], color="#0284C7", linewidth=2.2, label="Sông / Kênh (5)")
    ax1.plot([], [], color="#64748B", linewidth=1.3, label="Trục đường lớn (14)")
    ax1.legend(loc="lower left", fontsize=7.6, frameon=True, facecolor="white", edgecolor=BORDER, framealpha=0.95)

    # --- RIGHT PANEL: Zoom District 1 with explicit Spatial KG edges ---
    ax2.set_facecolor("#F8FAFC")
    for reg in regions:
        is_q1 = reg["name"] == "Quận 1"
        fc = "#EFF6FF" if is_q1 else "#F1F5F9"
        ec = BLUE if is_q1 else "#CBD5E1"
        lw = 2.0 if is_q1 else 0.8
        for ring in reg["geometry"]["rings"]:
            ax2.add_patch(MplPolygon(ring, closed=True, facecolor=fc, edgecolor=ec, linewidth=lw, alpha=0.8, zorder=1))

    for ln in lines:
        is_water = ln["category"] == "waterway"
        for seg in ln["geometry"]["lines"]:
            ax2.plot([p[0] for p in seg], [p[1] for p in seg], color="#0284C7" if is_water else "#94A3B8",
                     linewidth=2.4 if is_water else 1.2, alpha=0.75, zorder=2)

    # Draw near edges among iconic District 1 POIs
    poi_by_id = {p["id"]: p for p in pois}
    featured_keywords = [
        ("Chợ Bến Thành", (-72, -14)),
        ("Dinh Độc Lập", (-68, 6)),
        ("Nhà thờ Đức Bà Sài Gòn", (9, -15)),
        ("Nhà hát Thành phố Hồ Chí Minh", (8, -4)),
        ("Tháp Tài chính Bitexco", (8, -10)),
        ("Bệnh viện Đa khoa Sài Gòn", (9, -16)),
        ("Bệnh viện Nhi đồng 2", (8, 6)),
        ("Bảo tàng Chứng tích Chiến tranh", (-12, 13)),
        ("Thảo Cầm Viên Sài Gòn", (-78, 5)),
        ("Công viên Tao Đàn", (-76, -12)),
    ]
    featured_ids = {}
    for kw, offset in featured_keywords:
        for p in pois:
            if p["name"] == kw:
                featured_ids[p["id"]] = (p, offset)
                break

    # Plot KG near edges between featured nodes
    drawn_pairs = set()
    for ed in edges:
        if ed["relation"] == "near" and ed["source"] in featured_ids and ed["target"] in featured_ids:
            pair = tuple(sorted([ed["source"], ed["target"]]))
            if pair in drawn_pairs:
                continue
            drawn_pairs.add(pair)
            u, v = poi_by_id[ed["source"]], poi_by_id[ed["target"]]
            ax2.plot(
                [u["geometry"]["lon"], v["geometry"]["lon"]],
                [u["geometry"]["lat"], v["geometry"]["lat"]],
                color=TEAL,
                linewidth=1.1,
                linestyle="--",
                alpha=0.55,
                zorder=3,
            )

    # Highlight 2 example reasoning edges with distance/bearing labels
    def draw_highlight_edge(name_a: str, name_b: str, label_txt: str, color: str) -> None:
        pa = next((p for p in pois if p["name"] == name_a), None)
        pb = next((p for p in pois if p["name"] == name_b), None)
        if not pa or not pb:
            return
        x1, y1 = pa["geometry"]["lon"], pa["geometry"]["lat"]
        x2, y2 = pb["geometry"]["lon"], pb["geometry"]["lat"]
        ax2.annotate(
            "",
            xy=(x2, y2),
            xytext=(x1, y1),
            arrowprops=dict(arrowstyle="-|>", color=color, lw=2.2, shrinkA=5, shrinkB=5),
            zorder=7,
        )
        mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0
        ax2.text(
            mx, my, label_txt, fontsize=7.3, fontweight="bold", color=color,
            bbox=dict(boxstyle="round,pad=0.22", facecolor="white", edgecolor=color, lw=1.0, alpha=0.95),
            ha="center", va="center", zorder=8,
        )

    draw_highlight_edge("Dinh Độc Lập", "Thảo Cầm Viên Sài Gòn", "1.70 km • Đông Bắc (45°)", GREEN)
    draw_highlight_edge("Nhà thờ Đức Bà Sài Gòn", "Bảo tàng Chứng tích Chiến tranh", "0.75 km • Multi-source (1975)", PURPLE)

    # Plot all POIs in zoom box
    for p in pois:
        lon, lat = p["geometry"]["lon"], p["geometry"]["lat"]
        if not (zx0 <= lon <= zx1 and zy0 <= lat <= zy1):
            continue
        col, mk, _ = cat_style[p["category"]]
        is_feat = p["id"] in featured_ids
        sz = (120 if mk == "*" else 62) if is_feat else 22
        ax2.scatter([lon], [lat], c=col, marker=mk, s=sz, edgecolors=NAVY if is_feat else "white",
                    linewidths=0.9 if is_feat else 0.4, alpha=1.0 if is_feat else 0.45, zorder=6)

    for pid, (p, (dx, dy)) in featured_ids.items():
        short_n = (
            p["name"]
            .replace("Thành phố Hồ Chí Minh", "TP.HCM")
            .replace("Bảo tàng Chứng tích Chiến tranh", "BT Chứng tích CT")
            .replace("Bệnh viện Đa khoa Sài Gòn", "BV Đa khoa SG")
            .replace("Bệnh viện Nhi đồng 2", "BV Nhi đồng 2")
            .replace("Tháp Tài chính Bitexco", "Bitexco")
            .replace("Nhà thờ Đức Bà Sài Gòn", "Nhà thờ Đức Bà")
            .replace("Thảo Cầm Viên Sài Gòn", "Thảo Cầm Viên")
        )
        ax2.annotate(
            short_n,
            xy=(p["geometry"]["lon"], p["geometry"]["lat"]),
            xytext=(dx, dy),
            textcoords="offset points",
            fontsize=7.6,
            fontweight="bold",
            color=NAVY,
            bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor=BORDER, alpha=0.88),
            zorder=9,
        )

    ax2.set_xlim(zx0, zx1)
    ax2.set_ylim(zy0, zy1)
    ax2.set_aspect("equal", adjustable="box")
    ax2.set_title("B. Phóng to Trung tâm Quận 1 & Cạnh Đồ thị Không gian", fontsize=11.5, fontweight="bold", color=NAVY, pad=10)
    ax2.set_xlabel("Kinh độ (Longitude)", fontsize=9, color=SLATE)
    ax2.tick_params(labelsize=8, colors=SLATE)
    ax2.grid(True, linestyle=":", alpha=0.35, color="#94A3B8")

    plt.tight_layout(pad=1.6)
    out = OUT_DIR / "fig1_hcmc_spatial_kg_map.png"
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[SAVED] {out}")


def build_fig2_gsqa_baselines() -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.6, 5.2), gridspec_kw={"width_ratios": [1.18, 1.0]})
    fig.patch.set_facecolor("white")

    # --- Panel A: Exact GS-QA F1 scores across models/methods ---
    methods = [
        "Shuffled\n(Ngẫu nhiên)",
        "GPT-4o\nDirect",
        "GPT-4o\nRAG",
        "Ministral-14B\nText2SQL",
        "GPT-4o\nText2SQL",
        "Sonnet-4.6\nText2SQL",
    ]
    f1_overall = [0.166, 0.225, 0.204, 0.261, 0.429, 0.649]
    f1_t7_ms = [0.043, 0.033, 0.031, 0.027, 0.089, 0.153]
    f1_t10_tw = [0.062, 0.072, 0.057, 0.092, 0.158, 0.272]

    x = np.arange(len(methods))
    w = 0.26

    b1 = ax1.bar(x - w, f1_overall, width=w, label="Tổng thể Entity Name (12 templates)", color=NAVY)
    b2 = ax1.bar(x, f1_t10_tw, width=w, label="T10: Lọc hướng 'towards'", color=AMBER)
    b3 = ax1.bar(x + w, f1_t7_ms, width=w, label="T7: Đa nguồn (OSM + Wiki)", color=CORAL)

    for bars in (b1, b2, b3):
        for bar in bars:
            h = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width() / 2, h + 0.014, f"{h:.2f}", ha="center", va="bottom", fontsize=7.4, fontweight="bold", color=NAVY)

    ax1.set_ylim(0, 0.78)
    ax1.set_xticks(x)
    ax1.set_xticklabels(methods, fontsize=8.4, color=NAVY)
    ax1.set_ylabel("Điểm F1 (cao hơn là tốt hơn)", fontsize=9.5, color=NAVY, fontweight="bold")
    ax1.set_title("A. Hiệu năng F1 trên GS-QA: Direct/RAG thấp & T7/T10 sụp đổ", fontsize=11.0, fontweight="bold", color=NAVY, pad=10)
    ax1.grid(axis="y", linestyle="--", alpha=0.35, color="#94A3B8")
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="upper left", fontsize=8.2, frameon=True, facecolor="white", edgecolor=BORDER)

    # --- Panel B: SQL Error Breakdown on 2,800 queries (sql_error_summary.csv) ---
    models = ["Ministral-3 14B\n(Open / Free-size)", "GPT-4o", "Sonnet 4.6"]
    total = 2800.0
    valid = np.array([1409, 2221, 2473]) / total * 100
    col_err = np.array([728, 155, 94]) / total * 100
    fn_err = np.array([227, 277, 94]) / total * 100
    other_err = (total - np.array([1409 + 728 + 227, 2221 + 155 + 277, 2473 + 94 + 94])) / total * 100

    y = np.arange(len(models))
    h_bar = 0.48
    ax2.barh(y, valid, height=h_bar, color=TEAL, label="SQL chạy hợp lệ (Valid)")
    ax2.barh(y, col_err, left=valid, height=h_bar, color=CORAL, label="Ảo giác tên cột (column_does_not_exist)")
    ax2.barh(y, fn_err, left=valid + col_err, height=h_bar, color=AMBER, label="Ảo giác hàm PostGIS (function_does_not_exist)")
    ax2.barh(y, other_err, left=valid + col_err + fn_err, height=h_bar, color="#94A3B8", label="Lỗi khác (syntax, timeout, missing FROM)")

    for i in range(len(models)):
        ax2.text(valid[i] / 2, y[i], f"{valid[i]:.1f}%", ha="center", va="center", color="white", fontweight="bold", fontsize=9.2)
        fail_pct = 100 - valid[i]
        ax2.text(valid[i] + fail_pct / 2, y[i] + 0.31, f"Lỗi: {fail_pct:.1f}%", ha="center", va="bottom", color=CORAL, fontweight="bold", fontsize=8.4)
        if col_err[i] >= 5.0:
            ax2.text(valid[i] + col_err[i] / 2, y[i], f"{col_err[i]:.1f}%", ha="center", va="center", color="white", fontweight="bold", fontsize=8.0)
        if fn_err[i] >= 7.0:
            ax2.text(valid[i] + col_err[i] + fn_err[i] / 2, y[i], f"{fn_err[i]:.1f}%", ha="center", va="center", color="white", fontweight="bold", fontsize=8.0)

    ax2.set_xlim(0, 100)
    ax2.set_ylim(-0.55, 2.75)
    ax2.set_yticks(y)
    ax2.set_yticklabels(models, fontsize=9.0, fontweight="bold", color=NAVY)
    ax2.set_xlabel("Tỷ lệ trên 2.800 truy vấn GS-QA (%)", fontsize=9.5, color=NAVY, fontweight="bold")
    ax2.set_title("B. Tỷ lệ lỗi Text-to-SQL (Nguồn: GS-QA sql_error_summary.csv)", fontsize=11.0, fontweight="bold", color=NAVY, pad=10)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="lower center", bbox_to_anchor=(0.48, -0.34), ncol=2, fontsize=7.6, frameon=True, facecolor="white", edgecolor=BORDER)

    plt.tight_layout(pad=1.6)
    out = OUT_DIR / "fig2_gsqa_baselines_chart.png"
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[SAVED] {out}")


def build_fig3_vn_dataset() -> None:
    stats = json.loads(pathlib.Path("data/vn_spatial_kg/hcmc_kg_stats.json").read_text(encoding="utf-8"))
    dev = json.loads(pathlib.Path("data/vn_spatial_kg/vn_hcmc_qa_v1_dev.json").read_text(encoding="utf-8"))
    test = json.loads(pathlib.Path("data/vn_spatial_kg/vn_hcmc_qa_v1_test.json").read_text(encoding="utf-8"))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.4, 5.2), gridspec_kw={"width_ratios": [0.95, 1.25]})
    fig.patch.set_facecolor("white")

    # --- Panel A: Multi-geometry Entity composition (127 entities) ---
    labels = [
        "Địa danh / Di tích\n(Point)",
        "Bệnh viện\n(Point)",
        "Trường Đại học\n(Point)",
        "Trục đường lớn\n(LineString)",
        "Công viên\n(Point)",
        "Quận nội thành\n(Polygon)",
        "Bảo tàng\n(Point)",
        "Sông / Kênh\n(LineString)",
    ]
    counts = [
        stats["pois_by_category"]["landmark"],
        stats["pois_by_category"]["hospital"],
        stats["pois_by_category"]["university"],
        stats["lines_by_category"]["road"],
        stats["pois_by_category"]["park"],
        stats["num_regions"],
        stats["pois_by_category"]["museum"],
        stats["lines_by_category"]["waterway"],
    ]
    colors = [AMBER, CORAL, BLUE, SLATE, GREEN, TEAL, PURPLE, "#0284C7"]

    y1 = np.arange(len(labels))
    bars = ax1.barh(y1, counts, color=colors, height=0.62)
    ax1.invert_yaxis()
    for b, c in zip(bars, counts):
        ax1.text(c + 0.7, b.get_y() + b.get_height() / 2, str(c), va="center", fontsize=8.8, fontweight="bold", color=NAVY)
    ax1.set_xlim(0, 42)
    ax1.set_yticks(y1)
    ax1.set_yticklabels(labels, fontsize=8.5, color=NAVY)
    ax1.set_xlabel("Số lượng thực thể (Tổng = 127 thực thể, 1.454 cạnh)", fontsize=9.0, color=NAVY, fontweight="bold")
    ax1.set_title("A. Thành phần Đa hình học — Spatial KG TP.HCM v1.1", fontsize=10.8, fontweight="bold", color=NAVY, pad=10)
    ax1.grid(axis="x", linestyle="--", alpha=0.35, color="#94A3B8")
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # --- Panel B: 232 QA pairs grouped cleanly (Dev vs Test) ---
    c_dev = Counter(q["type"] for q in dev)
    c_test = Counter(q["type"] for q in test)
    all_types = sorted(set(c_dev.keys()) | set(c_test.keys()), key=lambda t: -(c_dev[t] + c_test[t]))

    y2 = np.arange(len(all_types))
    v_dev = np.array([c_dev[t] for t in all_types])
    v_test = np.array([c_test[t] for t in all_types])

    ax2.barh(y2, v_test, color=NAVY, height=0.65, label=f"Test ({len(test)} câu — 75%)")
    ax2.barh(y2, v_dev, left=v_test, color=TEAL, height=0.65, label=f"Dev ({len(dev)} câu — 25%)")
    ax2.invert_yaxis()
    for i, tot in enumerate(v_dev + v_test):
        ax2.text(tot + 0.4, y2[i], str(tot), va="center", fontsize=8.0, fontweight="bold", color=NAVY)

    ax2.set_xlim(0, 24)
    ax2.set_yticks(y2)
    ax2.set_yticklabels(all_types, fontsize=8.2, color=NAVY, family="monospace")
    ax2.set_xlabel("Số câu hỏi tiếng Việt (Tổng = 232 câu / 16 nhóm vị từ)", fontsize=9.0, color=NAVY, fontweight="bold")
    ax2.set_title("B. Phân bố VN-SpatialKGQA v1.1 theo Vị từ & Tập Dev/Test", fontsize=10.8, fontweight="bold", color=NAVY, pad=10)
    ax2.grid(axis="x", linestyle="--", alpha=0.35, color="#94A3B8")
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="lower right", fontsize=8.5, frameon=True, facecolor="white", edgecolor=BORDER)

    plt.tight_layout(pad=1.6)
    out = OUT_DIR / "fig3_vn_dataset_breakdown.png"
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[SAVED] {out}")


def build_fig4_architecture() -> None:
    fig, ax = plt.subplots(figsize=(13.6, 5.4))
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 5.8)
    ax.axis("off")

    def draw_box(x, y, w, h, title, body, fc, ec, title_color="white", body_color=NAVY, header_h=0.58):
        # Outer card
        card = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06,rounding_size=0.14",
                              facecolor=fc, edgecolor=ec, linewidth=1.8, zorder=2)
        ax.add_patch(card)
        # Header band
        hdr = FancyBboxPatch((x, y + h - header_h), w, header_h, boxstyle="round,pad=0.06,rounding_size=0.14",
                             facecolor=ec, edgecolor=ec, linewidth=1.0, zorder=3)
        ax.add_patch(hdr)
        ax.text(x + w / 2, y + h - header_h / 2, title, ha="center", va="center",
                fontsize=9.3, fontweight="bold", color=title_color, zorder=4)
        ax.text(x + w / 2, y + (h - header_h) / 2, body, ha="center", va="center",
                fontsize=8.3, color=body_color, linespacing=1.38, zorder=4)

    def arrow(x1, y1, x2, y2, color=NAVY, lbl=""):
        ax.annotate(
            "",
            xy=(x2, y2),
            xytext=(x1, y1),
            arrowprops=dict(arrowstyle="-|>", color=color, lw=2.0, mutation_scale=15),
            zorder=5,
        )
        if lbl:
            ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.16, lbl, ha="center", va="bottom",
                    fontsize=7.6, fontweight="bold", color=color)

    # Input box
    draw_box(
        0.15, 2.35, 2.05, 1.85,
        "INPUT",
        "Câu hỏi tự nhiên\n(Tiếng Việt / Anh)\n\nVD: \"Bảo tàng gần\nNhà thờ Đức Bà\nthành lập năm nào?\"",
        "#EFF6FF", NAVY,
    )

    # Stage 1: LLM Planner
    draw_box(
        2.65, 2.35, 2.45, 1.85,
        "1. LLM JSON Decomposer",
        "Phân rã câu hỏi thành\nkế hoạch có cấu trúc:\n• anchor, category\n• spatial_op (knn/range/\n  within/towards/angle)\n• semantic_attr",
        "#FFFBEB", AMBER,
    )

    # Stage 2: Entity Grounding
    draw_box(
        5.55, 2.35, 2.45, 1.85,
        "2. Entity Grounding",
        "Chuẩn hóa địa danh\nViệt / Anh / không dấu\n(Alias + Fuzzy Match)\n\nTrích xuất tiểu đồ thị\ntừ Spatial KG",
        "#F0FDFA", TEAL,
    )

    # Stage 3a: Deterministic Spatial Engine (top)
    draw_box(
        8.50, 3.45, 2.65, 1.95,
        "3a. Spatial Engine (Python)",
        "Thực thi hình học tất định:\n• Haversine & Bearing (°)\n• Point-in-Polygon (within)\n• Line-Polygon (intersects)\n• Corridor filter (towards)\n• Area (km²) / Length (km)",
        "#ECFDF5", GREEN,
    )

    # Stage 3b: Semantic Context (bottom)
    draw_box(
        8.50, 1.20, 2.65, 1.85,
        "3b. Semantic Context",
        "Truy xuất tri thức sự kiện\ncho câu hỏi đa nguồn:\n• Wikidata (P571 năm,\n  chiều cao, mô tả)\n• Tóm tắt Wikipedia VI/EN",
        "#F5F3FF", PURPLE,
    )

    # Stage 4: Synthesizer & Verifier
    draw_box(
        11.65, 2.35, 2.20, 1.85,
        "4. Verifier & Output",
        "Kiểm tra ràng buộc kiểu\n(Entity / Số / Góc / Đếm)\nFallback nếu rỗng\n\n→ Đáp án chính xác\n+ Truy vết giải thích",
        "#EFF6FF", BLUE,
    )

    # Arrows connecting stages
    arrow(2.26, 3.28, 2.59, 3.28, NAVY)
    arrow(5.16, 3.28, 5.49, 3.28, AMBER)
    ax.text(5.325, 3.55, "JSON", ha="center", va="bottom", fontsize=7.6, fontweight="bold", color=AMBER,
            bbox=dict(boxstyle="round,pad=0.14", facecolor="white", edgecolor=AMBER, lw=0.8), zorder=6)
    arrow(8.06, 3.55, 8.44, 4.25, GREEN)
    arrow(8.06, 3.00, 8.44, 2.15, PURPLE)
    arrow(11.21, 4.25, 11.59, 3.55, GREEN)
    arrow(11.21, 2.15, 11.59, 3.00, PURPLE)

    # Bottom contrast callout bar (clean 2-line wrap inside box)
    banner = FancyBboxPatch((0.15, 0.12), 13.70, 0.84, boxstyle="round,pad=0.05,rounding_size=0.12",
                            facecolor="#FEF2F2", edgecolor=CORAL, linewidth=1.5, zorder=2)
    ax.add_patch(banner)
    ax.text(
        7.0, 0.54,
        "Điểm đột phá so với Text-to-SQL của GS-QA:  Tách suy luận ngôn ngữ (LLM) khỏi tính toán hình học (Python tất định)\n"
        "→ Loại bỏ lỗi ảo giác cột/hàm PostGIS (49.7% trên model 14B) & hỗ trợ đa nguồn + tiếng Việt trên 100% API miễn phí.",
        ha="center", va="center", fontsize=8.8, fontweight="bold", color="#991B1B", linespacing=1.4, zorder=4,
    )

    plt.tight_layout(pad=0.4)
    out = OUT_DIR / "fig4_proposed_architecture.png"
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[SAVED] {out}")


if __name__ == "__main__":
    build_fig1_hcmc_map()
    build_fig2_gsqa_baselines()
    build_fig3_vn_dataset()
    build_fig4_architecture()
    print("ALL 4 FIGURES GENERATED SUCCESSFULLY.")
