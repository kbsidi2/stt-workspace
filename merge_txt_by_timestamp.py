#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
폴더 안의 *.txt 파일을 모두 읽어, 파일명에 포함된 타임스탬프(YYYYMMDDhhmmss)에서
전체 타임스탬프(YYYY-MM-DD HH:MM:SS)를 추출해 합친 텍스트 파일을 만듭니다.
출력 형식(각 항목):
YYYY-MM-DD HH:MM:SS
<원본 내용>
<빈 줄>
"""

from __future__ import annotations
import argparse
import re
from pathlib import Path
from datetime import datetime

TIMESTAMP_RE = re.compile(r'_(\d{14})\.txt$', re.IGNORECASE)

def extract_timestamp_from_name(name: str) -> datetime | None:
    """파일명에서 _(YYYYMMDDhhmmss).txt 패턴을 찾아 datetime으로 변환"""
    m = TIMESTAMP_RE.search(name)
    if not m:
        return None
    s = m.group(1)
    try:
        return datetime.strptime(s, "%Y%m%d%H%M%S")
    except ValueError:
        return None

def read_text_best_effort(p: Path) -> str:
    """인코딩을 여러 방식으로 시도"""
    for enc in ("utf-8-sig", "utf-8", "cp949", "latin-1"):
        try:
            return p.read_text(encoding=enc)
        except Exception:
            continue
    return ""

def main():
    ap = argparse.ArgumentParser(description="폴더 내 TXT를 타임스탬프+내용 형식으로 병합")
    ap.add_argument("--input-dir", "-i", type=str, required=True, help="입력 폴더 경로")
    ap.add_argument("--output", "-o", type=str, required=True, help="출력 파일 경로")
    ap.add_argument("--recursive", "-r", action="store_true", help="하위 폴더까지 포함")
    args = ap.parse_args()

    in_dir = Path(args.input_dir).expanduser().resolve()
    out_path = Path(args.output).expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    pattern = "**/*.txt" if args.recursive else "*.txt"
    candidates = list(in_dir.glob(pattern))

    items: list[tuple[datetime, Path]] = []
    for p in candidates:
        ts = extract_timestamp_from_name(p.name)
        if ts is None:
            continue
        items.append((ts, p))

    items.sort(key=lambda x: x[0])

    with out_path.open("w", encoding="utf-8", newline="\n") as w:
        first = True
        for ts, p in items:
            ts_str = ts.strftime("%Y-%m-%d %H:%M:%S")  # 전체 타임스탬프
            content = read_text_best_effort(p).rstrip()

            if not first:
                w.write("\n")
            first = False

            w.write(ts_str + "\n")
            w.write(content + "\n\n")

    print(f"완료: {len(items)}개 파일을 병합 → {out_path}")

if __name__ == "__main__":
    main()
