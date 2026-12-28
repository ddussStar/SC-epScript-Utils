import os
import json
from types import SimpleNamespace
from eudplib import *

# game_data.json 자동 탐색
# 1순위: dataLoader.py와 같은 폴더 (TriggerEditor/ 또는 data/)
# 2순위: 상위 폴더의 data/ 폴더 (lib/dataLoader.py + data/game_data.json 구조)
_BASE_DIR = os.path.dirname(__file__)
_CANDIDATE_PATHS = [
    os.path.join(_BASE_DIR, "game_data.json"),
    os.path.join(_BASE_DIR, "..", "data", "game_data.json"),
]

_JSON_PATH = next((p for p in _CANDIDATE_PATHS if os.path.isfile(p)), None)
if _JSON_PATH is None:
    raise FileNotFoundError(
        "game_data.json을 찾을 수 없습니다. "
        "dataLoader.py와 같은 폴더 또는 ../data/ 폴더에 game_data.json을 배치해 주세요."
    )

with open(_JSON_PATH, "r", encoding="utf-8") as _f:
    _RAW = json.load(_f)

_COLOR_CACHE = {}

def _color_db(code_int):
    """스타크래프트 텍스트 색상 코드 정수(예: 4 -> \x04)를 Db로 변환 (중복 생성 방지)"""
    if code_int not in _COLOR_CACHE:
        if code_int == 0:
            _COLOR_CACHE[code_int] = Db("")
        else:
            _COLOR_CACHE[code_int] = Db(bytes([code_int]))
    return _COLOR_CACHE[code_int]

def _is_int_str(s):
    s = s.strip()
    if not s:
        return False
    if s[0] in ("-", "+"):
        return s[1:].isdigit()
    return s.isdigit()

def _convert_val(val, col_type):
    if col_type == "string":
        return Db("" if val is None else str(val))
    elif col_type == "color":
        if val is None or val == "":
            return _color_db(4)  # 기본 흰색(\x04)
        return _color_db(int(val))
    elif col_type == "unit":
        if val is None or val == "":
            return 0
        if isinstance(val, (int, float)):
            return int(val)
        s = str(val).strip()
        if not s:
            return 0
        return int(s) if _is_int_str(s) else EncodeUnit(s)
    elif col_type == "location":
        if val is None or val == "":
            return 0
        if isinstance(val, (int, float)):
            return int(val)
        s = str(val).strip()
        if not s:
            return 0
        return int(s) if _is_int_str(s) else EncodeLocation(s)
    elif col_type == "upgrade":
        if val is None or val == "":
            return 0
        if isinstance(val, (int, float)):
            return int(val)
        s = str(val).strip()
        if not s:
            return 0
        return int(s) if _is_int_str(s) else EncodeUpgrade(s)
    elif col_type == "bool":
        if isinstance(val, str):
            return 1 if val.strip().lower() in ("1", "true", "yes", "on", "y") else 0
        return 1 if val else 0
    else:  # int
        if val is None or val == "":
            return 0
        return int(float(val))

def _load_table(table_data):
    columns = table_data.get("columns", [])
    rows = table_data.get("rows", [])
    key_col = table_data.get("keyCol", columns[0]["name"] if columns else "")

    ns = SimpleNamespace(
        COUNT=len(rows),
        IDX={},
        ROW={},
    )

    # 1) 런타임용 EUDArray 생성 (빈 테이블일 때도 빌드 에러 방지용 [0])
    for col_idx, col in enumerate(columns):
        cname = col["name"]
        ctype = col.get("type", "int")
        if rows:
            vals = [
                _convert_val(r[col_idx] if col_idx < len(r) else None, ctype)
                for r in rows
            ]
        else:
            vals = [0]
        setattr(ns, cname, EUDArray(vals))

    # 2) 컴파일 타임 이름 조회용 IDX / ROW 딕셔너리 생성
    key_idx = next((i for i, c in enumerate(columns) if c["name"] == key_col), 0)
    for row_idx, r in enumerate(rows):
        raw_key = r[key_idx] if key_idx < len(r) else ""
        key = str("" if raw_key is None else raw_key).strip()
        if not key:
            continue

        ns.IDX[key] = row_idx
        row_ns = SimpleNamespace()
        for col_idx, col in enumerate(columns):
            cname = col["name"]
            ctype = col.get("type", "int")
            v = r[col_idx] if col_idx < len(r) else None
            setattr(row_ns, cname, _convert_val(v, ctype))
        ns.ROW[key] = row_ns

    return ns

# 모든 테이블을 모듈 최상위 이름으로 자동 등록
# 예: db.Units.HP[idx], db.Units.COUNT, db.Units.IDX["신병 마린"], db.Units.ROW["신병 마린"].HP
for _tname, _tdata in _RAW.get("tables", {}).items():
    globals()[_tname] = _load_table(_tdata)
