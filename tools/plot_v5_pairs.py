#!/usr/bin/env python3
"""Render the five V5 obstacle-pair simulations as a standalone SVG."""
import argparse
import csv
from pathlib import Path
import tempfile
from xml.sax.saxutils import escape

from host_tools import ROOT, compiler_environment, compile_host, find_gpp, run

OUTPUT = ROOT / "v5_five_pairs.svg"


def simulate():
    compiler = find_gpp()
    if not compiler:
        raise RuntimeError("Install g++ or set CXX to its executable path.")
    env = compiler_environment(compiler)
    with tempfile.TemporaryDirectory() as temp:
        executable = Path(temp) / "v5_pairs.exe"
        code, output = compile_host(
            compiler, "test/ne_vat_can_v5_detour.cpp", executable,
            ("-DGEOM_MEASURED=1", "-Isrc/ne_vat_can_v5", "-Iinclude", "-Itest"), env,
        )
        if code:
            raise RuntimeError(output)
        code, output = run([executable, "--trace-pairs"], env=env, timeout=300)
        if code:
            raise RuntimeError(output)
    return parse_trace(output)


def parse_trace(output):
    cases, boxes, slots = [], [], []
    for row in csv.reader(output.splitlines()):
        if not row:
            continue
        if row[0] in ("BOX", "SLOT"):
            (boxes if row[0] == "BOX" else slots).append((float(row[1]), float(row[2])))
        elif row[0] == "CASE":
            cases.append({"a": int(row[1]), "b": int(row[2]),
                          "finish": row[3] == "1", "gap": float(row[4]),
                          "extra_gap": float(row[5]), "route": row[6].strip(),
                          "points": []})
        elif row[0] == "POINT":
            cases[-1]["points"].append((float(row[1]), float(row[2])))
    if len(cases) != 5 or len(slots) != 4 or not boxes or any(not case["points"] for case in cases):
        raise ValueError("Incomplete simulation trace: expected five routes and four obstacle slots.")
    return cases, boxes, slots


def render(cases, boxes, slots):
    width, height = 1300, 830
    scale = 0.2
    panel_w, panel_h = 410, 365
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title description">',
             '<title id="title">Mô phỏng V5 với năm cặp vật cản</title>',
             '<desc id="description">Đường tâm xe trong mô phỏng, không phải kết quả chạy trên xe thật. Mỗi khung tương ứng một cặp vật cản màu cam.</desc>',
             '<rect width="100%" height="100%" fill="#f5f2e9"/>',
             '<style>text{font-family:Arial,sans-serif;fill:#18312e} .title{font-size:24px;font-weight:700} .label{font-size:17px;font-weight:700} .small{font-size:13px}</style>',
             '<text x="30" y="39" class="title">V5 · Đường xe mô phỏng với 5 tổ hợp vật cản</text>',
             '<text x="30" y="62" class="small">Nhìn từ trên xuống · X theo chiều ngang sân, Y hướng lên · ô vuông 10 × 10 cm</text>']

    # Define the course once; panels only reference it with a translation.
    parts += ['<defs><g id="course">',
              '<rect width="360" height="240" fill="#f8faf7" stroke="#526b66" stroke-width="2"/>',
              '<rect x="120" y="120" width="120" height="120" fill="#f5e1dc" stroke="#d9a19a"/>']
    for x, y in boxes:
        parts.append(f'<rect x="{(x - 50) * scale:g}" y="{(1150 - y) * scale:g}" width="20" height="20" fill="#a5b5b1" stroke="#5a6c68"/>')
    parts += ['<line x1="240" y1="240" x2="360" y2="240" stroke="#121d1a" stroke-width="5" stroke-dasharray="8 5"/>', '</g></defs>']

    for index, case in enumerate(cases):
        col, row = index % 3, index // 3
        px, py = 20 + col * 425, 78 + row * 375
        ox, oy = px + 23, py + 48

        def pos(x, y):
            return ox + x * scale, oy + (1200 - y) * scale

        parts.append(f'<rect x="{px}" y="{py}" width="{panel_w}" height="{panel_h}" rx="10" fill="white" stroke="#d5d9d4"/>')
        title = escape(f'{case["a"]} & {case["b"]}')
        parts.append(f'<text x="{px + 19}" y="{py + 28}" class="label">{title}</text>')
        status = "Về đích" if case["finish"] else "Chưa về đích"
        route = case["route"] or "Tuyến chính"
        parts.append(f'<text x="{px + 120}" y="{py + 28}" class="small">{escape(status)} · {escape(route)} · khe nhỏ nhất {case["gap"]:.0f} mm</text>')
        parts.append(f'<use xlink:href="#course" x="{ox}" y="{oy}"/>')
        for slot in (case["a"], case["b"]):
            x, y = slots[slot - 1]
            bx, by = pos(x - 50, y + 50)
            parts.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{100 * scale:.1f}" height="{100 * scale:.1f}" fill="#db8b59" stroke="#a14f26" stroke-width="2"/>')
            parts.append(f'<text x="{bx + 10:.1f}" y="{by + 15:.1f}" text-anchor="middle" class="small">{slot}</text>')
        path = " ".join(f"{pos(x, y)[0]:.1f},{pos(x, y)[1]:.1f}" for x, y in case["points"])
        parts.append(f'<polyline points="{path}" fill="none" stroke="#13836d" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
        sx, sy = pos(300, -65)
        ex, ey = pos(*case["points"][-1])
        parts.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="5" fill="#2472a0"/>')
        parts.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="5" fill="#d34b38"/>')
        parts.append(f'<text x="{px + 20}" y="{py + 342}" class="small">Xanh: tâm xe · Cam: vật ngẫu nhiên · Đỏ: điểm dừng</text>')

    parts.append('</svg>')
    return "\n".join(parts) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    cases, boxes, slots = simulate()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(render(cases, boxes, slots), encoding="utf-8")
    print(args.output)
    for case in cases:
        print(f'{case["a"]}&{case["b"]}: {case["route"] or "main"}, finish={case["finish"]}, minimum gap={case["gap"]:.1f} mm')


if __name__ == "__main__":
    main()
