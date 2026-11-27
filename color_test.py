#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""disk_recover_tool 텍스트 색상 테스트 도구.

- 현재 disk_recover_tool.py 의 COLOR_* 설정으로 실제 화면과 같은 미리보기를 보여 줍니다.
- 16색 / 256색 / 트루컬러 팔레트를 보면서 원하는 색 코드를 고를 수 있습니다.
- 값을 바꿔 보고, 마음에 들면 `save` 로 disk_recover_tool.py 에 바로 반영합니다(백업 .bak 생성).

사용:  python color_test.py [disk_recover_tool.py 경로]
       (경로를 생략하면 이 파일과 같은 폴더의 disk_recover_tool.py 를 사용)
라이선스: MIT (disk_recover_tool 과 동일)
"""
import os
import re
import shutil
import sys

KEYS = {  # 이름 -> (상수 이름, 설명)
    "sus": ("COLOR_SUSPECT", "의심"),
    "bad": ("COLOR_DAMAGED", "손상 / 손상추정"),
    "file": ("COLOR_FILE", "정상 파일"),
    "folder": ("COLOR_FOLDER", "폴더"),
}
ALIASES = {"의심": "sus", "손상": "bad", "손상추정": "bad", "파일": "file", "폴더": "folder",
           "suspect": "sus", "damaged": "bad", "dir": "folder"}
DEFAULTS = {"COLOR_SUSPECT": "33;1", "COLOR_DAMAGED": "31;1", "COLOR_FILE": "38;5;244", "COLOR_FOLDER": "38;5;51"}
BG = {"none": "", "dark": "48;5;16", "light": "48;5;255"}


def enable_vt() -> bool:
    """Windows 콘솔에서 ANSI 색을 켠다. 색을 못 쓰면 False."""
    if os.environ.get("NO_COLOR") or not sys.stdout.isatty():
        return False
    if os.name == "nt":
        try:
            import ctypes
            k = ctypes.windll.kernel32  # type: ignore[attr-defined]
            h = k.GetStdHandle(-11)
            mode = ctypes.c_uint()
            if not k.GetConsoleMode(h, ctypes.byref(mode)):
                return False
            return bool(k.SetConsoleMode(h, mode.value | 0x4))
        except Exception:  # noqa: BLE001
            return False
    return True


COLOR_ON = True
BGMODE = "none"


def paint(text: str, code: str) -> str:
    if not COLOR_ON or not code:
        return text
    bg = BG[BGMODE]
    pre = f"\033[{bg};{code}m" if bg else f"\033[{code}m"
    return f"{pre}{text}\033[0m"


def load(path: str) -> dict:
    vals = dict(DEFAULTS)
    try:
        src = open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        return vals
    for const in DEFAULTS:
        m = re.search(rf'^{const}\s*=\s*"([0-9;]*)"', src, re.M)
        if m:
            vals[const] = m.group(1)
    return vals


def save(path: str, vals: dict) -> str:
    src = open(path, encoding="utf-8", errors="replace").read()
    new = src
    for const, v in vals.items():
        new, n = re.subn(rf'^({const}\s*=\s*)"[0-9;]*"', lambda m: f'{m.group(1)}"{v}"', new, flags=re.M)
        if n != 1:
            return f"{const} 줄을 찾지 못해 저장하지 않았습니다(파일 형식이 다름)."
    if new == src:
        return "바뀐 내용이 없습니다."
    shutil.copyfile(path, path + ".bak")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(new)
    return f"저장했습니다: {path}  (백업: {path}.bak)  - exe 를 쓰는 경우 다시 빌드해야 적용됩니다."


def preview(vals: dict) -> None:
    sus, bad, fil, fol = (vals["COLOR_SUSPECT"], vals["COLOR_DAMAGED"], vals["COLOR_FILE"], vals["COLOR_FOLDER"])
    print(f"\n[미리보기]  배경: {BGMODE}   (프로그램 화면과 같은 모양)")
    print(paint("   1. Documents/  (", fol) + paint("파일 12", fol) + paint(", ", fol) + paint("삭제 3", fol) + paint(", ", fol)
          + paint("의심 2", sus) + paint(", ", fol) + paint("손상추정 4", bad) + paint(", 8.1 MiB)", fol))
    print(paint("   2. Photos/  (파일 340, 1.2 GiB)", fol))
    print(paint("   3.   정상          1.4 MiB  report_final.docx", fil))
    print(paint("   4. x 정상          88.0 KiB  deleted_but_ok.txt", fil))
    print(paint("   5.   의심          2.1 MiB  vacation.mp4", sus))
    print(paint("   6. x 손상추정      700.0 KiB  broken.jpg", bad))
    print("   ※ 폴더 줄에서는 '의심 N' 은 의심색, '손상추정 N' 은 손상색으로 따로 표시됩니다.")
    print("   현재 설정:  " + "  ".join(f"{KEYS_BY_CONST[c]}={v!r}" for c, v in vals.items()))


KEYS_BY_CONST = {c: k for k, (c, _d) in KEYS.items()}


def table16() -> None:
    names = ["검정", "빨강", "초록", "노랑", "파랑", "자홍", "시안", "흰색"]
    print("\n[기본 16색]  코드 뒤에 ;1 을 붙이면 굵게(밝게) 표시됩니다")
    for i, n in enumerate(names):
        print(f"  {paint(f'{30 + i} {n:<3}', str(30 + i))}   {paint(f'{30 + i};1 {n:<3} 굵게', f'{30 + i};1')}"
              f"   {paint(f'{90 + i} 밝은{n}', str(90 + i))}")


def table256() -> None:
    print("\n[256색]  사용법: 38;5;번호   (예: 38;5;51)")
    print("  0~15 (기본 16색)")
    print("  " + "".join(f"\033[48;5;{i}m{i:^5}\033[0m" if COLOR_ON else f"{i:^5}" for i in range(16)))
    print("  16~231 (색 큐브, 한 줄 18개)")
    for r in range(16, 232, 18):
        print("  " + "".join(f"\033[48;5;{i};{'30' if (i - 16) % 36 > 17 or (i - 16) // 6 % 6 > 2 else '97'}m{i:^5}\033[0m" if COLOR_ON else f"{i:^5}"
                             for i in range(r, min(r + 18, 232))))
    print("  232~255 (회색 단계: 어두움 -> 밝음)")
    print("  " + "".join(f"\033[48;5;{i};{'97' if i < 244 else '30'}m{i:^5}\033[0m" if COLOR_ON else f"{i:^5}" for i in range(232, 256)))
    print("  * 글자색으로 쓸 때는 38;5;번호 (위 번호는 배경으로 표시한 것이라 글자색은 조금 다르게 보일 수 있음)")


def table_rgb() -> None:
    print("\n[트루컬러]  사용법: 38;2;R;G;B   (예: 38;2;16;185;129 = 에메랄드)")
    row = ""
    for i in range(0, 64):
        r, g, b = (int(255 * (1 - i / 63)), int(255 * i / 63), 128)
        row += f"\033[48;2;{r};{g};{b}m \033[0m" if COLOR_ON else "#"
    print("  " + row)
    print("  위 막대가 매끄러운 그라데이션이면 트루컬러 지원, 계단처럼 보이면 일부만 지원/미지원입니다.")


def text_sample(code: str) -> None:
    print("  " + paint(f"AaBb 가나다 0123 /Users/me/문서  [{code}]", code))


def help_() -> None:
    print("""
명령
  p                 미리보기 다시 보기
  16 | 256 | rgb    16색 / 256색 / 트루컬러 팔레트 보기
  set 항목 코드     색 바꿔 보기.  항목: 의심(sus) 손상(bad) 파일(file) 폴더(folder)
                    예) set 파일 38;5;244      set 폴더 36;1      set sus 33;1
  try 코드          코드 하나를 글자로 바로 확인 (예: try 38;5;42)
  bg dark|light|none  배경색을 바꿔 가며 보이는지 확인 (어두운/밝은 터미널 대비)
  reset             파일에 저장된 값으로 되돌리기
  save              지금 값을 disk_recover_tool.py 에 저장 (백업 .bak 생성)
  help | q
코드 규칙: 숫자와 ; 만 사용 (30~37 기본색, 90~97 밝은색, 1 굵게, 4 밑줄, 38;5;N 256색, 38;2;R;G;B 트루컬러)""")


def main() -> int:
    global COLOR_ON, BGMODE
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "disk_recover_tool.py")
    COLOR_ON = enable_vt()
    if not COLOR_ON:
        print("[!] 이 콘솔에서는 색상을 쓸 수 없어 색 없이 표시합니다 (파이프/리다이렉트, NO_COLOR, 또는 VT 미지원 콘솔).")
    have = os.path.isfile(path)
    vals = load(path)
    print(f"색상 테스트 도구 - 대상: {path if have else '(파일 없음: 기본값으로 미리보기만 가능)'}")
    preview(vals)
    help_()
    while True:
        try:
            line = input("\n색상> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not line:
            continue
        cmd, _, rest = line.partition(" ")
        cmd, rest = cmd.lower(), rest.strip()
        if cmd in ("q", "quit", "exit"):
            return 0
        if cmd in ("h", "help", "?"):
            help_()
        elif cmd == "p":
            preview(vals)
        elif cmd == "16":
            table16()
        elif cmd == "256":
            table256()
        elif cmd == "rgb":
            table_rgb()
        elif cmd == "try":
            if re.fullmatch(r"[0-9]+(;[0-9]+)*", rest):
                text_sample(rest)
            else:
                print("  코드는 숫자와 ; 로만 적어 주세요. 예) try 38;5;42")
        elif cmd == "bg":
            if rest.lower() in BG:
                BGMODE = rest.lower()
                preview(vals)
            else:
                print("  bg dark | light | none")
        elif cmd == "set":
            a, _, code = rest.partition(" ")
            key = ALIASES.get(a.lower(), a.lower())
            code = code.strip().strip('"')
            if key not in KEYS:
                print("  항목은 의심(sus) / 손상(bad) / 파일(file) / 폴더(folder) 중 하나입니다.")
            elif not re.fullmatch(r"[0-9]+(;[0-9]+)*", code):
                print("  코드는 숫자와 ; 로만 적어 주세요. 예) set 파일 38;5;42")
            else:
                vals[KEYS[key][0]] = code
                preview(vals)
        elif cmd == "reset":
            vals = load(path)
            preview(vals)
        elif cmd == "save":
            print("  " + (save(path, vals) if have else "저장할 disk_recover_tool.py 를 찾지 못했습니다. 경로를 인자로 주세요."))
        else:
            print("  알 수 없는 명령입니다. help 를 입력하세요.")


if __name__ == "__main__":
    sys.exit(main())
