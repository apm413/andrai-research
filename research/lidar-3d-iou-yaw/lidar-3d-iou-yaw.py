#!/usr/bin/env python3
"""Точный геометрический расчёт BEV IoU и 3D IoU при ошибке угла yaw (Сазерленд — Ходжман, без внешних пакетов)."""
import csv
import math
import sys


def box_corners(length, width, yaw_rad):
    hl, hw = length / 2.0, width / 2.0
    local = [(-hl, -hw), (hl, -hw), (hl, hw), (-hl, hw)]
    c, s = math.cos(yaw_rad), math.sin(yaw_rad)
    return [(x * c - y * s, x * s + y * c) for x, y in local]


def clip_polygon(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-12

    def intersect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        denom = dx1 * dy2 - dy1 * dx2
        if abs(denom) < 1e-15:
            return p2
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / denom
        return (p1[0] + t * dx1, p1[1] + t * dy1)

    output = list(subject)
    for i in range(len(clip)):
        a = clip[i]
        b = clip[(i + 1) % len(clip)]
        inp = output
        output = []
        if not inp:
            break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    output.append(intersect(s, e, a, b))
                output.append(e)
            elif inside(s, a, b):
                output.append(intersect(s, e, a, b))
            s = e
    return output


def poly_area(pts):
    if len(pts) < 3:
        return 0.0
    area = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        area += x1 * y2 - x2 * y1
    return abs(area) * 0.5


def compute_iou(length, width, height, yaw_deg, dz):
    ref_poly = box_corners(length, width, 0.0)
    hyp_poly = box_corners(length, width, math.radians(yaw_deg))
    inter_area = poly_area(clip_polygon(ref_poly, hyp_poly))
    box_area = length * width
    union_area = 2.0 * box_area - inter_area
    bev_iou = inter_area / union_area if union_area > 0 else 0.0

    z_overlap = max(0.0, height - abs(dz))
    inter_vol = inter_area * z_overlap
    union_vol = 2.0 * box_area * height - inter_vol
    iou_3d = inter_vol / union_vol if union_vol > 0 else 0.0
    return bev_iou, iou_3d


def build_rows():
    specs = [
        ("car", 4.5, 1.8, 1.5),
        ("truck", 12.0, 2.5, 3.2),
        ("pallet", 1.2, 0.8, 1.4),
    ]
    rows = []
    for cls, l, w, h in specs:
        for dz in (0.0, 0.15):
            for yaw in (0, 2, 5, 8, 10, 15):
                bev, i3d = compute_iou(l, w, h, yaw, dz)
                rows.append({
                    "class": cls,
                    "length_m": f"{l:.1f}",
                    "width_m": f"{w:.1f}",
                    "height_m": f"{h:.1f}",
                    "dz_m": f"{dz:.2f}",
                    "yaw_error_deg": str(yaw),
                    "bev_iou": f"{bev:.4f}",
                    "iou_3d": f"{i3d:.4f}",
                    "pass_070": "1" if i3d >= 0.70 else "0",
                })
    return rows


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "--write-csv":
        out_path = sys.argv[2]
        rows = build_rows()
        with open(out_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
        print(f"Записано строк: {len(rows)} -> {out_path}")
        return

    path = sys.argv[1] if len(sys.argv) > 1 else "lidar-3d-iou-yaw.csv"
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    print(f"Сценариев в таблице: {len(rows)}")
    for r in rows:
        if r["dz_m"] == "0.00" or r["yaw_error_deg"] in ("0", "5", "10", "15"):
            print(
                f"{r['class']:6s} dz={r['dz_m']} yaw={int(r['yaw_error_deg']):2d}° "
                f"BEV_IoU={float(r['bev_iou']):.4f} 3D_IoU={float(r['iou_3d']):.4f} pass_070={r['pass_070']}"
            )
    passed = sum(int(r["pass_070"]) for r in rows)
    dz0 = [r for r in rows if r["dz_m"] == "0.00"]
    dz15 = [r for r in rows if r["dz_m"] == "0.15"]
    print(f"Проходят порог 3D IoU >= 0.70: {passed}/{len(rows)} ({100.0 * passed / len(rows):.2f}%)")
    print(f"  при dz = 0.00 м: {sum(int(r['pass_070']) for r in dz0)}/{len(dz0)}")
    print(f"  при dz = 0.15 м: {sum(int(r['pass_070']) for r in dz15)}/{len(dz15)}")


if __name__ == "__main__":
    main()
