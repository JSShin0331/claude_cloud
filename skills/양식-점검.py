#!/usr/bin/env python3
"""양식 점검 — hwpx 스킬의 --template 으로 쓸 수 있는 양식인지 검사한다.

쓰는 법:
    python3 skills/양식-점검.py 내양식.hwpx

검사하는 것:
    1. 파일이 성한지 (ZIP 무결성, mimetype 규칙)
    2. 스킬이 본문·부록 섹션을 찾아내는지
    3. --template 으로 문서가 만들어지는지, 경고가 뜨는지
    4. 결과물에 양식의 글꼴이 넘어오는지, 한컴오피스 규칙을 지키는지

스킬 폴더를 자동으로 찾는다. 못 찾으면 HWPX_SKILL_DIR 환경변수로 알려주면 된다.
"""

import os
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path


def 스킬폴더_찾기():
    """hwpx 스킬이 설치된 폴더를 찾는다."""
    직접지정 = os.environ.get("HWPX_SKILL_DIR")
    if 직접지정:
        p = Path(직접지정)
        if (p / "scripts" / "generate_hwpx.py").exists():
            return p
        raise SystemExit(f"HWPX_SKILL_DIR 이 가리키는 곳에 스킬이 없습니다: {p}")

    뿌리 = Path.home() / ".claude" / "skills"
    for p in 뿌리.rglob("hwpx/scripts/generate_hwpx.py"):
        return p.parent.parent
    raise SystemExit(
        "hwpx 스킬 폴더를 찾지 못했습니다.\n"
        "   HWPX_SKILL_DIR 환경변수로 알려주세요. 예:\n"
        "   HWPX_SKILL_DIR=~/.claude/skills/.../hwpx python3 skills/양식-점검.py 내양식.hwpx"
    )


def 제목(글):
    print()
    print("=" * 62)
    print(f" {글}")
    print("=" * 62)


def 줄(라벨, 값, 판정=None):
    표시 = {True: "✅", False: "❌", None: "  "}[판정]
    print(f"  {표시} {라벨:<28} {값}")


def 검사1_파일상태(양식):
    제목("1. 파일이 성한가")
    try:
        z = zipfile.ZipFile(양식)
    except zipfile.BadZipFile:
        줄("ZIP 열기", "실패 — .hwpx 가 아니거나 손상됨", False)
        return None
    성함 = z.testzip() is None
    줄("ZIP 무결성", "정상" if 성함 else "손상", 성함)

    목록 = z.namelist()
    첫 = z.infolist()[0]
    규칙 = 첫.filename == "mimetype" and 첫.compress_type == zipfile.ZIP_STORED
    줄("mimetype 규칙",
       "첫 항목·무압축" if 규칙 else f"위반 (첫 항목이 {첫.filename})", 규칙)

    필수 = ["Contents/header.xml", "mimetype"]
    for f in 필수:
        있음 = f in 목록
        줄(f"{f}", "있음" if 있음 else "없음 — 필수", 있음)

    섹션 = sorted(n for n in 목록 if re.match(r"Contents/section\d+\.xml", n))
    줄("섹션 파일", f"{len(섹션)}개 {[s.split('/')[-1] for s in 섹션]}", len(섹션) > 0)
    줄("BinData(로고 등)", f"{sum(1 for n in 목록 if n.startswith('BinData/'))}개")
    return z


def 검사2_구조찾기(스킬, 양식):
    제목("2. 스킬이 본문·부록을 찾아내는가")
    sys.path.insert(0, str(스킬 / "scripts"))
    try:
        import generate_hwpx as G
    except Exception as e:
        줄("스킬 불러오기", f"실패 — {e}", False)
        return
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        with zipfile.ZipFile(양식) as zf:
            zf.extractall(td / "t")
        본문, 부록 = G._detect_template_sections(td / "t")
        줄("본문 섹션", 본문.name if 본문 else "못 찾음", 본문 is not None)
        줄("부록 섹션", 부록.name if 부록 else "없음 (1장짜리 양식 — 정상)")

        sm = G.build_style_map_from_template(td / "t")
        if sm is None:
            줄("서식 읽기", "실패 — 내장 기본 서식이 쓰임", False)
        else:
            기본 = dict(G.DEFAULT_STYLE_MAP)
            다름 = [k for k in sm if sm.get(k) != 기본.get(k)]
            줄("서식 읽기", "성공", True)
            줄("기본값과 다른 항목",
               f"{len(다름)}개" + (f" {다름[:4]}" if 다름 else " (내장 양식과 같은 서식)"))


def 검사3_생성(스킬, 양식, 작업):
    제목("3. 이 양식으로 문서가 만들어지는가")
    설정 = 작업 / "config.json"
    설정.write_text(
        '{"title":"양식 점검용 시험 문서","date":"2026.12.16.",'
        '"department":"점검","include_cover":false,'
        '"sections":[{"type":"body","title_bar":"시험",'
        '"content":[{"type":"heading","text":"첫째 항목"},'
        '{"type":"bullet","text":"둘째 항목"},'
        '{"type":"table","caption":"표 시험","headers":["가","나"],'
        '"rows":[["1","2"]]}]}]}',
        encoding="utf-8")
    결과 = 작업 / "점검결과.hwpx"
    r = subprocess.run(
        [sys.executable, str(스킬 / "scripts" / "generate_hwpx.py"),
         "-c", str(설정), "-o", str(결과), "--template", str(양식)],
        capture_output=True, text=True)

    줄("실행 결과", "성공" if r.returncode == 0 else f"실패 (종료 코드 {r.returncode})",
       r.returncode == 0)
    경고 = r.stderr.strip()
    if 경고:
        줄("경고", "있음 — 아래 내용 확인", False)
        for L in 경고.splitlines():
            print(f"       │ {L}")
    else:
        줄("경고", "없음", True)
    if r.returncode != 0:
        for L in (r.stdout + r.stderr).strip().splitlines()[-5:]:
            print(f"       │ {L}")
        return None
    return 결과 if 결과.exists() else None


def 검사4_결과물(양식, 결과):
    제목("4. 결과물이 쓸 만한가")
    z = zipfile.ZipFile(결과)
    줄("ZIP 무결성", "정상" if z.testzip() is None else "손상", z.testzip() is None)

    # 없는 스타일 번호를 참조하면 한컴오피스가 열기 오류를 낸다
    h = z.read("Contents/header.xml").decode("utf-8", "ignore")
    정의char = set(re.findall(r'<hh:charPr[^>]*\bid="(\d+)"', h))
    정의para = set(re.findall(r'<hh:paraPr[^>]*\bid="(\d+)"', h))
    참조char, 참조para = set(), set()
    for n in z.namelist():
        if re.match(r"Contents/section\d+\.xml", n):
            x = z.read(n).decode("utf-8", "ignore")
            참조char |= set(re.findall(r'charPrIDRef="(\d+)"', x))
            참조para |= set(re.findall(r'paraPrIDRef="(\d+)"', x))
    깨짐 = sorted(참조char - 정의char) + sorted(참조para - 정의para)
    줄("없는 스타일 번호 참조",
       "없음" if not 깨짐 else f"{깨짐} — 열기 오류 위험", not 깨짐)

    # 양식의 글꼴이 넘어왔는지
    def 글꼴(p):
        hh = zipfile.ZipFile(p).read("Contents/header.xml").decode("utf-8", "ignore")
        return set(re.findall(r'<hh:font[^>]*\bface="([^"]+)"', hh))
    원본글꼴, 결과글꼴 = 글꼴(양식), 글꼴(결과)
    남음 = 원본글꼴 & 결과글꼴
    줄("양식 글꼴 보존", f"{len(남음)} / {len(원본글꼴)}종", len(남음) == len(원본글꼴))
    빠짐 = sorted(원본글꼴 - 결과글꼴)
    if 빠짐:
        줄("빠진 글꼴", str(빠짐), False)

    # 미리보기 글자 줄바꿈 (한컴오피스는 CRLF)
    try:
        t = z.read("Preview/PrvText.txt").decode("utf-8")
        crlf = t.count("\r\n")
        lf = t.count("\n") - crlf
        줄("미리보기 줄바꿈", f"CRLF {crlf}개 / LF단독 {lf}개",
           lf == 0 and crlf > 0)
    except KeyError:
        줄("미리보기 글자", "없음")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(f"쓰는 법: python3 {sys.argv[0]} 내양식.hwpx")
    양식 = Path(sys.argv[1]).resolve()
    if not 양식.exists():
        raise SystemExit(f"파일이 없습니다: {양식}")

    스킬 = 스킬폴더_찾기()
    print(f"\n점검할 양식 : {양식.name}  ({양식.stat().st_size:,} 바이트)")
    print(f"스킬 폴더   : {스킬}")

    z = 검사1_파일상태(양식)
    if z is None:
        raise SystemExit("\n파일 자체를 열 수 없어 여기서 멈춥니다.")
    검사2_구조찾기(스킬, 양식)
    with tempfile.TemporaryDirectory() as 작업:
        결과 = 검사3_생성(스킬, 양식, Path(작업))
        if 결과:
            검사4_결과물(양식, 결과)

    print()
    print("=" * 62)
    print(" ❌ 표시가 하나도 없으면 이 양식은 --template 으로 쓸 수 있습니다.")
    print(" ❌ 가 있으면 그 줄을 알려주세요.")
    print("=" * 62)
    print()


if __name__ == "__main__":
    main()
