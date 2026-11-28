#!/usr/bin/env python3
"""check_manual.py — 지시서 원고(manual.md) 형식 검사.

원고(`_원고/manual.md`)를 검사하고, 통과한 원고만 `render_card.py` 가 지시서
(`<이름>_입력지시서.html`)로 렌더한다. 담당자에게 건네는 것은 그 지시서 하나다.

references/MANUAL-SPEC.md 의 규칙을 기계적으로 확인한다:
- 단계(## 제목) 수 = 저장/추가 버튼(→ [...]) 수
- 단계 번호가 1부터 끊기지 않고 연속
- 금지어 0 (내부 용어가 새어 들어갔는지)
- 원문자(①②...) 0
- 시트 좌표로 보이는 토큰(B46 같은) 0
- 절대 경로(/home/...) 0
- `폴더:` 줄이 `폴더: <공유 폴더명>/사진` 형식과 일치(--share-name 을 준 경우)
- 사진 단계에서 참조한 파일명이 실제 사진 폴더에 있는지(--photos 를 준 경우)
- 사진 파일명이 사진 폴더 밖을 가리키지 않는지(`..` · 절대 경로 · 제어 문자 — 늘 본다. --photos 를 주면
  폴더 안 심볼릭 링크가 밖을 가리키는 것까지) · `폴더:` 줄이 절대 경로이거나 `..` 를 품지 않는지
- 0단계(1·2·3 단계가 각각 환율 확인 · 거래처 확인 · 도시 확인)가 있는지
- 표의 칸 이름이 화면 사전(screen-dictionary.json)에 있는지
- 값에 나오는 금액이 계약서에 있는 숫자인지(--contract 를 준 경우, 경고만)
- 오퍼 `투숙 시작`·`판매일 열기` 시작일이 오늘보다 앞인지(오류 — 판매 구간은 지시서를 만드는 날부터다)
- 오퍼의 `예약 시작`·`예약 종료` 가 `비움` 인지(경고 — 예약 기간 제한이 없어진다)
- `시즌 만들기` 의 `기간 종료` 가 오늘보다 앞인지(오류 — 판매 구간 밖 시즌은 만들지 않는다)
- 같은 오퍼의 시즌끼리 날짜가 하루라도 겹치는지(겹침·포함 모두 오류 — 배너에 🟡 가 남는다)
- `시즌 가격 채우기` 에 `이미 값이 있는 날도 덮기 | 체크` 가 남아 있는지(겹치지 않으면 필요 없다 — 경고)
- 오퍼마다 `기본 취소 정책` 이 있는지(`지정 안 함`·빈 값이면 오류 — 배너가 🔴 로 막는다)
- `오퍼 고치기` 단계가 있는지(있으면 오류 — 호텔은 빈 상태로 만들어져 고칠 기본 오퍼가 없다)
- `룸 만들기`·`판매 연결` 단계가 첫 `오퍼 만들기` 보다 앞에 있는지(있으면 오류 — 오퍼가 없으면 객실 추가가 막힌다)
- `경고 넘어가기` 단계가 있는지(있으면 오류 — 원인을 지시서에서 고친다)
- 단계 제목의 갈래가 규칙서 §단계 갈래별 마지막 줄 표의 정본(또는 러너가 받는 별칭)인지(오류 — 러너가 모르는 갈래에서 멈춘다)
- `캠페인 만들기` 단계가 있는지(있으면 오류) · 어느 단계든 `캠페인` 칸이 있는지(있으면 오류 — 화면에서 없어졌다)
- 프로모션 `붙일 오퍼` 줄이 있는지(있으면 오류 — 연 카드의 오퍼가 이미 체크돼 있고, 지시서는 오퍼 카드마다 한 단계다)
- 프로모션에 걷힌 `다른 프로모션과 중복 적용`·`배타 그룹` 줄, 발동 조건 「객실 수」, 무료 숙박의 `적용 단위` 줄이 있는지(있으면 오류 — 2026-11-24 화면)
- 갈라디너·컴펄서리 디너를 부가옵션으로 넣었는지(오류 — 의무 부과금 하나로 넣는다. `숙박 N박 이상일 때만` 에 값이 있는 부가옵션은 넘긴다)
- 부가옵션 `숙박 N박 이상일 때만` 이 2~99의 정수 · `일자선택` 부가옵션 · `전 숙박일 의무`인지(오류 — 화면이 거절하거나 칸이 숨는다)
- 갈라디너 부과금이 `인당` 인지 · 연령 구간이 있는데 `연령별 단가` 줄이 없는지(오류)
- 유료 연령 구간마다 그 오퍼의 `시즌 가격 채우기` **회차마다** `아동 추가 금액 — <노출명>` 줄이 있는지(오류 — 빠진 회차의 날짜만 마감으로 팔린다)
- `시즌 가격 채우기` 의 `카드:` 로 시즌을 못 짚는 회차가 있는지(경고 — 그 회차는 오퍼를 축으로 도는 검사에서 빠진다)
- 그 줄의 값이 구간의 `요금 기준 유형` 과 맞는지(오류 — 유료인데 비었다 · 무료인데 줄이 있다 · `성인 요금의 %` 인데 금액을 적었다)
- `아동 추가 금액` 을 적었는데 `인원 조합(선택)` 이 비었는지(오류 — 아동 금액은 성인 좌표 위에 얹혀 화면이 저장을 막는다)
- `연령 구간 만들기` 가 그 오퍼의 첫 `시즌 가격 채우기` 보다 앞인지(오류 — 유료 구간이 없으면 그 드로어에 아동 금액 칸이 서지 않는다)
- 부가옵션이 아이의 잠자리(쉐어베드·소파베드·아동 1박)를 파는지(오류 — 식사·픽업·엑스트라베드는 따로 사는 것이라 부가옵션이 맞다)
- `밴드 코드` 가 영대문자·숫자 2~8자인지(오류 — 그 코드가 가격 셀 좌표에 그대로 실린다 · `C1` 처럼 `C`+숫자도 막는다)
- `인원 조합(선택)`·`인원 조합별 조정(선택)`·가격 셀 `카드:` 줄의 키가 A-형인지(오류 — 옛 숫자 키 `2,3` · 코드 없는 `A2C1` · 혼합 `A2C1_C1_CHD` · 32자 초과)
- `인원 조합별 조정(선택)` 의 값에 부호가 있고 그 키가 `인원 조합(선택)` 에 있는지(오류 — 부호 없는 `A3:8`, 닿지 않는 키)
- `박수별 단가(선택)` 가 `박수:1박 단가` 목록인지(오류 — 부호 없음 · 박수 2~30 · 층 6개까지 · 같은 박수 한 번)
- `박수별 단가` 를 적었는데 `판매 단가(공급 통화)` 가 비었는지(오류 — 1박 층이 없으면 그 좌표는 어느 박수로도 안 팔린다)
- 가격 셀 단계의 `박수~` 가 1~30인지(오류 — 1이 「박수 무관」이고 30 초과는 견적이 집지 않는다)
- 가격 셀 단계의 `카드:` 줄과 `인원 조합` 칸이 같은 좌표를 부르는지(오류 — 러너는 카드 줄을 읽는다)
- 가격 셀 단계의 좌표가 그 룸의 `시즌 가격 채우기` 가 깐 좌표인지(오류 — 없는 행을 고치거나 안 파는 좌표를 만든다)
- 부과금 이름이 `(성인)` 으로 끝나는지(경고 — 성인·소아를 하나로 합친다)
- `룸 만들기` 의 `룸 이름` 에 한글이 있는지(경고 — 룸 이름은 계약서 원어, 한글은 `오퍼별 표시명`)
- 엑스트라베드 부가옵션의 `의무 규칙` 이 `의무 아님` 인지(경고 — 계약서가 필수라고 하면 `기준 성인 초과 시 의무`)
- `기준 성인 초과 시 의무` 부가옵션이 있는 오퍼에서 `시즌 가격 채우기` 가 (기준+1)명 칸을 기준 칸보다 비싸게 채우는지(경고 — 추가 인원 값을 두 번 받는다)
- 같은 이름의 부가옵션이 오퍼 여럿에 있으면 가격 넣기 카드 줄이 오퍼를 한정하는지
- `시즌 만들기` 단계가 `→ [추가]` 로 끝나는지
- `취소정책 만들기` 단계가 `→ [추가]` 로 끝나는지(새 정책은 [추가], [저장] 은 이미 있는 정책을 고칠 때다)
- 반복 행 이름이 정본 형식(`<칸 이름> <N> · <하위 칸>`)인지 — 홑 빈칸, 가운뎃점은 빈칸으로 감싼 ` · `
- `체크`/`해제` 를 체크박스가 아닌 칸(다중 체크·선택·라디오)에 썼는지(고른 것은 `선택: …`, 안 고르면 `비움`)
- 적용 범위 줄이 화면과 맞는지(오류 — 모드 값이 정본 셋이 아님 · 부과금에 요금제 축 · `기존 범위 그대로` 인데 포함·제외를 적음 ·
  포함이 빈 `지정한 대상만` 에 `범위를 비운 채 저장` 이 없음 · 필요 없는 확인란)
- `포함`·`제외` 의 이름이 앞 단계에서 만든 요금제·룸·판매 연결인지(오류 — 화면 목록에 없는 이름은 고를 수 없다)
- 같은 대상이 `포함` 과 `제외` 에 함께 있는지(⚠ — 화면에서는 제외가 이긴다)
- `호텔 만들기` 단계의 `공급 통화` 가 USD 인지(아니면 경고만 — 막지 않는다)
- 혜택의 `수량` 이 비었는데 `제공 주기` 를 체크했는지(오류 — 그 칸은 수량이 있어야 화면에 선다)

사용법:
    python3 check_manual.py <_원고/manual.md> [--photos DIR] [--share-name NAME]
                            [--dictionary screen-dictionary.json] [--contract contract.md]

--photos 를 생략하면 사진 존재 확인은 건너뛴다.
--share-name 을 생략해도 원고가 `<이름>/_원고/manual.md` 자리에 있으면 공유 폴더명 `<이름>` 을
경로에서 알아낸다. 그 자리가 아니면 `폴더:` 줄 형식 확인은 건너뛴다(줄 목록만 보여준다).
--dictionary 를 생략하면 스크립트 옆의 ../references/screen-dictionary.json 을 쓴다(없으면 건너뛴다).
--contract 를 생략하면 금액 대조는 건너뛴다.
날짜 검사의 "오늘" 은 원고 맨 앞의 `작성일: YYYY-MM-DD` 줄이고, 그 줄이 없으면 검사하는 날이다.
"""
import argparse
import collections
import datetime
import decimal
import difflib
import json
import os
import re
import sys
from pathlib import Path

#: 원고 폴더 이름 — 공유 폴더 `<이름>/` 안에서 원고·부속 파일이 사는 곳.
#: 담당자에게 건네는 것은 `<이름>/<이름>_입력지시서.html` 하나이고, 원고는 여기 남는다.
DRAFT_DIR = "_원고"


def derive_share_name(manual_path):
    """원고 경로가 `<이름>/_원고/manual.md` 꼴이면 공유 폴더명 `<이름>` 을 돌려준다.

    옛 자리(`<이름>/manual.md`)나 그 밖의 경로면 None — 그때는 `--share-name` 으로 준다.
    """
    draft = os.path.dirname(os.path.abspath(os.path.expanduser(manual_path)))
    if os.path.basename(draft) != DRAFT_DIR:
        return None
    share = os.path.dirname(draft)
    name = os.path.basename(share)
    return name or None


# 지시서에 나오면 안 되는 내부 작업 용어 (회사·사람 이름은 계약서에서 온 값이면 표 안에서는 허용되므로
# 여기 포함하지 않는다 — 값 자체의 정당성은 사람이 판단한다)
FORBIDDEN = [
    "QA", "담당자", "확인 필요", "임시값", "위와 같이", "근거", "기대값", "<!--", "/home/",
]

CIRCLED = re.compile(r"[①-⑳]")
# 시트 좌표(B46 같은) 의심 토큰. 통화·요금제 코드(USD, VND, KRW, HB, FB, BB, D-14 등)는 오탐이라 뺀다.
CELL = re.compile(r"(?<![A-Za-z0-9])[A-Z]{1,2}\d{1,3}(?![A-Za-z0-9])")
CELL_EXCLUDE = re.compile(r"^(D|HB|FB|BB|USD|VND|KRW)\d")
#: 인원 조합 좌표의 **겉모양** — 성인 자리(`A2`) 뒤에 아동 조각이 붙는 A-형 한 덩어리다
#: (`A2` · `A2C1_CHD` · `A2C1_CHD_C1_INF`). 시트 좌표 검사가 이 토큰을 **통째로** 건너뛰게 하려고
#: 둔다: 둘째 조각 머리(`_C1`)는 `CELL` 의 눈에 엑셀 C열 좌표와 똑같이 생겼다. 종전처럼 `A2`
#: 한 조각만 빼면 `A2C1_CHD_C1_INF` 의 `C1` 이 「좌표 의심」으로 남아, 서버가 정상으로 받는 키에
#: 검사기가 종료 코드 1을 냈다(2026-09-09 실측). 이 모양의 잘잘못은 `find_occupancy_key_legacy`
#: 한 곳이 말한다 — 여기서는 판정하지 않고 넘긴다.
OCCUPANCY_TOKEN_RE = re.compile(r"(?<![A-Za-z0-9_])A\d+(?:C\d+)?(?:_[A-Za-z0-9]+)*(?![A-Za-z0-9_])")
ROW = re.compile(r"^\| ([^|]+) \| ([^|]+) \|$")
STEP_RE = re.compile(r"^## (\d+)\.")
STEP_TITLE_RE = re.compile(r"^## (\d+)\.\s*(.*)$")
FILE_REF_RE = re.compile(r"\b((?:hotel|room|offer)_[A-Za-z0-9_\-]+\.(?:jpe?g|png))", re.IGNORECASE)
# 사진 목록 줄의 출처: `- hotel_01.jpg — 출처: https://...` (출처는 선택)
PHOTO_SRC_RE = re.compile(
    r"^\s*-\s*(?P<name>[\w][\w.\-]*\.(?:jpe?g|png))\s*[\u2014\u2013-]+\s*출처\s*:\s*(?P<url>\S+)\s*$",
    re.IGNORECASE,
)
HTTP_URL_RE = re.compile(r"^https?://", re.IGNORECASE)
# 사진 목록의 한 줄 — `- hotel_01.jpg` 또는 `- hotel_01.jpg — 출처: https://…`
PHOTO_LINE_RE = re.compile(
    r"^\s*-\s*(?P<name>[\w][\w.\-]*\.(?:jpe?g|png))"
    r"(?:\s*[\u2014\u2013-]+\s*출처\s*:\s*\S+)?\s*$",
    re.IGNORECASE,
)
# 표 칸의 파일 값 — `| 오퍼 이미지 | 파일: offer_hero.jpg |`
PHOTO_FIELD_RE = re.compile(
    r"^파일\s*:\s*(?P<name>[\w][\w.\-]*\.(?:jpe?g|png))\s*$", re.IGNORECASE
)
# 경로 검사용 — 위 두 정규식은 모양이 맞는 이름만 잡아 `../x.jpg` 같은 이름을 **조용히 흘린다**.
# 표 칸의 `파일:` 값은 무엇이든, 목록 줄은 `파일 선택` 뒤·사진 단계 안의 것을 다 모아 경계를 본다.
FILE_VALUE_RE = re.compile(r"^파일\s*:\s*(.*\S)\s*$")
BULLET_RE = re.compile(r"^\s*-\s+(.*\S)\s*$")
PHOTO_SRC_TAIL_RE = re.compile(r"\s*[\u2014\u2013-]+\s*출처\s*:\s*\S+\s*$")

#: 사진 파일명의 경계. 러너(`stay-setup-run` `parse_guide.py`)와 설치 도구는 파일명을 `사진 폴더 / 파일명`
#: 으로 이어 붙여 그 파일을 ERP 에 호텔 사진으로 올린다(고객 화면에 실린다). 이름에 `..` 이나 절대 경로가
#: 있으면 사진 폴더 **밖**의 파일(열쇠·설정 파일)이 올라갈 수 있으니, 그런 원고는 도장을 받지 못하게 한다.
#: 이름을 **글자로 먼저** 본다 — NUL 은 경로를 만들 때 예외가 나고, Windows 꼴(`C:\x.jpg` · `\\host\x.jpg`)은
#: 리눅스에서 resolve() 해도 폴더 안의 이상한 상대 이름으로 보이기 때문이다. 사진 폴더를 주면(`--photos`)
#: 그다음 resolve() 로 심볼릭 링크까지 따라가 폴더 안에 머무는지 본다.
#: **러너 `parse_guide.py` `photo_path_problem` 과 같은 규칙이다** — 두 스크립트는 서로 import 하지 않는
#: 단독 파일이라 사본을 둔다. 한쪽을 고치면 다른 쪽도 같이 고친다.
PHOTO_ESCAPE_MSG = "사진 파일명이 사진 폴더 밖을 가리킨다"
PHOTO_SEP_RE = re.compile(r"[\\/]")
PHOTO_DRIVE_RE = re.compile(r"^[A-Za-z]:")


def photo_path_problem(name, photos_dir=None):
    """사진 파일명 하나 → 사진 폴더 밖을 가리키면 사유가 붙은 한글 문장, 괜찮으면 None.

    막는 것: 빈 이름 · NUL·제어 문자 · 절대 경로(`/…` · `\\…` · `C:\\…` · `C:/…` · `\\\\host\\…`) ·
    `..` 경로 조각(`/` 와 `\\` 둘 다로 자른다) · `photos_dir` 를 주면 `(photos_dir / 이름).resolve()` 가
    `photos_dir.resolve()` 안에 있지 않은 것(폴더 안 심볼릭 링크가 밖을 가리키는 것 포함).
    폴더 안의 하위 폴더(`객실/101.jpg`)는 막지 않는다. 바깥 경로를 열거나 있는지 묻지 않는다 —
    resolve() 한 번이 전부다.
    """
    text = name if isinstance(name, str) else ""
    shown = text if text.isprintable() else repr(text)

    def why(reason):
        return "%s — %s (%s)" % (PHOTO_ESCAPE_MSG, shown, reason)

    if not text.strip():
        return why("빈 이름")
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in text):
        return why("제어 문자")
    if text[0] in "/\\" or PHOTO_DRIVE_RE.match(text):
        return why("절대 경로")
    if ".." in PHOTO_SEP_RE.split(text):
        return why("`..` 경로 조각")
    if photos_dir is not None:
        base = Path(photos_dir).resolve()
        try:
            target = (base / text).resolve()
        except (OSError, RuntimeError, ValueError):
            return why("경로를 풀 수 없음")
        if target == base:
            return why("사진 폴더 자체")
        if base not in target.parents:
            return why("폴더 밖으로 이어짐")
    return None

# 단계 첫 줄들(`화면:` `탭:` `카드:` …)과 마지막 저장 줄
HEAD_RE = re.compile(r"^(화면|탭|카드|블록|버튼|폴더|주의):\s*(.*)$")
# 표 대신 라벨 줄 + 펜스 코드블록으로 적는 긴 값(`날짜 나열:` `상세설명:`)
LABEL_RE = re.compile(r"^([^|`#\-→\s][^|]*?)\s*:\s*$")
FENCE_RE = re.compile(r"^(```|~~~)")
SAVE_RE = re.compile(r"^→\s*\[([^\]]+)\]")
BACKTICK_RE = re.compile(r"`([^`]+)`")
# 부가옵션 가격 넣기 카드 줄의 오퍼 한정 형식: `<이름>` — 오퍼 칸이 `<오퍼>` 인 카드
ADDON_CARD_OFFER_RE = re.compile(
    r"^`(?P<name>[^`]+)`\s*[\u2014\u2013-]+\s*오퍼 칸이\s*`(?P<offer>[^`]+)`\s*인 카드\s*$"
)
# 시즌 날짜 값 안의 날짜·기간
DATE_TOKEN_RE = re.compile(r"(\d{4})-(\d{1,2})-(\d{1,2})")
DATE_SPAN_RE = re.compile(r"(\d{4}-\d{1,2}-\d{1,2})\s*~\s*(\d{4}-\d{1,2}-\d{1,2})")
MONTH_RE = re.compile(r"(\d{1,2})월")
# 시즌 하나가 담을 수 있는 날짜 수 상한 — 이보다 길면 값을 못 읽은 것으로 보고 대조에서 뺀다
MAX_SEASON_DAYS = 4000
# ERP 가 한 시즌에 담는 날짜 상한(`stay/services/season.MAX_SEASON_DAYS`) — 위 4000 은 "못 읽음" 문턱이라 다른 값이다
ERP_MAX_SEASON_DAYS = 550
# 시즌 날짜 줄(2026-10-28 ERP 날짜 선택 칸). `추가 날짜:` 는 고르지 않아도 되는 블록 — 월·요일 조건 밖이어도 넣는 날
SEASON_LIST_FIELD = "날짜 나열"
SEASON_EXTRA_FIELD = "추가 날짜"
SEASON_RULE_TYPES = ("기간 범위", "월 목록", "요일 규칙", "비연속 날짜 나열")
# 날짜 선택 칸으로 옮겨지는 원고 표 줄 — 시즌(`기간 시작`·`기간 종료`)과 셀 상태(`시작 날짜`·`종료 날짜`).
# 화면에는 이 이름의 칸이 없다(2026-10-28). `날짜 나열:` · `추가 날짜:` 는 블록이라 칸 이름 검사를 받지 않는다.
# 칸 셀에 화면 칸 key 를 백틱으로 적은 줄(`` `min_nights` ``) — 설치 도구·러너가 그 key 로 바로 찾는다(2026-10-28)
BACKTICK_KEY_RE = re.compile(r"^`[A-Za-z0-9_]+`$")
CLOSE_STEP_LABELS = ("바꿀 상태", "시작 날짜", "종료 날짜", "대상 룸", "요금제(선택)")
DATE_SELECTION_MANUSCRIPT_LABELS = ("기간 시작", "기간 종료", "시작 날짜", "종료 날짜")
STRICT_DAY_RE = re.compile(r"^\d{4}-\d{1,2}-\d{1,2}$")

OVERWRITE_FIELD = "이미 값이 있는 날도 덮기"
PROMO_COMMON_CARD = "전 오퍼 공통"

# 프로모션 `진행기간` 세 칸(2026-09-15 배포분) — 축이 `적용 숙박일` 과 **다르다**:
# `적용 숙박일 시작/종료` 는 고객이 **묵는 날**이고 `진행기간 시작/종료` 는 고객이 **예약하는 날**
# 이다. 네 칸이 한 카드(`적용 범위와 조합`)에 나란히 서므로 원고는 라벨 그대로 옮긴다.
#
# 규칙도 다르다 — `적용 숙박일` 은 한쪽만 채워도 저장되지만 진행기간은 **제한을 켜면 두 날짜가
# 둘 다 필수**다(ERP 거부 문구 「진행기간 제한을 켜면 시작일이 필요합니다」·「… 종료일이
# 필요합니다」), 그리고 종료가 시작보다 빠르면 「종료일이 시작일보다 빠릅니다」 로 막힌다.
PROMO_CREATE_TITLE = "프로모션 추가"
PROMO_WINDOW_FLAG = "진행기간 제한"
PROMO_WINDOW_START = "진행기간 시작"
PROMO_WINDOW_END = "진행기간 종료"

# 요일 규칙 시즌 — `적용 요일` 의 요일 글자를 파이썬 weekday(월=0)로 옮긴다
WEEKDAYS = {"월": 0, "화": 1, "수": 2, "목": 3, "금": 4, "토": 5, "일": 6}
WEEKDAY_TOKEN_RE = re.compile(r"[월화수목금토일](?:요일)?")

# 오퍼의 기본 취소 정책 — 이 값이면 판매 시작 배너에 🟡 가 남는다
CANCEL_POLICY_FIELD = "기본 취소 정책"
# 새 취소정책을 만드는 드로어의 저장 버튼은 [추가] 다 — [저장] 은 이미 있는 정책을 고칠 때다
# (`references/screen-dictionary.md` §취소정책: "새로 만들 때의 저장 버튼은 [추가]").
CANCEL_POLICY_CREATE_TITLE = "취소정책 만들기"
CANCEL_POLICY_CREATE_BUTTON = "추가"
CANCEL_POLICY_EMPTY = {"지정 안 함", "", "비움", "—", "-", "— 없음 —", "- 없음 -", "(지정 안 함)"}

# 캠페인은 2026-09-04 ERP 화면에서 제거됐다(모델·컬럼만 휴면 보존) — 오퍼가 `오퍼 이미지` 로
# 겉면을 직접 가진다. 단계로도 만들지 않고, 어느 단계 표에도 `캠페인` 줄을 두지 않는다.
CAMPAIGN_TITLE = "캠페인 만들기"
CAMPAIGN_FIELD = "캠페인"
# 프로모션 추가 드로어의 「붙일 오퍼」(2026-11-18) — 사전에는 있지만 지시서에는 적지 않는 칸이다(`find_target_offer_rows`).
TARGET_OFFERS_FIELD = "붙일 오퍼"
TARGET_OFFERS_KEY = "target_offers"
# 프로모션 드로어에서 걷힌 두 칸(2026-11-24) — 한 줄에 프로모션 하나만 팔아 판매에 반영되지 않았다(`find_retired_promotion_rows`).
RETIRED_PROMOTION_FIELDS = {"다른 프로모션과 중복 적용": "combinability", "배타 그룹": "exclusivity_group"}
# 발동 조건 「객실 수」 — 새 프로모션은 고를 수 없다(2026-11-24). 예약 한 건에 객실 하나만 판다.
PROMOTION_TRIGGER_FIELD = "발동 조건"
PROMOTION_ROOM_COUNT = "객실 수"
# 혜택 방식이 「무료 숙박」이면 `적용 단위` 줄이 숨는다(2026-11-24) — 가장 싼 밤부터 N박이 무료라 단위와 무관하다.
PROMOTION_BASIS_FIELD = "혜택 방식"
PROMOTION_FREE_NIGHT = "무료 숙박"
PROMOTION_UNIT_FIELD = "적용 단위"
# 위 세 칸의 화면 key — 줄을 백틱 key(`` `trigger_type` ``)로 적어도 같은 칸이다. 값도 화면 글자 대신 POST 값으로 올 수 있다.
PROMOTION_ROW_KEYS = {PROMOTION_TRIGGER_FIELD: "trigger_type", PROMOTION_BASIS_FIELD: "basis", PROMOTION_UNIT_FIELD: "unit"}
PROMOTION_ROOM_COUNT_VALUE = "ROOM_COUNT"
PROMOTION_FREE_NIGHT_VALUE = "FREE_NIGHT"

# 배너 경고를 사유로 넘기는 단계는 더 이상 쓰지 않는다 — 원인을 지시서에서 고친다
SKIP_WARNING_TITLE = "경고 넘어가기"
SKIP_WARNING_BUTTON = "넘어가기"

# ─────────────────────────────────────────────────────────────────────────────
# 단계 제목의 갈래 — 러너가 단계를 알아보는 **유일한** 열쇠다.
#
# 러너(`stay-setup-run/scripts/parse_guide.py`)는 제목 끝의 ` (…)` 를 떼고 남은 앞부분을
# `KNOWN_KINDS` 에서 찾는다. 없으면 그 단계를 실행하지 못하고 사람을 부른다 — 화면은 그대로
# 있는데 글자만 달라서 멈추는 자리라, 원고를 만들 때 잡아야 한다(실측: `택1 그룹에 혜택 추가`
# 6단계 · `프로모션 만들기` 1단계, 2026-09-09 재생성).
#
# `STEP_KINDS` 는 규칙서 §단계 갈래별 마지막 줄 표의 **정본**이고, `STEP_KIND_ALIASES` 는
# 러너가 더 받아 주는 표기다(같은 화면·같은 버튼이라 실행이 한 글자도 다르지 않다).
# 둘을 합친 것이 러너 `KNOWN_KINDS` 와 **한 글자도 다르면 안 된다** — 시험이 두 목록을 대조한다.
STEP_KINDS = (
    "환율 확인", "거래처 확인", "도시 확인",
    "호텔 만들기", "기본정보 글 입력", "대표이미지 올리기", "상품상세 이미지 올리기", "호텔 정보 입력",
    "취소정책 만들기",
    "오퍼 만들기", "연령 구간 만들기",
    "룸 만들기", "룸 사진 올리기",
    "판매 연결 한 번에 만들기", "판매 연결 표시명 넣기", "판매 연결 표시명 고치기",
    "시즌 만들기", "시즌 가격 채우기", "셀 상태 바꾸기",
    "가격 셀 만들기", "가격 셀 손으로 고치기",
    "선택 날짜 가격 수정", "선택 날짜 가격 가감",
    "요금제 고치기", "요금제 배포", "요금제 전체 적용", "기준 요금제 바꾸기",
    "판매일 열기", "재고 수량 판매 켜기", "재고 한꺼번에 넣기", "재고 수량 고치기",
    "부과금 추가", "부가옵션 만들기", "부가옵션 가격 넣기",
    "프로모션 추가", "혜택 추가", "택1 그룹 만들기", "선택 그룹 만들기", "그룹에 혜택 추가",
    "원화 표시 설정 확인", "정보 수집 질문 만들기", "정보 수집 질문 고치기", "선택 그룹 고치기",
    "판매 시작",
)
#: 러너가 더 받는 표기 — 정본은 아니지만 실행은 된다. 새 원고는 위 정본으로 적는다.
#: `택1 그룹 후보 추가`·`택1 후보 혜택 추가` 는 `그룹에 혜택 추가` 와 같은 화면이고,
#: `요금제 만들기`·`요금제 정본 …`·`요금제 삭제` 는 요금제 정본 화면의 다른 버튼이다.
STEP_KIND_ALIASES = (
    "요금제 만들기", "요금제 정본 고치기", "요금제 정본 만들기", "요금제 삭제",
    "택1 그룹 후보 추가", "택1 후보 혜택 추가",
)
KNOWN_STEP_KINDS = frozenset(STEP_KINDS) | frozenset(STEP_KIND_ALIASES)

# 오퍼 단계 — 호텔이 빈 상태로 만들어지므로(2026-09-04) 오퍼는 언제나 **만드는** 단계다.
OFFER_CREATE_TITLE = "오퍼 만들기"
# 종전 지시서의 흔적 — `기본 오퍼` 가 저절로 생기던 시절의 단계 제목이다.
OFFER_EDIT_TITLE = "오퍼 고치기"

# 오퍼가 없으면 판매 연결 카드의 [객실 추가] 가 아예 그려지지 않는다 —
# 이 제목들은 첫 `오퍼 만들기` 뒤에 와야 한다.
AFTER_OFFER_TITLES = ("룸 만들기", "판매 연결")

# `오퍼별 표시명 · <룸 카테고리명>` 처럼 뒤에 행 이름이 붙는 칸 — 사전과는 앞부분으로 대조한다.
# `연령별 단가 · <노출명>` 도 같다: 부과금 드로어의 그 표는 이 오퍼의 연령 구간마다 칸이 하나씩 늘어난다.
# `아동 추가 금액 — <노출명>` 은 시즌 가격 채우기 드로어에서 **유료** 연령 구간마다 늘어난다 —
# 구분자가 가운뎃점이 아니라 EM DASH 라 붙는 말을 뗄 때 그 구분자도 함께 본다.
ROW_SUFFIX_FIELDS = ("오퍼별 표시명", "연령별 단가", "아동 추가 금액")
#: 뒤에 붙는 행 이름을 가르는 구분자 — 정본은 ` · ` 와 ` — ` 다(원고 오타로 EN DASH·하이픈도 받는다).
ROW_SUFFIX_SEPARATORS = (" \u00b7 ", " \u2014 ", " \u2013 ", " - ")

# 룸 이름은 계약서·요금표가 부르는 **원어 그대로**다 — ERP 객실 목록과 계약서 요금표를 이름으로
# 맞춰야 어느 줄이 어느 룸인지 대조된다. 고객이 보는 한글 이름은 판매 연결 일괄 드로어의
# `오퍼별 표시명` 이 따로 가진다. 실제 사례(2026-09-07): 같은 계약서로 만든 두 지시서가
# `Superior Ocean View` 와 `슈페리어 오션뷰` 로 갈렸다.
ROOM_CREATE_TITLE = "룸 만들기"
ROOM_NAME_FIELD = "룸 이름"
HANGUL_RE = re.compile(r"[가-힣ㄱ-ㅎㅏ-ㅣ]")

# 엑스트라베드 부가옵션의 `의무 규칙` — 계약서가 "기준 인원 외 성인 추가 시 엑스트라베드 필수"
# 라고 하면 `기준 성인 초과 시 의무 (엑스트라베드)` 다. `의무 아님` 으로 두면 고객이 세 번째 성인을
# 침대 없이 넣을 수 있다. 계약서가 정말 선택이라고 하는 경우도 있어 경고로만 알린다.
EXTRA_BED_NAME_RE = re.compile(r"엑스트라\s*베드")
ADDON_RULE_FIELD = "의무 규칙"
ADDON_RULE_OPTIONAL = "의무 아님"
ADDON_RULE_OVER_ADULT = "기준 성인 초과 시 의무"

# 부가옵션 `숙박 N박 이상일 때만`(2026-11-25) — 날짜 의무를 N박 이상 숙박에만 세운다. ERP 는 `일자선택` 부가옵션에만,
# 2~99만 받고, 칸은 `의무 규칙` 이 「전 숙박일 의무」일 때만 보인다(`find_min_stay_rule_gaps`). 값이 있으면 고객이 날을 고르는
# "N박 이상 숙박 시 석식 1회 필수" 이므로 갈라디너 이름이어도 부과금으로 옮기라고 하지 않는다(`find_gala_addons`).
ADDON_MIN_STAY_FIELD = "숙박 N박 이상일 때만"
ADDON_APPLY_FIELD = "적용 방식"
ADDON_PER_DATE = "일자선택"
ADDON_ALL_NIGHTS_RULE = "전 숙박일 의무"
MIN_STAY_FIELDS = (ADDON_MIN_STAY_FIELD, "`mandatory_min_stay_nights`")
APPLY_TYPE_FIELDS = (ADDON_APPLY_FIELD, "`date_apply_type`")
MANDATORY_KIND_FIELDS = (ADDON_RULE_FIELD, "`mandatory_kind`")

# 연령 구간 — 계약서에 아동 정책이 있을 때만 넣는 선택 단계.
# 구간은 오퍼에 매달리므로 그 오퍼를 만든 뒤에 오고, 부과금 드로어의 `연령별 단가` 표와
# 시즌 가격 채우기 드로어의 `아동 추가 금액` 칸은 **이미 만들어 둔 구간만** 보여 주므로
# 둘보다 앞이다 — 2026-09-08 부로 자리가 `가격 셀 손입력` 뒤에서 `객실(룸)` 앞으로 올라왔다.
AGE_BAND_TITLE = "연령 구간 만들기"
AGE_RATE_FIELD = "연령별 단가"

# 연령 구간의 `요금 기준 유형` — `무료` · `정액` · `성인 요금의 %` · `타 밴드 요금과 동일`.
# `무료` 가 **아닌** 구간(= 유료)마다 `시즌 가격 채우기` 드로어에 `아동 추가 금액 — <노출명>`
# 칸이 하나씩 선다(2026-09-08 ERP 실측). 그 칸이 성인 좌표 옆에 아동 좌표를 함께 깔므로
# (`A2` → `A2C1_CHD` = A2 + 그 금액), 아이가 방에서 자는 1박 요금은 **그 칸 한 곳**에만 둔다.
AGE_BAND_TYPE_FIELD = "요금 기준 유형"
AGE_BAND_FREE_TYPE = "무료"
#: `성인 요금의 %` 구간의 아동 금액 칸은 **읽기 전용**이다(`SeasonPriceFillForm._build_child_extra_fields`
#: — `disabled=True`, 「성인 1인 추가분의 N% 로 계산됨」). 그 값의 정본은 구간 정의
#: (`rate_basis_value`)라 시즌에서 고칠 자리가 없다 — 지시서는 `자동 입력됨 · 그대로 둠` 으로 적는다.
AGE_BAND_PERCENT_TYPE = "성인 요금의 %"
AGE_BAND_AUTO_VALUE = "자동 입력됨"
AGE_BAND_NAME_FIELD = "노출명"
AGE_BAND_CODE_FIELD = "밴드 코드"
AGE_BAND_FLAT_TYPE = "정액"
#: `타 밴드 요금과 동일`(`RateBasisType.REF_BAND`) — 네 기준 중 **자기 얼굴을 스스로 정하지 않는**
#: 유일한 것이다. 그 구간의 아동 금액 칸은 `참조 밴드 코드` 를 끝까지 따라간 **해소된 기준**이
#: 정한다(ERP 주석 그대로: "칸의 종류는 해소된 뒤의 기준이 정한다").
AGE_BAND_REF_TYPE = "타 밴드 요금과 동일"
#: 화면은 **선택**이고 항목 글자가 `노출명 (연령 범위)` 다(`OfferAgeBandForm` 의 `choices` —
#: 값은 코드, 보이는 글자는 이름). 그래서 원고에는 코드가 아니라 이름이 적히고
#: `_ref_to_code` 가 그 글자를 코드로 되돌린다.
AGE_BAND_REF_FIELD = "참조 밴드 코드"
AGE_BAND_VALUE_FIELD = "요금 기준 값"

# 아동 금액 칸의 **여섯 얼굴** — `시즌 가격 채우기` 드로어가 그 구간에 세우는 칸의 모양이고,
# 원고에 적을 값이 여기서 갈린다(화면 사전 §16). 가지 순서는 ERP 그대로다(`_age_band_face`).
AGE_BAND_FACE_FREE = "free"                    # 칸이 서지 않는다 — 줄을 적지 않는다
AGE_BAND_FACE_AMOUNT = "amount"                # 편집 가능한 금액 칸 — 숫자를 적는다
AGE_BAND_FACE_PERCENT = "percent"              # 읽기 전용 「성인 1인 추가분의 N% 로 계산됨」
AGE_BAND_FACE_PERCENT_BLANK = "percent-blank"  # 읽기 전용 「… 비율이 비어 있습니다 …」
AGE_BAND_FACE_UNRESOLVED = "unresolved"        # 읽기 전용 「참조 구간을 해소할 수 없어 …」
AGE_BAND_FACE_BAD_CODE = "bad-code"            # 읽기 전용 「구간 코드를 … 실을 수 없어 …」
#: 화면이 **읽기 전용**으로 세우는 얼굴들 — 원고 값은 셋 다 `자동 입력됨 · 그대로 둠` 이다.
#: (`bad-code` 는 여기 없다 — 그 구간은 `find_band_code_format` 이 코드 자체를 오류로 잡으므로
#: 값을 두 번 따지지 않는다.)
AGE_BAND_READONLY_FACES = (
    AGE_BAND_FACE_PERCENT,
    AGE_BAND_FACE_PERCENT_BLANK,
    AGE_BAND_FACE_UNRESOLVED,
)
#: 읽기 전용인 이유 — 원고에 숫자를 적었을 때 무엇을 먼저 고쳐야 하는지가 얼굴마다 다르다.
AGE_BAND_READONLY_WHY = {
    AGE_BAND_FACE_PERCENT:
        "`성인 요금의 %` 로 해소된 구간이라 그 칸은 읽기 전용이다"
        "(값의 정본은 연령 구간의 비율이다)",
    AGE_BAND_FACE_PERCENT_BLANK:
        "`성인 요금의 %` 구간인데 비율이 비어 있어 그 칸은 읽기 전용이다"
        "(연령 구간에서 비율을 먼저 채운다)",
    AGE_BAND_FACE_UNRESOLVED:
        "참조 구간을 해소할 수 없어 그 칸은 읽기 전용이다"
        "(연령 구간에서 참조 대상을 먼저 고쳐주세요)",
}
SEASON_FILL_TITLE = "시즌 가격 채우기"
#: 시즌 가격 채우기의 1박 층 — `박수별 단가` 가 얹히는 바닥이다(폼에서 `required=True`).
FILL_PRICE_FIELD = "판매 단가(공급 통화)"
CHILD_EXTRA_FIELD = "아동 추가 금액"
#: `아동 추가 금액 — 소아` — 구분자는 EM DASH(U+2014)를 빈칸으로 감싼 것이 정본이다.
#: 원고 오타 하나로 검사가 헛돌면 안 되므로 EN DASH·하이픈·가운뎃점도 같은 칸으로 읽는다.
CHILD_EXTRA_LABEL_RE = re.compile(
    r"^아동\s*추가\s*금액(?:\s*[\u2014\u2013\-\u00b7\u30fb]\s*(?P<name>.+))?$"
)

# 밴드 코드 — 정본은 `occupancy_key.BAND_CODE_RE`(`^[A-Z0-9]{2,8}$`)다. 소문자로 쳐도 서버가
# 대문자로 굳히므로 검사기는 소문자를 받아 주고, 밑줄·한글·공백·기호·1자·9자 이상만 막는다
# (밑줄은 좌표 조각 구분자다 — `A2C1_CHD`). 정본 표기는 `CHD`·`INF`·`TEEN`.
BAND_CODE_RE = re.compile(r"^[A-Za-z0-9]{2,8}$")

#: 좌표 안에서 읽는 구간 코드 — `occupancy_key.BAND_CODE_RE` 그대로다(좌표는 언제나 대문자로
#: 굳어 저장되므로 좌표 안에서는 소문자를 받지 않는다).
KEY_BAND_CODE_RE = re.compile(r"^[A-Z0-9]{2,8}$")
#: 아동 조각의 머리(`C1`) — 코드와 조각을 가르는 유일한 표지다(`occupancy_key._CHILD_HEAD_RE`).
#: 그래서 `C1`·`C12` 는 **밴드 코드로 쓸 수 없다**: `A2C1_C1` 이 "1명 + 1명" 으로 읽혀 왕복이 깨진다.
CHILD_HEAD_RE = re.compile(r"^C(\d+)$")

# 인원 조합 좌표 — `stay.services.occupancy_key` 의 A-형 정규형이다: 성인 수 `A2` 뒤에 아동
# 조각이 붙고(첫 조각은 붙여 `A2C1_CHD`, 둘째부터 `_C1_TEEN` 이 더 붙는다). 옛 숫자 키
# (`2,3` · `3:+14`)도 서버가 받아 A-형으로 저장하지만, 같은 좌표가 화면·요금표·엔진 로그에서
# A-형으로 다시 나오므로 지시서는 A-형만 쓴다.
OCCUPANCY_KEYS_FIELDS = ("인원 조합(선택)", "인원 조합")
#: 룸의 `허용 인원 조합(선택)`(ERP 643bd564c2, 2026-09-23). 짧은 표기도 받는다.
ROOM_COMBOS_FIELDS = ("허용 인원 조합(선택)", "허용 인원 조합")
#: 이전 화면 사전을 지정해도 새 칸을 인식한다. 2026-09-23 이후 생성한 사전에는 이 칸이 있으며,
#: 사전에 같은 이름이 있으면 그 종류를 우선한다. 사전은 ERP 의 `stay_screen_dictionary` 관리
#: 명령으로만 생성한다(SKILL.md). 이전 사전용 종류는 `RoomTypeForm.allowed_combos` 의 TextInput이다.
PENDING_DICTIONARY_FIELDS = {
    "허용 인원 조합(선택)": "텍스트",
    "허용 인원 조합": "텍스트",
    # 재고는 아직 자동 화면 사전의 대상이 아니다. 운영 2026-10-08 폼의 보충 사전.
    "총 수량": "숫자",
    "판매 연결": "다중 체크",
}
OCCUPANCY_ADJUST_FIELDS = ("인원 조합별 조정(선택)", "인원 조합별 조정")
BARE_NUMBER_RE = re.compile(r"^\d+$")
#: `ProductPrice.occupancy_key` 의 `max_length`(`occupancy_key.KEY_MAX_LENGTH`). 넘는 좌표는
#: 컬럼에 들어가지 못해 그 조합의 셀이 **아예 만들어지지 않는다** — 유료 구간이 넷인 계약의
#: `A2C1_CHD_C1_TEEN_C1_JUNIOR_C1_YOUTH`(35자)가 실측 사례다.
OCCUPANCY_KEY_MAX = 32
#: 조정 값 한 칸 — 부호 필수다(`season._ADJUST_PATTERN`). `A3:8` 은 화면이 거부한다.
ADJUST_VALUE_RE = re.compile(r"^([+-])\s*(\d+(?:\.\d+)?)\s*(%?)$")
#: 조정 목록의 한 항목(`A3:+14`) — 값 쪽에 `%`·부호가 있으므로 첫 `:` 로만 가른다
#: (`season._OCCUPANCY_ADJUST_ENTRY`).
OCCUPANCY_ADJUST_ENTRY_RE = re.compile(r"^\s*([^:]+?)\s*:\s*(.+?)\s*$")
#: `인원 조합` 칸의 구분자 — 쉼표와 빈칸 둘 다다(`season._OCCUPANCY_SPLIT`). 쉼표만 보면
#: 서버가 통과시키는 `A2 A3` 을 검사기가 "읽지 못하는 좌표 하나" 로 세운다.
OCCUPANCY_SPLIT_RE = re.compile(r"[,\s]+")

# 기준 요금제 대비 조정 — 인원 조정과 **같은 파서**를 지난다(`season.parse_plan_adjust`).
# 다만 걸리는 자리가 요금제라, 요금제를 안 고른 전개에서는 이 칸이 아무 데도 닿지 않아
# 화면이 저장을 막는다(`SeasonPriceFillForm.clean`).
PLAN_ADJUST_FIELDS = ("기준 요금제 대비 조정(선택)", "기준 요금제 대비 조정")
#: 그 조정이 걸릴 대상 칸 — 비어 있으면 좌표가 룸별 기준 요금제 한 곳뿐이다.
RATE_PLAN_FIELDS = ("요금제(선택)", "요금제")
#: 정률 조정의 하한 — `-100%` 면 값이 0이고 그보다 작으면 음수가 된다
#: (`season.parse_plan_adjust`: 「정률 조정은 -100% 보다 작을 수 없습니다 — 가격이 음수가 됩니다」).
ADJUST_PERCENT_MIN = decimal.Decimal(-100)
#: 조정이 함께 걸리는 세 금액의 이름 — 순서까지 `season._AMOUNT_LABELS` 와 같다.
#: 판매가만 깎으면 정가(취소선)가 남아 할인폭이 요금제마다 벌어지고, 원가가 그대로면 마진이
#: 조용히 줄어든 채로 팔린다 — 그래서 서버는 셋에 같은 조정을 걸고 하나라도 음수면 막는다.
ADJUST_AMOUNT_FIELDS = (
    ("판매 단가", ("판매 단가(공급 통화)", "판매 단가")),
    ("정가", ("정가(취소선, 선택)", "정가(취소선)", "정가")),
    ("공급 원가", ("공급 원가(net, 선택)", "공급 원가(net)", "공급 원가")),
)

# 금액 칸의 서버 규칙 — 셋 다 `DecimalField` 라 **음수 금지 · 총 자릿수 · 소수 자릿수**가 걸린다.
# 정본은 ERP 폼이다: 시즌 가격 채우기의 `price`·`original_price`·`net_price`·`child_extra_<코드>`
# 가 `max_digits=12, decimal_places=2, min_value=0`(`forms.SeasonPriceFillForm`), 가격 셀의
# `판매가`·`정가` 는 모델 `ProductPrice` 를 따라 12/2(`clean_price`·`clean_original_price` 가
# 음수를 막는다), `공급 원가` 만 14/2 다(`PriceCellForm.net_amount`).
#: `{칸 이름: (총 자릿수, 소수 자릿수)}` — 이름은 지시서에 적히는 그대로다.
#: 같은 뜻의 칸이라도 화면이 다르면 상한이 다르다(가격 셀의 `공급 원가` 만 14자리다).
AMOUNT_FIELD_LIMITS = {
    "판매 단가(공급 통화)": (12, 2),
    "판매 단가": (12, 2),
    "정가(취소선, 선택)": (12, 2),
    "정가(취소선)": (12, 2),
    "정가": (12, 2),
    "판매가": (12, 2),
    "공급 원가(net, 선택)": (12, 2),
    "공급 원가(net)": (12, 2),
    "공급 원가": (14, 2),
}
#: `아동 추가 금액 — <노출명>` 도 같은 12/2 다 — 이름 뒤에 구간 노출명이 붙어 표에 없다.
CHILD_EXTRA_LIMITS = (12, 2)
#: 박수 층의 1박 단가 — 그대로 `ProductPrice.price` 로 깔리므로 판매가와 같은 12/2 다.
LOS_PRICE_LIMITS = (12, 2)
#: 금액으로 읽는 값의 꼴 — 천 단위 쉼표는 받는다(원고가 계약서 표기를 그대로 옮긴다).
AMOUNT_VALUE_RE = re.compile(r"^[+-]?[\d,]*\.?\d+$")

# 박수별 단가 — `박수:1박 단가` 를 쉼표로 잇는다(`3:100,5:90` = 3박부터 1박 100, 5박부터 90).
# 차액이 아니라 **단가**라 부호를 붙이지 않고, 1박 단가는 위 `판매 단가(공급 통화)` 칸이라
# 박수는 2 이상이다. 층 하나가 셀 수를 통째로 곱하므로 같은 박수를 두 번 적지 않는다.
LOS_PRICES_FIELDS = ("박수별 단가(선택)", "박수별 단가")
#: 한 전개가 만들 수 있는 층 수(1박 제외) · 박수 상한 — `season.MAX_LOS_TIERS`·`MAX_LOS_NIGHTS`.
#: 층 하나가 셀 수를 통째로 곱하고(룸 × 요금제 × 인원 조합 × 날짜), 30박을 넘는 계단은
#: 견적이 영영 집지 않는 셀만 날짜 수만큼 깐다.
MAX_LOS_TIERS = 6
MAX_LOS_NIGHTS = 30

# 가격 셀 손입력 — 러너는 `인원 조합` **칸이 아니라 `카드:` 줄**에서 좌표를 읽는다
# (`stay_boot.js`). 그래서 카드 줄과 칸이 서로 다른 행을 부르면 없는 행을 고치러 간다.
# 카드 줄 꼴: `` `<오퍼> · <룸>` × `<요금제>` 의 인원 조합 `A2` 행 `` ·
# `… 의 인원 무관 단일가 행` · `… 의 인원 조합 빈 행` · `… 행`(좌표 절 없음 = 무관) ·
# `… 의 `인원별 · 박수별 가격 추가``(새 행 표 — 좌표는 그 표의 셀렉트가 정한다).
CELL_STEP_TITLES = ("가격 셀 손으로 고치기", "가격 셀 만들기")
CELL_OCCUPANCY_FIELD = "인원 조합"
#: 가격 셀 모달의 박수 축(화면 사전 §18). 시즌 채우기의 `박수별 단가` 와 달리 **1을 받는다** —
#: 1이 「박수 무관」이고 견적이 언제나 집는 바닥 층이다(`CellEditForm.clean_los_nights`).
#: 상한은 같은 30박이다.
CELL_LOS_FIELD = "박수~"
MAX_CELL_LOS_NIGHTS = MAX_LOS_NIGHTS
#: 숫자 칸이라 값은 `3` **하나**가 정본이다(`CellEditForm.los_nights` 는 정수 칸이다).
CELL_LOS_VALUE_RE = re.compile(r"^-?\d+$")
#: 화면 배지 표기(`3박~`) — 원고가 위 표의 배지 글자를 그대로 옮겨 적는 일이 있다. 종전에는
#: 같은 숫자로 읽어 통과시켰는데, 그 원고를 러너가 실행하면 **박수 조건을 잃는다**: 부트가
#: 이 칸에서 숫자를 못 읽으면 `wantLos` 를 비우고 같은 인원 조합의 **첫 층**을 고른다
#: (`stay_boot.js`) — 3박 층을 만들려던 단계가 1박 행을 고치고 끝나고, 원문을 그대로 치므로
#: 서버 거부까지 이어진다(2026-09-09 Codex 리뷰 9). 그래서 읽어는 주되 통과시키지 않고
#: 숫자로 고치라고 말한다.
CELL_LOS_BADGE_RE = re.compile(r"^(-?\d+)\s*(?:박\s*~?|~)$")
#: 새 행을 만드는 표 — 카드에 좌표 절이 없는 것이 정본이라 카드↔칸 대조에서 뺀다.
CELL_NEW_ROW_CARDS = ("인원별 · 박수별 가격 추가", "인원별 가격 추가")
CELL_CARD_KEY_RE = re.compile(r"의\s*인원\s*조합\s*`(?P<key>[^`]+)`\s*행\s*$")
#: 좌표가 없다는 말 — 이 낱말들은 `인원 무관 단일가`(빈 키)로 읽는다.
BLANK_KEY_WORDS = {"인원무관단일가", "인원무관", "단일가", "무관", "빈행", "빈"}
LOS_ENTRY_RE = re.compile(r"^(?P<nights>\d+)\s*:\s*(?P<price>[\d,]+(?:\.\d+)?)$")

# 계약서가 아동을 말하면(나이대·정원 내 무료 투숙·성인 요금의 %·쉐어베드) 그것은 **인원**이다 —
# 방에서 자는 아이는 `연령 구간` 으로 넣어야 고객 화면 인원 선택기에 소아·유아가 선다.
# 부가옵션으로 만들면 "아이를 추가로 산다" 로 읽히고 인원 선택기에는 성인만 남는다.
# 실제 사례(2026-09-07): 정원 내 소아·유아 무료 투숙 계약이 연령 구간 0개로 깔렸다.
# 그 아이의 **1박 요금**은 2026-09-08 부로 자리가 하나다 — `시즌 가격 채우기` 의
# `아동 추가 금액 — <노출명>` 칸(§B-4). 부가옵션은 **따로 사는 것**(식사 업그레이드·픽업·
# 엑스트라베드)만 판다.
ADDON_STEP_TITLES = ("부가옵션 만들기", "부과금 추가")
CHILD_AUDIENCE_RE = re.compile(r"(소아|유아|아동|어린이)")
# 이름이 **대상만** 말하는 꼴 — `소아` · `소아 (만6~11세)`. 무엇을 파는지가 없다.
AUDIENCE_ONLY_NAME_RE = re.compile(r"^(소아|유아|아동|어린이|성인)\s*(\(.*\))?$")
# 아동이 방에서 잔다는 표시 — 이 말이 보이면 연령 구간이 있어야 한다.
CHILD_STAY_RE = re.compile(r"(무료\s*투숙|무료\s*숙박|쉐어\s*베드|쉐어베드|share\s*bed|엑스트라베드\s*무료)", re.I)
CHILD_POLICY_STEP_TITLES = ("부가옵션", "혜택")

# 부가옵션이 팔면 안 되는 것 — **아이가 방에서 자는 1박**이다(§D-1, 2026-09-08).
# 이름의 아동 대상어 + 숙박 성격 낱말로 잡는다.
CHILD_ADDON_AUDIENCE_RE = re.compile(r"(소아|아동|유아|초등학생|미취학|어린이|child|infant)", re.I)
# 잠자리 **자체**를 파는 말 — 조식이 묶여 있어도(`쉐어베드 소아 (조식 포함)`) 그 값은 아이의
# 1박 요금이라 `아동 추가 금액` 으로 간다.
CHILD_LODGING_RE = re.compile(
    r"(쉐어\s*베드|쉐어베드|share\s*bed|sharebed|베드\s*셰어|베드셰어|bed\s*share|"
    r"소파\s*베드|소파베드|sofa\s*bed|보트\s*베드|보트베드|"
    r"무료\s*투숙|동반\s*투숙|무료\s*숙박|추가\s*침대\s*없이)", re.I
)
# 잠자리로도, 물건 값의 **단위**로도 읽히는 약한 말 — `조식 소아 (만 6~11세) 1박 1인` 처럼
# 따로 사는 것의 단위면 부가옵션이 맞다. 그래서 이 말만 걸렸을 때는 아래 예외를 먼저 본다.
CHILD_STAY_UNIT_RE = re.compile(r"(1\s*박|숙박)", re.I)
# 따로 사는 것 — 식사 업그레이드·픽업·엑스트라베드는 이름에 아이가 들어가도 부가옵션이다.
ADDON_SEPARATE_GOODS_RE = re.compile(
    r"(조식|중식|석식|점심|저녁|식사|breakfast|meal|"
    r"하프\s*보드|하프보드|half\s*board|풀\s*보드|풀보드|full\s*board|디너|dinner|"
    r"픽업|pick\s*-?\s*up|셔틀|shuttle|엑스트라\s*베드|엑스트라베드|extra\s*bed)", re.I
)

# 갈라디너·컴펄서리 디너·행사 요금 — **특정 날짜에 인당으로 붙는 의무 요금**이다.
# 계약이 "반드시 낸다" 고 하는 돈은 고객이 뺄 수 있는 부가옵션이 아니라 **의무 부과금 하나**다:
# `부과 방식` 정액(성인 단가) · `부과 단위` 인당 · `부과 유형` 의무 · `적용 날짜 (선택)` 그 날짜 ·
# `연령별 단가 · <노출명>` 로 소아·유아 단가. 실제 사례(2026-09-07): 12/24·12/31 컴펄서리 디너가
# 부가옵션으로 깔려 고객이 빼면 호텔이 물리는 돈이 한 푼도 청구되지 않았다. 성인만 부과금으로 두고
# 소아를 부가옵션으로 나눈 것도 같은 구멍이다 — 소아분이 선택 항목이 되어 빠진다.
GALA_NAME_RE = re.compile(r"(갈라\s*디너|갈라디너|gala|컴펄서리|compulsory)", re.I)
# 계약서가 `선택`·`optional` 이라고 못 박은 디너만 부가옵션이다 — 그때는 이름 끝에 이 표시를 붙인다.
GALA_OPTIONAL_MARK = "(선택)"
ADDON_CREATE_TITLE = "부가옵션 만들기"
SURCHARGE_TITLE = "부과금 추가"
# `부과 단위` 가 이것이어야 사람 수만큼 곱해지고 `연령별 단가` 표가 화면에 선다.
PER_PERSON_UNIT = "인당"
# 성인·소아를 부과금 둘로 쪼갠 흔적 — 이름 끝의 `(성인)`.
ADULT_ONLY_SUFFIX_RE = re.compile(r"\(\s*성인\s*\)\s*$")

# 혜택 드로어(화면 사전 §24) — `제공 주기` 체크박스는 `수량` 에 값이 있어야만 화면에 그려진다.
# 실제 사례(2026-09-04): `수량` 을 비운 채 `제공 주기 | 체크` 만 남긴 원고를 러너가 실행하다
# "화면에 없는 칸" 으로 막혔다. 택1 그룹 안에 넣는 후보(`[이 그룹에 혜택 추가]`)도 같은 드로어다.
BENEFIT_CREATE_TITLE = "혜택 추가"
#: 택1 그룹 카드의 [이 그룹에 혜택 추가] 로 여는 **같은 드로어**의 갈래들 — 정본은 규칙서 표의
#: `그룹에 혜택 추가` 이고 나머지 둘은 러너가 받는 별칭이다(`STEP_KIND_ALIASES`). 셋 다 적어야
#: 하는 이유는 원고가 셋 중 아무 표기나 쓸 수 있기 때문이다 — 정본만 보면 별칭으로 적힌 원고가
#: 이 검사를 통째로 건너뛴다(실측: 정본 `그룹에 혜택 추가` 로 정규화되기 전 D·F 6단계).
BENEFIT_CANDIDATE_TITLE = ("그룹에 혜택 추가", "택1 그룹 후보 추가", "택1 후보 혜택 추가")
#: 혜택 드로어를 여는 단계 제목 전부 — `startswith` 에 그대로 넘긴다.
BENEFIT_STEP_TITLES = (BENEFIT_CREATE_TITLE,) + BENEFIT_CANDIDATE_TITLE
QUANTITY_FIELD = "수량"
PROVISION_FREQUENCY_FIELD = "제공 주기"

# 만들기 드로어에만 있는 칸 — `{칸 이름: 그 드로어의 저장 버튼}`.
# 요금제 정본은 만들 때와 고칠 때가 **다른 드로어**다(운영 화면 실측 — 만들기 드로어에만 그려지는 칸이 있다):
# `지금 모든 객실에 배포` 체크박스와 그 묶음 머리 `배포` 는 [정본 만들기] 쪽에만 그려지고,
# 기존 정본을 [편집] 로 열면 그 줄이 아예 없다 — 지시서가 그 줄을 쓰면 담당자가 없는 칸을 찾는다.
# 두 드로어는 저장 버튼으로 갈리므로(만들기 [만들기] · 편집 [저장]) 그 버튼으로 판정한다.
# 2026-10-28 화면 글자가 `지금 있는 룸 전부에 바로 붙이기` 로 바뀌었다 — 옛 원고의 글자도 같은 칸이다.
CREATE_ONLY_FIELDS = {"지금 모든 객실에 배포": "만들기", "지금 있는 룸 전부에 바로 붙이기": "만들기"}

# 그 칸을 쓰면 안 되는 **고치기 단계**의 제목. 버튼으로도 갈리지만(위 표), 제목이 이미
# "고치기" 라고 말하는 단계에서는 사람 말로 그대로 돌려주는 편이 고칠 자리를 바로 가리킨다.
CREATE_ONLY_EDIT_TITLES = ("요금제 고치기", "요금제 정본 고치기")

# 룸 사진 카드에는 **저장 버튼이 없다** — 파일 input 이 `hx-trigger="change"` 라 고르는 순간 올라간다
# (운영 화면 실측). 드로어 아래 [저장] 은 룸 폼의 저장이라 사진과 무관하고, 올리는
# 도중에 누르면 드로어가 먼저 닫힐 수 있다. 그래서 이 단계만 마지막 줄이 [사진 추가] 다.
ROOM_PHOTO_TITLE = "룸 사진 올리기"
ROOM_PHOTO_BUTTON = "사진 추가"

# 사진 단계의 제목이 `(N장)` 으로 장수를 약속하면 파일 줄도 그만큼 있어야 한다.
# 제목만 고치고 파일 줄을 안 늘린(또는 그 반대) 지시서가 실제로 나왔다 — 담당자는 제목을 세고
# 올리므로, 어긋나면 몇 장을 올려야 하는지 화면 밖에서 알 길이 없다.
PHOTO_STEP_TITLES = ("대표이미지", "상품상세 이미지", "룸 사진", "오퍼 이미지")
PHOTO_COUNT_RE = re.compile(r"\((\d+)장\)")

# 판매 구간은 **지시서를 만드는 날(오늘)부터**다. 계약(요금표)이 지난 날부터 유효해도 지난 날은
# 팔 수 없으므로, 오퍼 `투숙 시작` 과 `판매일 열기` 의 시작일은 max(계약 시작일, 오늘) 이다.
# 실제 사례(2026-09-07): 2026-01-05~2026-12-31 요금표를 그대로 옮겨 여덟 달 전 날짜를 열었다.
SALE_START_FIELDS = ((OFFER_CREATE_TITLE, "투숙 시작"), ("판매일 열기", "시작일"))
# 오퍼의 예약 창 — `비움` 으로 두면 예약 기간 제한이 없어져 지난 날짜·닫아야 할 날짜까지 열린다.
BOOKING_WINDOW_FIELDS = ("예약 시작", "예약 종료")
SEASON_CREATE_TITLE = "시즌 만들기"
SEASON_END_FIELD = "기간 종료"
# 원고가 맨 앞(첫 단계 앞)에 지닐 수 있는 작성일 — 있으면 이 날이 "오늘" 이다.
GUIDE_DATE_RE = re.compile(r"^\s*(?:작성일|rendered)\s*[:：]\s*(\d{4}-\d{1,2}-\d{1,2})\s*$")
#: 값이 비었다고 보는 표기
BLANK_VALUES = {"", "—", "-", "없음"}


def strip_select(value):
    """`선택: A, B` → `A, B`. 아니면 그대로."""
    return value[len("선택:"):].strip() if value.startswith("선택:") else value.strip()


def parse_steps(lines):
    """manual.md 를 단계 단위로 쪼갠다 — 번호·제목·첫 줄들·표·긴 값 블록·저장 줄."""
    steps = []
    cur = None
    label = None      # 방금 지나온 `<칸 이름>:` 라벨 줄
    fence = None      # 펜스 블록을 모으는 중이면 (칸 이름, 줄 목록)
    in_files = False  # `파일 선택 → 아래 파일` 바로 뒤의 목록 줄인가 (설치 도구의 원고 파서와 같은 문)
    for line in lines:
        if fence is not None:
            if FENCE_RE.match(line):
                name, buf = fence
                fence = None
                if cur is not None and name:
                    cur["fields"].setdefault(name, " / ".join(x.strip() for x in buf if x.strip()))
                    cur.setdefault("longtexts", {})[name] = "\n".join(buf)
                    cur.setdefault("longtext_labels", []).append(name)
            else:
                fence[1].append(line)
            continue
        if FENCE_RE.match(line):
            fence = (label, [])
            label = None
            continue
        m = STEP_TITLE_RE.match(line)
        if m:
            label = None
            cur = {"num": int(m.group(1)), "title": m.group(2).strip(),
                   "heads": {}, "rows": [], "fields": {}, "saves": [], "files": [],
                   "file_refs": []}
            steps.append(cur)
            in_files = False
            continue
        if cur is None:
            continue
        bullet = BULLET_RE.match(line)
        if line.strip().startswith("파일 선택"):
            in_files = True
        elif not bullet:
            in_files = False
        if bullet and (in_files or _is_photo_step(cur["title"])):
            # 모양이 어긋난 이름도 여기서는 다 모은다 — 경계 검사(`find_photo_path_gaps`)가 본다
            ref = PHOTO_SRC_TAIL_RE.sub("", bullet.group(1).replace("`", "")).strip()
            if ref:
                cur["file_refs"].append(ref)
        h = HEAD_RE.match(line)
        if h:
            cur["heads"].setdefault(h.group(1), []).append(h.group(2).strip())
            continue
        s = SAVE_RE.match(line)
        if s:
            cur["saves"].append(s.group(1).strip())
            continue
        r = ROW.match(line)
        if r:
            key, value = r.group(1).strip(), r.group(2).strip()
            if key in ("칸", "---"):
                continue
            cur["rows"].append((key, value))
            cur["fields"].setdefault(key, value)
            pf = PHOTO_FIELD_RE.match(value)
            if pf:
                cur["files"].append(pf.group("name"))
            fv = FILE_VALUE_RE.match(value)
            ref = fv.group(1).replace("`", "").strip() if fv else ""
            if ref:
                cur["file_refs"].append(ref)
            continue
        pl = PHOTO_LINE_RE.match(line)
        if pl:
            cur["files"].append(pl.group("name"))
            continue
        lb = LABEL_RE.match(line)
        label = lb.group(1).strip() if lb else (label if not line.strip() else None)
    return steps


def head(step, name):
    """단계의 `<name>:` 첫 줄 하나(없으면 None)."""
    values = step["heads"].get(name)
    return values[0] if values else None


def card_name(step):
    """`카드:` 줄에서 백틱 안 이름(첫 번째)만."""
    line = head(step, "카드")
    if not line:
        return None
    m = BACKTICK_RE.search(line)
    return m.group(1).strip() if m else line.strip()


def step_subject(title):
    """`시즌 만들기 (1번째, Regular)` → `Regular`. 괄호가 없으면 None."""
    m = re.match(r"^.*?\((.*)\)\s*$", title)
    if not m:
        return None
    inner = m.group(1)
    return inner.split(",", 1)[1].strip() if "," in inner else inner.strip()


def _date(token):
    y, mo, d = (int(x) for x in token.replace("/", "-").split("-"))
    try:
        return datetime.date(y, mo, d)
    except ValueError:
        return None


def _span(start, end):
    """두 날짜 사이의 날짜 집합. 뒤집혔거나 너무 길면 None(모름)."""
    if not start or not end or end < start or (end - start).days + 1 > MAX_SEASON_DAYS:
        return None
    return {start + datetime.timedelta(days=i) for i in range((end - start).days + 1)}


def season_dates(step):
    """시즌 만들기 단계의 표에서 날짜 집합을 읽는다. 읽을 수 없으면 None.

    `추가 날짜:` 블록(2026-10-28)의 날은 월·요일 조건과 상관없이 더한다 — ERP 날짜 선택 칸의 규칙이다.
    """
    base = _season_base_dates(step)
    if base is None:
        return None
    extras = {d for d in (_date(m.group(0)) for m in DATE_TOKEN_RE.finditer(step["fields"].get(SEASON_EXTRA_FIELD, ""))) if d}
    return base | extras


def _season_base_dates(step):
    fields = step["fields"]
    kind = strip_select(fields.get("날짜 규칙 유형", ""))
    if kind == "기간 범위":
        return _span(_date_field(fields, "기간 시작"), _date_field(fields, "기간 종료"))
    if kind == "월 목록":
        whole = _span(_date_field(fields, "기간 시작"), _date_field(fields, "기간 종료"))
        months = {int(m) for m in MONTH_RE.findall(strip_select(fields.get("적용 월", "")))}
        if whole is None or not months:
            return None
        return {d for d in whole if d.month in months}
    if kind == "비연속 날짜 나열":
        return _listed_dates(fields.get("날짜 나열", ""))
    if kind == "요일 규칙":
        return _weekday_dates(fields)
    return None  # 유형을 못 읽었으면 대조에서 뺀다


def _weekday_dates(fields):
    """요일 규칙 시즌 → 기간 안에서 그 요일에 해당하는 날짜 집합(못 읽으면 None).

    기간은 `기간 시작`·`기간 종료` 두 칸에서 읽고, 한 칸에 `2026-06-01 ~ 2026-08-31 중 토`
    처럼 몰아 적은 표기도 받는다.
    """
    weekday_value = strip_select(fields.get("적용 요일", ""))
    days = _weekday_set(weekday_value)
    if not days:
        return None
    whole = _span(_date_field(fields, "기간 시작"), _date_field(fields, "기간 종료"))
    if whole is None:
        m = DATE_SPAN_RE.search(weekday_value)
        whole = _span(_date(m.group(1)), _date(m.group(2))) if m else None
    if whole is None:
        return None
    picked = {d for d in whole if d.weekday() in days}
    return picked or None


def _weekday_set(value):
    """`일, 월, 화` 또는 `2026-06-01 ~ 2026-08-31 중 토` → {0, 6, ...}. 못 읽으면 빈 집합."""
    text = value.split("중", 1)[1] if "중" in value else value
    text = DATE_SPAN_RE.sub(" ", text)
    return {WEEKDAYS[m.group(0)[0]] for m in WEEKDAY_TOKEN_RE.finditer(text)}


def _date_field(fields, name):
    value = (fields.get(name) or "").strip()
    m = DATE_TOKEN_RE.search(value)
    return _date(m.group(0)) if m else None


def _listed_dates(value):
    """`2026-07-01 ~ 2026-07-10 / 2026-12-24` 같은 나열 → 날짜 집합(못 읽으면 None)."""
    rest = value
    days = set()
    for m in DATE_SPAN_RE.finditer(value):
        part = _span(_date(m.group(1)), _date(m.group(2)))
        if part is None:
            return None
        days |= part
        rest = rest.replace(m.group(0), " ")
    for m in DATE_TOKEN_RE.finditer(rest):
        one = _date(m.group(0))
        if one is None:
            return None
        days.add(one)
    return days or None


def season_index(steps):
    """`시즌 만들기` 단계들 → {(오퍼 카드, 시즌명): 날짜 집합 or None}."""
    seasons = {}
    for step in steps:
        if not step["title"].startswith("시즌 만들기"):
            continue
        name = step_subject(step["title"]) or step["fields"].get("시즌명")
        if not name:
            continue
        seasons[(card_name(step) or "", name)] = season_dates(step)
    return seasons


def target_rooms(step):
    """`대상 룸` 값 → 룸 이름 집합(못 읽으면 빈 집합 = 모든 룸과 겹치는 것으로 본다)."""
    value = strip_select(step["fields"].get("대상 룸", ""))
    return {part.strip() for part in value.split(",") if part.strip()}


def fill_season(step, seasons):
    """가격 채우기 단계 → (오퍼, 시즌명). 이름이 겹치거나 없으면 None."""
    card = card_name(step)
    if not card:
        return None
    matches = [key for key in seasons if key[1] == card]
    return matches[0] if len(matches) == 1 else None


def find_season_overlaps(steps):
    """같은 오퍼의 시즌끼리 날짜가 하루라도 겹치면 오류.

    판매 시작 배너에 🟡 를 남기지 않는 것이 합격선이라, 겹침(포함도 겹침이다)은 사유로
    넘기는 것이 아니라 시즌 날짜 자체를 갈라 없앤다. 날짜를 못 읽는 시즌(유형이 없거나
    값이 비었거나)은 대조에서 뺀다.
    """
    problems = []
    seen = []  # 앞 단계에서 만든 (오퍼 카드, 시즌명, 날짜 집합)
    for step in steps:
        if not step["title"].startswith("시즌 만들기"):
            continue
        name = step_subject(step["title"]) or step["fields"].get("시즌명")
        if not name:
            continue
        name = name.strip()
        offer = card_name(step) or ""
        mine = season_dates(step)
        if not mine:
            seen.append((offer, name, None))
            continue
        for prev_offer, prev_name, prev_dates in seen:
            if prev_offer != offer or prev_name == name or not prev_dates:
                continue
            hit = mine & prev_dates
            if not hit:
                continue
            how = "통째로 들어 있다" if mine <= prev_dates or prev_dates <= mine else f"{len(hit)}일 겹친다"
            problems.append(
                f"{step['num']}단계: 시즌 `{name}` 날짜가 같은 오퍼의 시즌 `{prev_name}` 와 {how} — "
                "같은 오퍼의 시즌은 하루도 겹칠 수 없다(넓은 시즌 날짜에서 빼거나 요일로 가른다)"
            )
        seen.append((offer, name, mine))
    return problems


def find_needless_overwrite(steps):
    """`시즌 가격 채우기` 의 `이미 값이 있는 날도 덮기` 체크는 이제 쓸 일이 없다(경고).

    시즌이 겹치지 않으면 덮을 값이 없다 — 체크가 남아 있으면 시즌을 아직 안 가른 흔적이다.
    """
    return [
        f"{step['num']}단계: `{OVERWRITE_FIELD}` 가 체크다 — 시즌이 겹치지 않으면 덮기가 필요 없다"
        for step in steps
        if step["title"].startswith("시즌 가격 채우기") and step["fields"].get(OVERWRITE_FIELD) == "체크"
    ]


def guide_date(lines, today=None):
    """지시서를 만드는 날 — 원고 맨 앞의 `작성일: YYYY-MM-DD` 가 있으면 그 날, 없으면 검사하는 날."""
    for line in lines:
        if line.startswith("## "):
            break
        m = GUIDE_DATE_RE.match(line)
        if m:
            day = _date(m.group(1))
            if day:
                return day
    return today or datetime.date.today()


def find_past_sale_starts(steps, today):
    """오퍼 `투숙 시작` 과 `판매일 열기` 시작일이 오늘보다 앞이면 오류.

    계약(요금표)이 지난 날부터 유효해도 **지난 날은 팔 수 없다** — 시작일은
    max(계약 시작일, 오늘) 이고, 종료일만 계약이 값을 주는 마지막 날이다.
    """
    problems = []
    for step in steps:
        for title, field in SALE_START_FIELDS:
            if not step["title"].startswith(title):
                continue
            start = _date_field(step["fields"], field)
            if start and start < today:
                problems.append(
                    f"{step['num']}단계: {field} {start.isoformat()} 이 "
                    f"오늘({today.isoformat()})보다 앞이다 — 판매 구간은 오늘부터"
                )
    return problems


def find_blank_booking_window(steps):
    """오퍼의 `예약 시작`·`예약 종료` 를 `비움` 으로 두면 경고.

    비우면 예약 기간 제한이 없어진다(화면 안내 그대로) — 예약 시작은 오늘 00:00,
    예약 종료는 계약서의 예약 마감(없으면 판매 종료일 23:59)을 적는다.
    """
    problems = []
    for step in steps:
        if not step["title"].startswith(OFFER_CREATE_TITLE):
            continue
        for field in BOOKING_WINDOW_FIELDS:
            raw = step["fields"].get(field)
            if raw is None:
                continue  # 줄 자체가 없는 것은 사전 검사가 본다
            value = strip_select(raw).strip()
            if value.startswith("비움") or value in BLANK_VALUES:
                problems.append(
                    f"{step['num']}단계: `{field}` 가 비었다 — 예약 시작은 오늘 00:00, "
                    "예약 종료는 계약서의 예약 마감(없으면 판매 종료일 23:59)"
                )
    return problems


def find_promotion_window_gaps(steps):
    """프로모션 `진행기간 제한` 을 켰으면 두 날짜가 **둘 다** 있어야 한다(오류).

    이 세 칸은 고객이 **예약하는 날** 축이고(`적용 숙박일` 은 묵는 날) 규칙이 그 옆 칸과
    다르다 — `적용 숙박일` 은 한쪽만 채워도 저장되지만 진행기간은 제한을 켠 순간 시작·종료가
    둘 다 필수다(ERP 거부 문구 「진행기간 제한을 켜면 시작일이 필요합니다」·「… 종료일이
    필요합니다」). 종료가 시작보다 빠르면 「종료일이 시작일보다 빠릅니다」 로 막힌다.

    한 칸만 적힌 지시서는 담당자가 드로어를 다 채우고 [저장] 을 누른 뒤에야 막힌다 — 그때는
    지시서에 없는 날짜를 스스로 지어내거나 되돌아와야 한다. 그래서 원고에서 잡는다.

    `진행기간 제한` 줄이 아예 없는 단계는 건너뛴다 — 칸을 빠뜨린 것은 사전 검사가 본다.
    """
    problems = []
    for step in steps:
        if not step["title"].startswith(PROMO_CREATE_TITLE):
            continue
        fields = step["fields"]
        if PROMO_WINDOW_FLAG not in fields:
            continue
        if not strip_select(fields.get(PROMO_WINDOW_FLAG) or "").strip().startswith("체크"):
            continue
        for field, why in ((PROMO_WINDOW_START, "시작일이 필요합니다"),
                           (PROMO_WINDOW_END, "종료일이 필요합니다")):
            raw = fields.get(field)
            if raw is None or _blank(raw):
                problems.append(
                    f"{step['num']}단계: `{PROMO_WINDOW_FLAG}` 가 체크인데 `{field}` 가 "
                    f"{'없다' if raw is None else '비었다'} — 화면이 "
                    f"「진행기간 제한을 켜면 {why}」 로 저장을 막는다"
                    "(예약하는 날 기준이다 · 상시 진행이면 제한을 `해제` 로 두고 두 날짜를 비운다)"
                )
        start = _date_field(fields, PROMO_WINDOW_START)
        end = _date_field(fields, PROMO_WINDOW_END)
        if start and end and end < start:
            problems.append(
                f"{step['num']}단계: `{PROMO_WINDOW_END}` {end.isoformat()} 가 "
                f"`{PROMO_WINDOW_START}` {start.isoformat()} 보다 빠르다 — "
                "화면이 「종료일이 시작일보다 빠릅니다」 로 저장을 막는다"
            )
    return problems


def _strict_range(raw, where):
    """한 줄 → (시작, 끝). ERP 날짜 선택 칸(`stay/date_selection.parse_ranges`)이 받는 모양만 받는다."""
    parts = [p.strip() for p in raw.split("~")]
    bad = f"{where} 날짜 형식을 확인해주세요 — YYYY-MM-DD 또는 YYYY-MM-DD ~ YYYY-MM-DD"
    if len(parts) > 2 or not all(STRICT_DAY_RE.match(p) for p in parts):
        raise ValueError(bad)
    start, end = _date(parts[0]), _date(parts[-1])
    if start is None or end is None:
        raise ValueError(bad)
    if end < start:
        raise ValueError(f"{where} 종료 날짜가 시작 날짜보다 빠릅니다")
    return start, end


def _block_lines(value):
    """블록 본문 → 줄. 이 검사기는 블록의 줄을 ` / ` 로 이어 담는다(`parse_steps`). 콤마로 이어 적은 줄도 나눈다."""
    out = []
    for raw in re.split(r"\n|\s/\s", value or ""):
        out += [p.strip() for p in raw.split(",") if p.strip()]
    return out


def season_date_problem(step):
    """시즌 단계의 날짜 줄이 ERP 날짜 선택 칸(`date_selection_0` 기간 · `_1` 추가 날짜)으로 옮겨지는가 — 이유 한 줄, 아니면 None.

    설치 도구·러너가 같은 규칙으로 옮긴다(`stay_installer/season_dates.py` · `stay_helper.js` `seasonDateValues`).
    날짜 줄이 하나도 없는 단계(고치기에서 우선순위만 바꾸기)는 보지 않는다.
    """
    fields = step["fields"]
    listed = _block_lines(fields.get(SEASON_LIST_FIELD, ""))
    extras_raw = _block_lines(fields.get(SEASON_EXTRA_FIELD, ""))
    start = (fields.get("기간 시작") or "").strip()
    end = (fields.get("기간 종료") or "").strip()
    start, end = ("" if start in BLANK_VALUES or start == "비움" else start), ("" if end in BLANK_VALUES or end == "비움" else end)
    if not (listed or extras_raw or start or end):
        return None
    kind = strip_select(fields.get("날짜 규칙 유형", ""))
    if kind and kind not in SEASON_RULE_TYPES:
        return f"`날짜 규칙 유형` 값 `{kind}` 을 모른다 — {' / '.join(SEASON_RULE_TYPES)} 중 하나다"
    if not kind:
        if listed and (start or end):
            return "`날짜 규칙 유형` 줄이 없는데 `날짜 나열` 과 `기간 시작`·`기간 종료` 이 함께 있다 — 유형을 적는다"
        kind = "비연속 날짜 나열" if listed else "기간 범위"
    try:
        if kind == "비연속 날짜 나열":
            if not listed:
                return "`날짜 규칙 유형` 이 비연속 날짜 나열인데 `날짜 나열:` 블록이 비었다"
            ranges = [_strict_range(raw, f"날짜 나열 {n}번째 줄의") for n, raw in enumerate(listed, 1)]
        else:
            if listed:
                return "`날짜 나열:` 블록은 `날짜 규칙 유형` 이 비연속 날짜 나열일 때만 쓴다"
            if not (start and end):
                return "`기간 시작`·`기간 종료` 두 줄이 모두 있어야 한다"
            ranges = [_strict_range(f"{start} ~ {end}", "`기간 시작`·`기간 종료` 의")]
        extras = set()
        for n, raw in enumerate(extras_raw, 1):
            a, b = _strict_range(raw, f"추가 날짜 {n}번째 줄의")
            if a != b:
                return f"추가 날짜 {n}번째 줄: 추가 날짜에는 하루씩 적는다(기간은 `기간 시작`·`기간 종료` 또는 `날짜 나열`)"
            extras.add(a)
    except ValueError as error:
        return str(error)
    # 월·요일 조건은 그 유형일 때만 기간에 걸린다(ERP `expand_dates`). 추가 날짜는 조건을 받지 않는다.
    months = {int(m) for m in MONTH_RE.findall(strip_select(fields.get("적용 월", "")))} if kind == "월 목록" else set()
    weekdays = _weekday_set(strip_select(fields.get("적용 요일", ""))) if kind == "요일 규칙" else set()
    days = set()
    for a, b in ranges:
        if (b - a).days + 1 > ERP_MAX_SEASON_DAYS * 4:
            return f"기간이 너무 길다 — 한 시즌은 최대 {ERP_MAX_SEASON_DAYS}일이다"
        for i in range((b - a).days + 1):
            d = a + datetime.timedelta(days=i)
            if (not months or d.month in months) and (not weekdays or d.weekday() in weekdays):
                days.add(d)
    days |= extras
    if not days:
        return "전개된 날짜가 0일이다 — 기간·월·요일 조건이 고르는 날이 없다"
    if len(days) > ERP_MAX_SEASON_DAYS:
        return f"전개 날짜가 {len(days)}일이다 — 한 시즌은 최대 {ERP_MAX_SEASON_DAYS}일이고 ERP 가 저장을 거절한다(기간을 나눈다)"
    return None


def find_season_date_problems(steps):
    """시즌 날짜 줄이 ERP 날짜 선택 칸으로 옮겨지지 않으면 오류 — 도구가 그 단계에서 멈추거나 ERP 가 저장을 거부한다."""
    problems = []
    for step in steps:
        if not (step["title"].startswith("시즌 만들기") or step["title"].startswith("시즌 고치기")):
            continue
        why = season_date_problem(step)
        if why:
            name = step_subject(step["title"]) or step["fields"].get("시즌명") or ""
            problems.append(f"{step['num']}단계: 시즌 `{name}` 날짜 — {why}")
    return problems


def find_field_keys(steps, dictionary_path, labels):
    """단계마다 표 줄의 칸 이름 → 화면 칸 key(`data-stay-field`) — 그 단계의 화면 안에서 푼다(`screen_keys.py`).

    돌려주는 것: `keys` {단계 번호: {칸 이름: key}} · `renamed` 옛 글자로 적은 줄(경고 — 옛 글자도 받는다) ·
    `off_screen` 사전에는 있지만 **그 단계 화면의 칸이 아닌** 줄(경고) · `error`.
    갈래 표(`references/step-kinds.json`)는 사전 옆에 있으면 그것을, 없으면 이 스킬의 것을 쓴다.
    """
    out = {"keys": {}, "renamed": [], "off_screen": [], "error": None}
    try:
        import screen_keys
        kinds_path = os.path.join(os.path.dirname(os.path.abspath(dictionary_path)), "step-kinds.json")
        if not os.path.exists(kinds_path):
            kinds_path = str(screen_keys.STEP_KINDS_PATH)
        keys = screen_keys.ScreenKeys.load(dictionary_path, kinds_path)
    except (ImportError, OSError, ValueError) as error:
        out["error"] = str(error)
        return out
    for step in steps:
        kind = step_kind(step["title"])
        if not keys.screen_ids(kind) or kind in CALENDAR_STEP_KINDS:
            continue  # 가격 캘린더 일괄 단계의 줄은 화면 칸 이름이 아니다(`find_calendar_price_gaps` 머리 주석)
        resolved = {}
        for name, _value in step["rows"]:
            hit = keys.resolve(kind, name)
            if hit is None:
                n = norm_field(name)
                known = (n in labels or strip_repeat_prefix(n) in labels or strip_row_suffix(n) in labels
                         or bool(BACKTICK_KEY_RE.match(n)))
                if known and n not in DICT_EXEMPT and n != CAMPAIGN_FIELD:
                    out["off_screen"].append(f"{step['num']}단계 `{name}` ({kind} 화면: {', '.join(keys.screen_ids(kind))})")
                continue
            resolved[name] = hit.key
            if hit.renamed:
                out["renamed"].append(f"{step['num']}단계 `{name}` → `{hit.label}`")
        if resolved:
            out["keys"][step["num"]] = resolved
    return out


def find_status_outside_season(steps):
    """`셀 상태 바꾸기` 의 `시작 날짜 ~ 종료 날짜` 가 그 시즌의 날짜 안이어야 한다 — 밖의 날이 하루라도 끼면 오류.

    ERP 의 종전 드로어(`status_fill_dates`)와 설치 도구의 판매 마감이 같은 규칙으로 막는다. 화면 러너는 그 시즌의 날만
    골라 닫지만 원고는 처음부터 시즌 안으로 적는다(2026-10-28). 시즌 날짜를 못 읽으면 날짜 대조는 하지 않는다.

    카드는 `<시즌>` 또는 `<오퍼> · <시즌>` 이다. 같은 이름의 시즌이 오퍼 둘 이상에 있는데 카드가 오퍼를 밝히지 않으면
    **오류**다 — 도구가 어느 오퍼의 날을 닫을지 모른다.
    """
    seasons = season_index(steps)
    problems = []
    for step in steps:
        if not step["title"].startswith("셀 상태 바꾸기"):
            continue
        card = (card_name(step) or "").strip()
        offer, name = (card.rsplit(" · ", 1) if " · " in card else ("", card or (step_subject(step["title"]) or "")))
        offer, name = offer.strip(), name.strip()
        found = [(o, v) for (o, season), v in seasons.items() if season == name and (not offer or o == offer)]
        if not offer and len({o for o, _v in found}) > 1:
            problems.append(f"{step['num']}단계: 시즌 `{name}` 이 오퍼 여럿({', '.join(sorted({o for o, _v in found}))})에 있다 — "
                            f"`카드: <오퍼> · {name}` 으로 오퍼를 밝힌다")
            continue
        days = [v for _o, v in found]
        if len(days) != 1 or not days[0]:
            continue
        start, end = _date_field(step["fields"], "시작 날짜"), _date_field(step["fields"], "종료 날짜")
        span = _span(start, end) if start and end else None
        if not span:
            continue
        outside = sorted(span - days[0])
        if outside:
            shown = ", ".join(d.isoformat() for d in outside[:4]) + (" …" if len(outside) > 4 else "")
            problems.append(f"{step['num']}단계: 셀 상태 날짜 중 시즌 `{name}` 의 날이 아닌 날 {len(outside)}일 ({shown}) — 시즌 안의 날짜로 좁힌다")
    return problems


def find_plain_plan_values(steps):
    """`셀 상태 바꾸기` 의 `요금제(선택)` 을 `선택:` 없이 맨 글자로 적은 줄(경고).

    도구는 맨 글자도 요금제 이름으로 읽는다(`조식 포함` = 그 요금제만, 러너·설치 도구 같다). 그래도 사전 종류가 `다중 체크`
    라 정본은 `선택: 조식 포함` 이고, `해제`·`비움` 이 모든 요금제다.
    """
    out = []
    for step in steps:
        if not step["title"].startswith("셀 상태 바꾸기"):
            continue
        raw = (step["fields"].get("요금제(선택)") or "").strip()
        if raw and not raw.startswith("선택:") and raw not in ("비움", "해제") and raw not in BLANK_VALUES:
            out.append(f"{step['num']}단계 `요금제(선택) | {raw}` — `선택: {raw}` 로 적는다(도구는 그 이름의 요금제만 닫는다)")
    return out


def find_past_seasons(steps, today):
    """`시즌 만들기` 의 기간 종료가 오늘보다 앞이면 오류 — 판매 구간 밖 시즌은 만들지 않는다."""
    problems = []
    for step in steps:
        if not step["title"].startswith(SEASON_CREATE_TITLE):
            continue
        end = _date_field(step["fields"], SEASON_END_FIELD)
        if end is None:
            days = season_dates(step)
            end = max(days) if days else None
        if end and end < today:
            name = step_subject(step["title"]) or step["fields"].get("시즌명") or ""
            problems.append(
                f"{step['num']}단계: 시즌 `{name}` 의 {SEASON_END_FIELD} {end.isoformat()} 가 "
                f"오늘({today.isoformat()})보다 앞이다 — 판매 구간 밖 시즌은 만들지 않는다"
            )
    return problems


def find_missing_cancel_policy(steps):
    """오퍼마다 `기본 취소 정책` 이 있어야 한다 — 빠지면 배너가 🔴 로 막는다(2026-09-04)."""
    problems = []
    for step in steps:
        title = step["title"]
        if not title.startswith(OFFER_CREATE_TITLE):
            continue
        raw = step["fields"].get(CANCEL_POLICY_FIELD)
        if raw is None:
            problems.append(
                f"{step['num']}단계: `{CANCEL_POLICY_FIELD}` 줄이 없다 — 오퍼마다 취소 정책을 고른다"
            )
            continue
        value = strip_select(raw).strip()
        if value in CANCEL_POLICY_EMPTY:
            problems.append(
                f"{step['num']}단계: `{CANCEL_POLICY_FIELD}` 가 `{value or '빈 값'}` 이다 — "
                "판매 시작 배너가 🔴 로 막는다(계약서에 없으면 사용자가 정한 공용 정책을 고른다)"
            )
    return problems


def find_legacy_offer_edit_steps(steps):
    """`오퍼 고치기` 단계는 쓰지 않는다 — 고칠 `기본 오퍼` 가 더 이상 생기지 않는다."""
    return [
        f"{step['num']}단계: `{OFFER_EDIT_TITLE}` 단계는 쓰지 않는다 — "
        f"호텔은 오퍼 0건으로 만들어진다, `{OFFER_CREATE_TITLE}` 로 [오퍼 추가] 한다"
        for step in steps
        if step["title"].startswith(OFFER_EDIT_TITLE)
    ]


def find_rooms_before_offer(steps):
    """`룸 만들기`·`판매 연결` 이 첫 `오퍼 만들기` 보다 앞에 오면 오류.

    오퍼가 하나도 없으면 판매 연결 카드의 [객실 추가] 버튼이 그려지지 않고, 드로어를 열어도
    폼 대신 "오퍼를 먼저 만드세요" 만 뜬다 — 지시서가 그 순서로 가면 담당자가 막힌다.
    """
    first_offer = next(
        (step["num"] for step in steps if step["title"].startswith(OFFER_CREATE_TITLE)), None
    )
    early = [
        step
        for step in steps
        if step["title"].startswith(AFTER_OFFER_TITLES)
        and (first_offer is None or step["num"] < first_offer)
    ]
    return [
        f"{step['num']}단계: `{step['title']}` 가 `{OFFER_CREATE_TITLE}` 보다 앞이다 — "
        "오퍼가 없으면 객실 추가가 막힌다(오퍼를 먼저 만든다)"
        for step in early
    ]


def find_hangul_room_names(steps):
    """`룸 만들기` 의 `룸 이름` 에 한글이 있으면 경고 — 룸 이름은 계약서 원어 그대로다.

    ERP 객실 목록과 계약서 요금표는 이름으로 맞춘다. 한글로 옮겨 적으면 요금표의 어느 줄이
    어느 룸인지 대조가 끊긴다. 고객이 보는 한글 이름은 판매 연결 일괄 드로어의
    `오퍼별 표시명` 이 따로 가진다. 계약서 자체가 한글이면 그 원어가 한글이니 그대로 두고
    `changes.md` 에 적는다 — 그래서 오류가 아니라 경고다.
    """
    problems = []
    for step in steps:
        if not step["title"].startswith(ROOM_CREATE_TITLE):
            continue
        name = (step["fields"].get(ROOM_NAME_FIELD) or "").strip()
        if name and HANGUL_RE.search(name):
            problems.append(
                f"{step['num']}단계: 룸 이름 {name} 에 한글이 있다 — "
                "룸 이름은 계약서 원어, 한글은 오퍼별 표시명에"
            )
    return problems


ROOM_BED_TYPE_RE = re.compile(r"^침대 구성 (\d+) · 침대 종류$")
ROOM_BED_DESCRIPTION_RE = re.compile(r"^침대 구성 (\d+) · 직접입력 내용$")
ROOM_BED_BLANK_VALUES = BLANK_VALUES | {"비움"}


def find_room_bed_description_gaps(steps):
    """`직접입력` 침대 행에는 고객에게 보여 줄 설명을 요구한다.

    침대 직접입력은 종류 `직접입력`을 고른 행에서만 보이는 필수 칸이다. 다른 종류에 설명을
    붙이면 실제 화면에서는 그 칸이 접혀 있어 러너가 채울 수 없다.
    """
    problems = []
    for step in steps:
        if not step["title"].startswith(ROOM_CREATE_TITLE):
            continue
        bed_types = {}
        descriptions = {}
        for name, value in step["rows"]:
            match = ROOM_BED_TYPE_RE.match(name)
            if match:
                bed_types[int(match.group(1))] = strip_select(value).strip()
                continue
            match = ROOM_BED_DESCRIPTION_RE.match(name)
            if match:
                descriptions[int(match.group(1))] = value.strip()
        for row, bed_type in bed_types.items():
            description = descriptions.get(row, "").strip()
            if bed_type == "직접입력" and description in ROOM_BED_BLANK_VALUES:
                problems.append(
                    f"{step['num']}단계: `침대 구성 {row} · 직접입력 내용` 이 비었다 — "
                    "침대 종류가 `직접입력`이면 설명을 입력한다"
                )
            elif bed_type != "직접입력" and description not in ROOM_BED_BLANK_VALUES:
                problems.append(
                    f"{step['num']}단계: `침대 구성 {row} · 직접입력 내용` 에 값이 있다 — "
                    "이 칸은 침대 종류 `직접입력`을 골랐을 때만 보인다"
                )
        for row, description in descriptions.items():
            if row not in bed_types and description.strip() not in ROOM_BED_BLANK_VALUES:
                problems.append(
                    f"{step['num']}단계: `침대 구성 {row} · 직접입력 내용` 에 값이 있다 — "
                    "해당 침대 행의 종류를 먼저 고른다"
                )
    return problems


#: 나이 칸의 이름은 2026-09-08 에 `최소 연령` → `최소 연령 (만 나이)` 로 바뀌었다
#: (`OfferAgeBandForm.__init__` — 세는 나이로 받아 적으면 한 밴드 위로 저장되고 그 한 칸이
#: 소아가와 성인가를 가른다). **두 표기를 다 읽는다** — 옛 원고를 이사시키지 않으면서 새 원고를
#: 받으려면 여기가 유일한 문이다. 이름 하나만 보던 동안에는 새 라벨을 쓴 원고에서 나이 겹침
#: 검사가 **조용히 건너뛰었다**(검출 0건). 화면이 거부하는 원고가 검사를 통과하는 것이라,
#: 담당자는 그 단계에 가서야 막힌다.
AGE_MIN_LABELS = ("최소 연령 (만 나이)", "최소 연령", "최소연령")
AGE_MAX_LABELS = ("최대 연령 (만 나이)", "최대 연령", "최대연령")


def _age_value(step, names):
    """`최소 연령 (만 나이)` · `최대 연령 (만 나이)` 칸의 숫자. 비었거나 숫자가 아니면 None."""
    for name in names:
        raw = (step["fields"].get(name) or "").strip()
        if not raw:
            continue
        try:
            return decimal.Decimal(raw.replace(",", ""))
        except (decimal.InvalidOperation, ValueError):
            return None
    return None


def find_age_band_overlaps(steps):
    """같은 오퍼(카드)의 연령 구간이 한 살이라도 겹치면 오류 — **양끝 포함**이다.

    화면이 거부하는 조합이라(`age_band.ranges_overlap`) 지시서에 남으면 담당자가 그 단계에서
    막힌다. 흔한 실수가 "만 12세 미만" 을 `0~11.99` 로 적으면서 그 아래 유아 구간(`0~5.99`)을
    함께 두는 것이다 — 아래 구간 위에서 시작해야 한다(`6~11.99`).
    """
    problems = []
    by_card = {}
    for step in steps:
        if not step["title"].startswith(AGE_BAND_TITLE):
            continue
        low, high = _age_value(step, AGE_MIN_LABELS), _age_value(step, AGE_MAX_LABELS)
        if low is None or high is None:
            continue
        by_card.setdefault(card_name(step) or "", []).append((step, low, high))
    for rows in by_card.values():
        for index, (step, low, high) in enumerate(rows):
            for other, other_low, other_high in rows[:index]:
                if low <= other_high and other_low <= high:
                    problems.append(
                        f"{step['num']}단계: 연령 구간이 {other['num']}단계와 겹친다 — "
                        f"만 {low}~{high}세 와 만 {other_low}~{other_high}세 "
                        "(양끝이 포함이라 경계가 맞닿기만 해도 겹친다 — 아래 구간 위에서 시작한다)"
                    )
                    break
    return problems


def find_age_band_order(steps):
    """`연령 구간 만들기` 는 첫 `오퍼 만들기` 뒤 · `연령별 단가` 와 `시즌 가격 채우기` 보다 앞이다.

    구간은 오퍼의 자식이라(오퍼 카드에서 [연령 구간 추가]) 오퍼가 없으면 만들 자리가 없고,
    부과금 드로어의 `연령별 단가` 표는 **이미 만들어 둔 구간만** 칸으로 보여 준다 — 순서가
    뒤집히면 담당자가 그 칸을 찾지 못한다.

    2026-09-08 부로 `시즌 가격 채우기` 보다도 앞이다 — 유료 구간이 하나도 없으면 그 드로어에
    `아동 추가 금액 — <노출명>` 칸이 아예 서지 않아, 아이 1박 요금을 적을 자리가 사라진다(§D-2).
    """
    problems = []
    first_offer = next(
        (step["num"] for step in steps if step["title"].startswith(OFFER_CREATE_TITLE)), None
    )
    band_steps = [step for step in steps if step["title"].startswith(AGE_BAND_TITLE)]
    for step in band_steps:
        if first_offer is None or step["num"] < first_offer:
            problems.append(
                f"{step['num']}단계: `{step['title']}` 가 `{OFFER_CREATE_TITLE}` 보다 앞이다 — "
                "연령 구간은 오퍼 카드에서 만든다(오퍼를 먼저 만든다)"
            )
    first_band = band_steps[0]["num"] if band_steps else None
    for step in steps:
        uses_rate = any(
            name == AGE_RATE_FIELD or name.startswith(f"{AGE_RATE_FIELD} · ") for name in step["fields"]
        )
        if not uses_rate:
            continue
        if first_band is None:
            problems.append(
                f"{step['num']}단계: `{AGE_RATE_FIELD}` 줄이 있는데 `{AGE_BAND_TITLE}` 단계가 없다 — "
                "연령 구간을 먼저 만들어야 그 칸이 화면에 생긴다"
            )
        elif step["num"] < first_band:
            problems.append(
                f"{step['num']}단계: `{AGE_RATE_FIELD}` 줄이 `{AGE_BAND_TITLE}` 단계보다 앞이다 — "
                "연령 구간을 먼저 만들어야 그 칸이 화면에 생긴다"
            )
    fills = _season_fill_steps(steps)
    for step in band_steps:
        earlier = [
            fill for fill in _fills_of_offer(fills, card_name(step) or "")
            if fill["num"] < step["num"]
        ]
        if not earlier:
            continue
        problems.append(
            f"{step['num']}단계: `{AGE_BAND_TITLE}` 가 {earlier[0]['num']}단계 "
            f"`{SEASON_FILL_TITLE}` 보다 뒤다 — 연령 구간을 먼저 만들어야 그 드로어에 "
            f"`{CHILD_EXTRA_FIELD}` 칸이 선다"
        )
    return problems


def _fold(text):
    """칸 이름·노출명 비교용 꼴 — 빈칸을 접고 대소문자를 무시한다."""
    return re.sub(r"\s+", "", text or "").casefold()


def _blank(value):
    """`비움` · `—` · 빈 칸처럼 값이 없다고 보는 표기인가."""
    text = (value or "").strip()
    return not text or text in BLANK_VALUES or text.startswith("비움")


def _labeled_value(step, names):
    """`인원 조합(선택)` 처럼 `(선택)` 이 붙거나 안 붙거나 하는 칸의 값(없으면 None)."""
    for name in names:
        if name in step["fields"]:
            return step["fields"][name]
    return None


def _season_fill_steps(steps):
    """`시즌 가격 채우기` 단계를 `(단계, 오퍼 카드 or None)` 로 모은다.

    가격 채우기 단계의 `카드:` 는 **시즌 이름**이라(`카드: Regular`) 오퍼는 `시즌 만들기`
    단계를 거쳐 찾는다. 시즌 이름이 겹치거나 그 단계가 없으면 오퍼를 알 수 없어 None 이다.
    """
    seasons = season_index(steps)
    fills = []
    for step in steps:
        if not step["title"].startswith(SEASON_FILL_TITLE):
            continue
        key = fill_season(step, seasons)
        fills.append((step, key[0] if key else None))
    return fills


def _fills_of_offer(fills, offer):
    """그 오퍼의 가격 채우기 단계 — 오퍼를 못 읽은 단계도 함께 본다(어느 오퍼인지 모른다)."""
    return [step for step, own in fills if own is None or own == offer]


def _child_extra_rows(step):
    """그 단계의 `아동 추가 금액 — <노출명>` 줄을 `{노출명(비교용 꼴): 값}` 으로 모은다."""
    rows = {}
    for name, value in step["rows"]:
        m = CHILD_EXTRA_LABEL_RE.match(name.strip())
        if m and m.group("name"):
            rows.setdefault(_fold(m.group("name")), value)
    return rows


def _child_extra_names(step):
    """그 단계의 `아동 추가 금액 — <노출명>` 줄에서 노출명(비교용 꼴)만."""
    return set(_child_extra_rows(step))


def _age_band_steps(steps):
    """`연령 구간 만들기` 단계를 `(단계, 유형, 노출명)` 으로 — 유형·이름을 못 읽은 구간은 뺀다.

    유형(`요금 기준 유형`)을 못 읽으면 유료인지 무료인지 모르고, 이름을 못 읽으면 시즌 채우기의
    어느 줄이 그 구간인지 이을 수 없다 — 둘 다 근거가 모자라 아무 말도 하지 않는다.
    """
    found = []
    for step in steps:
        if not step["title"].startswith(AGE_BAND_TITLE):
            continue
        kind = strip_select(step["fields"].get(AGE_BAND_TYPE_FIELD) or "")
        label = (step["fields"].get(AGE_BAND_NAME_FIELD)
                 or step["fields"].get(AGE_BAND_CODE_FIELD) or "")
        if _blank(kind) or _blank(label):
            continue
        found.append((step, kind.strip(), label.strip()))
    return found

# ─────────────────────────────────────────────────────────────────────────────
# 참조 구간(`타 밴드 요금과 동일` = `RateBasisType.REF_BAND`) 해소
#
# SYNC: 규약의 정본은 `stay/services/season.py` 의 두 함수다 —
#   * `_resolve_band(band, by_code)` — 참조를 끝까지 따라가 `(기준, 값)` 을 돌려준다.
#     아래 `_resolve_age_band` 가 그 코드 블록을 **줄 단위로 옮긴 것**이다: 반복 상한
#     `len(by_code) + 1`, `seen` 집합, `빈 코드 · 이미 본 코드 · 없는 코드` → `(None, None)`.
#     `rate_basis_type` 이 NULL 인 구간은 `(None, 값)` 이고 **`(None, None)` 과 다른 상태**다.
#   * `is_paid_band(band, by_code)` — "끝까지 따라간 뒤 유료인가" 의 판정 한 곳. 이 파일에서
#     그 짝은 `find_child_extra_missing`(줄이 있어야 하는 구간인가)이고, 설치기 쪽 짝은
#     `stay_installer/precheck.py` 의 `_resolve_band_basis` + `_paid_fixed_bands` 다 —
#     **세 곳이 같은 규약을 써야 한다. 규약을 바꿀 때는 셋을 같은 날 함께 바꾼다.**
#
#     같은 규약이지만 **요구하는 것이 다른 자리가 하나 있고 그것은 드리프트가 아니다**: 설치기는
#     해소된 기준이 `정액` 인 구간에만 줄을 요구하고(그 칸에만 값을 쳐 넣을 수 있다), 이 검사기는
#     `무료` 로 해소된 구간과 코드를 못 싣는 구간을 빼고 **전부** 줄을 요구한다 — 읽기 전용 칸도
#     화면에 서므로 담당자가 그 줄을 보고 "이 칸은 그대로 둔다" 를 알아야 한다. 값이 다를 뿐이다
#     (`자동 입력됨 · 그대로 둠`).
#
# **ERP 를 import 하지 않는다.** 이 스킬은 담당자 노트북에서 도는 공개 스킬이고 Django 가 없다
# (ERP 자신은 `stay/forms.py` 가 `_resolve_band` 를 끌어와 정본을 하나로 뒀다 — 우리는 그 길이
# 없다). 정본이 둘이 되는 비용은 골든 픽스처 `tests/fixtures/ref_band_resolution.json` 로 치른다:
# ERP 가 규약을 바꾸면 그 표를 다시 뽑는 순간 갈라짐이 시험 실패로 드러난다.
# ─────────────────────────────────────────────────────────────────────────────


def _age_band_basis(kind):
    """`요금 기준 유형` 칸의 글자 → 네 기준 중 하나(못 읽으면 글자 그대로, 비었으면 `None`).

    `None` 은 **기준을 모르는 구간**이다(ERP `_band_basis` 가 `rate_basis_type` NULL 에서
    `None` 을 돌려주는 것과 같은 자리). 사전에 없는 글자는 그대로 돌려 종전 판정을 지킨다 —
    `무료` 도 `%` 도 아니면 "그 밖의 유료" 로 다뤄 왔다.
    """
    text = strip_select(kind or "").strip()
    if _blank(text):
        return None
    for basis in (AGE_BAND_FREE_TYPE, AGE_BAND_PERCENT_TYPE,
                  AGE_BAND_REF_TYPE, AGE_BAND_FLAT_TYPE):
        if text.startswith(basis):
            return basis
    return text


def _ref_to_code(raw, by_code, by_name):
    """`참조 밴드 코드` 칸의 값 → 구간 코드(못 짚으면 대문자로 굳힌 그 글자 = 없는 코드).

    화면이 **선택**이고 항목 글자가 `노출명 (연령 범위)` 라(`OfferAgeBandForm`) 원고에는 대개
    이름이 적힌다 — `선택: 소아 (만 5세 이상 ~ 만 12세 미만)`. 코드로 적은 원고도 받는다.
    `---------` 와 `비움` 은 **고르지 않은 것**이라 빈 코드다.
    """
    text = strip_select(raw or "").strip()
    if _blank(text) or not text.strip("-\u2014\u2013"):
        return ""
    head = text.split("(", 1)[0].strip() or text
    if _fold(head) in by_name:
        return by_name[_fold(head)]
    for candidate in (text, head):
        code = candidate.strip().upper()
        if code in by_code:
            return code
    return head.strip().upper()


def _age_band_defs(steps):
    """오퍼마다 `{코드: (기준, 값, 참조 코드)}` — 참조 해소의 입력이다.

    ERP `by_code` 와 같은 규약이다(`forms.py` `_build_child_extra_fields` ·
    `season.child_band_rates`): 코드는 대문자·앞뒤 공백 제거이고 **코드가 빈 구간은 표에 넣지
    않는다**. 참조는 같은 오퍼 안에서만 이어지므로(`age_band_service.sibling_bands`) 오퍼별로
    표를 따로 만든다 — 다른 오퍼의 같은 코드를 가리켜 해소되면 화면과 갈린다.
    """
    raw = {}
    for step in steps:
        if not step["title"].startswith(AGE_BAND_TITLE):
            continue
        code = (step["fields"].get(AGE_BAND_CODE_FIELD) or "").strip().upper()
        if _blank(code):
            continue
        raw.setdefault(card_name(step) or "", {})[code] = (
            _age_band_basis(step["fields"].get(AGE_BAND_TYPE_FIELD)),
            step["fields"].get(AGE_BAND_VALUE_FIELD),
            step["fields"].get(AGE_BAND_REF_FIELD),
            (step["fields"].get(AGE_BAND_NAME_FIELD) or "").strip(),
        )
    defs = {}
    for offer, bands in raw.items():
        by_name = {_fold(name): code for code, (_b, _v, _r, name) in bands.items() if name}
        defs[offer] = {
            code: (basis, value, _ref_to_code(ref, bands, by_name))
            for code, (basis, value, ref, _name) in bands.items()
        }
    return defs


def _resolve_age_band(band, by_code):
    """`(기준, 값, 참조 코드)` 구간 하나를 끝까지 따라가 `(해소된 기준, 해소된 값)`.

    `stay/services/season.py` `_resolve_band` 를 줄 단위로 옮긴 것이다 — 그 함수의 주석이
    이 판정의 정본이다(고리 `A→B→A` 는 폼이 막지 못한다: 자기 참조와 없는 코드까지만 막고
    두 번에 걸쳐 닫는 고리는 통과한다. 그 상태의 안전판이 여기다).

    반복 상한이 `len(by_code) + 1` 인 것을 줄이지 않는다 — 구간 수만큼 따라가야 마지막 고리가
    닫히는 자리를 보고, 한 번 더 돌아야 그것이 고리임을 안다.
    """
    seen = set()
    current = band
    for _ in range(len(by_code) + 1):
        basis = current[0]
        if basis != AGE_BAND_REF_TYPE:
            return basis, current[1]
        code = (current[2] or "").strip().upper()
        if not code or code in seen or code not in by_code:
            return None, None
        seen.add(code)
        current = by_code[code]
    return None, None


def _resolve_age_band_basis(bands):
    """`{코드: (기준, 값, 참조 코드)}` → `{코드: (해소된 기준, 해소된 값)}`.

    골든 픽스처(`tests/fixtures/ref_band_resolution.json`)가 이 함수의 입출력을 표로 잠근다.
    """
    return {code: _resolve_age_band(band, bands) for code, band in bands.items()}


def _code_usable(code):
    """그 코드를 가격 셀 좌표에 실을 수 있는가 — ERP `occupancy_key.validate_band_code` 와 같다.

    빈 코드는 여기서 **실을 수 있는 것으로 본다** — ERP 는 빈 코드 구간에 칸을 아예 세우지
    않지만(`if not code: continue`), 그 구간의 진짜 문제는 `find_band_code_format` 이
    「필수 항목입니다.」로 이미 말한다. 여기서 얼굴까지 바꾸면 한 원고에 오류가 둘로 늘고
    두 번째 오류는 담당자가 고칠 수 없는 말이 된다.
    """
    up = (code or "").strip().upper()
    if not up:
        return True
    return bool(KEY_BAND_CODE_RE.match(up)) and not CHILD_HEAD_RE.match(up)


def _age_band_face(basis, value, code):
    """해소된 기준 → `시즌 가격 채우기` 의 아동 금액 칸이 갖는 **얼굴**(여섯 중 하나).

    가지 순서는 ERP `SeasonPriceFillForm._build_child_extra_fields` 그대로다 —
    **무료 → 코드 불가 → 기준 모름 → % → 정액**. 순서가 뒤집히면 무료를 가리키는 참조 구간에
    못 쓰는 코드가 붙었을 때 화면은 칸을 세우지 않는데 검사기는 읽기 전용 칸을 기대한다.

    `value` 가 `None` 인 것(= 원고에 `요금 기준 값` 줄이 아예 없다)과 비어 있는 것(`비움`)은
    다르게 읽는다 — 줄이 없으면 비율이 비었는지 알 수 없으므로 아무 말도 하지 않는다.
    """
    if basis == AGE_BAND_FREE_TYPE:
        return AGE_BAND_FACE_FREE
    if not _code_usable(code):
        return AGE_BAND_FACE_BAD_CODE
    if basis is None:
        return AGE_BAND_FACE_UNRESOLVED
    if basis == AGE_BAND_PERCENT_TYPE:
        if value is None:
            return AGE_BAND_FACE_PERCENT
        return AGE_BAND_FACE_PERCENT_BLANK if _blank(value) else AGE_BAND_FACE_PERCENT
    return AGE_BAND_FACE_AMOUNT


def _age_band_faces(steps):
    """`연령 구간 만들기` 단계를 `(단계, 노출명, 얼굴, 해소된 기준, 해소된 값)` 으로.

    `_age_band_steps` 와 같은 이유로 유형·이름을 못 읽은 구간은 뺀다(유료인지 모르고, 시즌
    채우기의 어느 줄이 그 구간인지 이을 수 없다). 다른 점은 하나다 — `요금 기준 유형` 글자를
    그대로 쓰지 않고 `참조 밴드 코드` 를 끝까지 따라간 **해소된 기준**으로 얼굴을 정한다.
    """
    defs = _age_band_defs(steps)
    found = []
    for step in steps:
        if not step["title"].startswith(AGE_BAND_TITLE):
            continue
        kind = strip_select(step["fields"].get(AGE_BAND_TYPE_FIELD) or "")
        label = (step["fields"].get(AGE_BAND_NAME_FIELD)
                 or step["fields"].get(AGE_BAND_CODE_FIELD) or "")
        if _blank(kind) or _blank(label):
            continue
        by_code = defs.get(card_name(step) or "", {})
        code = (step["fields"].get(AGE_BAND_CODE_FIELD) or "").strip().upper()
        band = by_code.get(code)
        if band is None:
            # 코드가 비어 표에 없는 구간 — 참조를 따라갈 길이 없으니 자기 기준으로 읽는다.
            band = (_age_band_basis(kind), step["fields"].get(AGE_BAND_VALUE_FIELD), "")
        basis, value = _resolve_age_band(band, by_code)
        found.append((step, label.strip(), _age_band_face(basis, value, code), basis, value))
    return found


def _step_numbers(steps, limit=6):
    """`7·9단계` — 여럿이면 앞에서 `limit` 개까지만 적고 나머지는 `…` 로 접는다."""
    nums = [str(step["num"]) for step in steps]
    shown = "·".join(nums[:limit])
    return f"{shown}…단계 ({len(nums)}회차)" if len(nums) > limit else f"{shown}단계"


def find_child_extra_missing(steps):
    """유료 연령 구간마다 그 오퍼의 `시즌 가격 채우기` **회차마다** 아동 금액 줄이 있어야 한다.

    칸이 서는가는 `요금 기준 유형` 글자가 아니라 **참조를 끝까지 따라간 뒤의 기준**이 정한다
    (`_age_band_faces` · ERP `is_paid_band` 와 같은 축). 해소된 기준이 `무료` 가 아닌 구간은
    시즌 채우기 드로어에 아동 금액 칸을 하나 세우고, 그 칸이 성인 좌표 옆에 아동 좌표를 함께
    깐다(`A2` → `A2C1_CHD`). 줄이 빠지면 아이 1박 요금이 어디에도 실리지 않는다 — 그 돈을
    부가옵션으로 옮겨 적는 길은 2026-09-08 부로 막혔다(§D-1).

    `타 밴드 요금과 동일` 구간을 글자로만 읽으면 여기가 **미탐과 오탐을 한꺼번에** 낸다:
    참조가 무료를 가리키면 칸이 서지 않는데 줄을 요구하고(오탐), 참조가 정액을 가리키면
    유료인데 글자만 보고 지나칠 여지가 생긴다. 코드를 좌표에 못 싣는 구간도 칸이 읽기 전용이라
    줄을 요구하지 않는다 — 그 구간은 `find_band_code_format` 이 코드 자체를 오류로 잡는다.

    **회차마다 본다**(2026-09-09). 아동 금액은 그 회차가 깔 날짜에만 걸리므로, 한 회차에서
    빠지면 그 시즌의 날짜에만 아동 조합 셀이 없다 — 그 날짜의 그 조합은 통째로 마감으로 팔린다.
    "어느 회차엔가 있으면 통과" 로 두면 시즌 하나가 통째로 빠진 원고가 조용히 지나간다.

    회차의 오퍼는 `카드:`(시즌 이름) → `시즌 만들기` 를 거쳐 찾는다. **오퍼를 못 읽은 회차는
    건너뛴다** — 그 회차가 이 구간의 오퍼인지 알 수 없어서 물으면 오탐이 된다. 못 읽은 회차가
    있다는 사실 자체는 `find_unmatched_fill_steps` 가 경고로 따로 알린다.

    그 구간의 오퍼로 확인된 회차가 **하나도 없으면** 종전처럼 느슨하게 본다(오퍼를 못 읽은
    회차까지 통틀어 어딘가에 줄이 있으면 통과) — 근거가 없는 자리에서 오류를 세우지 않는다.

    가격을 셀로 손입력하는 원고(=`시즌 가격 채우기` 단계가 아예 없다)와 `요금 기준 유형` 줄이
    없어 유료인지 알 수 없는 구간은 건너뛴다.
    """
    fills = _season_fill_steps(steps)
    if not fills:
        return []
    problems = []
    for step, label, face, _basis, _value in _age_band_faces(steps):
        if face in (AGE_BAND_FACE_FREE, AGE_BAND_FACE_BAD_CODE):
            continue
        offer = card_name(step) or ""
        known = [fill for fill, own in fills if own is not None and own == offer]
        if known:
            missing = [fill for fill in known if _fold(label) not in _child_extra_names(fill)]
            if not missing:
                continue
            problems.append(
                f"{step['num']}단계: 유료 연령 구간 `{label}` 의 "
                f"`{CHILD_EXTRA_FIELD} — {label}` 줄이 "
                f"`{SEASON_FILL_TITLE}` {_step_numbers(missing)}에 없다 — "
                "아이 1박 요금은 그 칸 한 곳에만 둔다"
                "(그 회차가 깔 날짜에는 아동 조합 셀이 없어 그 조합이 통째로 마감으로 보인다)"
            )
            continue
        mine = _fills_of_offer(fills, offer)
        if not mine:
            continue
        if any(_fold(label) in _child_extra_names(fill) for fill in mine):
            continue
        problems.append(
            f"{step['num']}단계: 유료 연령 구간 `{label}` 의 "
            f"`{CHILD_EXTRA_FIELD} \u2014 {label}` 줄이 `{SEASON_FILL_TITLE}` 에 없다 — "
            "아이 1박 요금은 그 칸 한 곳에만 둔다"
            "(유료 아동인데 조합 셀이 없으면 그 조합이 통째로 마감으로 보인다)"
        )
    return problems


def find_unmatched_fill_steps(steps):
    """`시즌 가격 채우기` 의 `카드:` 로 시즌을 못 짚으면 경고 — 그 회차는 오퍼 검사에서 빠진다.

    이 드로어는 `시즌` 탭 시즌 줄의 [가격] 으로 열리므로 `카드:` 줄은 그 회차가 여는 **시즌
    이름**이다(`카드: Regular`). 거기에 오퍼 이름을 적으면 `시즌 만들기` 색인과 이어지지 않아
    그 회차의 오퍼를 알 수 없고, 오퍼를 축으로 도는 검사들이 그 회차를 **말없이 건너뛴다**
    (`find_child_extra_missing` · `find_cell_step_without_filled_coordinate`). 오류가 아니라
    경고인 이유는 그 표기만으로 화면 조작이 틀어지지는 않기 때문이다 — 검사의 눈이 감길 뿐이다.

    시즌 이름이 원고 안에서 겹칠 때도 같은 자리에 선다(어느 시즌인지 하나로 정해지지 않는다).
    """
    fills = _season_fill_steps(steps)
    unmatched = [step for step, own in fills if own is None]
    if not unmatched:
        return []
    return [
        f"오퍼를 못 읽은 `{SEASON_FILL_TITLE}` 회차가 있다 — {_step_numbers(unmatched)} · "
        f"`카드:` 줄은 그 회차가 여는 시즌 이름이다(`카드: Regular`) — "
        "오퍼 이름을 적거나 시즌 이름이 겹치면 그 회차는 아동 금액·좌표 검사에서 빠진다"
    ]


def find_child_extra_value_gaps(steps):
    """`아동 추가 금액 — <노출명>` 줄의 **값**이 그 구간의 `요금 기준 유형` 과 맞는지 본다.

    판정의 축은 `요금 기준 유형` 글자가 아니라 **참조를 끝까지 따라간 뒤의 기준**이 세우는
    칸의 **얼굴**이다(`_age_band_face` — 여섯 얼굴, 화면 사전 §16). 글자로만 갈랐던 동안
    `타 밴드 요금과 동일` 은 늘 "그 밖의 유료" 로 떨어져 **오탐 셋**을 냈다: 참조가 %를
    가리키면 `자동 입력됨` 이 정답인데 "담당자가 적는 숫자다" 로 막고, 참조가 무료를 가리키면
    줄이 없는 것이 정답인데 줄이 없다고 막고, 해소 실패 구간은 죽은 칸이 서는 사실을 몰랐다.

    다섯이 오류다:

    * **유료 구간인데 값이 비었다** — 그 구간의 아동 조합 셀이 아예 만들어지지 않는다
      (화면 사전 §16: "비우면 이 구간의 아동 조합 셀을 만들지 않습니다"). 그러면 소아 1명이 낀
      요청은 좌표를 못 찾아 머릿수 셀(`A3`)로 내려가고, `인원 조합` 에 `A3` 도 없으면 **판매
      불가**다. 아이를 무료로 팔 생각이면 `0` 이 그 뜻이다 — 빈 칸과 `0` 은 다른 값이다.
    * **무료 구간인데 줄이 있다** — 그 칸은 화면에 서지 않는다
      (`SeasonPriceFillForm._build_child_extra_fields` 가 `FREE` 를 건너뛴다). 없는 칸을 채우라는
      단계라 담당자가 화면에서 그 줄을 찾다가 멈춘다.
    * **읽기 전용 칸에 금액을 적었다** — `성인 요금의 %` 로 해소된 구간, 비율이 빈 % 구간,
      참조를 해소할 수 없는 구간 셋이다(`AGE_BAND_READONLY_FACES`). 그 칸은 `disabled=True`
      이고 값의 정본은 연령 구간이다 — 지시서는 `자동 입력됨 · 그대로 둠` 으로 적는다.
      숫자를 적어 두면 담당자가 못 고치는 칸 앞에서 멈춘다.
    * **편집 가능한 금액 칸에 `자동 입력됨` 을 적었다** — 반대 방향의 같은 사고다. 그 칸은
      담당자가 실제로 채워야 하는 숫자인데 "그대로 둠" 이라고 적혀 있으면 빈 칸으로 지나간다.

    줄이 아예 없는 유료 구간은 `find_child_extra_missing` 이 말한다(두 번 알리지 않는다).
    참조를 해소할 수 없는 구간 자체는 **오류가 아니라 경고**다 —
    `find_unresolved_ref_bands` 가 말한다(원고 값은 `자동 입력됨 · 그대로 둠` 이 맞고, 고칠
    자리는 연령 구간 단계다).
    """
    fills = _season_fill_steps(steps)
    if not fills:
        return []
    problems = []
    for step, label, face, basis, _value in _age_band_faces(steps):
        for fill in _fills_of_offer(fills, card_name(step) or ""):
            rows = _child_extra_rows(fill)
            if _fold(label) not in rows:
                continue
            if face == AGE_BAND_FACE_BAD_CODE:
                continue
            value = str(rows[_fold(label)] or "").strip()
            if face == AGE_BAND_FACE_FREE:
                problems.append(
                    f"{fill['num']}단계: `{CHILD_EXTRA_FIELD} \u2014 {label}` 줄이 있는데 "
                    f"그 구간({step['num']}단계)은 해소된 기준이 `{AGE_BAND_FREE_TYPE}` 다 — "
                    "무료 구간은 그 칸이 화면에 서지 않으므로 줄을 적지 않는다"
                    f"(`{AGE_BAND_REF_TYPE}` 이 무료 구간을 가리키는 구간도 같다)"
                )
                continue
            auto = value.startswith(AGE_BAND_AUTO_VALUE)
            if face in AGE_BAND_READONLY_FACES:
                if not auto:
                    problems.append(
                        f"{fill['num']}단계: `{CHILD_EXTRA_FIELD} \u2014 {label}` 이 `{value}` 다 — "
                        f"{AGE_BAND_READONLY_WHY[face]} · "
                        "`자동 입력됨 · 그대로 둠` 으로 적는다"
                    )
                continue
            if auto:
                problems.append(
                    f"{fill['num']}단계: `{CHILD_EXTRA_FIELD} \u2014 {label}` 을 `자동 입력됨` 으로 "
                    f"적었는데 그 구간({step['num']}단계)은 해소된 기준이 `{basis}` 다 — "
                    "그 칸은 담당자가 적는 숫자다"
                )
                continue
            if _blank(value):
                problems.append(
                    f"{fill['num']}단계: 유료 연령 구간 `{label}` 의 "
                    f"`{CHILD_EXTRA_FIELD} \u2014 {label}` 이 비어 있다 — "
                    "비우면 그 구간의 아동 조합 셀을 만들지 않는다"
                    "(유료 아동인데 조합 셀이 없으면 성인 전용 좌표로 내려가지 않아 "
                    "그 조합이 통째로 마감으로 보인다 · 무료로 팔 생각이면 `0` 이 그 뜻이다)"
                )
    return problems


def find_unresolved_ref_bands(steps):
    """참조를 해소할 수 없는 구간·비율이 빈 % 구간은 **경고** — 원고는 맞고 화면 설정이 틀렸다.

    그 구간의 아동 금액 칸은 읽기 전용 안내 칸이라 원고에 적을 값은 `자동 입력됨 · 그대로 둠`
    이 **맞다**(그래서 오류가 아니다 — 2026-09-15 결정). 문제는 그 구간이 **깔리지
    않는다**는 것이다: 화면이 「참조 구간을 해소할 수 없어 이 구간은 깔리지 않습니다」 를 띄우고
    전개도 같은 판정으로 건너뛰므로(`season.child_band_rates`), 그 나이의 아이가 낀 조합 셀이
    만들어지지 않는다. 지시서를 글자 그대로 입력해도 화면은 통과하니 여기서 알리지 않으면
    아무도 모른다 — 고칠 자리는 `연령 구간 만들기` 단계다.
    """
    problems = []
    for step, label, face, _basis, _value in _age_band_faces(steps):
        if face == AGE_BAND_FACE_UNRESOLVED:
            problems.append(
                f"{step['num']}단계: 연령 구간 `{label}` 의 `{AGE_BAND_REF_FIELD}` 를 해소할 수 "
                "없다(고리 · 자기 참조 · 없는 코드) — 화면이 「참조 구간을 해소할 수 없어 이 "
                "구간은 깔리지 않습니다」 를 띄우고 그 구간의 아동 조합 셀이 만들어지지 않는다 · "
                f"`{CHILD_EXTRA_FIELD}` 줄은 `자동 입력됨 · 그대로 둠` 이 맞고 "
                "연령 구간에서 참조 대상을 먼저 고쳐주세요"
            )
        elif face == AGE_BAND_FACE_PERCENT_BLANK:
            problems.append(
                f"{step['num']}단계: 연령 구간 `{label}` 은 `{AGE_BAND_PERCENT_TYPE}` 인데 "
                f"`{AGE_BAND_VALUE_FIELD}` 가 비었다 — 화면이 「성인 요금의 % 구간인데 비율이 "
                "비어 있습니다 — 연령 구간에서 먼저 채워주세요」 를 띄운다 · "
                f"`{CHILD_EXTRA_FIELD}` 줄은 `자동 입력됨 · 그대로 둠` 이 맞고 "
                "비율을 먼저 채워주세요"
            )
    return problems



def find_child_extra_without_occupancy(steps):
    """`아동 추가 금액` 에 값을 적었는데 `인원 조합(선택)` 이 비었으면 오류 — 화면이 저장을 막는다.

    아동 금액은 **성인 좌표 위에 얹히는** 값이라(`A2` → `A2C1_CHD` = A2 + 그 금액) 좌표가
    인원 무관 단일가 한 곳(`""`)이면 얹힐 데가 없다. `SeasonPriceFillForm.clean` 이 그 조합을
    거부한다(ERP 실측): "아동 추가 금액은 성인 좌표를 적은 전개에서만 쓰입니다 — A2 처럼 성인
    수를 적거나 금액을 비워주세요". `인원 조합별 조정` · `기준 요금제 대비 조정` 이 막히는 것과
    같은 판단이다.

    `성인 요금의 %` 구간의 `자동 입력됨 · 그대로 둠` 줄도 그 목록에 실리므로 예외가 아니다 —
    그 줄만 있어도 인원 조합을 적어야 저장된다. 값을 `비움` 으로 둔 아동 줄은 그 구간의 셀을
    아예 만들지 않으므로(§B-4) 걸리지 않는다.
    """
    problems = []
    for step in steps:
        if not step["title"].startswith(SEASON_FILL_TITLE):
            continue
        filled = any(
            CHILD_EXTRA_LABEL_RE.match(name.strip()) and not _blank(value)
            for name, value in step["rows"]
        )
        if not filled or not _blank(_labeled_value(step, OCCUPANCY_KEYS_FIELDS)):
            continue
        problems.append(
            f"{step['num']}단계: {CHILD_EXTRA_FIELD}을 적었는데 인원 조합이 비어 있다 — "
            "아동 금액은 성인 좌표 위에 얹히므로 A2 처럼 성인 수를 적어야 저장된다"
        )
    return problems


def find_child_lodging_addon(steps):
    """`부가옵션 만들기` 이름이 아이의 **잠자리**를 팔면 오류(§D-1, 2026-09-08).

    아이가 방에서 자는 1박 요금은 `시즌 가격 채우기` 의 `아동 추가 금액 — <노출명>` 한 곳에만
    둔다 — 부가옵션으로 만들면 고객이 빼 버릴 수 있고, 인원 선택기에도 그 아이가 서지 않는다.
    식사 업그레이드·픽업·엑스트라베드는 **따로 사는 것**이라 이름에 아이가 들어가도 부가옵션이
    맞다(`하프보드 소아` · `조식 소아 (만 6~11세) 1박 1인`) — 그 예외를 먼저 본다. 다만
    쉐어베드·소파베드처럼 **잠자리 자체**를 파는 이름은 조식이 묶여 있어도(`쉐어베드 소아
    (조식 포함)`) 파는 것이 아이의 1박이라 예외가 아니다.
    """
    problems = []
    for step in steps:
        if not step["title"].startswith(ADDON_CREATE_TITLE):
            continue
        name = (step["fields"].get("이름") or "").strip()
        if not name or not CHILD_ADDON_AUDIENCE_RE.search(name):
            continue
        lodging = bool(CHILD_LODGING_RE.search(name))
        unit_only = bool(CHILD_STAY_UNIT_RE.search(name)) and not ADDON_SEPARATE_GOODS_RE.search(name)
        if not (lodging or unit_only):
            continue
        problems.append(
            f"{step['num']}단계: 부가옵션 `{name}` 은 아이의 1박 요금이다 — "
            f"부가옵션이 아니라 `{SEASON_FILL_TITLE}` 의 `{CHILD_EXTRA_FIELD}` 칸이다"
        )
    return problems


def find_band_code_format(steps):
    """`밴드 코드` 가 영대문자·숫자 2~8자가 아니면 오류 — 그 코드가 좌표에 그대로 실린다.

    소문자로 쳐도 서버가 대문자로 굳히므로 소문자는 받아 준다. 밑줄은 좌표 조각 구분자라
    (`A2C1_CHD`) 코드 안에 들어가면 좌표가 갈라지고, 한글·공백·기호·1자·9자 이상도 막힌다.

    막는 이유는 저장이 아니라 **계산**이다 — 구간 코드를 읽지 못하면 그 나이의 아이는
    성인으로 계산된다(경고만 로그에 남고 화면은 조용하다, §연령 구간). 밑줄이 든 옛 코드
    (`CHILD_UNDER12`)가 그 자리라, 그런 구간은 코드를 `CHD` 처럼 고쳐야 아이 값이 제 좌표로 간다.
    """
    problems = []
    for step in steps:
        if not step["title"].startswith(AGE_BAND_TITLE):
            continue
        code = (step["fields"].get(AGE_BAND_CODE_FIELD) or "").strip()
        if _blank(code):
            # 빈 코드는 서버가 **필수**로 막는다 — `OfferAgeBand.code` 에 `blank=True` 가 없어
            # ModelForm 이 required 로 세운다(2026-09-09 실측). 종전에는 여기서 그냥 넘겨서
            # `| 밴드 코드 | 비움 |` 이 검사기를 통과했고, 담당자는 그 드로어 앞에서 막힌 채
            # 지시서에 없는 코드를 스스로 지어내야 했다 — 지어낸 코드는 좌표에 그대로 실린다.
            problems.append(
                f"{step['num']}단계: 밴드 코드가 비어 있다 — 화면이 「필수 항목입니다.」로 막는다"
                "(CHD·INF·TEEN 처럼 영대문자·숫자 2~8자로 정해 적는다 · "
                "이 글자가 좌표 `A2C1_CHD` 에 그대로 실린다)"
            )
            continue
        if CHILD_HEAD_RE.match(code.upper()):
            # `C1` 은 아동 조각의 머리와 글자가 같다 — 코드로 쓰면 `A2C1_C1` 이 "1명 + 1명" 으로
            # 읽혀 서버가 만든 좌표를 서버가 도로 못 읽는다(`occupancy_key.validate_band_code`).
            problems.append(
                f"{step['num']}단계: 밴드 코드 `{code}` 는 쓸 수 없다 — "
                "`C`+숫자는 좌표의 아동 조각 표기(`A2C1`)와 같아 좌표가 갈린다(CHD·TEEN 처럼 글자로 시작한다)"
            )
            continue
        if BAND_CODE_RE.match(code):
            continue
        problems.append(
            f"{step['num']}단계: 밴드 코드 `{code}` 는 쓸 수 없다 — "
            "영대문자·숫자 2~8자다(CHD·INF·TEEN · 밑줄은 좌표 조각 구분자라 못 쓴다) · "
            "구간 코드를 읽지 못하면 그 나이의 아이는 성인으로 계산된다"
        )
    return problems


def read_occupancy_key(key):
    """좌표 하나를 ERP 와 **같은 문**으로 읽는다 — 통과하면 `None`, 아니면 왜 못 쓰는지 한 마디.

    정본은 `stay.services.occupancy_key.parse_key` 다(2026-09-09 배포). 정규식 한 줄로 흉내
    내면 통과하는 모양이 서로 어긋난다 — 종전 `OCCUPANCY_KEY_RE` 는 `A2C1_C1` 을 "C1 조각 +
    코드 C1" 로 읽어 통과시켰는데, 서버는 그 키를 **거부한다**(코드 없는 조각이 둘이다).
    그래서 파서를 그대로 옮겼다: 조각 머리(`C<n>`)가 먼저고, 머리가 아닌 토큰은 **직전 조각의
    코드**다.

    말은 규칙서 §인원 조합·§연령 구간과 **같은 말**을 쓴다(검사기와 규칙서가 다른 낱말을 쓰면
    담당자가 두 글을 같은 규칙으로 못 읽는다):

    * "인원 조합 키는 32자까지다" — 넘으면 화면이 「인원 조합 키가 너무 깁니다(32자까지)」로
      막는다. 그때는 구간 코드를 짧게 하거나 조합을 줄인다.
    * "키의 철자는 한 가지뿐이다" — 첫 아동 조각은 성인 자리에 붙여 쓰고(`A2C1_CHD`,
      `A2_C1_CHD` 아님), 조각마다 구간 코드를 하나씩 붙인다. 코드 있는 조각과 없는 조각을 섞은
      `A2C1_C1_CHD` 는 거부되고, **코드가 없는 형식은 정확히 `A<성인수>C<아동수>` 한 가지**다.
    * "코드 없는 `A2C1` 은 지시서가 쓰지 않는다" — 그 옛 손입력 키가 후보가 되는 것은 그 오퍼의
      유료 구간이 하나뿐일 때만이라, 둘 이상이면 TEEN 값이 CHD 로 팔릴 수 있다. 원고는 언제나
      구간 코드가 붙은 키(`A2C1_CHD`)를 적는다.

    답은 `None`(통과) 또는 `(갈래, 까닭)` 이다. 갈래를 나누는 이유는 **고치는 손이 다르기**
    때문이다: `long` 은 구간 코드를 짧게 하는 일이고, `codeless` 는 코드를 덧붙이는 일이며,
    `legacy` 는 표기를 A-형으로 옮기는 일이고, `unread` 는 좌표를 다시 쓰는 일이다.

    * `legacy`   — 맨 숫자(`3`). 서버는 `A3` 으로 옮겨 저장하지만 화면에는 A-형으로 다시 뜬다.
    * `long`     — 32자 초과. **읽히기는 한다** — 다만 컬럼이 32자라 그 셀이 안 생긴다.
    * `codeless` — 코드 없는 `A2C1`. 서버는 하위호환으로 읽지만 원고는 쓰지 않는다(위 목록 ③).
    * `unread`   — 서버도 거부하는 모양(혼합 `A2C1_C1_CHD` · `A2_C1_CHD` · 알 수 없는 글자).
    """
    text = (key or "").strip().upper()
    if not text:
        return None  # 인원 무관 단일가 — 좌표가 아니라 폴백이다
    if len(text) > OCCUPANCY_KEY_MAX:
        return ("long", f"{len(text)}자")
    if BARE_NUMBER_RE.match(text):
        return ("legacy", "성인·아동 구분이 없는 옛 숫자 표기다")
    adults, parts, why = _read_a_form(text)
    if why is not None:
        return ("unread", why)
    if all(code is not None for _, code in parts):
        return None
    if len(parts) != 1:
        # `A2C1_C1_CHD` 처럼 코드 있는 조각과 없는 조각이 섞인 모양 — 서버도 거부한다.
        return ("unread",
                "코드 있는 조각과 없는 조각을 섞었다"
                "(코드가 없는 형식은 정확히 `A<성인수>C<아동수>` 한 가지다)")
    return ("codeless", "구간 코드가 없다")


def _read_a_form(text):
    """A-형 좌표의 **몸통**을 ERP `parse_key` 와 같은 걸음으로 읽는다.

    돌려주는 것은 `(성인 수, [[아동 수, 구간 코드 or None], …], None)` 이고, 못 읽으면
    `(None, None, 까닭)` 이다. 빈 키·맨 숫자·길이 초과는 몸통 밖의 갈래라 여기서 보지 않는다
    (`read_occupancy_key` 가 먼저 가른다).

    `read_occupancy_key`(모양 판정)와 `normalize_occupancy_key`(정규화)가 **한 파서**를 나눠
    쓰라고 뗀 함수다 — 두 벌이 되면 한쪽이 읽는 키를 다른 쪽이 못 읽어, 같은 좌표가 검사
    하나는 통과하고 다른 하나는 막는 자리가 생긴다.
    """
    head_match = re.match(r"^A(\d+)", text)
    if head_match is None:
        return None, None, "A-형이 아니다"
    rest = text[head_match.end():]
    adults = int(head_match.group(1))
    if not rest:
        return adults, [], None
    if rest.startswith("_"):
        return None, None, "첫 아동 조각은 성인 자리에 붙여 쓴다(`A2C1_CHD`, `A2_C1_CHD` 아님)"
    parts = []  # [[아동 수, 구간 코드 or None], …]
    for token in rest.split("_"):
        if not token:
            return None, None, "빈 조각이 있다"
        child_head = CHILD_HEAD_RE.match(token)
        if child_head is not None:
            if int(child_head.group(1)) <= 0:
                return None, None, "아동 수가 0인 조각은 좌표가 될 수 없다"
            parts.append([int(child_head.group(1)), None])
            continue
        if not parts:
            return None, None, f"구간 코드 `{token}` 앞에 아동 조각(`C`+숫자)이 없다"
        if parts[-1][1] is not None:
            return None, None, "아동 조각 하나에 구간 코드가 둘이다"
        if not KEY_BAND_CODE_RE.match(token):
            return None, None, f"구간 코드 `{token}` 가 영대문자·숫자 2~8자가 아니다"
        parts[-1][1] = token
    return adults, parts, None


def normalize_occupancy_key(key):
    """좌표 하나를 **서버와 같은 정규형**으로 굳힌다 — 존재·중복 판정이 지나는 유일한 문(門).

    정본은 `stay.services.occupancy_key.normalize_key` 다. 대문자로만 굳혀 문자열을 견주면
    서버가 **한 좌표로 보는 두 철자**가 검사기에서 갈린다(2026-09-09 실측):

    * `A02` 와 `A2` — 성인 수는 숫자라 앞의 0이 뜻을 바꾸지 않는다. 검사기는 `인원 조합=A02`
      에 `조정=A2:+10` 을 "없는 키" 로 막았는데, 서버는 둘 다 `A2` 로 받아 조정을 건다.
    * `A2C1_TEEN_C1_CHD` 와 `A2C1_CHD_C1_TEEN` — 조각 순서만 다르다. 서버는 구간 코드로
      정렬해 한 좌표로 모은다(유니크 제약이 좌표에 키를 포함하므로, 두 철자를 다른 좌표로
      보면 같은 방·같은 날에 값이 둘 깔린다).
    * `A2C1_CHD_C1_CHD` 와 `A2C2_CHD` — 같은 구간의 조각은 합친다.
    * 맨 숫자 `3` 은 `A3` 이다 — 성인·아동 분해를 모를 때 서버가 고르는 해석이다.

    **읽지 못하는 값과 코드 없는 `A2C1` 은 그대로 돌려준다.** 그 오퍼의 유일한 유료 구간이
    무엇인지는 오퍼를 봐야 알고, 지어내서 코드를 붙이면 다른 구간의 좌표를 덮는다 — 서버도
    같은 자리에서 손을 뗀다. 그 모양의 잘잘못은 `find_occupancy_key_legacy` 가 따로 말한다.
    """
    text = (key or "").strip().upper()
    if not text:
        return ""
    if BARE_NUMBER_RE.match(text):
        return f"A{int(text)}"
    adults, parts, why = _read_a_form(text)
    if why is not None or any(code is None for _, code in parts):
        return text
    merged = {}
    for count, code in parts:
        merged[code] = merged.get(code, 0) + count
    # 첫 조각만 성인 자리에 붙는다(`A2` + `C1_CHD`) — 나머지는 `_` 로 잇는다(`occupancy_key.assemble_key`).
    joined = "_".join(f"C{merged[code]}_{code}" for code in sorted(merged))
    return f"A{adults}{joined}"


def find_occupancy_key_legacy(steps):
    """`인원 조합(선택)`·`인원 조합별 조정(선택)` 의 좌표가 A-형이 아니면 오류.

    옛 숫자 키(`2,3` · `3:+14`)도 서버가 받아 `A2,A3` 로 저장하지만, 같은 좌표가 화면·요금표·
    엔진 로그에서 A-형으로 다시 나온다 — 지시서와 화면이 다른 글자를 쓰면 대조가 끊긴다.
    아동을 더한 좌표는 밴드 코드까지 적는다(`A2C1_CHD` · 둘째 구간부터 `_C1_TEEN`). `비움` 은 통과.

    칸이 세 갈래라 값의 꼴도 세 갈래다:
    - `시즌 가격 채우기` 의 `인원 조합(선택)` 은 **텍스트** — `A2,A3` 쉼표 목록 그대로 본다.
    - 가격 셀 편집 모달의 `인원 조합` 은 **셀렉트** — `선택: A2C1_CHD · 성인 2 · 소아 1` 처럼
      옵션 글자를 그대로 적는 것이 정본이라(§표기 규칙) `_occupancy_key_of_value` 로 키만 뽑고,
      `선택: 인원 무관 단일가`(빈 키)는 통과시킨다.
    - 가격 셀 단계의 **`카드:` 줄**(`… 의 인원 조합 A2C1_CHD 행`) — 러너가 좌표를 실제로
      읽는 자리다(`stay_boot.js`). 칸만 보면 카드 줄의 `A2C1` 이 그대로 남아 러너가 그 오퍼에
      뜻이 정해지지 않는 행을 연다.

    모양은 `read_occupancy_key` 한 문으로 본다 — 32자 초과·코드 없는 `A2C1`·혼합
    (`A2C1_C1_CHD`)·읽지 못하는 코드가 모두 그 문에서 갈린다.
    """
    problems = []
    for step in steps:
        select = any(step["title"].startswith(t) for t in CELL_STEP_TITLES)
        sources = [
            (OCCUPANCY_KEYS_FIELDS, "인원 조합", "A2,A3", False),
            (OCCUPANCY_ADJUST_FIELDS, "인원 조합별 조정", "A3:+14,A4:+26", True),
        ]
        seen = set()
        for names, what, example, with_amount in sources:
            value = _labeled_value(step, names)
            if value is None or _blank(value):
                continue
            text = str(value).strip()
            if select:
                # 셀렉트 항목 글자 하나 — 문(門)으로 키만 뽑는다(`인원 무관 단일가` 는 빈 키)
                keys = [key for key in [_occupancy_key_of_value(text)] if key]
                shape = "선택: A2 · 성인 2"
            elif with_amount:
                # 조정 칸은 **쉼표만** 가른다 — 값 쪽(`-5 %`)에 빈칸이 들어갈 수 있다.
                keys = [part.split(":", 1)[0].strip() for part in text.split(",") if part.strip()]
                shape = example
            else:
                keys = [part for part in OCCUPANCY_SPLIT_RE.split(text) if part]
                shape = example
            seen.update(keys)
            problem = _occupancy_key_problem(step, what, text, keys, shape)
            if problem:
                problems.append(problem)
        if select and not _cell_new_row_card(step):
            # 카드 줄은 러너가 읽는 좌표다 — 칸에서 이미 말한 키는 두 번 알리지 않는다.
            card_key = _cell_card_key(step)
            if card_key and card_key not in seen:
                problem = _occupancy_key_problem(
                    step, "카드 줄의 인원 조합", card_key, [card_key],
                    "… 의 인원 조합 `A2C1_CHD` 행",
                )
                if problem:
                    problems.append(problem)
    return problems


#: 한 칸에 여러 갈래가 섞이면 이 순서로 말한다 — 옛 숫자 표기부터 고쳐야 나머지가 드러난다.
_KEY_PROBLEM_ORDER = ("legacy", "long", "codeless", "unread")


def _occupancy_key_problem(step, what, text, keys, shape):
    """좌표 목록 하나를 보고 문제 한 줄(없으면 None).

    한 칸에서 여러 키가 어긋나도 줄은 하나다 — 담당자가 고치는 자리는 그 칸 하나이고, 같은
    칸을 키 수만큼 반복해 적으면 보고가 그 칸 하나로 뒤덮인다. 갈래마다 말이 다른 이유는
    고치는 손이 다르기 때문이다(`read_occupancy_key`).
    """
    found = []
    for key in keys:
        judged = read_occupancy_key(key)
        if judged:
            found.append((key, judged[0], judged[1]))
    if not found:
        return None
    kind = min((k for _, k, _ in found), key=_KEY_PROBLEM_ORDER.index)
    picked = [(key, why) for key, k, why in found if k == kind]
    listed = " · ".join(f"`{key}`" for key, _ in picked)
    why = picked[0][1]
    if kind == "legacy":
        return (f"{step['num']}단계: {what} `{text}` 은 옛 숫자 표기다 — "
                f"{shape} 처럼 A-형 좌표로 적는다(아이를 더하면 A2C1_CHD)")
    if kind == "long":
        return (f"{step['num']}단계: {what} 의 좌표 {listed} 가 {OCCUPANCY_KEY_MAX}자를 넘는다({why}) — "
                f"화면이 「인원 조합 키가 너무 깁니다({OCCUPANCY_KEY_MAX}자까지)」로 막는다 · "
                "구간 코드를 짧게 하거나 조합을 줄인다(그 좌표의 셀은 만들어지지 않는다)")
    if kind == "codeless":
        return (f"{step['num']}단계: {what} 의 좌표 {listed} 에 구간 코드가 없다 — "
                "원고는 언제나 구간 코드가 붙은 키(`A2C1_CHD`)를 적는다"
                "(코드 없는 `A2C1` 은 그 오퍼의 유료 구간이 하나뿐일 때만 뜻이 정해져, "
                "둘 이상이면 TEEN 값이 CHD 로 팔릴 수 있다)")
    return (f"{step['num']}단계: {what} 의 좌표 {listed} 를 읽지 못한다 — {why} · "
            f"{shape} 처럼 성인 수 A2 뒤에 아동 조각 C1_CHD 를 붙인다")


def find_los_prices_format(steps):
    """`박수별 단가(선택)` 는 `박수:1박 단가` 쉼표 목록이다 — 부호·1박 이하·30박 초과·층 초과·중복은 오류.

    차액이 아니라 **단가**라 부호를 붙이지 않고(`3:+100` 은 화면이 거부한다), 1박 단가는 위
    `판매 단가(공급 통화)` 칸이라 박수는 2 이상이다. 상한은 `season.MAX_LOS_NIGHTS`(30박)·
    `MAX_LOS_TIERS`(6층)다 — 층 하나가 (룸 × 요금제 × 인원 조합 × 날짜)를 통째로 곱하고,
    30박을 넘는 계단은 견적이 영영 집지 않는 셀만 날짜 수만큼 깐다. `비움` 은 통과.
    """
    problems = []
    for step in steps:
        value = _labeled_value(step, LOS_PRICES_FIELDS)
        if value is None or _blank(value):
            continue
        text = str(value).strip()
        seen, message = set(), None
        for part in text.split(","):
            part = part.strip()
            if not part:
                continue
            m = LOS_ENTRY_RE.match(part)
            if not m:
                message = (
                    f"{step['num']}단계: 박수별 단가 `{text}` 를 읽지 못한다 — "
                    "3:100,5:90 처럼 `박수:1박 단가` 로 적는다"
                    "(차액이 아니라 단가라 부호를 붙이지 않는다)"
                )
                break
            nights = int(m.group("nights"))
            if nights <= 1:
                message = (
                    f"{step['num']}단계: 박수별 단가 `{text}` 의 박수가 {nights} 다 — "
                    "박수는 2 이상이다(1박 단가는 위 `판매 단가(공급 통화)` 칸이다)"
                )
                break
            if nights > MAX_LOS_NIGHTS:
                message = (
                    f"{step['num']}단계: 박수별 단가 `{text}` 의 박수가 {nights} 다 — "
                    f"{MAX_LOS_NIGHTS}박까지다(그보다 긴 계단은 견적이 집지 않는 셀만 깐다)"
                )
                break
            if nights in seen:
                message = (
                    f"{step['num']}단계: 박수별 단가 `{text}` 에 {nights}박이 두 번 있다 — "
                    "박수마다 한 번만 적는다"
                )
                break
            seen.add(nights)
        if message is None and len(seen) > MAX_LOS_TIERS:
            message = (
                f"{step['num']}단계: 박수별 단가 `{text}` 의 층이 {len(seen)}개다 — "
                f"{MAX_LOS_TIERS}개까지다(층 하나가 룸 × 요금제 × 인원 조합 × 날짜를 통째로 곱한다)"
            )
        if message:
            problems.append(message)
    return problems


def find_los_without_base_price(steps):
    """`박수별 단가` 를 적었는데 `판매 단가(공급 통화)` 가 비면 오류 — 1박 층이 없는 시즌이 된다.

    2026-09-09 배포로 LOS 의 뜻이 **날짜마다 요청 박수 이하에서 가장 큰 층**으로 바뀌었고,
    이하 층이 하나도 없는 날이 체류에 끼면 **그 체류는 마감**이다(최소 층으로 물러나지 않는다).
    그래서 3박 층만 깔린 좌표는 1·2박 요청에 팔리지 않고, 1박 층이 없는 날이 하루라도 끼면
    3박 요청까지 통째로 막힌다 — `박수별 단가` 는 1박 층 **위에** 층을 더하는 칸이지 1박 층을
    대신하는 칸이 아니다(화면 사전 §16).

    폼도 막는다(`판매 단가` 는 `required=True`) — 여기서 먼저 잡는 이유는 그 거부가 담당자
    화면에서야 나오고, 그때 담당자는 지시서에 없는 숫자를 스스로 지어내야 하기 때문이다.
    """
    problems = []
    for step in steps:
        if not step["title"].startswith(SEASON_FILL_TITLE):
            continue
        los = _labeled_value(step, LOS_PRICES_FIELDS)
        if los is None or _blank(los):
            continue
        price = _field_value(step, FILL_PRICE_FIELD)
        if price is not None and not _blank(price):
            continue
        problems.append(
            f"{step['num']}단계: 박수별 단가 `{str(los).strip()}` 를 적었는데 "
            f"`{FILL_PRICE_FIELD}` 가 비어 있다 — 그 칸이 1박 층이다"
            "(1박 층이 없으면 그 좌표는 어느 박수로도 팔리지 않는다)"
        )
    return problems


def find_cell_los_nights(steps):
    """가격 셀 단계의 `박수~` 는 1~30 정수여야 한다 — 1이 「박수 무관」이다.

    시즌 채우기의 `박수별 단가` 와 달리 이 칸은 **1을 받는다**(`CellEditForm.clean_los_nights`):
    견적은 날짜마다 요청 박수 이하에서 가장 큰 층을 고르므로 1박 층은 언제나 집히는 바닥이다.
    0·음수는 화면이 거부하고, 30을 넘는 계단은 견적이 집지 않는 셀만 남긴다. `비움` 은 통과 —
    그 칸의 초깃값이 1이다.
    """
    problems = []
    for step in steps:
        if not any(step["title"].startswith(t) for t in CELL_STEP_TITLES):
            continue
        value = _field_value(step, CELL_LOS_FIELD)
        if value is None or _blank(value):
            continue
        text = strip_select(str(value)).strip()
        if CELL_LOS_VALUE_RE.match(text) is None:
            badge = CELL_LOS_BADGE_RE.match(text)
            if badge:
                problems.append(
                    f"{step['num']}단계: `{CELL_LOS_FIELD}` 가 `{text}` 다 — "
                    f"그것은 위 표의 배지 글자이고 이 칸은 숫자라 `{badge.group(1)}` 로 적는다"
                    "(러너가 숫자를 못 읽으면 박수 조건을 잃고 그 인원 조합의 첫 층을 고친다)"
                )
                continue
            problems.append(
                f"{step['num']}단계: `{CELL_LOS_FIELD}` `{text}` 를 읽지 못한다 — "
                "3 처럼 숫자만 적는다(1이 「박수 무관」이다)"
            )
            continue
        nights = int(text)
        if 1 <= nights <= MAX_CELL_LOS_NIGHTS:
            continue
        if nights < 1:
            problems.append(
                f"{step['num']}단계: `{CELL_LOS_FIELD}` 가 {nights} 다 — "
                "1 이상이다(1이 「박수 무관」이라 언제나 집히는 바닥 층이다)"
            )
        else:
            problems.append(
                f"{step['num']}단계: `{CELL_LOS_FIELD}` 가 {nights} 다 — "
                f"{MAX_CELL_LOS_NIGHTS} 이하다(그보다 긴 계단은 견적이 집지 않는다)"
            )
    return problems


def _normalized_occupancy_key(key):
    """조정 키와 인원 조합 키를 **같은 문**으로 굳힌다 — `normalize_occupancy_key` 한 곳이다.

    서버가 두 칸을 같은 `normalize_key` 로 지나게 하므로(`season._normalized_adjust_key`),
    검사기가 문자열 그대로 견주면 `A02` + `A2:+10` 처럼 **서버에서는 맞물리는** 조합을
    어긋난다고 말하고, `A02,A2` 처럼 **서버가 한 좌표로 접는** 조합은 그냥 통과시킨다.
    A-형 강제는 `find_occupancy_key_legacy` 가 따로 한다.
    """
    return normalize_occupancy_key(key)


def _occupancy_keys_of(step):
    """그 단계의 `인원 조합` 칸이 부르는 좌표들 — `(적힌 대로, 정규형)` 목록.

    칸이 두 갈래라 읽는 법도 둘이다(`find_occupancy_key_legacy` 와 같은 갈래):

    * `시즌 가격 채우기` 의 `인원 조합(선택)` 은 **텍스트**라 `A2,A3` 쉼표(·빈칸) 목록이다.
    * 가격 셀 편집 모달의 `인원 조합` 은 **셀렉트**라 `선택: A2 · 성인 2` 항목 하나다.

    셀렉트를 빈칸으로 자르면 이름 조각이 좌표로 둔갑한다 — `선택: A2 · 성인 2` 의 끝 `2` 가
    `A2` 로 정규화돼 같은 칸의 `A2` 와 **중복**으로 잡혔다(2026-09-09 실측, C-voco 68단계).
    """
    value = _labeled_value(step, OCCUPANCY_KEYS_FIELDS)
    if value is None or _blank(value):
        return []
    text = str(value).strip()
    if any(step["title"].startswith(t) for t in CELL_STEP_TITLES):
        key = _occupancy_key_of_value(text)
        return [(key, normalize_occupancy_key(key))] if key else []
    return [
        (part, normalize_occupancy_key(part))
        for part in OCCUPANCY_SPLIT_RE.split(text) if part
    ]


#: ERP `occupancy_combo` 의 세 표기와 구분자 — 글자 그대로 같다(`2A+2C` · `A2C2` · `성인 2 + 소아 2`).
ROOM_COMBO_SPLIT_RE = re.compile(r"\s*(?:[,/;\n]|\bOR\b|또는)\s*", re.IGNORECASE)
ROOM_COMBO_FORMS = (
    re.compile(r"^(\d+)\s*A(?:\s*\+?\s*(\d+)\s*C)?$"),
    re.compile(r"^A\s*(\d+)(?:\s*C\s*(\d+))?$"),
)
ROOM_COMBO_KOREAN_RE = re.compile(r"^성인\s*(\d+)\s*명?(?:\s*\+?\s*(?:소아|아동)\s*(\d+)\s*명?)?$")


def parse_room_combos(text):
    """`허용 인원 조합` 값 → `([(성인, 소아), …], 까닭)`. 비었거나 `비움` 이면 `([], None)` = 제한 없음.

    ERP `occupancy_combo.parse_combos` 와 같은 걸음이다: 구간 코드가 붙은 좌표(`A2C1_CHD`)는
    거부하고(조합은 룸에 붙고 구간은 오퍼마다 다르다), 성인 0명·같은 조합 두 번도 거부한다.
    """
    if _blank(text):
        return [], None
    combos = []
    for item in ROOM_COMBO_SPLIT_RE.split(str(text).strip()):
        item = item.strip()
        if not item:
            continue
        if "_" in item:
            return None, f"연령 구간 코드를 적지 않는다 — 아동은 머릿수만(예 2A+1C): {item}"
        match = next((m for m in (r.match(item.upper()) for r in ROOM_COMBO_FORMS) if m), None)
        match = match or ROOM_COMBO_KOREAN_RE.match(item)
        if match is None:
            return None, f"읽지 못했다 — 2A+2C, 3A 처럼 성인(A)·소아(C) 수로 적는다: {item}"
        combo = (int(match.group(1)), int(match.group(2) or 0))
        if combo[0] < 1:
            return None, f"성인은 1명 이상이다: {item}"
        if combo[0] > 20 or combo[1] > 20:
            return None, f"성인·소아는 각각 20명 이하다: {item}"
        if combo in combos:
            return None, f"같은 조합이 두 번 적혀 있다: {item}"
        combos.append(combo)
    return sorted(combos), None


def room_combo_key_allowed(combos, key):
    """좌표가 그 룸에 깔려도 되는가 — ERP `occupancy_combo.key_allowed` 와 같은 판정.

    아동 조각이 있는 키(`A2C1_CHD`)는 (성인, 조각 합)이 어느 조합의 천장 아래(성인 ≤ · 소아 ≤)면
    참이고, 아동 조각이 없는 키(`A3`)는 **머릿수 좌표**라 성인 수 ≤ 조합들의 최대 총원이면 참이다.
    조합이 없거나 키를 못 읽으면 참(ERP 도 막지 않는다).
    """
    if not combos:
        return True
    text = normalize_occupancy_key(key) or ""
    if not text or BARE_NUMBER_RE.match(text):
        return True
    adults, parts, why = _read_a_form(text)
    if why is not None or adults is None:
        return True
    if not parts:
        return adults <= max(a + c for a, c in combos)
    children = sum(count for count, _code in parts)
    return any(adults <= a and children <= c for a, c in combos)


def _room_combos_by_name(steps):
    """`룸 만들기` 단계에서 룸 이름(비교용 꼴) → 읽은 허용 인원 조합. 못 읽은 룸은 넣지 않는다."""
    out = {}
    for step in steps:
        if not step["title"].startswith(ROOM_CREATE_TITLE):
            continue
        name = (step["fields"].get(ROOM_NAME_FIELD) or "").strip()
        raw = _labeled_value(step, ROOM_COMBOS_FIELDS)
        if not name or raw is None:
            continue
        combos, why = parse_room_combos(raw)
        if why is None and combos:
            out[_fold(name)] = combos
    return out


def find_room_combo_gaps(steps):
    """`허용 인원 조합` 값이 읽히지 않거나 같은 표의 룸 인원 칸을 넘으면 오류 — ERP 폼이 저장을 막는다.

    ERP `RoomTypeForm._clean_allowed_combos` 가 같은 요청의 `최대 성인`·`최대 소아`·`최대 총원`
    과 맞춰 보고 넘는 조합을 거부한다(`occupancy_combo.limit_problems`). 칸이 `비움` 이면 보지 않는다.
    """
    problems = []
    for step in steps:
        if not step["title"].startswith(ROOM_CREATE_TITLE):
            continue
        raw = _labeled_value(step, ROOM_COMBOS_FIELDS)
        if raw is None:
            continue
        combos, why = parse_room_combos(raw)
        if why is not None:
            problems.append(f"{step['num']}단계: 허용 인원 조합을 {why}")
            continue
        limits = {}
        for field, label in (("max_adult", "최대 성인"), ("max_child", "최대 소아"), ("max_total", "최대 총원")):
            value = str(step["fields"].get(label) or "").strip()
            limits[field] = int(value) if value.isdigit() else None
        for a, c in combos:
            shown = f"{a}A+{c}C" if c else f"{a}A"
            if limits["max_adult"] is not None and a > limits["max_adult"]:
                problems.append(f"{step['num']}단계: 허용 인원 조합 {shown} 의 성인이 최대 성인({limits['max_adult']})보다 많다")
            if limits["max_child"] is not None and c > limits["max_child"]:
                problems.append(f"{step['num']}단계: 허용 인원 조합 {shown} 의 소아가 최대 소아({limits['max_child']})보다 많다")
            if limits["max_total"] is not None and a + c > limits["max_total"]:
                problems.append(f"{step['num']}단계: 허용 인원 조합 {shown} 의 인원 합이 최대 총원({limits['max_total']})보다 많다")
    return problems


def find_fill_keys_outside_room_combos(steps):
    """`시즌 가격 채우기` 에 **적은** 좌표가 그 룸의 허용 인원 조합 밖이면 오류 — ERP 가 전개 전에 거부한다.

    ERP `season.typed_keys_outside_combos` 가 그 회차를 통째로 막는다(자동으로 붙는 `A3C1_CHD`
    는 조용히 거르지만 사람이 적은 키는 막는다). 룸은 `대상 룸` 의 `<오퍼> · <룸>` 뒤 조각으로 찾는다.
    """
    by_room = _room_combos_by_name(steps)
    if not by_room:
        return []
    problems = []
    for step in steps:
        if not step["title"].startswith(SEASON_FILL_TITLE):
            continue
        for raw in target_rooms(step):
            room = _fold(raw.split("\u00b7")[-1].strip())
            combos = by_room.get(room)
            if not combos:
                continue
            outside = [shown for shown, _norm in _occupancy_keys_of(step) if not room_combo_key_allowed(combos, shown)]
            if outside:
                allowed = " / ".join(f"{a}A+{c}C" if c else f"{a}A" for a, c in combos)
                problems.append(
                    f"{step['num']}단계: 인원 조합 {', '.join(outside)} 이(가) 룸 "
                    f"{raw.split(chr(183))[-1].strip()} 의 허용 인원 조합({allowed}) 밖이다 — ERP 가 이 회차를 거부한다"
                )
    return problems


def find_occupancy_key_duplicates(steps):
    """`인원 조합(선택)` 에 **같은 좌표**가 두 번 있으면 오류 — 서버는 둘을 하나로 접는다.

    철자가 달라도 좌표는 하나다(`A02` 와 `A2`, `A2C1_TEEN_C1_CHD` 와 `A2C1_CHD_C1_TEEN`,
    `A2C1_CHD_C1_CHD` 와 `A2C2_CHD`). `parse_occupancy_keys` 가 정규화한 뒤 중복을 조용히
    접으므로 저장은 성공하고, 화면에는 두 줄을 적은 사람의 뜻과 다른 **한 좌표**만 깔린다 —
    담당자는 두 인원의 값을 넣었다고 믿는데 셀은 한 벌뿐이다.

    같은 좌표를 두 값으로 팔 생각이었다면 고칠 자리는 이 칸이 아니라 키다(성인 수를 나누거나
    아동 조각을 붙인다). 그래서 조용히 접지 않고 두 철자를 함께 보여 준다.
    """
    problems = []
    for step in steps:
        seen, said = {}, set()
        for raw, key in _occupancy_keys_of(step):
            if key in seen and key not in said:
                said.add(key)
                problems.append(
                    f"{step['num']}단계: 인원 조합의 `{seen[key]}` 와 `{raw}` 가 "
                    f"같은 좌표(`{key}`)다 — 화면이 둘을 한 좌표로 접어 셀이 한 벌만 깔린다"
                    "(둘을 따로 팔 생각이면 성인 수나 아동 조각을 달리 적는다)"
                )
            seen.setdefault(key, raw)
    return problems


def _occupancy_key_sites(step):
    """그 단계에서 좌표가 적히는 **모든 자리** — `(자리 이름, [좌표…])` 목록.

    셋이다(`find_occupancy_key_legacy` 와 같은 갈래): `인원 조합` 칸(시즌은 텍스트 목록,
    가격 셀은 셀렉트 한 항목) · `인원 조합별 조정` 칸의 키 쪽 · 가격 셀 단계의 `카드:` 줄.
    셋을 함께 보는 이유는 러너가 좌표를 **카드 줄**에서 읽고(`stay_boot.js`) 서버는 **칸**을
    읽기 때문이다 — 한 자리만 고치면 둘이 다른 행을 가리킨다.
    """
    sites = [("인원 조합", [raw for raw, _ in _occupancy_keys_of(step)])]
    adjust = _labeled_value(step, OCCUPANCY_ADJUST_FIELDS)
    if adjust is not None and not _blank(adjust):
        # 조정 칸은 **쉼표만** 가른다 — 값 쪽(`-5 %`)에 빈칸이 들어갈 수 있다.
        sites.append((
            "인원 조합별 조정",
            [part.split(":", 1)[0].strip() for part in str(adjust).split(",") if part.strip()],
        ))
    if any(step["title"].startswith(t) for t in CELL_STEP_TITLES) and not _cell_new_row_card(step):
        card_key = _cell_card_key(step)
        if card_key:
            sites.append(("카드 줄의 인원 조합", [card_key]))
    return sites


def find_occupancy_key_denormalized(steps):
    """좌표를 **서버 정규형이 아닌 철자**로 적었으면 오류 — 저장되는 글자가 달라진다.

    `normalize_key` 는 좌표를 저장 전에 다시 세운다: 구간 코드를 **알파벳순**으로 정렬하고,
    같은 코드 조각을 **합치고**, 성인 수의 앞자리 0을 떼어 낸다. 그래서 원고가 적은 글자와
    화면에 뜨는 글자가 갈린다(2026-09-09 실측):

    | 원고 | 저장·화면 |
    |---|---|
    | `A2C1_TEEN_C1_CHD` | `A2C1_CHD_C1_TEEN` |
    | `A2C1_CHD_C1_CHD` | `A2C2_CHD` |
    | `A02` | `A2` |

    **왜 오류인가.** 러너는 좌표를 `카드:` 줄의 글자로 읽어 셀 편집 표에서 그 이름의 행을
    찾는다(`stay_boot.js`) — 표에 뜨는 것은 서버가 정규화한 글자다. 원고가 `A2C1_TEEN_C1_CHD`
    라고 적으면 러너는 없는 행을 찾아간다. 사람이 화면을 볼 때도 같다: 방금 적은 좌표가
    목록에 없으니 담당자가 같은 좌표를 한 번 더 만든다.

    **유료 구간이 둘 이상인 계약에서만 나타난다** — 조각이 하나면 정렬할 것이 없다.

    모양이 이미 어긋난 좌표는 여기서 말하지 않는다(`read_occupancy_key` 가 잡는 32자 초과·
    코드 없는 `A2C1`·읽지 못하는 값) — 그 칸은 `find_occupancy_key_legacy` 의 몫이고, 두
    검사가 같은 칸을 두 줄로 말하면 담당자가 한 칸을 두 번 고치러 간다.
    """
    problems = []
    for step in steps:
        for what, keys in _occupancy_key_sites(step):
            found = []
            for raw in keys:
                text = (raw or "").strip().upper()
                if not text or read_occupancy_key(text):
                    continue  # 모양이 어긋난 좌표는 다른 문이 말한다
                normal = normalize_occupancy_key(text)
                if normal != text:
                    found.append((raw, normal))
            if not found:
                continue
            listed = " · ".join(f"`{raw}` → `{normal}`" for raw, normal in found)
            problems.append(
                f"{step['num']}단계: {what}의 좌표가 서버 정규형이 아니다 — {listed} 로 적는다"
                "(화면은 구간 코드를 알파벳순으로 다시 세우고 같은 코드를 합쳐 저장한다 · "
                "원고와 화면의 글자가 갈리면 러너가 없는 행을 찾아간다)"
            )
    return problems


def _amount_of(step, names):
    """그 단계의 금액 칸 하나를 `Decimal` 로(비었거나 못 읽으면 None).

    못 읽은 값을 여기서 말하지 않는 이유는 `find_amount_format_gaps` 가 형식으로 이미
    말하기 때문이다 — 같은 칸을 두 검사가 각자 말하면 담당자가 칸 하나를 두 번 고치러 간다.
    """
    value = _labeled_value(step, names)
    if value is None or _blank(value):
        return None
    return _amount_value(str(value))


def _amount_value(text):
    """금액 글자 하나 → `Decimal`(못 읽으면 None). 천 단위 쉼표는 떼고 읽는다."""
    token = strip_select(str(text)).strip()
    if not AMOUNT_VALUE_RE.match(token):
        return None
    try:
        return decimal.Decimal(token.replace(",", ""))
    except decimal.InvalidOperation:
        return None


def _adjusted(base, sign, digits, percent):
    """조정 한 칸을 금액 하나에 건다 — `season.PlanAdjust.apply` 와 같은 계산이다."""
    value = decimal.Decimal(digits) * (decimal.Decimal(-1) if sign == "-" else decimal.Decimal(1))
    if percent:
        return base * (decimal.Decimal(100) + value) / decimal.Decimal(100)
    return base + value


def _adjust_bases(step):
    """그 전개가 조정을 걸 **기준 금액들** — `(칸 이름, 값)` 목록.

    ERP 는 `fill_amount_matrix` 로 판매 단가·정가·공급 원가 셋에 같은 조정을 함께 걸고
    (`season._AMOUNT_LABELS`), `fill_los_matrix` 가 박수 층마다 그 계산을 다시 돈다 — 층의
    1박 단가도 같은 조정을 받는 기준가다. 그래서 셋과 층을 함께 세운다. 못 읽는 값은
    빼 둔다(`find_amount_format_gaps` 가 형식으로 말한다).
    """
    bases = []
    for label, names in ADJUST_AMOUNT_FIELDS:
        amount = _amount_of(step, names)
        if amount is not None:
            bases.append((label, amount))
    los = _labeled_value(step, LOS_PRICES_FIELDS)
    if los is not None and not _blank(los):
        for part in str(los).split(","):
            m = LOS_ENTRY_RE.match(part.strip())
            if m is None:
                continue
            amount = _amount_value(m.group("price"))
            if amount is not None:
                bases.append((f"{m.group('nights')}박 층의 1박 단가", amount))
    return bases


def _plan_adjust_of(step):
    """그 단계의 `기준 요금제 대비 조정` — `(부호, 숫자, 퍼센트 여부)` 또는 None(없거나 못 읽음).

    인원 조정이 **그 위에** 얹히므로(`fill_amount_matrix`: 요금제 조정 먼저, 인원 조정 나중)
    인원 조정 검사도 이 값을 알아야 서버와 같은 금액을 본다.
    """
    value = _labeled_value(step, PLAN_ADJUST_FIELDS)
    if value is None or _blank(value):
        return None
    m = ADJUST_VALUE_RE.match(str(value).strip())
    return m.groups() if m else None


def find_plan_adjust_gaps(steps):
    """`기준 요금제 대비 조정(선택)` — 부호 필수 · 요금제를 고른 전개에서만 · 결과가 음수면 오류.

    셋 다 화면이 막는 자리인데 종전 검사기는 이 칸을 **아예 보지 않았다**(2026-09-09 Codex
    리뷰 6): `기준 요금제 대비 조정=8` 에 요금제를 비운 원고가 `ALL OK` 로 나갔고, 담당자는
    그 단계 화면에서야 막혔다.

    * **부호 필수** — 이 칸은 차액이라 부호가 문법의 일부다(`season.parse_plan_adjust`).
      `8` 은 "8 비싸게" 가 아니라 읽지 못하는 값이다. 일괄 경로에는 되돌리기가 없어서, 부호를
      기본값으로 정해 주는 대신 거부하는 쪽을 골랐다.
    * **요금제 필수** — 조정은 고른 요금제 중 **기준이 아닌 것**에만 걸린다. 요금제를 비우면
      좌표가 룸별 기준 요금제 한 곳뿐이라 이 칸이 아무 데도 닿지 않는다: 「조정은 요금제를
      고른 전개에서만 쓰입니다 — 요금제를 고르거나 이 칸을 비워주세요」.
    * **음수 금지** — 정률은 `-100%` 가 하한이고(그 아래는 값이 음수다), 정액은 판매가·정가·
      원가·박수 층 중 하나라도 결과가 0 미만이면 `adjusted_amounts` 가 깔기 전에 막는다.
    """
    problems = []
    for step in steps:
        if not step["title"].startswith(SEASON_FILL_TITLE):
            continue
        value = _labeled_value(step, PLAN_ADJUST_FIELDS)
        if value is None or _blank(value):
            continue
        text = str(value).strip()
        m = ADJUST_VALUE_RE.match(text)
        if m is None:
            problems.append(
                f"{step['num']}단계: 기준 요금제 대비 조정 `{text}` 의 조정 값에 부호가 없다 — "
                "-8(8 싸게) · +12(12 비싸게) · -5% 처럼 부호를 붙인다(차액이라 부호가 문법이다)"
            )
            continue
        sign, digits, percent = m.groups()
        message = _adjust_amount_problem(step, "기준 요금제 대비 조정", text, sign, digits, percent)
        if message:
            problems.append(message)
            continue
        plans = _labeled_value(step, RATE_PLAN_FIELDS)
        if plans is None or _blank(plans):
            problems.append(
                f"{step['num']}단계: 기준 요금제 대비 조정 `{text}` 을 적었는데 요금제가 비어 있다 — "
                "조정은 요금제를 고른 전개에서만 쓰인다"
                "(요금제 칸을 채우거나 조정을 비운다 · 비우면 룸별 기준 요금제 한 곳에만 깔려 "
                "이 칸이 아무 데도 닿지 않는다)"
            )
    return problems


def _adjust_amount_problem(step, what, shown, sign, digits, percent, extra=()):
    """조정 한 칸이 금액을 음수로 만드는지 — 문제 한 줄(없으면 None).

    `extra` 는 이 조정 **위에** 이미 얹힌 조정이 만든 기준가다(요금제 조정 뒤의 인원 조정).
    """
    value = decimal.Decimal(digits) * (decimal.Decimal(-1) if sign == "-" else decimal.Decimal(1))
    if percent and value < ADJUST_PERCENT_MIN:
        return (
            f"{step['num']}단계: {what} `{shown}` 의 정률이 -100% 보다 작다 — "
            "화면이 「정률 조정은 -100% 보다 작을 수 없습니다 — 가격이 음수가 됩니다」로 막는다"
        )
    for label, base in list(_adjust_bases(step)) + list(extra):
        result = _adjusted(base, sign, digits, percent)
        if result < 0:
            return (
                f"{step['num']}단계: {what} `{shown}` 을 걸면 {label}가 음수({result})가 된다 — "
                f"기준가 {base} 에 그 조정을 걸 수 없다(화면이 깔기 전에 막는다)"
            )
    return None


def find_occupancy_adjust_gaps(steps):
    """`인원 조합별 조정(선택)` — 부호 필수 · `인원 조합(선택)` 에 있는 키만 · 같은 키 한 번 ·
    정률 -100% 이상 · 결과가 음수가 아닐 것.

    이 칸은 위 단가 대비 **차액**이라 부호가 문법의 일부다(`season.parse_plan_adjust` —
    `A3:8` 은 "8 비싸게" 가 아니라 읽지 못하는 값이다). 그리고 조정은 좌표 위에 얹히는 값이라
    인원 조합 칸에 없는 키를 적으면 그 줄은 **아무 좌표에도 닿지 않는다** — 저장은 성공하고
    화면에는 아무 일도 일어나지 않으므로 `occupancy_amounts` 가 이름을 대고 막는다.

    값의 **크기**도 본다(2026-09-09 Codex 리뷰 6 — 종전에는 부호만 보고 넘겼다): 정률은
    `-100%` 가 하한이고(그 아래는 가격이 음수다), 정액은 기준가에 걸어 본 결과가 0 미만이면
    `adjusted_amounts` 가 깔기 전에 막는다 — 기준가 8500에 `A1:-9000` 이 그 자리였다.
    기준가는 요금제 조정을 **먼저 얹은** 값이다(`fill_amount_matrix` 의 순서 — 정액끼리는
    순서가 결과를 바꾸지 않지만 정률이 끼면 바꾼다).

    키를 견주는 자리는 `normalize_occupancy_key` 한 문을 지난다 — 서버가 두 칸을 같은
    `normalize_key` 로 지나게 하므로(`season._normalized_adjust_key`) `인원 조합=A02` 에
    `조정=A2:+10` 은 **맞물리는** 조합이다.

    좌표의 **모양**은 여기서 보지 않는다(`find_occupancy_key_legacy` 의 몫이다) — 두 검사가
    같은 값을 두 줄로 말하면 담당자가 칸 하나를 두 번 고치러 간다.
    """
    problems = []
    for step in steps:
        text = _labeled_value(step, OCCUPANCY_ADJUST_FIELDS)
        if text is None or _blank(text):
            continue
        text = str(text).strip()
        keys_value = _labeled_value(step, OCCUPANCY_KEYS_FIELDS)
        laid = [key for _, key in _occupancy_keys_of(step)]
        if not laid:
            problems.append(
                f"{step['num']}단계: 인원 조합별 조정 `{text}` 을 적었는데 인원 조합이 비어 있다 — "
                "조정은 인원 조합을 적은 전개에서만 걸린다(인원 조합 칸을 채우거나 조정을 비운다)"
            )
            continue
        # 인원 조정은 요금제 조정 **위에** 얹힌다 — 그 순서로 계산해야 서버와 같은 금액을 본다.
        stacked = []
        plan = _plan_adjust_of(step)
        if plan is not None:
            stacked = [
                (f"요금제 조정을 얹은 {label}", _adjusted(base, *plan))
                for label, base in _adjust_bases(step)
            ]
        message, seen, missing = None, set(), []
        for chunk in text.split(","):
            entry = chunk.strip()
            if not entry:
                continue
            m = OCCUPANCY_ADJUST_ENTRY_RE.match(entry)
            if m is None:
                message = (
                    f"{step['num']}단계: 인원 조합별 조정 `{text}` 를 읽지 못한다 — "
                    "A3:+14,A4:+26 처럼 `키:조정` 으로 적는다"
                )
                break
            key, amount = _normalized_occupancy_key(m.group(1)), m.group(2).strip()
            value = ADJUST_VALUE_RE.match(amount)
            if value is None:
                message = (
                    f"{step['num']}단계: 인원 조합별 조정 `{entry}` 의 조정 값에 부호가 없다 — "
                    "+14(14 비싸게) · -8(8 싸게) · -5% 처럼 부호를 붙인다(차액이라 부호가 문법이다)"
                )
                break
            message = _adjust_amount_problem(
                step, "인원 조합별 조정", entry, *value.groups(), extra=stacked
            )
            if message:
                break
            if key in seen:
                message = (
                    f"{step['num']}단계: 인원 조합별 조정 `{text}` 에 `{key}` 가 두 번 있다 — "
                    "어느 쪽을 쓸지 정해지지 않아 화면이 거부한다"
                )
                break
            seen.add(key)
            if key not in laid:
                missing.append(key)
        if message is None and missing:
            message = (
                f"{step['num']}단계: 인원 조합별 조정의 키 "
                f"{' · '.join(f'`{key}`' for key in missing)} 가 "
                f"인원 조합 칸(`{str(keys_value).strip()}`)에 없다 — "
                "그 조정은 아무 좌표에도 닿지 않는다(키를 인원 조합에 더하거나 조정을 뺀다)"
            )
        if message:
            problems.append(message)
    return problems


def _decimal_shape(amount):
    """`Decimal` 하나의 `(총 자릿수, 소수 자릿수)` — Django `DecimalValidator` 와 **같은 셈**이다.

    자릿수를 글자로 세면 안 된다: `1e3` 도 `0.010` 도 화면은 지수와 자릿수 튜플로 센다
    (`1.5E+3` 은 소수가 0자리고 총 4자리다). 셈이 갈리면 검사기가 통과시킨 값이 화면에서 막힌다.
    """
    digit_tuple, exponent = amount.as_tuple()[1:]
    if exponent >= 0:
        return len(digit_tuple) + exponent, 0
    if abs(exponent) > len(digit_tuple):
        return abs(exponent), abs(exponent)
    return len(digit_tuple), abs(exponent)


def _amount_format_problem(step, label, text, limits):
    """금액 한 칸이 서버 `DecimalField` 규칙에 맞는지 — 문제 한 줄(없으면 None).

    셋을 본다: **숫자인가 · 0 이상인가 · 자릿수가 상한 안인가**. 종전 검사기는 이 칸의 값을
    아예 읽지 않아 `판매 단가=-1` · `아동 추가 금액=abc` 가 `ALL OK` 로 나갔다(2026-09-09
    Codex 리뷰 7) — 담당자는 그 단계 화면에서야 막히고, 그 자리에서 지시서에 없는 숫자를
    스스로 지어내야 한다.
    """
    max_digits, max_places = limits
    amount = _amount_value(text)
    if amount is None:
        return (
            f"{step['num']}단계: `{label}` 의 값 `{text}` 를 읽지 못한다 — 금액 칸이라 숫자만 받는다"
            "(화면이 「숫자로 입력해주세요」로 막는다)"
        )
    if amount < 0:
        return (
            f"{step['num']}단계: `{label}` 의 값이 `{text}` 다 — 금액은 0보다 작을 수 없다"
            "(깎는 값은 조정 칸이 따로 있다)"
        )
    digits, places = _decimal_shape(amount)
    if places > max_places:
        return (
            f"{step['num']}단계: `{label}` `{text}` 의 소수 자릿수가 {places}자리다 — "
            f"{max_places}자리까지다(화면이 「전체 유효자리 개수가 {max_places} 개를 넘지 "
            "않도록 해주세요」로 막는다)"
        )
    if digits > max_digits:
        return (
            f"{step['num']}단계: `{label}` `{text}` 의 자릿수가 {digits}자리다 — "
            f"{max_digits}자리까지다(화면이 「전체 자릿수가 {max_digits} 개를 넘지 않도록 "
            "해주세요」로 막는다)"
        )
    whole = digits - places
    if whole > max_digits - max_places:
        return (
            f"{step['num']}단계: `{label}` `{text}` 의 소수점 앞이 {whole}자리다 — "
            f"{max_digits - max_places}자리까지다(소수 {max_places}자리를 뺀 자리만 쓴다)"
        )
    return None


def find_amount_format_gaps(steps):
    """금액 칸의 **형식**과 **정가 관계**를 본다 — 화면이 거부하는 값을 원고에서 먼저 잡는다.

    보는 칸은 `판매 단가(공급 통화)` · `정가` · `공급 원가` · `아동 추가 금액 — <노출명>` ·
    `박수별 단가` 의 층 단가다. 규칙의 정본은 ERP 폼의 `DecimalField` 이고, 상한은
    `AMOUNT_FIELD_LIMITS` 가 옮겨 둔다.

    관계는 둘이다 — **정가 ≥ 판매가** 와 **정가 ≥ 각 박수 층 단가**:

    * 정가(취소선)가 판매가보다 싸면 고객 화면에서 할인이 **거꾸로** 그려진다. 시즌 채우기
      폼과 셀 편집 폼이 같은 규칙으로 막는다(「정가는 판매가보다 작을 수 없습니다」).
    * 정가는 층이 갈리지 않는다 — 모든 층이 1박의 정가를 쓴다. 그래서 어느 층의 단가라도
      정가보다 비싸면 그 층에서만 할인이 거꾸로 그려지는데, 화면에는 1박 줄만 보여 담당자가
      원인을 못 찾는다(「정가보다 비싼 박수 단가가 있습니다」).

    `자동 입력됨`(읽기 전용 아동 칸)은 값이 아니라 상태라 건너뛴다 —
    `find_child_extra_value_gaps` 가 그 줄의 옳고 그름을 따로 말한다.
    """
    problems = []
    for step in steps:
        for name, value in step["rows"]:
            label = name.strip()
            if _blank(value) or str(value).strip().startswith(AGE_BAND_AUTO_VALUE):
                continue
            limits = AMOUNT_FIELD_LIMITS.get(label)
            if limits is None and CHILD_EXTRA_LABEL_RE.match(label):
                limits = CHILD_EXTRA_LIMITS
            if limits is None:
                continue
            message = _amount_format_problem(step, label, str(value).strip(), limits)
            if message:
                problems.append(message)
        problems.extend(_price_relation_problems(step))
    return problems


def _price_relation_problems(step):
    """`정가 ≥ 판매가` · `정가 ≥ 각 박수 층 단가` — 어긋난 줄들."""
    original = _amount_of(step, ("정가(취소선, 선택)", "정가(취소선)", "정가"))
    if original is None:
        return []
    problems = []
    price = _amount_of(step, ("판매 단가(공급 통화)", "판매 단가", "판매가"))
    if price is not None and original < price:
        problems.append(
            f"{step['num']}단계: 정가 {original} 가 판매가 {price} 보다 싸다 — "
            "화면이 「정가는 판매가보다 작을 수 없습니다」로 막는다"
            "(고객 화면에서는 할인이 거꾸로 그려진다)"
        )
    los = _labeled_value(step, LOS_PRICES_FIELDS)
    if los is None or _blank(los):
        return problems
    over = []
    for part in str(los).split(","):
        m = LOS_ENTRY_RE.match(part.strip())
        if m is None:
            continue
        amount = _amount_value(m.group("price"))
        if amount is not None and amount > original:
            over.append(f"{m.group('nights')}박")
    if over:
        problems.append(
            f"{step['num']}단계: 박수별 단가에 정가 {original} 보다 비싼 층이 있다"
            f"({' · '.join(over)}) — 화면이 「정가보다 비싼 박수 단가가 있습니다」로 막는다"
            "(정가는 층이 갈리지 않아 모든 층이 1박의 정가를 쓴다)"
        )
    return problems


def _occupancy_key_of_value(value):
    """**셀렉트 칸**의 값에서 좌표 키 하나를 뽑는 유일한 문(門).

    `선택: A2C1_CHD · 성인 2 · 소아 1` → `A2C1_CHD` · `A2 · 성인 2` → `A2` ·
    `선택: 인원 무관 단일가` → `""` · `비움` → `""` · 맨 `A2` → `A2`(옛 원고 호환).

    가격 셀 편집 모달의 `인원 조합` 은 텍스트가 아니라 `<select>` 라(`_calendar_cell_edit.html`)
    지시서는 표기 규칙대로 `선택: <옵션 글자 그대로>` 로 적고, 옵션 글자는 **키가 앞**이다
    (화면 사전 §18). 좌표를 읽는 자리는 모두 이 함수를 지나야 서로 어긋나지 않는다 —
    `find_occupancy_key_legacy` · `find_cell_step_occupancy_mismatch` ·
    `find_cell_step_without_filled_coordinate` 가 이것 하나를 쓴다.

    `시즌 가격 채우기` 의 `인원 조합(선택)` 은 **텍스트**라 `A2,A3` 쉼표 목록 그대로다 —
    거기서 ` · ` 로 자르면 안 되므로 그 값은 이 문을 지나지 않는다.
    """
    if _blank(value):
        return ""
    token = strip_select(str(value)).split("\u00b7")[0].strip()
    if _blank(token) or _fold(token) in BLANK_KEY_WORDS:
        return ""
    return token


def _key_text(key):
    """좌표 키를 사람 말로 — 빈 키는 `인원 무관 단일가 행`."""
    return "인원 무관 단일가 행" if not key else f"인원 조합 `{key}` 행"


def _cell_new_row_card(step):
    """그 단계의 카드가 새 행을 만드는 `인원별 · 박수별 가격 추가` 표인가."""
    line = head(step, "카드") or ""
    return any(name in line for name in CELL_NEW_ROW_CARDS)


def _cell_card_key(step):
    """가격 셀 단계의 **카드 줄**이 부르는 좌표(`""` = 인원 무관 단일가 · 좌표 절이 없어도 무관)."""
    line = head(step, "카드") or ""
    m = CELL_CARD_KEY_RE.search(line.strip())
    return _occupancy_key_of_value(m.group("key")) if m else ""


def _cell_step_key(step):
    """가격 셀 단계가 실제로 가리키는 좌표 — 새 행 표는 칸(셀렉트)이, 나머지는 카드 줄이 정한다."""
    if _cell_new_row_card(step):
        return _occupancy_key_of_value(_field_value(step, CELL_OCCUPANCY_FIELD))
    return _cell_card_key(step)


def _cell_card_room(step):
    """가격 셀 단계 카드의 `<오퍼> · <룸>` 에서 (오퍼, 룸). 못 읽으면 ("", "")."""
    card = card_name(step) or ""
    if "\u00b7" not in card:
        return "", card.strip()
    offer, room = card.rsplit("\u00b7", 1)
    return offer.strip(), room.strip()


def _fill_rooms(step):
    """`시즌 가격 채우기` 단계가 덮는 룸 이름들(비교용 꼴) — `대상 룸` 과 제목의 `× <룸>` 둘 다 본다."""
    rooms = set()
    for raw in target_rooms(step):
        name = raw.split("\u00b7")[-1].strip()  # `<오퍼> · <룸>` 이면 뒤 조각이 룸이다
        if name:
            rooms.add(_fold(name))
    subject = step_subject(step["title"]) or ""
    if "\u00d7" in subject:
        rooms.add(_fold(subject.split("\u00d7")[-1]))
    return rooms


def find_cell_step_occupancy_mismatch(steps):
    """가격 셀 단계의 `카드:` 줄과 `인원 조합` 칸이 다른 행을 부르면 오류.

    러너는 칸이 아니라 **카드 줄**에서 좌표를 읽는다(`stay_boot.js`) — 좌표 절을 빼고
    `` × `조식 포함` 행 `` 으로만 적으면 칸에 `A2` 를 적어 두어도 러너는 `인원 무관 단일가`
    행을 연다. 사람이 읽는 칸과 러너가 읽는 카드 줄이 같은 키를 불러야 한다.

    새 행을 만드는 `인원별 · 박수별 가격 추가` 표는 카드에 좌표 절이 없는 것이 정본이라
    건너뛴다(그 좌표는 표 안의 셀렉트가 정한다).
    """
    problems = []
    for step in steps:
        if not any(step["title"].startswith(t) for t in CELL_STEP_TITLES):
            continue
        if _cell_new_row_card(step):
            continue
        value = _field_value(step, CELL_OCCUPANCY_FIELD)
        if value is None:
            continue
        card_key = _cell_card_key(step)
        field_key = _occupancy_key_of_value(value)
        if _fold(card_key) == _fold(field_key):
            continue
        shown = "비었다" if not field_key else f"`{field_key}` 다"
        problems.append(
            f"{step['num']}단계: 카드 줄은 {_key_text(card_key)}을 가리키는데 "
            f"`{CELL_OCCUPANCY_FIELD}` 은 {shown} — "
            "러너는 카드 줄에서 좌표를 읽으므로 둘이 같은 키를 불러야 한다"
        )
    return problems


def find_cell_step_without_filled_coordinate(steps):
    """가격 셀 단계의 좌표가 그 룸의 `시즌 가격 채우기` 가 깐 좌표와 어긋나면 오류.

    채우기가 `인원 조합(선택)` 에 `A2` 를 적으면 그 룸의 셀은 `A2` 에 깔리고 **인원 무관 단일가
    행은 만들어지지 않는다** — 그런데도 셀 단계가 빈 좌표를 가리키면 없는 행을 고치라는 단계가
    되고, 새로 만들면 아무도 팔지 않는 좌표가 하나 더 생긴다(견적은 `A2` 를 먼저 집는다).
    반대로 채우기가 전부 비었는데 셀 단계가 `A2` 를 부르면 그 좌표가 아예 깔리지 않는다.

    룸은 셀 단계 카드의 `<오퍼> · <룸>` 과 채우기의 `대상 룸`·제목(`× <룸>`)으로 잇고, 오퍼를
    읽을 수 있으면 오퍼까지 맞춘다. 한 룸의 채우기가 **전부 같은 쪽**일 때만 말한다 — 섞여
    있으면 근거가 모자라 건너뛴다.
    """
    fills = _season_fill_steps(steps)
    if not fills:
        return []
    problems = []
    for step in steps:
        if not any(step["title"].startswith(t) for t in CELL_STEP_TITLES):
            continue
        offer, room = _cell_card_room(step)
        if not room:
            continue
        folded = _fold(room)
        mates = [
            fill for fill, own in fills
            if folded in _fill_rooms(fill)
            and (not offer or own is None or _fold(own) == _fold(offer))
        ]
        if not mates:
            continue
        modes = {
            bool(_occupancy_key_of_value(_labeled_value(fill, OCCUPANCY_KEYS_FIELDS)))
            for fill in mates
        }
        if len(modes) != 1:
            continue
        keyed = modes.pop()
        key = _cell_step_key(step)
        if keyed == bool(key):
            continue
        if keyed:
            laid = str(_labeled_value(mates[0], OCCUPANCY_KEYS_FIELDS) or "").strip()
            problems.append(
                f"{step['num']}단계: {_key_text(key)}을 가리키는데 그 룸(`{room}`)의 "
                f"`{SEASON_FILL_TITLE}` 는 `{laid}` 로 깐다 — 그 행은 만들어지지 않는다"
            )
        else:
            problems.append(
                f"{step['num']}단계: {_key_text(key)}을 가리키는데 그 룸(`{room}`)의 "
                f"`{SEASON_FILL_TITLE}` 는 인원 조합을 비웠다 — 그 좌표는 깔리지 않는다"
            )
    return problems


def find_audience_only_names(steps):
    """`부가옵션 만들기` · `부과금 추가` 의 `이름` 이 **대상만** 적혀 있으면 오류.

    `소아 (만6~11세)` 처럼 파는 물건이 빠진 이름은 고객 화면에서 "아이를 따로 산다" 로 읽힌다.
    하프보드 소아 식사면 `하프보드 소아 (만6~11세)` 처럼 **무엇을 파는지**를 앞에 적는다.
    (방에서 자는 아이 자체는 부가옵션이 아니라 `연령 구간` 이고, 그 아이의 1박 요금은
    `시즌 가격 채우기` 의 `아동 추가 금액 — <노출명>` 이다 — `find_child_lodging_addon`.)
    """
    problems = []
    for step in steps:
        if not any(step["title"].startswith(t) for t in ADDON_STEP_TITLES):
            continue
        name = (step["fields"].get("이름") or "").strip()
        if name and AUDIENCE_ONLY_NAME_RE.match(name):
            problems.append(
                f"{step['num']}단계: 부가옵션 이름이 대상만 적혀 있다({name}) — "
                "무엇을 파는지 앞에 적는다(예: 하프보드 소아)"
            )
    return problems


def find_extra_bed_optional_rules(steps):
    """엑스트라베드 부가옵션의 `의무 규칙` 이 `의무 아님` 이면 경고.

    계약서가 "기준 인원 외 성인 추가 시 엑스트라베드 추가 필수" 라고 하면 그 침대는 고객이
    뺄 수 없다 — `기준 성인 초과 시 의무 (엑스트라베드)` 로 둬야 세 번째 성인이 침대 없이
    들어가지 않는다. 계약서가 정말 선택으로 파는 침대도 있으므로 경고로만 알린다.
    """
    problems = []
    for step in steps:
        if not step["title"].startswith(ADDON_CREATE_TITLE):
            continue
        name = (step["fields"].get("이름") or "").strip()
        if not EXTRA_BED_NAME_RE.search(name):
            continue
        rule = strip_select(_labeled_value(step, MANDATORY_KIND_FIELDS) or "")
        if rule.startswith(ADDON_RULE_OPTIONAL):
            problems.append(
                f"{step['num']}단계: 엑스트라베드 의무 규칙이 `{ADDON_RULE_OPTIONAL}` — "
                f'계약서에 "추가 시 필수" 문장이 있으면 `{ADDON_RULE_OVER_ADULT}`'
            )
    return problems


def _fill_adjustments(step):
    """`인원 조합별 조정(선택)` → {키: (부호, 수, 퍼센트 여부)}. 못 읽는 조각은 뺀다(꼴은 `find_occupancy_key_forms` 가 본다)."""
    raw = next((step["fields"].get(name) for name in OCCUPANCY_ADJUST_FIELDS if step["fields"].get(name)), "") or ""
    out = {}
    for part in raw.split(","):
        key, _, value = part.partition(":")
        m = ADJUST_VALUE_RE.match(value.strip())
        if key.strip() and m:
            out[_normalized_occupancy_key(key)] = m.groups()
    return out


def find_extra_bed_double_charge(steps):
    """기준 성인 초과 의무 엑스트라베드와 (기준+1)명 칸의 웃돈이 한 오퍼에 같이 있으면 계약서와 대조하도록 경고한다.

    ERP 는 성인이 객실 `기준 성인` 을 넘으면 그 부가옵션을 견적에 스스로 붙인다(넘은 수만큼). 같은 객실의 `시즌 가격 채우기` 가
    기준 조합과 (기준+1)명 조합을 둘 다 만들고 후자를 더 비싸게 깔면 추가 성인은 칸의 차액과 옵션 값을 둘 다 낸다.
    ERP 부가옵션 패널도 같은 경고를 낸다. 계약서에 별도 요금 두 개가 있을 수 있어 경고로만 알린다.
    옵션의 적용 객실(연결 룸 · 적용 범위)은 보지 않는다 — 오퍼 단위로 넓게 본다.
    """
    bases = {}
    for step in steps:
        if step["title"].startswith(ROOM_CREATE_TITLE):
            name = (step["fields"].get(ROOM_NAME_FIELD) or "").strip()
            base = (step["fields"].get("기준 성인") or "").strip()
            if name and base.isdigit() and int(base) > 0:
                bases[name] = int(base)
    fills = _season_fill_steps(steps)
    problems = []
    for step in steps:
        rule = strip_select(_labeled_value(step, MANDATORY_KIND_FIELDS) or "")
        if not step["title"].startswith(ADDON_CREATE_TITLE) or not rule.startswith(ADDON_RULE_OVER_ADULT):
            continue
        offer = strip_select(step["fields"].get("오퍼") or "")
        name = (step["fields"].get("이름") or "").strip()
        for fill in _fills_of_offer(fills, offer):
            adjust = _fill_adjustments(fill)
            planned_keys = {key for _, key in _occupancy_keys_of(fill)}
            # `체크: Deluxe Garden` · `<오퍼> · <룸>` 둘 다 — 룸 이름은 끝 조각이다
            rooms = {re.sub(r"^체크\s*[:：]\s*", "", room).split("\u00b7")[-1].strip() for room in target_rooms(fill)}
            # 판매 단가와 박수별 판매 단가에만 비교한다. 인원 조정은 요금제 조정 뒤에 붙으며,
            # 정액과 정률이 섞이면 실제 단가에 적용해야 두 인원 칸의 차이를 알 수 있다.
            sales = [value for label, value in _adjust_bases(fill) if label == "판매 단가" or "박 층" in label]
            plan = _plan_adjust_of(fill)
            if plan:
                sales += [_adjusted(base, *plan).quantize(decimal.Decimal(".01"), rounding=decimal.ROUND_HALF_UP)
                          for base in sales]

            def cell_amount(base, key):
                change = adjust.get(key)
                return (_adjusted(base, *change).quantize(decimal.Decimal(".01"), rounding=decimal.ROUND_HALF_UP)
                        if change else base)

            raised = []
            for room in sorted(rooms):
                base = bases.get(room)
                if base is None:
                    continue
                base_key, extra_key = f"A{base}", f"A{base + 1}"
                if {base_key, extra_key} <= planned_keys and any(
                    cell_amount(price, extra_key) > cell_amount(price, base_key) for price in sales
                ):
                    raised.append(f"{room} {extra_key}")
            if raised:
                problems.append(
                    f"{step['num']}단계 부가옵션 `{name}` 은 성인이 객실 기준을 넘으면 견적에 저절로 붙는데, {fill['num']}단계가 "
                    f"{', '.join(raised)} 칸을 기준 칸보다 비싸게 채운다. 같은 비용을 두 번 받는지 계약서와 대조한다. "
                    "같은 비용은 한 곳에만 두고, 별도 요금은 각 청구 단위에 맞는 칸에 둔다"
                )
    return problems


def find_child_policy_without_age_band(steps):
    """아이가 보이는데 `연령 구간 만들기` 단계가 하나도 없으면 경고. 두 가지를 함께 본다.

    - 부가옵션·혜택 글에 "정원 내 소아·유아 무료 투숙(쉐어베드)" 처럼 **방에서 잔다**는 말이 있다
    - 부가옵션 `이름` 이 아이를 대상으로 한다(`하프보드 소아`) — 파는 것이 식사라도 그 아이를
      인원으로 고를 수 없으면 아무도 그 부가옵션을 살 수 없다

    아이는 `연령 구간` 으로 넣어야 고객 화면 인원 선택기에 소아·유아가 서고, 방에서 자는 아이의
    1박 요금은 그 다음 `시즌 가격 채우기` 의 `아동 추가 금액 — <노출명>` 이 정한다(§D-1).
    한 단계에서 둘 다 걸려도 한 번만 알린다.
    """
    if any(step["title"].startswith(AGE_BAND_TITLE) for step in steps):
        return []
    problems = []
    for step in steps:
        if not any(kind in step["title"] for kind in CHILD_POLICY_STEP_TITLES):
            continue
        text = " ".join([step["title"]] + [str(v) for v in step["fields"].values()])
        name = (step["fields"].get("이름") or "").strip()
        sleeps = bool(CHILD_AUDIENCE_RE.search(text) and CHILD_STAY_RE.search(text))
        child_named = bool(
            step["title"].startswith(ADDON_CREATE_TITLE) and CHILD_AUDIENCE_RE.search(name)
        )
        if not (sleeps or child_named):
            continue
        problems.append(
            f"{step['num']}단계: 아동 정책이 보이는데 연령 구간 단계가 없다 — "
            "계약서의 아동 정책은 연령 구간으로 넣는다"
        )
    return problems


def _is_gala(step):
    """단계 제목·`이름` 칸에 갈라디너·컴펄서리 디너로 읽히는 말이 있는가."""
    name = (step["fields"].get("이름") or "").strip()
    return bool(GALA_NAME_RE.search(f"{step['title']} {name}"))


def find_gala_addons(steps):
    """갈라디너를 `부가옵션 만들기` 로 넣으면 오류 — 고객이 빼 버릴 수 있다.

    계약이 물리는 컴펄서리 디너는 **의무 부과금 하나**다(인당·정액·적용 날짜·연령별 단가).
    부가옵션은 고객이 고를 때만 붙으므로 그 돈이 청구되지 않는다. 계약서가 `선택`·`optional`
    이라고 못 박은 디너만 부가옵션이고, 그때는 이름 끝에 `(선택)` 을 붙여 그 사실을 남긴다.
    `숙박 N박 이상일 때만` 에 값이 있는 부가옵션은 고객이 날을 고르는 N박 조건 디너라 부과금으로 담을 수 없어 넘긴다.
    """
    problems = []
    for step in steps:
        if not step["title"].startswith(ADDON_CREATE_TITLE) or not _is_gala(step):
            continue
        name = (step["fields"].get("이름") or "").strip()
        if GALA_OPTIONAL_MARK in name or GALA_OPTIONAL_MARK in step["title"]:
            continue
        if not _blank(_labeled_value(step, MIN_STAY_FIELDS)):
            continue
        problems.append(
            f"{step['num']}단계: 갈라디너는 의무 부과금(인당·정액·적용 날짜·연령별 단가)로 넣는다 — "
            "계약서가 선택이라고 명시한 경우만 부가옵션이며 그때는 이름에 (선택) 을 붙인다"
        )
    return problems


def find_min_stay_rule_gaps(steps):
    """부가옵션의 `숙박 N박 이상일 때만` 이 ERP 가 받는 모양인지 — 아니면 오류(화면이 저장을 거절하거나 칸이 없다).

    - 값은 2~99의 정수다.
    - `적용 방식` 이 `일자선택` 인 부가옵션에만 저장된다.
    - 칸은 `의무 규칙` 이 전 숙박일 의무일 때만 보인다 — 아니면 러너가 칸을 못 찾는다.
    """
    problems = []
    for step in steps:
        value = (_labeled_value(step, MIN_STAY_FIELDS) or "").strip()
        if not step["title"].startswith(ADDON_CREATE_TITLE) or _blank(value):
            continue
        where = f"{step['num']}단계: `{ADDON_MIN_STAY_FIELD}`"
        if not re.fullmatch(r"0*(?:[2-9]|[1-9][0-9])", value):
            problems.append(f"{where} 에는 2~99 사이의 정수를 넣는다(입력값 {value})")
        if not strip_select(_labeled_value(step, APPLY_TYPE_FIELDS) or "").startswith(ADDON_PER_DATE):
            problems.append(f"{where} 은 `{ADDON_APPLY_FIELD}` 이 `일자선택 (원하는 날만 — 조식)` 인 부가옵션에만 쓴다 — 화면이 거절한다")
        if strip_select(_labeled_value(step, MANDATORY_KIND_FIELDS) or "") != ADDON_ALL_NIGHTS_RULE:
            problems.append(f"{where} 칸은 `{ADDON_RULE_FIELD}` 이 `전 숙박일 의무`일 때만 화면에 보인다")
    return problems


def find_gala_surcharge_gaps(steps):
    """갈라디너 부과금이 `인당` 이 아니거나 `연령별 단가` 줄이 없으면 오류.

    행사비는 사람 수만큼 붙는 돈이라 `부과 단위` 가 `인당` 이어야 하고, 그 오퍼에 연령 구간이
    있으면 소아·유아 단가는 **그 부과금 안의** `연령별 단가 · <노출명>` 줄로 적는다. 소아분을
    부가옵션으로 따로 만들면 그쪽만 빠진다(성인만 내는 행사면 유아·소아 줄에 `0`).
    """
    problems = []
    bands = {}
    for step in steps:
        if step["title"].startswith(AGE_BAND_TITLE):
            bands[card_name(step) or ""] = bands.get(card_name(step) or "", 0) + 1
    for step in steps:
        if not step["title"].startswith(SURCHARGE_TITLE) or not _is_gala(step):
            continue
        unit = strip_select(step["fields"].get("부과 단위") or "")
        if unit != PER_PERSON_UNIT:
            problems.append(
                f"{step['num']}단계: 갈라디너 부과금의 `부과 단위` 가 `{PER_PERSON_UNIT}` 이 아니다"
                f"({unit or '비움'}) — 인당·정액·적용 날짜로 넣어야 사람 수만큼 붙고 "
                "`연령별 단가` 칸이 화면에 선다"
            )
            continue
        has_rate = any(
            name == AGE_RATE_FIELD or name.startswith(f"{AGE_RATE_FIELD} · ") for name in step["fields"]
        )
        card = card_name(step) or ""
        count = bands.get(card, 0) if card else sum(bands.values())
        if not has_rate and count:
            problems.append(
                f"{step['num']}단계: 갈라디너 부과금에 연령별 단가 줄이 없다 — "
                "소아·유아 단가를 연령별 단가로 넣는다(성인만이면 유아·소아 0)"
            )
    return problems


def find_adult_only_charge_names(steps):
    """부과금 이름이 `(성인)` 으로 끝나면 경고 — 성인·소아를 둘로 쪼갠 흔적이다.

    한 부과금의 `정액 금액` 이 성인가이고 `연령별 단가 · <노출명>` 이 아이 단가다. 이름으로
    성인을 한정하면 아이 몫이 다른 곳(대개 부가옵션)에 남아 고객이 뺄 수 있게 된다.
    """
    problems = []
    for step in steps:
        if not step["title"].startswith(SURCHARGE_TITLE):
            continue
        name = (step["fields"].get("이름") or "").strip()
        if name and ADULT_ONLY_SUFFIX_RE.search(name):
            problems.append(
                f"{step['num']}단계: 부과금 이름이 `(성인)` 으로 끝난다({name}) — "
                "성인·소아를 부과금 하나의 연령별 단가로 합친다"
            )
    return problems


# ─────────────────────────────────────────────────────────────────────────────
# 적용 범위 — 네 드로어(프로모션·부가옵션·가격행·부과금) 맨 아래 카드 (2026-09-21 배포)
#
# 축마다 셀렉트 한 줄(`<축> 적용 범위`)이고, `기존 범위 그대로` 가 아닐 때만 그 아래
# `<축> 포함`·`<축> 제외` 줄이 화면에 선다(Alpine `x-show`). 줄이 아예 없는 것은
# `기존 범위 그대로` 와 같은 뜻이다 — 그래서 없는 줄은 묻지 않고, **있는 줄만** 본다.
#
# 부과금에는 요금제 축이 아예 없다(`stay/enums.py` ScopeResource — 부과금의 룸 축은
# 룸 타입이고 요금제 축은 저장 자체가 거부된다). 그 줄을 적은 지시서는 화면에 없는 칸을
# 채우라고 시키는 것이라 담당자가 그 단계에서 멈춘다.
SCOPE_MODE_SUFFIX = "적용 범위"
SCOPE_MODE_LEGACY = "기존 범위 그대로"
SCOPE_MODE_ALL = "구조 적격 전체"
SCOPE_MODE_EXPLICIT = "지정한 대상만"
SCOPE_MODES = (SCOPE_MODE_LEGACY, SCOPE_MODE_ALL, SCOPE_MODE_EXPLICIT)
SCOPE_RATE_AXIS = "요금제"
SCOPE_ROOM_AXIS = "객실"
SCOPE_AXES = (SCOPE_RATE_AXIS, SCOPE_ROOM_AXIS)
SCOPE_INCLUDE_SUFFIX = "포함"
SCOPE_EXCLUDE_SUFFIX = "제외"
SCOPE_CONFIRM_FIELD = "범위를 비운 채 저장"
#: 확인란을 켠 표기 — 정본은 `Y` 다(설치 도구가 그 글자를 읽는다). `체크` 로 적어도 받는다.
SCOPE_CONFIRM_ON = {"y", "체크"}
#: 적용 범위 카드가 서는 단계 갈래.
SCOPE_STEP_TITLES = ("프로모션 추가", "부가옵션 만들기", "부가옵션 가격 넣기", SURCHARGE_TITLE)
#: 요금제 축이 없는 갈래 — 부과금 하나뿐이다.
SCOPE_NO_RATE_TITLES = (SURCHARGE_TITLE,)
#: 이름의 정본 — 요금제는 `요금제 고치기` 의 `요금제명`, 룸(룸 타입)은 `룸 만들기` 의 `룸 이름`,
#: 판매 연결은 `판매 연결 한 번에 만들기` 가 오퍼 × 룸으로 만드는 `<오퍼 이름> · <룸 이름>` 이다.
RATE_PLAN_NAME_FIELD = "요금제명"
RATE_PLAN_STEP_TITLES = ("요금제 고치기", "요금제 만들기", "요금제 정본 만들기", "요금제 정본 고치기")
ROOM_LINK_TITLE = "판매 연결 한 번에 만들기"
ROOM_LINK_ROOMS_FIELD = "룸 카테고리"
ROOM_LINK_OFFER_FIELD = "오퍼"
SCOPE_TARGET_ROOMS_FIELD = "대상 룸"


def _scope_targets(value):
    """`선택: A, B` → `['A', 'B']` · `비움`·빈 칸 → `[]`."""
    if _blank(value):
        return []
    return [part.strip() for part in strip_select(value).split(",") if part.strip()]


def scope_rows(step):
    """그 단계의 적용 범위 줄 — `{(축, 갈래): (칸 이름, 값)}` · 확인란은 키 `confirm`."""
    found = {}
    suffixes = (
        (SCOPE_MODE_SUFFIX, "mode"),
        (SCOPE_INCLUDE_SUFFIX, "include"),
        (SCOPE_EXCLUDE_SUFFIX, "exclude"),
    )
    for name, value in step["rows"]:
        n = norm_field(name)
        if n == SCOPE_CONFIRM_FIELD:
            found.setdefault("confirm", (name, value))
            continue
        for axis in SCOPE_AXES:
            for suffix, key in suffixes:
                if n == f"{axis} {suffix}":
                    found.setdefault((axis, key), (name, value))
    return found


def scope_mode(found, axis):
    """그 축의 모드 — 줄이 없으면 `기존 범위 그대로`, 셋 중 하나가 아니면 None."""
    row = found.get((axis, "mode"))
    if row is None:
        return SCOPE_MODE_LEGACY
    value = strip_select(row[1]).strip()
    return value if value in SCOPE_MODES else None


def _scope_confirm_on(value):
    return (value or "").strip().casefold() in SCOPE_CONFIRM_ON


def _scope_steps(steps):
    """적용 범위 카드가 서는 단계만."""
    return [step for step in steps if step_kind(step["title"]) in SCOPE_STEP_TITLES]


def find_scope_row_gaps(steps):
    """적용 범위 줄이 화면과 어긋나면 오류.

    네 가지를 본다 — 모드 값이 정본 셋이 아닌 것, 부과금에 요금제 축을 적은 것, 모드가
    `기존 범위 그대로` 인데 포함·제외를 적은 것(그 줄은 화면에 서지 않는다), 그리고 포함이 빈
    `지정한 대상만`(전면 거부)을 확인란 없이 적은 것이다. 마지막 것은 화면이 저장을 막는 자리라
    지시서대로 따라가면 담당자가 그 단계에서 멈춘다.
    """
    problems = []
    for step in _scope_steps(steps):
        kind = step_kind(step["title"])
        found = scope_rows(step)
        axes = (SCOPE_ROOM_AXIS,) if kind in SCOPE_NO_RATE_TITLES else SCOPE_AXES
        if kind in SCOPE_NO_RATE_TITLES:
            for key in ("mode", "include", "exclude"):
                row = found.get((SCOPE_RATE_AXIS, key))
                if row:
                    problems.append(
                        f"{step['num']}단계: 부과금에는 요금제 축이 없다 — `{row[0]}` 줄을 뺀다"
                        "(부과금의 적용 범위는 `객실 …` 줄뿐이다)"
                    )
        explicit_empty = []
        explicit_any = False
        for axis in axes:
            mode = scope_mode(found, axis)
            if mode is None:
                row = found[(axis, "mode")]
                problems.append(
                    f"{step['num']}단계: `{row[0]}` 값이 `{row[1]}` 이다 — "
                    f"`선택: {SCOPE_MODE_LEGACY}` · `선택: {SCOPE_MODE_ALL}` · "
                    f"`선택: {SCOPE_MODE_EXPLICIT}` 셋 중 하나로 적는다"
                )
                continue
            include = found.get((axis, "include"))
            exclude = found.get((axis, "exclude"))
            if mode == SCOPE_MODE_LEGACY:
                for row in (include, exclude):
                    if row is not None:
                        problems.append(
                            f"{step['num']}단계: `{row[0]}` 줄이 있는데 "
                            f"`{axis} {SCOPE_MODE_SUFFIX}` 가 `{SCOPE_MODE_LEGACY}` 다 — "
                            "그 상태에서는 포함·제외 줄이 화면에 서지 않는다"
                        )
                continue
            if mode == SCOPE_MODE_EXPLICIT:
                explicit_any = True
                if not _scope_targets(include[1] if include else ""):
                    explicit_empty.append(axis)
        confirm = found.get("confirm")
        if explicit_empty and not (confirm and _scope_confirm_on(confirm[1])):
            axes_text = " · ".join(f"`{axis} {SCOPE_MODE_SUFFIX}`" for axis in explicit_empty)
            problems.append(
                f"{step['num']}단계: {axes_text} 가 `{SCOPE_MODE_EXPLICIT}` 인데 포함이 비었다 — "
                f"포함할 대상을 적거나, 아무 데서도 팔지 않으려면 `{SCOPE_CONFIRM_FIELD} | Y` 를 더한다"
            )
        if confirm and not explicit_any:
            problems.append(
                f"{step['num']}단계: `{confirm[0]}` 줄이 있는데 `{SCOPE_MODE_EXPLICIT}` 인 축이 없다 — "
                "그 확인란은 어느 축이든 `지정한 대상만` 일 때만 화면에 선다"
            )
    return problems


def _scope_known_names(steps):
    """지시서가 만드는 이름 — `(요금제, 룸 타입, 판매 연결)` 각각 `{접은 이름: (단계, 이름)}`."""
    plans, rooms, links = {}, {}, {}

    def add(book, name, num):
        key = _fold(name)
        if key and key not in book:
            book[key] = (num, name)

    for step in steps:
        kind = step_kind(step["title"])
        num = step["num"]
        if kind in RATE_PLAN_STEP_TITLES:
            name = (step["fields"].get(RATE_PLAN_NAME_FIELD) or "").strip()
            if name and not _blank(name):
                add(plans, name, num)
        if kind == ROOM_CREATE_TITLE:
            name = (step["fields"].get(ROOM_NAME_FIELD) or "").strip()
            if name and not _blank(name):
                add(rooms, name, num)
        if kind == ROOM_LINK_TITLE:
            offer = strip_select(step["fields"].get(ROOM_LINK_OFFER_FIELD, "")).strip()
            for room in _scope_targets(step["fields"].get(ROOM_LINK_ROOMS_FIELD, "")):
                add(rooms, room, num)
                if offer and not _blank(offer):
                    add(links, f"{offer} · {room}", num)
        # 시즌 가격 채우기의 `대상 룸` 도 연결행 이름이다 — 일괄 단계를 쓰지 않은 지시서까지 받는다.
        for name in _scope_targets(step["fields"].get(SCOPE_TARGET_ROOMS_FIELD, "")):
            add(links, name, num)
    return plans, rooms, links


def find_scope_target_gaps(steps):
    """`포함`·`제외` 에 적은 이름이 앞 단계에서 만든 요금제·룸이 아니면 오류.

    화면의 그 목록은 이 호텔에 **이미 만들어 둔** 요금제·판매 연결·룸 타입만 보여 준다 —
    이름이 한 글자라도 다르거나 아직 만들지 않은 것이면 담당자가 고를 항목이 화면에 없다.
    """
    plans, rooms, links = _scope_known_names(steps)
    room_or_link = dict(links)
    for key, value in rooms.items():
        if key not in room_or_link or value[0] < room_or_link[key][0]:
            room_or_link[key] = value
    problems = []
    for step in _scope_steps(steps):
        kind = step_kind(step["title"])
        found = scope_rows(step)
        for axis in SCOPE_AXES:
            if axis == SCOPE_RATE_AXIS and kind in SCOPE_NO_RATE_TITLES:
                # 부과금의 요금제 축은 `find_scope_row_gaps` 가 이미 잡는다 — 두 번 알리지 않는다
                continue
            if axis == SCOPE_RATE_AXIS:
                known, what = plans, "요금제"
            elif kind in SCOPE_NO_RATE_TITLES:
                known, what = rooms, "객실(룸 타입)"
            else:
                known, what = room_or_link, "판매 연결(객실)"
            for key in ("include", "exclude"):
                row = found.get((axis, key))
                if not row:
                    continue
                for name in _scope_targets(row[1]):
                    hit = known.get(_fold(name))
                    if hit is None:
                        near = difflib.get_close_matches(_fold(name), list(known), n=1, cutoff=0.6)
                        hint = f" — `{known[near[0]][1]}` 인가" if near else ""
                        problems.append(
                            f"{step['num']}단계: `{row[0]}` 의 `{name}` 은 이 지시서가 만드는 "
                            f"{what} 이름이 아니다{hint}"
                        )
                    elif hit[0] > step["num"]:
                        problems.append(
                            f"{step['num']}단계: `{row[0]}` 의 `{name}` 은 {hit[0]}단계에서 만든다 — "
                            "앞 단계에서 만든 것만 고를 수 있다"
                        )
    return problems


def find_scope_target_overlaps(steps):
    """같은 대상이 포함과 제외에 함께 있으면 경고 — 화면에서는 제외가 이긴다."""
    problems = []
    for step in _scope_steps(steps):
        found = scope_rows(step)
        for axis in SCOPE_AXES:
            include = found.get((axis, "include"))
            exclude = found.get((axis, "exclude"))
            if not include or not exclude:
                continue
            excluded = {_fold(name) for name in _scope_targets(exclude[1])}
            both = [name for name in _scope_targets(include[1]) if _fold(name) in excluded]
            for name in both:
                problems.append(
                    f"{step['num']}단계: `{name}` 이 `{include[0]}` 과 `{exclude[0]}` 에 함께 있다 — "
                    "화면에서는 제외가 이긴다(한쪽에서 지운다)"
                )
    return problems


def _field_value(step, base):
    """`<base>` 또는 `<base> · <체크박스 문구>` 로 적힌 값을 하나 찾는다(없으면 None).

    체크박스 칸은 지시서에서 `제공 주기 · 1박당 제공 (비우면 체류당)` 처럼 사전의
    `checkbox_text` 를 붙여 쓸 수 있다(§load_dictionary) — 둘 다 같은 칸으로 본다.
    """
    for name, value in step["fields"].items():
        if name == base or name.startswith(f"{base} · "):
            return value
    return None


def find_benefit_frequency_without_quantity(steps):
    """혜택의 `수량` 이 비었는데 `제공 주기` 를 체크했으면 오류.

    화면 사전 §24 대로 `제공 주기` 체크박스는 `수량` 에 값이 있어야만 화면에 그려진다 —
    수량을 비운 채 체크만 원고에 남기면 담당자(또는 러너)가 화면에서 그 칸을 찾지 못한다.
    """
    problems = []
    for step in steps:
        if not step["title"].startswith(BENEFIT_STEP_TITLES):
            continue
        frequency = _field_value(step, PROVISION_FREQUENCY_FIELD)
        if (frequency or "").strip() != "체크":
            continue
        quantity = (_field_value(step, QUANTITY_FIELD) or "").strip()
        if quantity and quantity != "비움":
            continue
        problems.append(
            f"{step['num']}단계: 수량이 비어 있는데 `제공 주기` 를 체크했다 — "
            "수량을 채우거나 제공 주기를 해제한다"
        )
    return problems


def find_photo_count_gaps(steps):
    """사진 단계 제목의 `(N장)` 과 그 단계의 파일 줄 수가 다르면 오류.

    파일 줄은 두 모양을 함께 센다 — 목록 줄(`- hotel_02.jpg`, 출처가 붙은 것 포함)과
    표 칸의 파일 값(`| 오퍼 이미지 | 파일: offer_hero.jpg |`).
    제목에 장수가 없는 단계(`룸 사진 올리기 (1번째, Single)`)는 약속한 것이 없으므로 보지 않는다.
    """
    problems = []
    for step in steps:
        title = step["title"]
        if not any(kind in title for kind in PHOTO_STEP_TITLES):
            continue
        m = PHOTO_COUNT_RE.search(title)
        if not m:
            continue
        want, have = int(m.group(1)), len(step["files"])
        if want != have:
            problems.append(f"{step['num']}단계: 제목은 {want}장인데 파일 줄은 {have}개다")
    return problems


def _is_photo_step(title):
    return any(kind in title for kind in PHOTO_STEP_TITLES)


def find_photo_path_gaps(steps, photos_dir=None):
    """사진 파일명이 사진 폴더 밖을 가리키면 오류(`photo_path_problem`).

    보는 이름: 표 칸의 `파일:` 값(모양과 상관없이) · `파일 선택` 바로 뒤의 목록 줄 · 사진 단계 안의 목록 줄.
    `--photos` 를 주면 폴더 안 심볼릭 링크가 밖을 가리키는 것까지 본다.
    """
    problems = []
    for step in steps:
        seen = set()
        for name in step.get("file_refs", ()):
            if name in seen:
                continue
            seen.add(name)
            problem = photo_path_problem(name, photos_dir)
            if problem:
                problems.append(f"{step['num']}단계: {problem}")
    return problems


def find_folder_line_escapes(folder_lines):
    """`폴더:` 줄이 절대 경로이거나 `..` 를 품으면 오류 — MANUAL-SPEC: 공유 폴더 기준 상대 경로.

    `--share-name` 이 없어도 돈다(형식 대조는 공유 폴더명을 알 때만 하지만, 밖을 가리키는 것은 늘 틀렸다).
    """
    problems = []
    for line in folder_lines:
        value = line.split(":", 1)[1].replace("`", "").strip() if ":" in line else ""
        if not value:
            continue
        if (any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in value)
                or value[0] in "/\\" or PHOTO_DRIVE_RE.match(value)
                or ".." in PHOTO_SEP_RE.split(value)):
            problems.append(f"폴더 줄이 공유 폴더 밖을 가리킨다 — {value} "
                            "(`폴더:` 는 `<공유 폴더명>/사진` 상대 경로다)")
    return problems


def find_room_photo_saves(steps):
    """`룸 사진 올리기` 단계가 [저장] 으로 끝나면 오류 — 그 카드에는 저장 버튼이 없다.

    「대표이미지」·「상품상세 이미지」는 대상이 아니다. 그쪽은 「기본정보」 탭(상품 공통 화면)이라
    탭 오른쪽 위 [저장] 이 진짜 저장이다.
    """
    problems = []
    for step in steps:
        if not step["title"].startswith(ROOM_PHOTO_TITLE):
            continue
        saves = step["saves"]
        last = saves[-1] if saves else ""
        if last == ROOM_PHOTO_BUTTON:
            continue
        problems.append(
            f"{step['num']}단계: `{ROOM_PHOTO_TITLE}` 는 `→ [{ROOM_PHOTO_BUTTON}]` 로 끝낸다 — "
            f"룸 사진 카드에는 저장 버튼이 없고 파일을 고르면 바로 올라간다"
            f"(지금은 [{last or '?'}])"
        )
    return problems


def find_create_only_fields(steps):
    """만들기 드로어에만 있는 칸이 편집 단계에 적혀 있으면 오류.

    `지금 모든 객실에 배포` 가 그 첫 사례다 — [정본 만들기] 드로어에만 있는 체크박스라,
    `요금제 고치기` 처럼 [저장] 으로 끝나는 단계에 적으면 화면에 없는 칸이 된다.
    """
    problems = []
    for step in steps:
        saves = step["saves"]
        last = saves[-1] if saves else ""
        is_edit_step = step["title"].startswith(CREATE_ONLY_EDIT_TITLES)
        for name in step["fields"]:
            want = CREATE_ONLY_FIELDS.get(norm_field(name))
            if want is None:
                continue
            if is_edit_step:
                problems.append(
                    f"{step['num']}단계: `{name}` 는 새로 만들 때만 있는 칸이다 — 고치기 표에서 뺀다"
                )
                continue
            if last == want:
                continue
            problems.append(
                f"{step['num']}단계: `{name}` 칸은 [{want}] 로 끝나는 만들기 드로어에만 있다 — "
                f"이 단계는 [{last or '?'}] 로 끝난다(그 줄을 뺀다)"
            )
    return problems


def find_campaign_uses(steps):
    """캠페인은 화면에서 없어졌다 — 단계도, 어느 표의 `캠페인` 줄도 두지 않는다."""
    problems = []
    for step in steps:
        if step["title"].startswith(CAMPAIGN_TITLE):
            problems.append(
                f"{step['num']}단계: 캠페인 단계는 만들지 않는다(오퍼 이미지로 대신)"
            )
            continue
        if CAMPAIGN_FIELD in step["fields"]:
            problems.append(
                f"{step['num']}단계: `{CAMPAIGN_FIELD}` 칸은 화면에서 없어졌다 — 줄을 뺀다"
            )
    return problems


def find_target_offer_rows(steps):
    """프로모션 `붙일 오퍼` 줄은 적지 않는다(2026-11-18) — 지시서는 오퍼 카드마다 한 단계다.

    오퍼 카드의 [프로모션 추가] 를 열면 그 카드의 오퍼가 이미 체크돼 있어, 줄이 없으면 그 오퍼에 한 건이다.
    `비움` 으로 적으면 러너·설치 도구가 그 체크까지 풀어 화면이 「붙일 오퍼를 하나 이상 고르세요.」 로 저장을 막는다.
    """
    problems = []
    for step in steps:
        for name in step["fields"]:
            if norm_field(name) in (TARGET_OFFERS_FIELD, f"`{TARGET_OFFERS_KEY}`"):
                problems.append(
                    f"{step['num']}단계: `{TARGET_OFFERS_FIELD}` 줄은 적지 않는다 — 연 카드의 오퍼가 이미 체크돼 있다. "
                    f"같은 할인이 오퍼 여럿에 걸리면 오퍼 카드마다 `프로모션 추가` 단계를 하나씩 쓴다(그 줄을 뺀다)"
                )
    return problems


def find_retired_promotion_rows(steps):
    """2026-11-24 프로모션 드로어가 받지 않는 줄 — 걷힌 두 칸, 발동 조건 「객실 수」, 무료 숙박의 `적용 단위`.

    - `다른 프로모션과 중복 적용` · `배타 그룹` 은 화면에서 없어졌다. 계약서의 "중복 할인" 조건은 옮길 자리가 없다.
    - 새 프로모션은 발동 조건 「객실 수」 를 고를 수 없다 — 예약 한 건에 객실 하나만 팔아 "N실 이상" 은 늘 거짓이다.
    - 혜택 방식이 「무료 숙박」 이면 `적용 단위` 줄이 숨어, 러너가 그 칸을 찾지 못하고 멈춘다.
    """
    problems = []
    for step in steps:
        fields = step["fields"]
        for name in fields:
            label = norm_field(name)
            if label in RETIRED_PROMOTION_FIELDS or label.strip("`") in RETIRED_PROMOTION_FIELDS.values():
                problems.append(
                    f"{step['num']}단계: `{label}` 칸은 화면에서 없어졌다 — 줄을 뺀다"
                    "(한 줄에 프로모션 하나만 팔아 판매에 반영되지 않는다. 계약서의 중복 할인 조건은 `changes.md` 에 적는다)"
                )
        rows = {norm_field(name): value for name, value in fields.items()}

        def row(label):
            """그 칸의 값 — 화면 글자 줄이나 백틱 key 줄. 둘 다 없으면 None."""
            got = rows.get(label, rows.get(f"`{PROMOTION_ROW_KEYS[label]}`"))
            return None if got is None else strip_select(got)

        trigger = row(PROMOTION_TRIGGER_FIELD) or ""
        if trigger.startswith(PROMOTION_ROOM_COUNT) or trigger == PROMOTION_ROOM_COUNT_VALUE:
            problems.append(
                f"{step['num']}단계: 발동 조건 「{PROMOTION_ROOM_COUNT}」 는 새 프로모션에 고를 수 없다 — "
                "Stay 는 예약 한 건에 객실 하나만 판다. 계약서의 \"N실 이상\" 조건은 옮기지 않고 `changes.md` 에 적는다"
            )
        basis = row(PROMOTION_BASIS_FIELD) or ""
        if (basis.startswith(PROMOTION_FREE_NIGHT) or basis == PROMOTION_FREE_NIGHT_VALUE) and row(PROMOTION_UNIT_FIELD) is not None:
            problems.append(
                f"{step['num']}단계: 혜택 방식이 「{PROMOTION_FREE_NIGHT}」 이면 `{PROMOTION_UNIT_FIELD}` 줄이 화면에서 숨는다 — 줄을 뺀다"
            )
    return problems


def step_kind(title):
    """제목에서 갈래만 — 끝의 ` (…)` 를 떼되 괄호가 겹쳐도 짝을 맞춘다.

    러너 `parse_guide.title_kind` 와 **같은 셈**이다. 여기서 한 글자라도 다르게 자르면
    검사기가 통과시킨 제목을 러너가 모르는 갈래로 읽는다 — `가격 셀 손으로 고치기
    (1번째, 2026-12-24)` 처럼 괄호 안에 또 괄호가 드는 제목이 그 자리다.
    """
    text = (title or "").strip()
    if not text.endswith(")"):
        return text
    depth = 0
    for i in range(len(text) - 1, -1, -1):
        if text[i] == ")":
            depth += 1
        elif text[i] == "(":
            depth -= 1
            if depth == 0:
                return text[:i].strip()
    return text


# ─────────────────────────────────────────────────────────────────────────────
# 가격 캘린더 일괄 단계 둘 (2026-11-13) — `선택 날짜 가격 수정` · `선택 날짜 가격 가감`
#
# 이미 깔린 가격을 기간 ∩ 요일로 옮기는 단계다. 원고 꼴의 정본은 규칙서 §가격 캘린더 일괄 단계이고, 러너
# (`parse_guide.py` · `stay_boot.js`)와 설치 도구가 같은 꼴로 읽는다. 줄 `오퍼`·`객실`·`요금제` 는 칩·셀렉트를 고르는
# 줄이고, 가격 줄 `<인원 조합 키> · <N>박 이상 · <열>` 은 드로어 표의 한 칸이라 화면 사전의 칸 이름이 아니다 —
# 그래서 `사전에 없는 칸 이름`·`그 단계 화면에 없는 칸`·반복 행 형식 검사에서 이 두 갈래의 줄은 빼고, 아래 전용 검사가 본다.
# ─────────────────────────────────────────────────────────────────────────────

CAL_PRICE_TITLE = "선택 날짜 가격 수정"
CAL_ADJUST_TITLE = "선택 날짜 가격 가감"
CALENDAR_STEP_KINDS = (CAL_PRICE_TITLE, CAL_ADJUST_TITLE)
#: 한 번에 고를 수 있는 날 — ERP 날짜 선택 칸의 상한(두 날 포함).
CAL_MAX_DAYS = 550
CAL_DAY_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
CAL_LINK_FIELD = "연동 방식"
#: 드로어 ② 셀렉트 글자 그대로 — 가운데는 EM DASH(U+2014)다. 앞 조각만 적어도 받는다.
CAL_LINK_BASE = "기준 조합만 입력 — 나머지는 현재 차액 유지"
CAL_LINK_MANUAL = "조합마다 직접 입력"
CAL_LINK_HEADS = {"기준 조합만 입력": "base", "조합마다 직접 입력": "manual"}
CAL_BASE_FIELD = "기준 조합"
CAL_BLANK_KEY = "인원 무관 단일가"
CAL_PRICE_FIXED = ("오퍼", "객실", "요금제", "시작일", "종료일", "요일", CAL_LINK_FIELD, CAL_BASE_FIELD)
#: 가격 줄 — `A2 · 1박 이상 · 판매가` · `A2C1_CHD · 1박 이상 · 판매가 차액` · `인원 무관 단일가 · 3박 이상 · 정가`
CAL_PRICE_LINE_RE = re.compile(
    r"^(?P<key>\S(?:.*?\S)?) · (?P<nights>\d+)박 이상 · (?P<col>판매가|정가|공급 원가)(?P<diff> 차액)?$")
#: 새 값 — 부호 없는 숫자, 쉼표 묶음은 제자리일 때만, 소수 둘째 자리까지
CAL_NEW_VALUE_RE = re.compile(r"^(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d{1,2})?$")
#: 새 차액 — 부호 필수(또는 맨 `0`), 쉼표 묶음은 제자리일 때만, 소수 둘째 자리까지
CAL_DIFF_VALUE_RE = re.compile(r"^(?:[+-](?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d{1,2})?|0(?:\.0{1,2})?)$")
CAL_ADJUST_FIELD = "가감"
CAL_ADJUST_CHECKS = ("정가도 같이 조정", "날짜별로 직접 고친 가격도 같이 바꾸기", "추가 인원 요금도 같이 조정")
CAL_ADJUST_FIXED = ("오퍼", "객실", "요금제", "시작일", "종료일", "요일", "인원 조합", "박수 층",
                    CAL_ADJUST_FIELD) + CAL_ADJUST_CHECKS
CAL_LOS_CHOICES = ("전 층", "1박 층만")
#: 가감 값 — ERP 가감 칸의 규칙(시즌 `기준 요금제 대비 조정` 과 같은 꼴 + 제자리 쉼표)
CAL_ADJUST_VALUE_RE = re.compile(
    r"^(?P<sign>[+-])\s*(?P<num>\d{1,3}(?:,\d{3})+|\d+)(?:\.(?P<frac>\d+))?\s*(?P<pct>%?)$")


def _cal_items(value):
    """`선택: A, B (C, D)` → ['A', 'B (C, D)'] — 괄호 밖의 `, ` 에서만 자른다(러너 `split_options` 와 같다)."""
    body, parts, buf, depth = strip_select(value or ""), [], [], 0
    i = 0
    while i < len(body):
        ch = body[i]
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth = max(0, depth - 1)
        if ch == "," and depth == 0 and body[i + 1:i + 2] == " " and body[i + 2:i + 3].strip():
            parts.append("".join(buf).strip())
            buf, i = [], i + 2
            continue
        buf.append(ch)
        i += 1
    parts.append("".join(buf).strip())
    return [p for p in parts if p]


def _cal_key_problem(key):
    """가격 줄·기준 조합·인원 조합의 키 하나 — 쓸 수 없으면 까닭, 괜찮으면 None.

    `인원 무관 단일가` 는 빈 키다. 맨 숫자(`2`)는 시즌 규칙처럼 막는다 — 화면에는 A-형으로 다시 뜬다.
    키는 화면 표의 줄 표식(`data-stay-occupancy-key`)과 글자로 맞추므로 대문자로 적는다.
    """
    if key == CAL_BLANK_KEY:
        return None
    if key != key.upper():
        return f"인원 조합 키 `{key}` 는 대문자로 적는다(`{key.upper()}`) — 화면 표의 줄과 글자로 맞춘다"
    found = read_occupancy_key(key)
    if found is None or found[0] == "codeless":
        return None
    if found[0] == "legacy":
        return f"인원 조합 키 `{key}` 는 옛 숫자 표기다 — `A{key}` 처럼 A-형으로 적는다"
    return f"인원 조합 키 `{key}` 를 읽지 못한다 — {found[1]}"


def _cal_period_problems(step, where, today):
    """두 갈래가 함께 쓰는 `시작일`·`종료일`·`요일` — 문제 목록과 고른 날(기간 ∩ 요일)."""
    fields, problems = step["fields"], []
    raw_start, raw_end = (fields.get("시작일") or "").strip(), (fields.get("종료일") or "").strip()
    start = _date(raw_start) if CAL_DAY_RE.match(raw_start) else None
    end = _date(raw_end) if CAL_DAY_RE.match(raw_end) else None
    if start is None:
        problems.append(f"{where}: `시작일` 은 `YYYY-MM-DD` 다(지금 `{raw_start or '없음'}`)")
    if end is None:
        problems.append(f"{where}: `종료일` 은 `YYYY-MM-DD` 다(지금 `{raw_end or '없음'}`)")
    raw_days = (fields.get("요일") or "").strip()
    items = _cal_items(raw_days) if raw_days.startswith("선택:") else []
    weekdays = {WEEKDAYS[i] for i in items if i in WEEKDAYS}
    if not raw_days.startswith("선택:") or not weekdays:
        problems.append(f"{where}: `요일` 은 `선택: 월, 화, …` 로 하나 이상 고른다 — 비우면 화면이 받지 않는다"
                        f"(지금 `{raw_days or '없음'}`)")
    elif len(weekdays) != len(items):
        bad = [i for i in items if i not in WEEKDAYS]
        problems.append(f"{where}: `요일` 에 요일이 아닌 글자 {bad} 가 있다 — `월`~`일` 만 쓴다")
    days = []
    if start and end:
        if end < start:
            problems.append(f"{where}: `종료일` {end.isoformat()} 이 `시작일` {start.isoformat()} 보다 앞이다")
        elif (end - start).days + 1 > CAL_MAX_DAYS:
            problems.append(f"{where}: 기간이 {(end - start).days + 1}일이다 — 한 번에 {CAL_MAX_DAYS}일까지 고를 수 있다"
                            "(기간을 나눠 단계를 둘로)")
        else:
            span = [start + datetime.timedelta(days=i) for i in range((end - start).days + 1)]
            days = [d for d in span if d.weekday() in weekdays]
            if weekdays and not days:
                problems.append(f"{where}: {start.isoformat()} ~ {end.isoformat()} 에 고른 요일이 하루도 없다")
        if today and end < today:
            problems.append(f"{where}: `종료일` {end.isoformat()} 이 작성일({today.isoformat()})보다 앞이다 — "
                            "판매 구간 밖 날만 다루는 단계는 만들지 않는다")
    return problems, days


def _cal_single_choice(step, name, where, many_why):
    """`선택: <하나>` 줄 하나 — 문제 목록과 값."""
    raw = step["fields"].get(name)
    if raw is None or _blank(raw) or not raw.startswith("선택:"):
        return [f"{where}: `{name}` 줄은 `선택: <{name}>` 로 적는다(지금 `{raw or '없음'}`)"], None
    items = _cal_items(raw)
    if len(items) != 1:
        return [f"{where}: `{name}` 은 하나만 고른다 — {many_why}"], None
    return [], items[0]


def _cal_duplicate_rows(step, where):
    counts = collections.Counter(name for name, _ in step["rows"])
    return [f"{where}: `{name}` 줄이 {n}번 적혔다 — 한 번만 적는다" for name, n in counts.items() if n > 1]


def find_calendar_price_gaps(steps, today=None):
    """`선택 날짜 가격 수정` 단계 — 줄 꼴·값 꼴·연동 방식의 규칙(오류). 규칙서 §가격 캘린더 일괄 단계."""
    problems = []
    for step in steps:
        if step_kind(step["title"]) != CAL_PRICE_TITLE:
            continue
        where = f"{step['num']}단계 `{CAL_PRICE_TITLE}`"
        fields = step["fields"]
        problems += _cal_duplicate_rows(step, where)
        problems += _cal_single_choice(step, "오퍼", where, "한 단계는 오퍼 하나다")[0]
        problems += _cal_single_choice(step, "객실", where, "한 단계 = 객실 하나다(여럿이면 단계를 나눈다)")[0]
        problems += _cal_single_choice(step, "요금제", where,
                                       "가격 수정은 현재 요금제 하나에만 적용된다(여럿이면 단계를 나눈다)")[0]
        problems += _cal_period_problems(step, where, today)[0]

        link_raw = (fields.get(CAL_LINK_FIELD) or "").strip()
        link_text = strip_select(link_raw)
        mode = None
        if link_raw.startswith("선택:"):
            mode = CAL_LINK_HEADS.get(link_text) or {CAL_LINK_BASE: "base", CAL_LINK_MANUAL: "manual"}.get(link_text)
        if mode is None:
            problems.append(f"{where}: `{CAL_LINK_FIELD}` 은 `선택: {CAL_LINK_BASE}` 또는 `선택: {CAL_LINK_MANUAL}` 이다"
                            f"(지금 `{link_raw or '없음'}`)")
        base_raw = fields.get(CAL_BASE_FIELD)
        base_key = None
        if mode == "base":
            if base_raw is None or _blank(base_raw) or not base_raw.startswith("선택:"):
                problems.append(f"{where}: 기준 방식이면 `{CAL_BASE_FIELD}` 줄을 `선택: <키>` 로 적는다(예 `선택: A2 · 성인 2`)")
            else:
                base_key = strip_select(base_raw).split(" · ")[0].strip()
                why = _cal_key_problem(base_key)
                if why:
                    problems.append(f"{where}: `{CAL_BASE_FIELD}` — {why}")
        elif mode == "manual" and base_raw is not None:
            problems.append(f"{where}: `{CAL_LINK_MANUAL}` 이면 `{CAL_BASE_FIELD}` 줄을 쓰지 않는다")

        lines, seen = [], set()
        for name, value in step["rows"]:
            if name in CAL_PRICE_FIXED:
                continue
            m = CAL_PRICE_LINE_RE.match(name)
            if not m:
                problems.append(f"{where}: `{name}` 는 이 단계의 줄이 아니다 — 가격 줄은 "
                                "`<인원 조합 키> · <N>박 이상 · <열>` 이다(예 `A2 · 1박 이상 · 판매가`)")
                continue
            if name in seen:
                continue  # 두 번 적힌 줄은 위 `_cal_duplicate_rows` 가 말했다
            seen.add(name)
            key, nights, diff = m.group("key"), int(m.group("nights")), bool(m.group("diff"))
            why = _cal_key_problem(key)
            if why:
                problems.append(f"{where}: `{name}` — {why}")
            if not 1 <= nights <= MAX_CELL_LOS_NIGHTS:
                problems.append(f"{where}: `{name}` 의 박수 {nights} 는 1~{MAX_CELL_LOS_NIGHTS} 이다")
            text = (value or "").strip()
            blank = text == "비움"
            if not blank:
                if diff and not CAL_DIFF_VALUE_RE.match(text):
                    problems.append(f"{where}: `{name}` 은 부호를 붙인 차액이다 — `+99000` · `-5000` · `0`"
                                    f"(쉼표 묶음 `+99,000` 도 된다, 소수 둘째 자리까지 · 지금 `{text}`)")
                elif not diff and not CAL_NEW_VALUE_RE.match(text):
                    problems.append(f"{where}: `{name}` 은 부호 없는 새 값이다 — `220000` · `92.00`"
                                    f"(쉼표 묶음 `220,000` 도 된다, 소수 둘째 자리까지 · 지금 `{text}`)")
            lines.append({"name": name, "key": "" if key == CAL_BLANK_KEY else key, "nights": nights,
                          "col": m.group("col"), "diff": diff, "blank": blank, "value": text})

        if mode == "base" and base_key is not None:
            want = "" if base_key == CAL_BLANK_KEY else base_key
            for line in lines:
                if line["key"] == want and line["diff"]:
                    problems.append(f"{where}: `{line['name']}` — 기준 조합 줄은 새 값 열(`판매가`·`정가`·`공급 원가`)이다")
                elif line["key"] != want and not line["diff"]:
                    problems.append(f"{where}: `{line['name']}` — 기준 방식에서 기준이 아닌 줄은 차액 열"
                                    "(`판매가 차액`·`정가 차액`·`공급 원가 차액`)만 적는다 — 다른 조합은 차액을 지켜 따라온다")
            prices = [l for l in lines if l["key"] == want and l["col"] == "판매가" and not l["diff"]]
            if not prices:
                problems.append(f"{where}: 기준 조합 `{base_key}` 의 `판매가` 줄이 없다 — 기준 방식은 기준 조합의 새 판매가로 옮긴다"
                                f"(예 `{base_key} · 1박 이상 · 판매가`)")
            for line in prices:
                if line["blank"]:
                    problems.append(f"{where}: `{line['name']}` 이 비었다 — 기준 방식은 기준 조합의 판매가를 숫자로 적는다")
        elif mode == "manual":
            for line in lines:
                if line["diff"]:
                    problems.append(f"{where}: `{line['name']}` — 차액 열은 `{CAL_LINK_BASE}` 에서만 쓴다")
            if not any(not l["blank"] for l in lines):
                problems.append(f"{where}: 값을 적은 가격 줄이 하나도 없다 — 저장할 것이 없다")
        # 같은 줄의 정가 < 판매가 — 화면이 「정가는 판매가보다 작을 수 없습니다」로 거부한다
        pairs = {}
        for line in lines:
            if not line["diff"] and not line["blank"] and CAL_NEW_VALUE_RE.match(line["value"]):
                pairs.setdefault((line["key"], line["nights"]), {})[line["col"]] = decimal.Decimal(line["value"].replace(",", ""))
        for (key, nights), cols in pairs.items():
            if "판매가" in cols and "정가" in cols and cols["정가"] < cols["판매가"]:
                problems.append(f"{where}: `{key or CAL_BLANK_KEY} · {nights}박 이상` 의 정가 {cols['정가']} 가 "
                                f"판매가 {cols['판매가']} 보다 작다 — 화면이 거부한다")
    return problems


def find_calendar_adjust_gaps(steps, today=None):
    """`선택 날짜 가격 가감` 단계 — `(오류, 경고)`. 규칙서 §가격 캘린더 일괄 단계."""
    problems, warnings = [], []
    for step in steps:
        if step_kind(step["title"]) != CAL_ADJUST_TITLE:
            continue
        where = f"{step['num']}단계 `{CAL_ADJUST_TITLE}`"
        fields = step["fields"]
        problems += _cal_duplicate_rows(step, where)
        for name, _value in step["rows"]:
            if name not in CAL_ADJUST_FIXED:
                problems.append(f"{where}: `{name}` 는 이 단계의 줄이 아니다 — 줄은 {', '.join(CAL_ADJUST_FIXED)} 뿐이다")
        missing = [name for name in CAL_ADJUST_FIXED if name not in fields]
        if missing:
            problems.append(f"{where}: 줄이 빠졌다 — {missing} (열두 줄을 다 적는다)")
        problems += _cal_single_choice(step, "오퍼", where, "한 단계는 오퍼 하나다(오퍼마다 단계를 나눈다)")[0]
        for name in ("객실", "요금제", "인원 조합"):
            raw = fields.get(name)
            if raw is not None and (_blank(raw) or not raw.startswith("선택:") or not _cal_items(raw)):
                problems.append(f"{where}: `{name}` 은 `선택: <항목>, <항목>` 으로 하나 이상 고른다(지금 `{raw}`)")
        for item in _cal_items(fields.get("인원 조합") or "") if (fields.get("인원 조합") or "").startswith("선택:") else []:
            why = _cal_key_problem(item.split(" · ")[0].strip())
            if why:
                problems.append(f"{where}: `인원 조합` — {why}")
        problems += _cal_period_problems(step, where, today)[0]
        los = fields.get("박수 층")
        if los is not None and (not los.startswith("선택:") or strip_select(los) not in CAL_LOS_CHOICES):
            problems.append(f"{where}: `박수 층` 은 `선택: 전 층` 또는 `선택: 1박 층만` 이다(지금 `{los}`)")
        raw = (fields.get(CAL_ADJUST_FIELD) or "").strip()
        percent = False
        if CAL_ADJUST_FIELD in fields:
            m = CAL_ADJUST_VALUE_RE.match(raw)
            if not m:
                problems.append(f"{where}: `{CAL_ADJUST_FIELD}` 는 부호를 붙인 금액이나 %다 — `+12` · `-5%` · `+1,000`(지금 `{raw}`)")
            else:
                percent = bool(m.group("pct"))
                number = decimal.Decimal(m.group("num").replace(",", "") + ("." + m.group("frac") if m.group("frac") else ""))
                signed = number if m.group("sign") == "+" else -number
                if number == 0:
                    problems.append(f"{where}: `{CAL_ADJUST_FIELD}` 가 0이다 — 올리거나 내릴 만큼을 적는다")
                if m.group("frac") and len(m.group("frac")) > 2:
                    problems.append(f"{where}: `{CAL_ADJUST_FIELD}` 는 소수 둘째 자리까지다(지금 `{raw}`)")
                if percent and signed < -100:
                    problems.append(f"{where}: 정률 `{CAL_ADJUST_FIELD}` 는 -100% 보다 작을 수 없다 — 가격이 음수가 된다")
        for name in CAL_ADJUST_CHECKS:
            value = fields.get(name)
            if value is not None and value.strip() not in CHECK_VALUES:
                problems.append(f"{where}: `{name}` 은 `체크` / `해제` 다(지금 `{value}`)")
        if not percent and (fields.get(CAL_ADJUST_CHECKS[2]) or "").strip() == "체크" and CAL_ADJUST_VALUE_RE.match(raw):
            warnings.append(f"{where}: 정액 가감인데 `{CAL_ADJUST_CHECKS[2]}` 가 체크다 — 그 체크는 정률(%)일 때만 쓰인다")
    return problems, warnings


def find_calendar_step_order(steps):
    """가격 캘린더 일괄 단계 뒤에 같은 오퍼의 `시즌 가격 채우기` 가 다시 오면 경고 — 옮긴 가격 위에 시즌 단가를 다시 까는 차례다."""
    fills = _season_fill_steps(steps)
    warnings = []
    for step in steps:
        if step_kind(step["title"]) not in CALENDAR_STEP_KINDS:
            continue
        offer = strip_select(step["fields"].get("오퍼") or "").strip()
        later = [fill for fill, own in fills if fill["num"] > step["num"] and own == offer]
        if later:
            warnings.append(f"{step['num']}단계 `{step_kind(step['title'])}` 뒤에 같은 오퍼의 `{SEASON_FILL_TITLE}`"
                            f"({later[0]['num']}단계)가 있다 — 이미 깔린 가격을 옮기는 단계는 시즌 가격 채우기 뒤에 둔다")
    return warnings


def calendar_step_labels(steps):
    """두 갈래의 줄 이름 — 화면 사전 대조(`사전에 없는 칸 이름`·`그 단계 화면에 없는 칸`)에서 뺀다(위 머리 주석)."""
    return {name for step in steps if step_kind(step["title"]) in CALENDAR_STEP_KINDS for name, _ in step["rows"]}


# ─────────────────────────────────────────────────────────────────────────────
# 연령 구간의 빈 나이 · 겹친 나이 (2026-11-13) — ERP 의 판매 시작 검증(연령 구간 덮임)과 같은 판정
# ─────────────────────────────────────────────────────────────────────────────

AGE_GAP_HELP = "성인 요금을 받는 나이라면 '성인 요금의 100%' 구간으로 넣어 주세요."


def age_spans_text(ages):
    """정수 나이 목록 → `만 4세, 만 9~10세` — ERP 배너·연령 구간 경고와 같은 글자."""
    spans = []
    for age in sorted(set(ages)):
        if spans and age == spans[-1][1] + 1:
            spans[-1][1] = age
        else:
            spans.append([age, age])
    return ", ".join(f"만 {low}세" if low == high else f"만 {low}~{high}세" for low, high in spans)


def find_age_band_coverage(steps):
    """오퍼(카드)마다 연령 구간이 만 0세부터 맨 위 구간의 끝까지 빈 나이·겹침 없이 이어지는가(오류).

    ERP 는 그 오퍼를 [판매 시작] 차단(🔴)으로 막는다 — 넘어가기 대상이 아니고, 저장은 막지 않아 지시서를 끝까지 깐
    뒤에야 배너에서 드러난다. 판정은 ERP 와 같다: 만 0세부터 가장 높은 `최대 연령` 의 정수 내림까지 정수 나이마다
    `최소 ≤ 나이 ≤ 최대` 인 구간 수를 센다 — 0 이면 빈 나이, 2 이상이면 겹침. 구간이 없는 오퍼는 보지 않는다.
    나이를 못 읽은 구간이 하나라도 있는 오퍼는 건너뛴다(그 칸은 다른 검사가 본다). 겹침은 `find_age_band_overlaps` 가
    단계 짝으로도 알린다 — 여기서는 ERP 배너와 같은 글자로 한 줄 더 남긴다.
    """
    by_card, unreadable = {}, set()
    for step in steps:
        if not step["title"].startswith(AGE_BAND_TITLE):
            continue
        card = card_name(step) or ""
        low, high = _age_value(step, AGE_MIN_LABELS), _age_value(step, AGE_MAX_LABELS)
        if low is None or high is None:
            unreadable.add(card)
            continue
        by_card.setdefault(card, []).append((low, high))
    problems = []
    for card, bands in by_card.items():
        if card in unreadable:
            continue
        top = int(max(high for _low, high in bands) // 1)
        gaps, overlaps = [], []
        for age in range(0, top + 1):
            hits = sum(1 for low, high in bands if low <= age <= high)
            if hits == 0:
                gaps.append(age)
            elif hits > 1:
                overlaps.append(age)
        where = f"오퍼 `{card}` 연령 구간" if card else "연령 구간"
        if gaps:
            problems.append(f"{where}: {age_spans_text(gaps)}가 어느 구간에도 없습니다. 이 나이는 성인 요금으로 계산됩니다. "
                            f"{AGE_GAP_HELP} — ERP 가 [판매 시작] 을 막는다")
        if overlaps:
            problems.append(f"{where}: {age_spans_text(overlaps)}가 두 구간에 겹칩니다. 한 구간에만 들어가게 고쳐 주세요. "
                            "— ERP 가 [판매 시작] 을 막는다")
    return problems


# 재고는 선택 단계다. 없는 원고에는 아무 조건도 추가하지 않는다.
INVENTORY_KINDS = ("재고 수량 판매 켜기", "재고 한꺼번에 넣기", "재고 수량 고치기")
INVENTORY_WEEKDAYS = ("월", "화", "수", "목", "금", "토", "일")


def find_inventory_gaps(steps):
    """운영 재고 폼의 명시 입력·범위·켜기 순서를 저장 전에 확인한다."""
    problems, enabled = [], set()
    for step in steps:
        kind = step_kind(step["title"])
        if kind not in INVENTORY_KINDS:
            continue
        fields = step["fields"]
        def fail(message):
            problems.append(f"{step['num']}단계: {message}")
        def name(value):
            return (value or "").replace("`", "").strip()
        def qualified(value):
            parts = value.split(" · ", 1)
            return len(parts) == 2 and all(part.strip() for part in parts)
        def day(value):
            try:
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value or ""):
                    return None
                return datetime.date.fromisoformat(value)
            except ValueError:
                return None
        if name(head(step, "탭")) != "재고":
            fail("재고 단계의 탭은 `재고`다")
        if kind == "재고 수량 판매 켜기":
            card = name(card_name(step))
            if not qualified(card):
                fail("수량으로 판매할 `카드: 오퍼명 · 객실명`을 적는다")
            else:
                enabled.add(card)
            if fields:
                fail("수량으로 판매 스위치는 입력 칸이 없다")
            if step["saves"] != ["수량으로 판매"]:
                fail("수량 판매 켜기의 마지막 줄은 [수량으로 판매]다")
            continue
        qty = fields.get("총 수량", "")
        if not re.fullmatch(r"[0-9]+", qty) or not 0 <= int(qty) <= 9999:
            fail("총 수량은 명시된 0~9999의 정수다 — 비움·남음·자동 값은 쓰지 않는다")
        if kind == "재고 수량 고치기":
            targets = [name(card_name(step))]
            if not day(name(head(step, "블록"))):
                fail("날짜별 수량의 `블록:`은 YYYY-MM-DD 날짜 하나다")
            allowed = {"총 수량"}
            submit = "저장"
        else:
            allowed = {"시작일", "종료일", "요일", "판매 연결", "총 수량"}
            start, end = day(fields.get("시작일")), day(fields.get("종료일"))
            if not start or not end or not 1 <= (end - start).days + 1 <= 400:
                fail("재고 시작일·종료일은 양끝 포함 최대 400일이다")
            raw_days = fields.get("요일", "")
            weekdays = [x.strip() for x in raw_days.removeprefix("선택:").split(",") if x.strip()]
            if not raw_days.startswith("선택:") or not weekdays or any(x not in INVENTORY_WEEKDAYS for x in weekdays):
                fail("재고 요일은 `선택: 월, 화, …`로 하나 이상 명시한다")
            elif start and end and 1 <= (end - start).days + 1 <= 400:
                if not any(INVENTORY_WEEKDAYS[(start + datetime.timedelta(days=i)).weekday()] in weekdays
                           for i in range((end - start).days + 1)):
                    fail("고른 기간에 해당 요일이 없다")
            raw_rooms = fields.get("판매 연결", "")
            targets = [x.strip() for x in raw_rooms.removeprefix("선택:").split(",") if x.strip()]
            if not raw_rooms.startswith("선택:") or not targets:
                fail("판매 연결을 하나 이상 명시한다 — 기본 선택 전체를 쓰지 않는다")
            submit = "넣기"
        for target in targets:
            if not qualified(target):
                fail("판매 연결은 `오퍼명 · 객실명`으로 한정한다")
            elif target not in enabled:
                fail(f"`{target}`의 재고 수량 판매 켜기를 앞에 둔다")
        if set(fields) - allowed:
            fail("재고 폼에 없는 입력 칸: " + ", ".join(sorted(set(fields) - allowed)))
        if step["saves"] != [submit]:
            fail(f"재고 단계의 마지막 줄은 [{submit}]다")
    return problems


def find_customer_option_gaps(steps):
    """2026-10-22 화면 계약. 질문 선택지는 쉼표가 아닌 줄바꿈으로 나눈다."""
    problems = []
    defined = {}
    for step in steps:
        kind = step_kind(step["title"])
        fields = step["fields"]
        def fail(message):
            problems.append(f"{step['num']}단계: {message}")
        if kind == "원화 표시 설정 확인":
            if set(fields) != {"Stay 온라인 요금은 원화만 표시"} or fields.get("Stay 온라인 요금은 원화만 표시") not in {"체크", "해제"}:
                fail("원화 표시 설정 확인은 `Stay 온라인 요금은 원화만 표시`를 체크/해제로 명시한다")
            if step["saves"] != ["확인"]:
                fail("원화 설정은 CCS에서 먼저 수동 저장한다 — 지시서의 마지막 줄은 [확인]이다")
        if kind in {"정보 수집 질문 만들기", "정보 수집 질문 고치기"}:
            labels = [k for k, _ in step['rows']] + step.get('longtext_labels', [])
            if len(labels) != len(set(labels)):
                fail("질문 단계의 같은 칸·긴 글 블록을 두 번 적지 않는다")
            owner = [x.strip() for x in card_name(step).split(" · ")]
            if len(owner) != 3 or not all(owner) or owner[1] not in {"혜택", "부과금", "부가옵션"}:
                fail("질문 카드에는 `오퍼명 · 혜택|부과금|부가옵션 · 항목명`을 적는다")
            elif " ".join(step["heads"].get("탭", [])) != owner[1]:
                fail("질문 탭은 카드 가운데의 혜택/부과금/부가옵션과 같아야 한다")
            allowed = {"구분", "질문", "필수 여부", "선택지 표시 방식", "안내문", "선택지 (한 줄에 하나)"}
            if set(fields) - allowed:
                fail("질문 화면에 없는 칸: " + ", ".join(sorted(set(fields) - allowed)))
            qtype = fields.get("구분", "").removeprefix("선택:").strip()
            if fields.get("구분") != "선택: " + qtype or qtype not in {"단답형", "장문형", "체크박스", "객관식", "서술형"}:
                fail("구분은 단답형/장문형/체크박스/객관식/서술형 중 화면 항목을 선택한다")
            title = fields.get("질문", "").strip()
            key = card_name(step)
            previous = defined.setdefault(key, set())
            old_title = None
            for button in step['heads'].get('버튼', []):
                match = re.search(r"`([^`]+)`\s*행의\s*\[편집\]", button)
                if match:
                    old_title = match.group(1)
            if title in previous or (kind.endswith('고치기') and old_title in previous):
                fail("한 원고에는 같은 질문의 최종 정의를 한 번만 적는다 — 만들기 뒤 고치기/이름 변경을 연결하지 않는다")
            previous.add(title)
            if old_title:
                previous.add(old_title)
            # 바뀐 이전 제목은 문항 수에 더하지 않는다. 새 질문만으로 200개를 넘는 경우를 잡는다.
            created = defined.setdefault((key, 'created'), set())
            if kind.endswith('만들기'):
                created.add(title)
                if len(created) > 200:
                    fail("같은 항목의 정보 수집 폼에는 최대 200문항을 넣는다")
            description = step.get("longtexts", {}).get("안내문", fields.get("안내문", ""))
            if len(description) > 20000:
                fail("질문 안내문은 20000자 이내다")
            if not title or title in {"비움", "자동 입력됨 · 그대로 둠"} or len(title) > 200:
                fail("질문은 비우지 않고 200자 이내로 적는다")
            if fields.get("필수 여부") not in {"체크", "해제"}:
                fail("질문의 필수 여부를 체크/해제로 명시한다")
            if qtype == "서술형" and fields.get("필수 여부") != "해제":
                fail("서술형은 고객 답변이 없는 안내이므로 필수 여부를 해제한다")
            if fields.get("선택지 표시 방식") not in {"선택: 칩 선택형", "선택: 셀렉트 박스형"}:
                fail("선택지 표시 방식은 칩 선택형 또는 셀렉트 박스형으로 명시한다 (객관식에만 적용)")
            raw = step.get("longtexts", {}).get("선택지 (한 줄에 하나)", "")
            choices = [line.strip() for line in raw.splitlines() if line.strip()]
            if qtype in {"객관식", "체크박스"} and not choices:
                fail("객관식/체크박스 선택지는 긴 값 블록에 한 줄에 하나씩 넣는다")
            if len(choices) != len(set(choices)) or any(len(x) > 200 for x in choices):
                fail("선택지는 중복 없이 각각 200자 이내로 적는다")
            if len(choices) > 100:
                fail("예약에서 받을 수 있는 선택지는 질문당 최대 100개다")
            if qtype not in {"객관식", "체크박스"} and choices:
                fail("선택형이 아닌 질문의 선택지는 비운다")
            want = "질문 추가" if kind.endswith("만들기") else "질문 저장"
            if step["saves"] != [want]:
                fail(f"질문 단계의 마지막 줄은 [{want}]다")
            if kind.endswith("고치기") and not any(re.search(r"`[^`]+`\s*행의\s*\[편집\]", x) for x in step["heads"].get("버튼", [])):
                fail("질문 수정은 버튼: `<기존 질문 제목>` 행의 [편집]으로 대상을 명시한다")
        if kind in {"선택 그룹 만들기", "선택 그룹 고치기", "택1 그룹 만들기"}:
            if kind.startswith("선택 그룹") and not {"선택 상한", "정확히 하나 선택 (끄면 선택 사항)"} <= set(fields):
                fail("새 선택 그룹은 선택 상한과 정확히 하나 선택 (끄면 선택 사항)을 모두 명시한다")
            limit = fields.get("선택 상한", "비움")
            exact = fields.get("정확히 하나 선택 (끄면 선택 사항)", fields.get("택1 여부", "해제"))
            if limit != "비움" and (not limit.isdecimal() or int(limit) < 1):
                fail("선택 상한은 비움(무제한) 또는 1 이상의 정수다")
            if exact == "체크" and limit not in {"1", "비움"}:
                fail("정확히 하나 선택을 켤 때 선택 상한은 1이다")
        if kind == "부과금 추가" and any(k.startswith("현장 ") for k in fields):
            onsite = {k: v for k, v in fields.items() if k == "현장 결제 단가" or k.startswith("현장 연령별 단가 · ")}
            def number(value):
                try:
                    return decimal.Decimal(value.replace(',', ''))
                except decimal.InvalidOperation:
                    return None
            for key, value in onsite.items():
                if value == "비움":
                    continue
                amount = number(value)
                if amount is None or not amount.is_finite() or amount < 0 or amount >= decimal.Decimal('10000000000') or amount.as_tuple().exponent < -2:
                    fail(f"{key}는 비움 또는 0 이상의 소수 둘째 자리까지 금액이다 (정수 최대 10자리)")
            currency = fields.get("현장 결제 통화", "비움")
            has_currency = currency.startswith("선택:") and bool(currency.removeprefix("선택:").strip())
            has_amount = any(value != "비움" for value in onsite.values())
            if has_amount and not has_currency:
                fail("현장 단가를 적으면 현장 결제 통화를 선택한다")
            if has_currency:
                online = [v for k, v in fields.items() if re.fullmatch(r"정액 금액(?: \([^)]*\))? 값", k)]
                if fields.get("부과 방식") != "선택: 정액" or len(online) != 1 or number(online[0]) != 0:
                    fail("현장 결제 항목은 부과 방식 정액, 온라인 정액 금액 값 0을 명시한다")
                if any(k.startswith("연령별 단가 · ") and v != "비움" and number(v) != 0 for k, v in fields.items()):
                    fail("현장 결제 항목의 온라인 연령별 단가는 0 또는 비움이다")
                if any(re.match(r"(?:시간대별 )?요율 \d+", k) for k in fields):
                    fail("현장 결제 항목에 시간대별 요율을 함께 넣지 않는다")
            if any(k.startswith("현장 연령별 단가 · ") and v != "비움" for k, v in onsite.items()) and fields.get("부과 단위") != "선택: 인당":
                fail("현장 연령별 단가는 인당일 때만 입력한다")
    return problems


def find_unknown_step_kinds(steps):
    """단계 제목의 갈래가 정본도 러너 별칭도 아니면 오류 — 러너가 그 단계에서 멈춘다.

    러너는 제목의 갈래로 무슨 화면을 여는지 정한다(`parse_guide.KNOWN_KINDS`). 화면도 버튼도
    맞는데 **글자만** 다르면 그 단계는 실행되지 않고 사람이 불려 나온다 — 원고에서 고치면
    되는 일이라 여기서 오류로 잡는다. 실측(2026-09-09 재생성): `택1 그룹에 혜택 추가` 6단계,
    `프로모션 만들기` 1단계.

    `오퍼 고치기`·`경고 넘어가기` 는 여기서 말하지 않는다 — 갈래를 몰라서가 아니라 **쓰면 안
    되는 단계**라 전용 검사가 이유를 대고 막는다(같은 단계를 두 줄로 말하지 않는다).
    """
    problems = []
    for step in steps:
        kind = step_kind(step["title"])
        if not kind or kind in KNOWN_STEP_KINDS:
            continue
        if kind.startswith(OFFER_EDIT_TITLE) or kind.startswith(SKIP_WARNING_TITLE):
            continue
        near = difflib.get_close_matches(kind, sorted(KNOWN_STEP_KINDS), n=1, cutoff=0.5)
        hint = f" — 가장 가까운 정본은 `{near[0]}` 다" if near else ""
        problems.append(
            f"{step['num']}단계: 단계 갈래 `{kind}` 는 러너가 모르는 제목이다{hint} · "
            "제목의 갈래는 규칙서 §단계 갈래별 마지막 줄 표의 글자 그대로 적는다"
            "(러너는 그 갈래로 열 화면을 정하므로 글자가 다르면 그 단계에서 멈춘다)"
        )
    return problems


def find_skip_warning_steps(steps):
    """`경고 넘어가기` 단계는 쓰지 않는다 — 배너에 🟡 가 남으면 지시서를 고친다."""
    problems = []
    for step in steps:
        saves = step["saves"]
        is_skip = SKIP_WARNING_TITLE in step["title"] or (saves and saves[-1] == SKIP_WARNING_BUTTON)
        if is_skip:
            problems.append(
                f"{step['num']}단계: `{SKIP_WARNING_TITLE}` 단계는 쓰지 않는다 — "
                "판매 시작 전 배너에 🟡 가 남으면 지시서가 틀린 것이니 원인을 지시서에서 고친다"
            )
    return problems


def find_addon_card_gaps(steps):
    """같은 이름의 부가옵션이 오퍼 여럿에 있는데 가격 넣기 카드가 오퍼를 한정하지 않은 곳."""
    offers_by_name = {}
    for step in steps:
        title = step["title"]
        if "부가옵션" not in title or "가격" in title:
            continue
        name = step["fields"].get("이름")
        offer = strip_select(step["fields"].get("오퍼", ""))
        if name and offer:
            offers_by_name.setdefault(name.strip(), set()).add(offer)
    problems = []
    for step in steps:
        title = step["title"]
        if "부가옵션" not in title or "가격" not in title:
            continue
        line = head(step, "카드")
        if not line:
            continue
        if ADDON_CARD_OFFER_RE.match(line):
            continue
        name = card_name(step)
        if name and len(offers_by_name.get(name, ())) > 1:
            problems.append(
                f"{step['num']}단계: 부가옵션 `{name}` 이 오퍼 "
                f"{len(offers_by_name[name])}곳에 있다 — 카드 줄에 "
                "`<이름>` — 오퍼 칸이 `<오퍼>` 인 카드 형식으로 오퍼를 적어야 한다"
            )
    return problems


def find_promo_common_cards(steps):
    """(비활성) `전 오퍼 공통` 카드는 실재한다 — 오퍼 없는 공통 프로모션이며 모든 오퍼에 붙는다.
    공통 프로모션이 0건이면 화면이 카드를 감출 뿐이라(러너가 오퍼 0 요청으로 연다) 검사하지 않는다."""
    return []

def supply_currency(steps):
    """`호텔 만들기` 단계의 `공급 통화` 값. 단계나 칸이 없으면 None."""
    for step in steps:
        if step["title"].startswith(CURRENCY_STEP_TITLE):
            value = step["fields"].get("공급 통화")
            if value is None:
                return None
            return strip_select(value) or None
    return None


def find_season_save_gaps(steps):
    """`시즌 만들기` 단계는 `→ [추가]` 로 끝나야 한다(드로어 버튼 문구)."""
    problems = []
    for step in steps:
        if not step["title"].startswith("시즌 만들기"):
            continue
        saves = step["saves"]
        if saves and saves[-1] != "추가":
            problems.append(f"{step['num']}단계: 시즌 만들기의 마지막 줄은 `→ [추가]` 다 (지금 [{saves[-1]}])")
    return problems


def find_cancel_policy_save_gaps(steps):
    """`취소정책 만들기` 단계는 `→ [추가]` 로 끝나야 한다.

    새 정책을 만드는 드로어의 버튼 문구가 [추가] 다(`references/screen-dictionary.md` §취소정책).
    [저장] 은 **이미 있는 정책을 고칠 때**의 버튼이라, 만들기 단계에 적으면 담당자가 없는 버튼을 찾는다.
    """
    problems = []
    for step in steps:
        if not step["title"].startswith(CANCEL_POLICY_CREATE_TITLE):
            continue
        saves = step["saves"]
        if saves and saves[-1] != CANCEL_POLICY_CREATE_BUTTON:
            problems.append(
                f"{step['num']}단계: `{CANCEL_POLICY_CREATE_TITLE}` 의 마지막 줄은 "
                f"`→ [{CANCEL_POLICY_CREATE_BUTTON}]` 다 — [저장] 은 이미 있는 정책을 고칠 때의 버튼이다"
                f" (지금 [{saves[-1]}])"
            )
    return problems


# 0단계 — 호텔을 만들기 전에 반드시 먼저 보는 세 화면. 제목에 이 낱말이 들어 있으면 통과한다
# (`환율 등록 확인` 처럼 말이 붙어도 되게 부분 일치로 본다)
ZERO_STEPS = ["환율", "거래처", "도시"]

# 공급 통화는 USD 가 원칙이다 — 다른 통화면 경고만 한다(막지는 않는다)
DEFAULT_CURRENCY = "USD"
CURRENCY_STEP_TITLE = "호텔 만들기"

# 칸 이름 뒤에 붙는 통화 꼬리표는 화면 사전과 표기가 달라 떼고 비교한다
CURRENCY_SUFFIX_RE = re.compile(r"\s*\((?:[A-Z]{3}|공급 통화)\)")

# 금액이 아닌 숫자 칸(개수·연도·인원·전화·좌표·우선순위)
NOT_MONEY_FIELD_RE = re.compile(r"(객실 수|개수|연도|인원|전화|위도|경도|우선순위|층|번호|수량|박\)|D-N)")

# 반복 행 이름의 **정본 형식**은 `<칸 이름> <N> · <하위 칸>` 이다 — 낱말 사이는 홑 빈칸 하나,
# 가운뎃점은 U+00B7 을 빈칸으로 감싼 ` · ` 다. 지시서를 화면에서 실행하는 도우미가 이 형태로
# 행을 찾으므로(빈칸 없는 `1·`, 전각 가운뎃점 `・`, 홑화살괄호 변종은 못 찾는다) 검사기도
# 이 형태만 받는다. 사전과는 `<하위 칸>`(열 이름)으로 대조한다.
REPEAT_PREFIX_RE = re.compile(r"^.+? \d+ \u00b7 ")
# 정본에서 벗어난 반복 행을 잡는 그물 — 가운뎃점 변종·빈칸 빠짐·겹빈칸을 모두 받아 본 뒤
# 위 정본과 견줘 어긋난 것만 오류로 돌려준다.
REPEAT_LOOSE_RE = re.compile(r"^.+?\s*\d+\s*[\u00b7\u30fb\u2027\u2219]\s*.+$")

# 사전은 행마다 늘어나는 칸을 자리표시 라벨 한 줄로 담는다(`연령별 단가 · 〈연령 구간 노출명〉`).
# 지시서는 그 자리에 실제 이름을 넣어 쓰므로(`연령별 단가 · 소아`) 허용 집합에는 자리표시를
# 뗀 bare 이름(`연령별 단가`)도 함께 넣어 둔다 — `strip_row_suffix()` 가 줄인 형태와 만난다.
PLACEHOLDER_SUFFIX_RE = re.compile(r"\s*[\u00b7\u2014\u2013]\s*\u3008[^\u3009]*\u3009\s*$")

# 상품 공통 화면의 칸이라 화면 사전이 일부러 담지 않는 이름 — 대조에서 통과시킨다
DICT_EXEMPT = {"상품명"}

# `체크` / `해제` 는 **체크박스 한 칸**의 값이다. `다중 체크`·`선택`·`라디오` 처럼 목록에서 고르는
# 칸은 고른 것을 `선택: …` 으로 적고, 아무것도 안 고르면 `비움` 이다 — 그 칸에는 끌 스위치가 없다.
CHECKBOX_KIND = "체크박스"
CHECK_VALUES = {"체크", "해제"}

# 금액이 아닌 숫자(날짜·시각·좌표·면적)는 대조에서 뺀다
DATE_RE = re.compile(r"\d{4}[-/.]\d{1,2}[-/.]\d{1,2}")
TIME_RE = re.compile(r"\d{1,2}:\d{2}(?::\d{2})?")
COORD_RE = re.compile(r"\d+\.\d{6,}")
AREA_RE = re.compile(r"\d[\d,]*(?:\.\d+)?\s*㎡")
# 전화번호 — `+` 로 시작하거나 하이픈으로 이어 붙인 숫자 묶음 (+84-297-0000000, 02-123-4567)
PHONE_RE = re.compile(r"\+?\d{1,4}(?:-\d{2,8}){2,5}")
NUM_RE = re.compile(r"\d[\d,]*(?:\.\d+)?")


def norm_field(name):
    """칸 이름 비교용 정규화 — 통화 꼬리표 제거 + 공백 정리."""
    return re.sub(r"\s+", " ", CURRENCY_SUFFIX_RE.sub("", name)).strip()


def strip_repeat_prefix(name):
    """`구간 1 · 수수료 값` → `수수료 값`. 반복 행이 아니면 그대로."""
    return REPEAT_PREFIX_RE.sub("", name, count=1).strip()


def strip_row_suffix(name):
    """`오퍼별 표시명 · Single` → `오퍼별 표시명` · `아동 추가 금액 — 소아` → `아동 추가 금액`.

    판매 연결 일괄 드로어의 표시명은 체크한 룸마다 칸이 하나씩 늘어난다 — 사전에는 한 줄
    (`오퍼별 표시명 · 〈룸 카테고리명〉`)로 있고 지시서는 룸 이름을 넣어 쓴다.
    """
    for base in ROW_SUFFIX_FIELDS:
        for sep in ROW_SUFFIX_SEPARATORS:
            if name.startswith(f"{base}{sep}"):
                return base
    return name


def strip_placeholder_suffix(label):
    """`연령별 단가 · 〈연령 구간 노출명〉` → `연령별 단가`. 자리표시가 없으면 그대로."""
    return PLACEHOLDER_SUFFIX_RE.sub("", label).strip()


def find_repeat_row_format_gaps(steps):
    """반복 행 이름이 정본 형식(`<칸 이름> <N> · <하위 칸>`)에서 벗어나면 오류.

    화면에서 지시서를 실행하는 도우미는 이 형태로 행을 찾는다 — 빈칸 없는 `구간 1· 수수료 값`,
    전각 가운뎃점 `구간 1 ・ 수수료 값` 은 같은 줄로 읽히지 않는다.
    """
    problems = []
    seen = set()
    for step in steps:
        if step_kind(step["title"]) in CALENDAR_STEP_KINDS:
            continue  # `A2 · 1박 이상 · 판매가` 는 반복 행이 아니라 가격 줄이다(전용 검사가 본다)
        for name, _ in step["rows"]:
            if not REPEAT_LOOSE_RE.match(name) or REPEAT_PREFIX_RE.match(name):
                continue
            if (step["num"], name) in seen:
                continue
            seen.add((step["num"], name))
            problems.append(
                f"{step['num']}단계: 반복 행 이름 `{name}` 이 정본 형식이 아니다 — "
                "`<칸 이름> <N> · <하위 칸>` 으로 적는다(홑 빈칸 · 가운뎃점은 빈칸으로 감싼 ` · `)"
            )
    return problems


def find_check_value_class_gaps(steps, kinds):
    """`체크`/`해제` 를 체크박스가 아닌 칸에 쓰면 오류 — 그 칸에는 끌 스위치가 없다.

    `다중 체크`·`선택`·`라디오` 는 고른 것을 `선택: …` 으로 적고, 아무것도 안 고르면 `비움` 이다.
    사전에 없는 이름은 건드리지 않는다(그쪽은 `사전에 없는 칸 이름` 이 따로 알린다).
    """
    problems = []
    for step in steps:
        if step_kind(step["title"]) in CALENDAR_STEP_KINDS:
            continue  # 가격 가감의 체크 세 줄은 전용 검사가 본다
        for name, value in step["rows"]:
            if value.strip() not in CHECK_VALUES:
                continue
            n = norm_field(name)
            for key in (n, strip_repeat_prefix(n), strip_row_suffix(n)):
                found = kinds.get(key)
                if found:
                    break
            if not found or CHECKBOX_KIND in found:
                continue
            kind = " · ".join(sorted(found))
            problems.append(
                f"{step['num']}단계: `{name}` 은 체크박스가 아니라 `{kind}` 다 — "
                f"고른 것은 `선택: …`, 아무것도 안 고르면 `비움` 으로 적는다(지금 `{value}`)"
            )
    return problems


def load_dictionary(path):
    """화면 사전에서 필드 label · screen_label 과 반복 행의 columns 를 모은다."""
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    labels = set()

    def add(value):
        """칸 이름 하나를 허용 집합에 넣는다 — 자리표시 라벨이면 bare 이름도 함께."""
        norm = norm_field(value)
        if not norm:
            return
        labels.add(norm)
        bare = strip_placeholder_suffix(norm)
        if bare and bare != norm:
            labels.add(bare)

    # `screens` 의 검증 배너 줄은 최상위 `validation` 키를 가리키는 참조(`ref`)라 칸이 없다 —
    # 정본 한 벌을 함께 읽어 그 화면의 칸도 사전에 들어오게 한다.
    screens = list(data.get("screens") or []) + list(data.get("supplemental_screens") or [])
    validation = data.get("validation")
    if isinstance(validation, dict):
        screens.append(validation)
    # 날짜 선택 칸(`date_selection`)이 선 화면의 원고 줄 — 화면 글자가 아니라 도구가 그 칸으로 옮기는 줄이다
    if any(field.get("key", "").startswith("date_selection")
           for screen in screens for block in screen.get("blocks") or [] for field in block.get("fields") or []):
        for label in DATE_SELECTION_MANUSCRIPT_LABELS:
            add(label)
    # `셀 상태 바꾸기` 의 원고 줄 — 그 화면(시즌 [기존 가격 상태 변경])은 2026-10-28 에 없어졌고 도구가 가격 캘린더 [판매 마감]
    # 으로 옮긴다(`stay_boot.js` `runCloseStep` · 설치 도구 `_calendar_close`). 사전에 그 화면이 없어도 원고의 줄이다.
    for label in CLOSE_STEP_LABELS:
        add(label)
    for screen in screens:
        for block in screen.get("blocks") or []:
            for field in block.get("fields") or []:
                for key in ("label", "screen_label"):
                    value = field.get(key)
                    if value:
                        add(value)
                # 옛 화면 글자(2026-10-28 사전부터) — 옛 원고가 쓰는 글자라 계속 받는다
                for alias in list(field.get("aliases") or []) + list(field.get("former_labels") or []):
                    add(alias)
                # 체크박스 칸은 지시서에서 `<칸 이름> · <체크박스 문구>` 로도 쓴다
                checkbox_text = field.get("checkbox_text")
                if checkbox_text:
                    for key in ("label", "screen_label"):
                        value = field.get(key)
                        if value:
                            add(f"{value} · {checkbox_text}")
                # 반복 행 필드가 열 이름 목록을 들고 있으면 그것도 허용한다(아직 없는 사전이면 무시)
                for column in field.get("columns") or []:
                    if isinstance(column, str):
                        add(column)
                    elif isinstance(column, dict):
                        for key in ("label", "screen_label"):
                            value = column.get(key)
                            if value:
                                add(value)
    for label in PENDING_DICTIONARY_FIELDS:
        add(label)
    return labels


def load_dictionary_kinds(path):
    """화면 사전에서 `{칸 이름: {종류, …}}` 를 모은다 — 같은 이름이 화면마다 다른 종류일 수 있다."""
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    screens = list(data.get("screens") or []) + list(data.get("supplemental_screens") or [])
    validation = data.get("validation")
    if isinstance(validation, dict):
        screens.append(validation)
    kinds = {}
    for screen in screens:
        for block in screen.get("blocks") or []:
            for field in block.get("fields") or []:
                kind = field.get("kind")
                if not kind:
                    continue
                for key in ("label", "screen_label"):
                    value = field.get(key)
                    if value:
                        kinds.setdefault(norm_field(value), set()).add(kind)
                for alias in field.get("aliases") or []:
                    kinds.setdefault(norm_field(alias), set()).add(kind)
    for label, kind in PENDING_DICTIONARY_FIELDS.items():
        kinds.setdefault(norm_field(label), {kind})
    return kinds


def norm_num(token):
    """숫자 토큰을 비교용 표준형으로. 실패하면 None."""
    try:
        return format(decimal.Decimal(token.replace(",", "")).normalize(), "f")
    except (decimal.InvalidOperation, ValueError):
        return None


def amounts_in(text, min_digits=3):
    """금액으로 볼 만한 숫자만 뽑는다 — 날짜·시각·좌표·면적·전화번호 제외, 3자리 이상이거나 소수."""
    cleaned = text
    for pat in (DATE_RE, PHONE_RE, TIME_RE, COORD_RE, AREA_RE):
        cleaned = pat.sub(" ", cleaned)
    found = []
    for m in NUM_RE.finditer(cleaned):
        token = m.group(0)
        whole = token.split(".")[0].replace(",", "")
        if len(whole) < min_digits and "." not in token:
            continue
        key = norm_num(token)
        if key:
            found.append((key, token))
    return found


def check(md_path, photos_dir=None, share_name=None, dictionary_path=None, contract_path=None,
          today=None):
    with open(md_path, encoding="utf-8") as handle:
        lines = handle.read().splitlines()
    text = "\n".join(lines)

    steps = [l for l in lines if l.startswith("## ")]
    saves = [l for l in lines if l.startswith("→ [")]

    rows = [ROW.match(l) for l in lines if ROW.match(l)]
    rows = [(m.group(1).strip(), m.group(2).strip()) for m in rows if m.group(1).strip() not in ("칸", "---")]
    kinds = {"입력": 0, "선택": 0, "체크": 0, "해제": 0, "비움": 0, "자동": 0, "파일": 0, "괄호": 0}
    for _, v in rows:
        if v.startswith("선택:"):
            kinds["선택"] += 1
        elif v == "체크":
            kinds["체크"] += 1
        elif v == "해제":
            kinds["해제"] += 1
        elif v.startswith("비움"):
            kinds["비움"] += 1
        elif v.startswith("자동 입력됨"):
            kinds["자동"] += 1
        elif v.startswith("파일:"):
            kinds["파일"] += 1
        elif v.startswith("(") and v.endswith(")"):
            kinds["괄호"] += 1
        else:
            kinds["입력"] += 1

    forb = {w: text.count(w) for w in FORBIDDEN if text.count(w)}
    circled = len(CIRCLED.findall(text))
    # 주소 칸(`Lot TT13` 같은 필지 번호)은 시트 좌표가 아니다 — 그 행은 검사하지 않는다
    def _address_row(l):
        m = ROW.match(l)
        return bool(m and "주소" in m.group(1))

    #: 인원 조합의 값은 **A-형 좌표**다(`A2,A3` · `A3:+14` · `A2C1_CHD_C1_INF`) — 시트 좌표가
    #: 아니라 화면이 요구하는 정본 표기다(2026-09-08 `services/occupancy_key`). 표 행뿐 아니라
    #: `카드: … 의 인원 조합 \`A2\` 행` · `주의: 이 룸만 인원 조합이 \`A2\` 하나다` 처럼
    #: 머리 줄에도 나온다.
    #:
    #: 거르는 축이 **둘**인 이유 — 어느 한쪽만으로는 구멍이 난다:
    #:  ① 자리(줄): `인원 조합` 이 적힌 줄에서만 눈감는다. 전역으로 `^A\d{1,2}$` 를
    #:     `CELL_EXCLUDE` 에 더하면 `A2` 는 통과하지만 **진짜 시트 A열 좌표 `A70` 까지
    #:     함께 눈감아**, 오탐을 없애려다 미탐을 만든다.
    #:  ② 모양(토큰): 그 줄에서도 A-형 좌표만 빼고 `B47` 은 그대로 잡는다. 줄만 보고
    #:     통째로 건너뛰면 `주의: 인원 조합은 요금표 B47 참고` 같은 줄이 통과한다.
    #: `_address_row`(주소 칸의 `Lot TT13`)와 같은 결이되 축이 하나 더 있다.
    #:
    #: ②의 단위는 **좌표 한 덩어리**(`OCCUPANCY_TOKEN_RE`)다 — 조각이 아니다. 종전에는
    #: `^A\d+$` 한 조각만 빼서 `A2C1_CHD_C1_INF` 의 둘째 조각 머리 `_C1` 이 C열 좌표로 잡혔고,
    #: 서버가 정상으로 받는 키에 검사기가 종료 코드 1을 냈다(2026-09-09 실측).
    def _occupancy_line(l):
        # 가격 캘린더 일괄 단계의 가격 줄(`A2 · 1박 이상 · 판매가`)과 `기준 조합` 줄도 A-형 좌표를 적는 자리다
        m = ROW.match(l)
        name = m.group(1).strip() if m else ""
        return "인원 조합" in l or name == CAL_BASE_FIELD or bool(CAL_PRICE_LINE_RE.match(name))

    def _keyed_spans(l):
        """그 줄에서 A-형 좌표가 차지한 구간 — 그 안의 토큰은 시트 좌표로 세지 않는다."""
        return [m.span() for m in OCCUPANCY_TOKEN_RE.finditer(l)] if _occupancy_line(l) else []

    cells = []
    for l in lines:
        if l.startswith("```") or _address_row(l):
            continue
        # MA02, XX01 Plus 같은 계약 코드는 호텔측 코드 값에 그대로 입력한다.
        if re.fullmatch(r"\s*\|\s*호텔측 코드\s*\|\s*[A-Z]{1,2}\d{1,3}(?: +[A-Za-z]+)?\s*\|\s*", l):
            continue
        spans = _keyed_spans(l)
        for m in CELL.finditer(l):
            if CELL_EXCLUDE.match(m.group(0)):
                continue
            if any(start <= m.start() and m.end() <= end for start, end in spans):
                continue
            cells.append(m.group(0))

    folders = [l for l in lines if l.startswith("폴더:")]
    bad_folder = []
    if share_name:
        expected = f"폴더: {share_name}/사진"
        bad_folder = [l for l in folders if l.strip() != expected]

    have = set()
    if photos_dir:
        if os.path.isdir(photos_dir):
            have = {f for f in os.listdir(photos_dir) if re.search(r"\.(jpe?g|png)$", f, re.I)}
    # 출처 URL 안의 파일명이 참조로 잡히지 않게 URL 부분은 떼고 찾는다
    ref_text = "\n".join(PHOTO_SRC_RE.sub(lambda m: f"- {m.group('name')}", l) for l in lines)
    referenced = set(FILE_REF_RE.findall(ref_text))
    bad_sources = [
        f"{m.group('name')} — {m.group('url')}"
        for m in (PHOTO_SRC_RE.match(l) for l in lines)
        if m and not HTTP_URL_RE.match(m.group("url"))
    ]
    missing_files = sorted(referenced - have) if photos_dir else []
    unused_files = sorted(have - referenced) if photos_dir else []

    parsed = parse_steps(lines)
    # 가격 캘린더 일괄 단계(`선택 날짜 가격 수정`·`선택 날짜 가격 가감`)는 `인원 조합`·`정가` 같은 이름을 다른 꼴로 쓴다 —
    # 시즌 채우기·가격 셀용 검사에는 그 단계를 빼고 넘기고, 전용 검사(`find_calendar_*`)가 본다.
    core = [step for step in parsed if step_kind(step["title"]) not in CALENDAR_STEP_KINDS]
    inventory_gaps = find_inventory_gaps(parsed)
    guide_day = guide_date(lines, today)
    past_sale_starts = find_past_sale_starts(parsed, guide_day)
    blank_booking_window = find_blank_booking_window(parsed)
    promotion_window_gaps = find_promotion_window_gaps(parsed)
    past_seasons = find_past_seasons(parsed, guide_day)
    season_overlaps = find_season_overlaps(parsed)
    season_date_problems = find_season_date_problems(parsed) + find_status_outside_season(parsed)
    plain_plan_values = find_plain_plan_values(parsed)
    needless_overwrite = find_needless_overwrite(parsed)
    cancel_policy_gaps = find_missing_cancel_policy(parsed)
    legacy_offer_steps = find_legacy_offer_edit_steps(parsed)
    rooms_before_offer = find_rooms_before_offer(parsed)
    skip_warning_steps = find_skip_warning_steps(parsed)
    unknown_step_kinds = find_unknown_step_kinds(parsed)
    campaign_uses = find_campaign_uses(parsed)
    target_offer_rows = find_target_offer_rows(parsed)
    retired_promotion_rows = find_retired_promotion_rows(parsed)
    age_band_order = find_age_band_order(parsed)
    age_band_overlaps = find_age_band_overlaps(parsed)
    band_code_formats = find_band_code_format(parsed)
    child_extra_missing = find_child_extra_missing(parsed)
    unresolved_ref_bands = find_unresolved_ref_bands(parsed)
    child_extra_values = find_child_extra_value_gaps(parsed)
    unmatched_fills = find_unmatched_fill_steps(parsed)
    child_extra_no_occupancy = find_child_extra_without_occupancy(parsed)
    child_lodging_addons = find_child_lodging_addon(parsed)
    occupancy_key_legacy = find_occupancy_key_legacy(core)
    occupancy_key_duplicates = find_occupancy_key_duplicates(core)
    occupancy_key_denormalized = find_occupancy_key_denormalized(core)
    plan_adjust_gaps = find_plan_adjust_gaps(parsed)
    occupancy_adjust_gaps = find_occupancy_adjust_gaps(core)
    amount_format_gaps = find_amount_format_gaps(core)
    los_prices_formats = find_los_prices_format(parsed)
    los_without_base_price = find_los_without_base_price(parsed)
    cell_los_nights = find_cell_los_nights(parsed)
    cell_occupancy_mismatch = find_cell_step_occupancy_mismatch(parsed)
    cell_coordinate_gaps = find_cell_step_without_filled_coordinate(parsed)
    audience_only_names = find_audience_only_names(parsed)
    hangul_room_names = find_hangul_room_names(parsed)
    room_bed_description_gaps = find_room_bed_description_gaps(parsed)
    room_combo_gaps = find_room_combo_gaps(parsed)
    fill_keys_outside_combos = find_fill_keys_outside_room_combos(parsed)
    extra_bed_rules = find_extra_bed_optional_rules(parsed)
    extra_bed_double_charges = find_extra_bed_double_charge(parsed)
    child_policy_gaps = find_child_policy_without_age_band(parsed)
    gala_addons = find_gala_addons(parsed)
    min_stay_rule_gaps = find_min_stay_rule_gaps(parsed)
    gala_surcharge_gaps = find_gala_surcharge_gaps(parsed)
    adult_only_names = find_adult_only_charge_names(parsed)
    scope_row_gaps = find_scope_row_gaps(parsed)
    scope_target_gaps = find_scope_target_gaps(parsed)
    scope_target_overlaps = find_scope_target_overlaps(parsed)
    benefit_frequency_gaps = find_benefit_frequency_without_quantity(parsed)
    create_only_fields = find_create_only_fields(parsed)
    room_photo_saves = find_room_photo_saves(parsed)
    photo_count_gaps = find_photo_count_gaps(parsed)
    photo_path_gaps = find_photo_path_gaps(parsed, photos_dir)
    folder_escapes = find_folder_line_escapes(folders)
    addon_card_gaps = find_addon_card_gaps(parsed)
    promo_common = find_promo_common_cards(parsed)
    season_saves = find_season_save_gaps(parsed)
    cancel_policy_saves = find_cancel_policy_save_gaps(parsed)
    repeat_row_formats = find_repeat_row_format_gaps(parsed)
    calendar_price_gaps = find_calendar_price_gaps(parsed, guide_day)
    calendar_adjust_gaps, calendar_adjust_warnings = find_calendar_adjust_gaps(parsed, guide_day)
    calendar_step_order = find_calendar_step_order(parsed)
    age_band_coverage = find_age_band_coverage(parsed)
    # 가격 캘린더 일괄 단계의 줄(칩 고르기 · 표 한 칸)은 사전 칸 이름이 아니다 — 다른 단계가 같은 이름을 쓰지 않으면 사전 대조에서 뺀다
    calendar_only_labels = calendar_step_labels(parsed) - {
        name for step in parsed if step_kind(step["title"]) not in CALENDAR_STEP_KINDS for name, _ in step["rows"]}
    currency = supply_currency(parsed)

    nums = [int(m.group(1)) for l in steps for m in [STEP_RE.match(l)] if m]
    seq_ok = nums == list(range(1, len(nums) + 1))

    titles = {}
    for l in lines:
        m = STEP_TITLE_RE.match(l)
        if m:
            titles.setdefault(int(m.group(1)), m.group(2))
    zero_missing = [
        want for i, want in enumerate(ZERO_STEPS, start=1) if want not in titles.get(i, "")
    ]

    dict_error = None
    unknown_fields = []
    check_value_classes = []
    field_keys = {"keys": {}, "renamed": [], "off_screen": [], "error": None}
    if dictionary_path:
        try:
            labels = load_dictionary(dictionary_path)
            field_kinds = load_dictionary_kinds(dictionary_path)
        except (OSError, ValueError) as e:
            dict_error = str(e)
        else:
            check_value_classes = find_check_value_class_gaps(parsed, field_kinds)
            seen = []
            for name, _ in rows:
                n = norm_field(name)
                if not n or n in labels or n in DICT_EXEMPT or n in seen:
                    continue
                if name in calendar_only_labels:  # 가격 캘린더 일괄 단계의 줄 — 전용 검사가 본다
                    continue
                if strip_repeat_prefix(n) in labels:  # 반복 행은 열 이름으로 한 번 더 본다
                    continue
                if strip_row_suffix(n) in labels:  # `오퍼별 표시명 · <룸 이름>` 은 앞부분으로 본다
                    continue
                if n == CAMPAIGN_FIELD:  # 걷힌 칸 — `find_campaign_uses` 가 오류로 잡는다(두 번 알리지 않는다)
                    continue
                if n in RETIRED_PROMOTION_FIELDS:  # 걷힌 칸 — `find_retired_promotion_rows` 가 오류로 잡는다
                    continue
                if BACKTICK_KEY_RE.match(n):  # 백틱 key(`` `min_nights` ``) — 그 단계 화면에서 `find_field_keys` 가 본다
                    continue
                seen.append(n)
            unknown_fields = seen
            field_keys = find_field_keys(parsed, dictionary_path, labels)

    contract_error = None
    loose_amounts = []
    if contract_path:
        try:
            with open(contract_path, encoding="utf-8") as handle:
                contract_text = handle.read()
        except OSError as e:
            contract_error = str(e)
        else:
            known = {key for key, _ in amounts_in(contract_text, min_digits=1)}
            seen_amounts = {}
            for name, v in rows:
                if "㎡" in name:  # 면적 칸은 값에 단위가 없다 — 칸 이름으로 걸러낸다
                    continue
                if NOT_MONEY_FIELD_RE.search(name):  # 개수·연도·인원·전화·좌표 칸은 금액이 아니다
                    continue
                for key, token in amounts_in(v):
                    if key not in known and key not in seen_amounts:
                        seen_amounts[key] = token
            loose_amounts = [seen_amounts[k] for k in sorted(seen_amounts, key=lambda x: decimal.Decimal(x))]

    return {
        "steps": len(steps), "saves": len(saves), "seq_ok": seq_ok, "rows": len(rows), "kinds": kinds,
        "forbidden": forb, "circled": circled, "sheet_cells": cells[:5],
        "folder_lines": len(folders), "bad_folder": bad_folder,
        "photos_checked": bool(photos_dir), "photos_have": len(have),
        "photos_missing": missing_files, "photos_unused": unused_files,
        "bad_sources": bad_sources,
        "zero_missing": zero_missing,
        "guide_date": guide_day,
        "past_sale_starts": past_sale_starts,
        "blank_booking_window": blank_booking_window,
        "promotion_window_gaps": promotion_window_gaps,
        "past_seasons": past_seasons,
        "season_overlaps": season_overlaps, "season_date_problems": season_date_problems,
        "plain_plan_values": plain_plan_values,
        "needless_overwrite": needless_overwrite,
        "cancel_policy_gaps": cancel_policy_gaps, "skip_warning_steps": skip_warning_steps,
        "unknown_step_kinds": unknown_step_kinds, "inventory_gaps": inventory_gaps,
        "customer_option_gaps": find_customer_option_gaps(parsed),
        "legacy_offer_steps": legacy_offer_steps, "rooms_before_offer": rooms_before_offer,
        "campaign_uses": campaign_uses,
        "target_offer_rows": target_offer_rows,
        "retired_promotion_rows": retired_promotion_rows,
        "age_band_order": age_band_order,
        "age_band_overlaps": age_band_overlaps,
        "band_code_formats": band_code_formats,
        "child_extra_missing": child_extra_missing,
        "child_extra_values": child_extra_values,
        "unresolved_ref_bands": unresolved_ref_bands,
        "unmatched_fills": unmatched_fills,
        "child_extra_no_occupancy": child_extra_no_occupancy,
        "child_lodging_addons": child_lodging_addons,
        "occupancy_key_legacy": occupancy_key_legacy,
        "occupancy_key_duplicates": occupancy_key_duplicates,
        "room_combo_gaps": room_combo_gaps,
        "fill_keys_outside_combos": fill_keys_outside_combos,
        "occupancy_key_denormalized": occupancy_key_denormalized,
        "plan_adjust_gaps": plan_adjust_gaps,
        "occupancy_adjust_gaps": occupancy_adjust_gaps,
        "amount_format_gaps": amount_format_gaps,
        "los_prices_formats": los_prices_formats,
        "los_without_base_price": los_without_base_price,
        "cell_los_nights": cell_los_nights,
        "cell_occupancy_mismatch": cell_occupancy_mismatch,
        "cell_coordinate_gaps": cell_coordinate_gaps,
        "audience_only_names": audience_only_names,
        "hangul_room_names": hangul_room_names,
        "room_bed_description_gaps": room_bed_description_gaps,
        "extra_bed_rules": extra_bed_rules,
        "extra_bed_double_charges": extra_bed_double_charges,
        "child_policy_gaps": child_policy_gaps,
        "gala_addons": gala_addons,
        "min_stay_rule_gaps": min_stay_rule_gaps,
        "gala_surcharge_gaps": gala_surcharge_gaps,
        "adult_only_names": adult_only_names,
        "scope_row_gaps": scope_row_gaps,
        "scope_target_gaps": scope_target_gaps,
        "scope_target_overlaps": scope_target_overlaps,
        "benefit_frequency_gaps": benefit_frequency_gaps,
        "create_only_fields": create_only_fields,
        "room_photo_saves": room_photo_saves,
        "photo_count_gaps": photo_count_gaps,
        "photo_path_gaps": photo_path_gaps, "folder_escapes": folder_escapes,
        "addon_card_gaps": addon_card_gaps,
        "promo_common": promo_common, "season_saves": season_saves,
        "cancel_policy_saves": cancel_policy_saves,
        "repeat_row_formats": repeat_row_formats,
        "check_value_classes": check_value_classes,
        "calendar_price_gaps": calendar_price_gaps,
        "calendar_adjust_gaps": calendar_adjust_gaps,
        "calendar_adjust_warnings": calendar_adjust_warnings,
        "calendar_step_order": calendar_step_order,
        "age_band_coverage": age_band_coverage,
        "currency": currency,
        "dict_checked": bool(dictionary_path), "dict_error": dict_error, "unknown_fields": unknown_fields,
        "field_keys": field_keys["keys"], "renamed_labels": field_keys["renamed"],
        "off_screen_fields": field_keys["off_screen"], "field_key_error": field_keys["error"],
        "contract_checked": bool(contract_path), "contract_error": contract_error,
        "loose_amounts": loose_amounts,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description="입력 지시서(manual.md) 형식 검사")
    ap.add_argument("manual", help="검사할 manual.md 경로")
    ap.add_argument("--photos", default=None, help="사진 폴더 (선택 — 주면 파일 존재까지 확인)")
    ap.add_argument("--share-name", default=None,
                    help="공유 폴더명 (선택 — 주면 `폴더:` 줄 형식까지 확인, 예: 우에노_토우가네야. "
                         "생략해도 원고가 `<이름>/_원고/manual.md` 자리면 경로에서 알아낸다)")
    ap.add_argument("--dictionary", default=None,
                    help="화면 사전 JSON (선택 — 생략하면 ../references/screen-dictionary.json 을 자동으로 씀)")
    ap.add_argument("--contract", default=None, help="계약서 md (선택 — 주면 금액이 계약서에 있는지 경고로 알림)")
    ap.add_argument("--strict", action="store_true",
                    help="경고(사전에 없는 칸 이름 · 계약서에 없는 금액)를 실패로 다룬다")
    args = ap.parse_args(argv)

    if not os.path.exists(args.manual):
        print(f"파일 없음: {args.manual}")
        return 1

    dictionary = args.dictionary
    if dictionary is None:
        default_dict = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), os.pardir, "references", "screen-dictionary.json"
        )
        if os.path.exists(default_dict):
            dictionary = os.path.normpath(default_dict)

    share_name = args.share_name
    derived_share = None
    if not share_name:
        derived_share = derive_share_name(args.manual)
        share_name = derived_share

    r = check(args.manual, args.photos, share_name, dictionary, args.contract)

    problems = []
    if r["steps"] != r["saves"]:
        problems.append(f"단계 {r['steps']} ≠ 저장 {r['saves']}")
    if not r["seq_ok"]:
        problems.append("단계 번호 불연속")
    if r["forbidden"]:
        problems.append(f"금지어 {r['forbidden']}")
    if r["circled"]:
        problems.append(f"원문자 {r['circled']}")
    if r["sheet_cells"]:
        problems.append(f"좌표 의심 {r['sheet_cells']}")
    if r["bad_folder"]:
        problems.append(f"폴더 줄 이상 {r['bad_folder'][:2]}")
    if r["photos_missing"]:
        problems.append(f"없는 사진 참조 {r['photos_missing']}")
    if r["zero_missing"]:
        problems.append("0단계(환율·거래처·도시 확인) 누락")
    for p in (r["past_sale_starts"] + r["past_seasons"]
              + r["season_overlaps"] + r["season_date_problems"] + r["cancel_policy_gaps"] + r["skip_warning_steps"]
              + r["unknown_step_kinds"] + r["inventory_gaps"] + r["customer_option_gaps"]
              + r["legacy_offer_steps"] + r["rooms_before_offer"]
              + r["campaign_uses"] + r["target_offer_rows"] + r["retired_promotion_rows"] + r["age_band_order"] + r["age_band_overlaps"]
              + r["band_code_formats"] + r["child_extra_missing"]
              + r["child_extra_values"] + r["child_extra_no_occupancy"]
              + r["promotion_window_gaps"]
              + r["child_lodging_addons"] + r["occupancy_key_legacy"]
              + r["occupancy_key_duplicates"] + r["occupancy_key_denormalized"]
              + r["room_combo_gaps"] + r["fill_keys_outside_combos"]
              + r["plan_adjust_gaps"]
              + r["occupancy_adjust_gaps"] + r["amount_format_gaps"]
              + r["los_prices_formats"] + r["los_without_base_price"]
              + r["cell_los_nights"]
              + r["cell_occupancy_mismatch"] + r["cell_coordinate_gaps"]
              + r["audience_only_names"] + r["room_bed_description_gaps"] + r["gala_addons"] + r["min_stay_rule_gaps"]
              + r["gala_surcharge_gaps"] + r["create_only_fields"]
              + r["room_photo_saves"] + r["photo_count_gaps"] + r["addon_card_gaps"]
              + r["photo_path_gaps"] + r["folder_escapes"]
              + r["promo_common"] + r["season_saves"] + r["cancel_policy_saves"]
              + r["repeat_row_formats"] + r["check_value_classes"]
              + r["scope_row_gaps"] + r["scope_target_gaps"]
              + r["benefit_frequency_gaps"]
              + r["calendar_price_gaps"] + r["calendar_adjust_gaps"] + r["age_band_coverage"]):
        problems.append(p)
    if r["dict_error"]:
        problems.append(f"화면 사전 읽기 실패 {r['dict_error']}")
    if r["contract_error"]:
        problems.append(f"계약서 읽기 실패 {r['contract_error']}")

    warnings = []
    if r["currency"] and r["currency"] != DEFAULT_CURRENCY:
        warnings.append(
            f"공급 통화가 {DEFAULT_CURRENCY} 가 아니다({r['currency']}) — "
            "사용자에게 확인받은 기록이 changes.md 에 있어야 한다"
        )
    for w in r["blank_booking_window"]:
        warnings.append(w)
    for w in r["needless_overwrite"]:
        warnings.append(w)
    for w in r["unmatched_fills"]:
        warnings.append(w)
    for w in r["unresolved_ref_bands"]:
        warnings.append(w)
    for w in r["child_policy_gaps"]:
        warnings.append(w)
    for w in r["adult_only_names"]:
        warnings.append(w)
    for w in r["hangul_room_names"]:
        warnings.append(w)
    for w in r["extra_bed_rules"] + r["extra_bed_double_charges"]:
        warnings.append(w)
    for w in r["scope_target_overlaps"]:
        warnings.append(w)
    for w in r["calendar_adjust_warnings"] + r["calendar_step_order"]:
        warnings.append(w)
    if r["plain_plan_values"]:
        warnings.append(f"`요금제(선택)` 맨 글자 {len(r['plain_plan_values'])}개: {r['plain_plan_values'][:5]}")
    if r["renamed_labels"]:
        warnings.append(f"옛 화면 글자 {len(r['renamed_labels'])}개 — 지금 글자로 바꾸면 좋다(옛 글자도 받는다): "
                        f"{r['renamed_labels'][:10]}")
    if r["off_screen_fields"]:
        warnings.append(f"그 단계 화면에 없는 칸 {len(r['off_screen_fields'])}개: {r['off_screen_fields'][:10]}")
    if r["field_key_error"]:
        warnings.append(f"칸 key 를 풀지 못했다 — {r['field_key_error']}")
    if r["unknown_fields"]:
        shown = r["unknown_fields"][:15]
        msg = f"사전에 없는 칸 이름 {len(r['unknown_fields'])}개: {shown}"
        (problems if args.strict else warnings).append(msg)
    if r["bad_sources"]:
        warnings.append(f"사진 출처 형식 {len(r['bad_sources'])}개 (http(s):// 아님): {r['bad_sources'][:5]}")
    if r["loose_amounts"]:
        shown = r["loose_amounts"][:15]
        msg = f"계약서에 없는 금액 {len(r['loose_amounts'])}개: {shown}"
        (problems if args.strict else warnings).append(msg)

    k = r["kinds"]
    print(
        f"단계 {r['steps']} · 값 {r['rows']} "
        f"(입력 {k['입력']} 선택 {k['선택']} 체크 {k['체크']} 해제 {k['해제']} 비움 {k['비움']} 자동 {k['자동']} 파일 {k['파일']}) "
        f"· 폴더줄 {r['folder_lines']}"
    )
    if r["photos_checked"]:
        print(f"사진 {r['photos_have']}장 확인 (미사용 {len(r['photos_unused'])})")
    else:
        print("사진 폴더 미지정 — 파일 존재 확인 건너뜀 (--photos 로 지정)")
    if derived_share:
        print(f"공유 폴더명 `{derived_share}` — 원고 경로(`<이름>/{DRAFT_DIR}/manual.md`)에서 알아냄")
    elif not share_name:
        print("공유 폴더명 미지정 — `폴더:` 줄 형식 확인 건너뜀 (--share-name 으로 지정)")
    if not r["dict_checked"]:
        print("화면 사전 없음 — 칸 이름 확인 건너뜀 (--dictionary 로 지정)")
    if not r["contract_checked"]:
        print("계약서 미지정 — 금액 대조 건너뜀 (--contract 로 지정)")

    for w in warnings:
        print(f"   ⚠ {w}")

    if problems:
        for p in problems:
            print(f"   ✗ {p}")
        print("문제 있음")
        return 1

    print("ALL OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
