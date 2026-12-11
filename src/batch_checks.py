"""Run box rules and lot rules over a group's six lots, then write batch_report.json.

    python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv
    python src/batch_checks.py data --fixed ket-qua --out ket-qua/batch_report_sau_sua.json

`data` holds lo1 … lo6 from the coach's zip, each with prelabel.json and lidar/<frame>.bin.
With --fixed DIR, a lot whose DIR/lo<n>_fixed.json exists is read from that file instead.

Two kinds of rules, found by name:
  rule_*(box, ctx)        -> list of E codes for one box
  batch_rule_*(lot, ctx)  -> {"flag": bool, "type": "L-…", "evidence": {...}} for a whole lot
`lot` is the list of every box in the lot (all frames). `ctx` gives ctx.points_in(box),
ctx.ground_z(box) and ctx.neighbors(box, r), each read from the frame the box belongs to.
The starter ships three box rules from Day 24 and ONE lot rule (median box base per class).
The other lot rules, and the thresholds, are the group's work: write them from audit_plan.md.
"""

import argparse
import csv
import json
import math
from pathlib import Path
import re
import statistics
import sys

import numpy as np

# Table 4.3: (min, max) of length, width, height in metres
SIZES = {
    "Car": ((3.8, 5.3), (1.7, 2.1), (1.4, 2.1)),
    "Truck": ((2.0, 16.0), (1.5, 2.6), (0.8, 4.1)),
    "Bus": ((10.0, 18.5), (2.5, 3.1), (3.0, 3.5)),
    "Cyclist": ((1.6, 3.5), (0.5, 1.5), (1.4, 2.0)),
    "Pedestrian": ((0.3, 0.9), (0.3, 0.9), (0.9, 1.95)),
}
# Median box base (z - h/2) per class over the VF reference labels, in metres
REF_BASE = {"Car": -1.74, "Truck": -1.65, "Bus": -1.73, "Cyclist": -1.56, "Pedestrian": -1.46}
LOT_TYPES = ("L-YAW", "L-SIZE", "L-Z", "L-XY", "L-OTHER", "L-NONE")
MAX_RANGE = 50.0


class LotContext:
    """Point clouds and boxes of one lot. Every method takes a box and uses that box's frame."""

    def __init__(self, lot_dir, boxes):
        self.lot_dir = Path(lot_dir)
        self.by_frame = {}
        for box in boxes:
            self.by_frame.setdefault(box["frame"], []).append(box)
        self._points = {}

    def points(self, frame):
        if frame not in self._points:
            path = self.lot_dir / "lidar" / f"{frame}.bin"
            if not path.is_file() or not path.stat().st_size or path.stat().st_size % 16:
                raise ValueError(f"{path}: thiếu hoặc sai kích thước BIN (float32 x 4)")
            self._points[frame] = np.fromfile(path, dtype="<f4").reshape(-1, 4)
        return self._points[frame]

    def footprint(self, box):
        pts = self.points(box["frame"])
        dx, dy = pts[:, 0] - box["x"], pts[:, 1] - box["y"]
        c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
        return pts, abs(c * dx + s * dy), abs(-s * dx + c * dy)

    def points_in(self, box):
        pts, u, v = self.footprint(box)
        return pts[(u <= box["l"] / 2) & (v <= box["w"] / 2) & (abs(pts[:, 2] - box["z"]) <= box["h"] / 2)]

    def ground_z(self, box):
        """5th percentile of the ring 0–4 m around the footprint, or None when the ring is too sparse."""
        pts, u, v = self.footprint(box)
        l, w = box["l"] / 2, box["w"] / 2
        z = pts[(u <= l + 4) & (v <= w + 4) & ((u > l) | (v > w)), 2]
        if len(z) < 12:
            return None
        ground = float(np.percentile(z, 5))
        if np.count_nonzero((z >= ground - 0.1) & (z <= ground + 0.15)) < 12:
            return None
        return ground

    def neighbors(self, box, radius):
        return [o for o in self.by_frame.get(box["frame"], ()) if o is not box
                and math.hypot(o["x"] - box["x"], o["y"] - box["y"]) <= radius]


def base(box):
    return box["z"] - box["h"] / 2


# ---- Box rules (Day 24). Each returns a list of E codes. ----

def rule_base(box, ctx):
    ground = ctx.ground_z(box)
    return ["E2"] if ground is not None and abs(base(box) - ground) > 0.3 else []


def rule_size(box, ctx):
    bounds = [(low * 0.85, high * 1.15) for low, high in SIZES[box["label"]]]
    return ["E3"] if any(not low <= box[k] <= high for k, (low, high) in zip("lwh", bounds)) else []


def rule_points(box, ctx):
    # Few points are a reason to look for E6, but a real object far away or occluded also has few.
    return ["E6"] if len(ctx.points_in(box)) < 5 else []


# ---- Lot rules. Each returns {"flag", "type", "evidence"}. ----

def _angle_diff_deg(a, b):
    d = abs(a - b) % math.tau
    return math.degrees(min(d, math.tau - d))


def _box_flag_rates(lot, ctx):
    """Per-code box-rule flag rates across the lot (E2, E3, E6)."""
    if not lot:
        return {}
    counts = {"E2": 0, "E3": 0, "E6": 0}
    for b in lot:
        for code in rule_base(b, ctx) + rule_size(b, ctx) + rule_points(b, ctx):
            if code in counts:
                counts[code] += 1
    n = len(lot)
    return {f"rate_{k.lower()}": round(v / n, 3) for k, v in counts.items()}


def batch_rule_base(lot, ctx):
    """Detect lot-wide Z shift (L-Z) using local ground clearance (base - ground_z) and REF_BASE.

    Requires at least 12 boxes in a class (and 10 with valid ground rings) so sparse ghost classes
    (e.g. Pedestrian on raised medians) do not trigger false alarms.
    """
    evidence, flag = {}, False
    flagged_classes = []
    for cls, ref in REF_BASE.items():
        grp = [b for b in lot if b["label"] == cls]
        if len(grp) < 5:
            continue
        med_base = round(statistics.median(base(b) for b in grp), 3)
        gdiffs = [base(b) - gz for b in grp if (gz := ctx.ground_z(b)) is not None]
        med_bgz = round(statistics.median(gdiffs), 3) if gdiffs else None
        key = cls.lower()
        evidence[f"median_base_{key}"] = med_base
        evidence[f"n_{key}"] = len(grp)
        if med_bgz is not None:
            evidence[f"median_base_minus_ground_{key}"] = med_bgz
            evidence[f"n_ground_{key}"] = len(gdiffs)
        if len(grp) >= 12 and len(gdiffs) >= 10:
            # Normal prelabel median(base - ground_z) sits near +0.05..+0.21 m; >0.35 m or <-0.25 m flags L-Z.
            if abs(med_bgz - 0.08) > 0.28:
                flag = True
                flagged_classes.append(cls)
                evidence[f"ref_{key}"] = ref
    if flagged_classes:
        evidence["flagged_classes"] = flagged_classes
        evidence.update(_box_flag_rates(lot, ctx))
    return {"flag": flag, "type": "L-Z" if flag else "L-NONE", "evidence": evidence}


def batch_rule_size(lot, ctx):
    """Detect lot-wide size scaling (L-SIZE) against Table 4.3 bounds."""
    evidence, flag = {}, False
    flagged_classes = []
    for cls, bounds in SIZES.items():
        grp = [b for b in lot if b["label"] == cls]
        if len(grp) < 12:
            continue
        meds = {k: round(statistics.median(b[k] for b in grp), 3) for k in "lwh"}
        inside = sum(all(low <= b[k] <= high for k, (low, high) in zip("lwh", bounds)) for b in grp)
        in_rate = round(inside / len(grp), 3)
        out_dims = sum(not (low <= meds[k] <= high) for k, (low, high) in zip("lwh", bounds))
        key = cls.lower()
        evidence[f"median_lwh_{key}"] = [meds["l"], meds["w"], meds["h"]]
        evidence[f"in_table_4_3_{key}"] = in_rate
        evidence[f"n_{key}"] = len(grp)
        if in_rate < 0.25 and out_dims >= 2:
            flag = True
            flagged_classes.append(cls)
            evidence[f"table_4_3_{key}"] = [list(b) for b in bounds]
    if flagged_classes:
        evidence["flagged_classes"] = flagged_classes
        evidence.update(_box_flag_rates(lot, ctx))
    return {"flag": flag, "type": "L-SIZE" if flag else "L-NONE", "evidence": evidence}


def batch_rule_xy(lot, ctx):
    """Detect lot-wide planar translation (L-XY) via LiDAR point-cloud alignment and centroid offset."""
    evidence, flag = {}, False
    flagged_classes = []
    grid = np.round(np.arange(-0.8, 0.81, 0.1), 2)
    for cls in ("Car", "Cyclist", "Pedestrian"):
        grp = [b for b in lot if b["label"] == cls and math.hypot(b["x"], b["y"]) <= 35.0]
        if len(grp) < 12:
            continue
        rel_items = []
        in_dx, in_dy = [], []
        for b in grp:
            pin = ctx.points_in(b)
            if len(pin) >= 10:
                in_dx.append(float(np.median(pin[:, 0])) - b["x"])
                in_dy.append(float(np.median(pin[:, 1])) - b["y"])
            gz = ctx.ground_z(b)
            if gz is None:
                continue
            pts = ctx.points(b["frame"])
            m = (
                (np.abs(pts[:, 0] - b["x"]) <= b["l"] + 1.2)
                & (np.abs(pts[:, 1] - b["y"]) <= b["l"] + 1.2)
                & (pts[:, 2] >= gz + 0.30)
                & (pts[:, 2] <= gz + b["h"] + 0.60)
            )
            sub = pts[m]
            if len(sub) >= 10:
                cs, sn = math.cos(b["yaw"]), math.sin(b["yaw"])
                rel_items.append((b["l"] / 2, b["w"] / 2, cs, sn, sub[:, 0] - b["x"], sub[:, 1] - b["y"]))
        if len(rel_items) < 10:
            continue
        best_score, best_ox, best_oy, base_score = -1, 0.0, 0.0, 0
        for ox in grid:
            for oy in grid:
                tot = 0
                for hl, hw, cs, sn, rdx, rdy in rel_items:
                    ddx = rdx - ox
                    ddy = rdy - oy
                    u = np.abs(cs * ddx + sn * ddy)
                    v = np.abs(-sn * ddx + cs * ddy)
                    tot += min(int(np.count_nonzero((u <= hl) & (v <= hw))), 80)
                if ox == 0.0 and oy == 0.0:
                    base_score = tot
                if tot > best_score or (tot == best_score and (ox * ox + oy * oy) < (best_ox * best_ox + best_oy * best_oy)):
                    best_score, best_ox, best_oy = tot, float(ox), float(oy)
        gain = (best_score - base_score) / max(base_score, 1)
        shift_norm = math.hypot(best_ox, best_oy)
        key = cls.lower()
        evidence[f"best_fix_xy_{key}"] = [round(best_ox, 2), round(best_oy, 2)]
        evidence[f"xy_shift_m_{key}"] = round(shift_norm, 3)
        evidence[f"xy_point_gain_{key}"] = round(gain, 3)
        evidence[f"n_xy_{key}"] = len(rel_items)
        if in_dx:
            evidence[f"median_points_in_dxy_{key}"] = [round(statistics.median(in_dx), 3), round(statistics.median(in_dy), 3)]
        if shift_norm >= 0.25 and gain >= 0.06:
            flag = True
            flagged_classes.append(cls)
    if flagged_classes:
        evidence["flagged_classes"] = flagged_classes
        evidence.update(_box_flag_rates(lot, ctx))
    return {"flag": flag, "type": "L-XY" if flag else "L-NONE", "evidence": evidence}


def batch_rule_yaw(lot, ctx):
    """Detect lot-wide 180-deg yaw flip (L-YAW) on Cyclist via nearby Car yaw and traffic lane flow.

    Sign alone is an indicator; confirm on >= 2 camera frames before applying a whole-lot fix.
    """
    evidence, flag = {}, False
    cycs = [b for b in lot if b["label"] == "Cyclist"]
    if len(cycs) < 12:
        return {"flag": False, "type": "L-NONE", "evidence": evidence}

    # 1. Opposite yaw (>135 deg) against nearest Car within 8 m
    near_diffs = []
    for b in cycs:
        cars = [o for o in ctx.neighbors(b, 8.0) if o["label"] == "Car"]
        if cars:
            nc = min(cars, key=lambda o: math.hypot(o["x"] - b["x"], o["y"] - b["y"]))
            near_diffs.append(_angle_diff_deg(b["yaw"], nc["yaw"]))
    opp_near = sum(d > 135.0 for d in near_diffs)
    opp_near_rate = round(opp_near / len(near_diffs), 3) if near_diffs else 0.0

    # 2. Lane-flow check in KITTI-like frame (+x forward, +y left):
    # right lanes (-12 <= y <= 2) flow along 0 deg; left lanes (4 <= y <= 25) flow along 180 deg.
    lane_checked = 0
    lane_opp = 0
    for b in cycs:
        deg = math.degrees(b["yaw"] % math.tau)
        if -12.0 <= b["y"] <= 2.0:
            if _angle_diff_deg(b["yaw"], 0.0) < 45.0:
                lane_checked += 1
            elif _angle_diff_deg(b["yaw"], math.pi) < 45.0:
                lane_checked += 1
                lane_opp += 1
        elif 4.0 <= b["y"] <= 25.0:
            if _angle_diff_deg(b["yaw"], math.pi) < 45.0:
                lane_checked += 1
            elif _angle_diff_deg(b["yaw"], 0.0) < 45.0:
                lane_checked += 1
                lane_opp += 1
    lane_opp_rate = round(lane_opp / lane_checked, 3) if lane_checked else 0.0

    evidence.update({
        "n_cyclist": len(cycs),
        "cyclist_opp_car8m": f"{opp_near}/{len(near_diffs)}",
        "cyclist_opp_car8m_rate": opp_near_rate,
        "cyclist_opp_lane_flow": f"{lane_opp}/{lane_checked}",
        "cyclist_opp_lane_flow_rate": lane_opp_rate,
    })
    if len(near_diffs) >= 10 and lane_checked >= 8 and opp_near_rate >= 0.38 and lane_opp_rate >= 0.65:
        flag = True
        evidence["flagged_classes"] = ["Cyclist"]
        evidence.update(_box_flag_rates(lot, ctx))
    return {"flag": flag, "type": "L-YAW" if flag else "L-NONE", "evidence": evidence}


def read_lot(path):
    """Boxes of one lot file. box_id is p<n>, the box's position in its frame, as prelabel.py push and to-csv use."""
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    boxes = []
    for frame, items in sorted(doc["frames"].items()):
        if re.fullmatch(r"s\d{2}f\d{2}", frame) is None:
            raise ValueError(f"{path}: tên frame không đúng dạng sSSfII: {frame}")
        for n, raw in enumerate(items, 1):
            box = {k: float(raw[src]) for k, src in
                   (("x", "x"), ("y", "y"), ("z", "z"), ("l", "length"), ("w", "width"), ("h", "height"))}
            box["yaw"] = float(raw["yaw"]) % math.tau
            if not all(map(math.isfinite, box.values())) or min(box["l"], box["w"], box["h"]) <= 0:
                raise ValueError(f"{path} frame {frame} hộp {n}: số không hữu hạn hoặc kích thước <= 0")
            if raw["label"] not in SIZES:
                raise ValueError(f"{path} frame {frame} hộp {n}: lớp lạ {raw['label']!r}")
            if math.hypot(box["x"], box["y"]) > MAX_RANGE:
                continue
            boxes.append(dict(box, frame=frame, label=raw["label"], score=raw.get("score"),
                              box_id=f"p{n}"))
    return boxes


def find_lots(data_dir, fixed_dir=None):
    lots = {}
    for lot_dir in sorted(Path(data_dir).glob("lo*"), key=lambda p: (len(p.name), p.name)):
        if re.fullmatch(r"lo\d+", lot_dir.name) and (lot_dir / "prelabel.json").is_file():
            fixed = Path(fixed_dir) / f"{lot_dir.name}_fixed.json" if fixed_dir else None
            lots[lot_dir.name] = (lot_dir, fixed if fixed and fixed.is_file() else lot_dir / "prelabel.json")
    if not lots:
        raise ValueError(f"{data_dir}: không thấy lo<n>/prelabel.json")
    return lots


def class_table(name, boxes):
    rows = []
    for cls in SIZES:
        group = [b for b in boxes if b["label"] == cls]
        if not group:
            continue
        med = {k: statistics.median(b[k] for b in group) for k in "lwh"}
        inside = sum(all(low <= b[k] <= high for k, (low, high) in zip("lwh", SIZES[cls])) for b in group)
        rows.append((name, cls, len(group), *(round(med[k], 2) for k in "lwh"),
                     round(inside / len(group), 2), round(statistics.median(base(b) for b in group), 2)))
    return rows


def run(lots):
    box_rules = [(n, f) for n, f in globals().items() if n.startswith("rule_") and callable(f)]
    lot_rules = [(n, f) for n, f in globals().items() if n.startswith("batch_rule_") and callable(f)]
    report, flags, table = [], [], []
    for name, (lot_dir, path) in lots.items():
        boxes = read_lot(path)
        ctx = LotContext(lot_dir, boxes)
        for box in boxes:
            for rule_name, rule in box_rules:
                flags.extend((name, box["frame"], box["box_id"], box["label"], code, rule_name)
                             for code in rule(box, ctx))
        entries = []
        for rule_name, rule in lot_rules:
            result = rule(boxes, ctx)
            if result.get("type") not in LOT_TYPES or not isinstance(result.get("evidence", {}), dict):
                raise ValueError(f"{rule_name} trả type ngoài {LOT_TYPES} hoặc evidence không phải dict")
            if result.get("flag"):
                entries.append({"lot": name, "flag": True, "type": result["type"],
                                "evidence": result.get("evidence", {}), "rule": rule_name})
        report.extend(entries or [{"lot": name, "flag": False, "type": "L-NONE", "evidence": {}}])
        table.extend(class_table(name, boxes))
    return report, flags, table


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data", type=Path, help="thư mục chứa lo1 … lo6")
    parser.add_argument("--fixed", type=Path, help="thư mục có lo<n>_fixed.json để dùng thay prelabel.json")
    parser.add_argument("--out", type=Path, default=Path("batch_report.json"))
    parser.add_argument("--flags", type=Path, help="ghi cờ từng box ra CSV")
    args = parser.parse_args()
    try:
        report, flags, table = run(find_lots(args.data, args.fixed))
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.flags:
        with args.flags.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(("lot", "frame", "box_id", "class", "code", "rule"))
            writer.writerows(flags)
    print("lot | class | n | l | w | h | trong_bang_4_3 | base")
    for row in table:
        print(" | ".join(map(str, row)))
    flagged = [f"{e['lot']}:{e['type']}" for e in report if e["flag"]]
    print(f"{len(flags)} cờ box, lô có cờ: {', '.join(flagged) or 'không'} -> {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
