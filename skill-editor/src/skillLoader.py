import os
import json
import math
from eudplib import *

# skills.json 자동 탐색 (같은 폴더 -> 상위 ../data/ 폴더)
_BASE_DIR = os.path.dirname(__file__)
_CANDIDATES = [
    os.path.join(_BASE_DIR, "skills.json"),
    os.path.join(_BASE_DIR, "..", "data", "skills.json"),
]
_JSON_PATH = next((p for p in _CANDIDATES if os.path.isfile(p)), None)
if _JSON_PATH is None:
    raise FileNotFoundError(
        "skills.json을 찾을 수 없습니다. "
        "skillLoader.py와 같은 폴더 또는 ../data/ 폴더에 skills.json을 배치해 주세요."
    )

with open(_JSON_PATH, "r", encoding="utf-8") as _f:
    _RAW = json.load(_f)

# epScript 부호 없는 32비트 정수 연산용 바이어스
OFFSET_BIAS = 4096
TRIG_SCALE  = 256
TRIG_BIAS   = 256

# 32방향 회전 테이블 (dir 0 = 동쪽/+X, 시계 방향 11.25도 단위)
COS32 = EUDArray([int(round(math.cos(math.pi * 2 * i / 32) * TRIG_SCALE)) + TRIG_BIAS for i in range(32)])
SIN32 = EUDArray([int(round(math.sin(math.pi * 2 * i / 32) * TRIG_SCALE)) + TRIG_BIAS for i in range(32)])

def _encode_vfx_target(val, mode):
    """mode==4(VFX_SPRITE)는 Weapon ID 정수, 그 외는 EncodeUnit"""
    if val is None or val == "":
        return 0
    if isinstance(val, (int, float)):
        return int(val)
    s = str(val).strip()
    if not s:
        return 0
    if s.isdigit():
        return int(s)
    if mode == 4:
        return EncodeWeapon(s)
    return EncodeUnit(s)

_skills = _RAW.get("skills", [])
SKILL_COUNT = len(_skills)

_skill_start = []
_skill_end = []
_skill_dur = []
_skill_cd = []
_skill_names = []

_n_frame = []
_n_dx = []
_n_dy = []
_n_radius = []
_n_dmg = []
_n_vfx_mode = []
_n_vfx_unit = []
_n_vfx_dur = []
_n_cc_type = []
_n_cc_val = []
_n_sound = []

SKILL_IDX = {}

for _idx, _sk in enumerate(_skills):
    _sid = str(_sk.get("id", f"SKILL_{_idx}")).strip()
    globals()[f"SKILL_{_sid}"] = _idx
    SKILL_IDX[_sid] = _idx

    _nodes = sorted(_sk.get("nodes", []), key=lambda x: int(x.get("frame", 0)))
    _start = len(_n_frame)
    _max_frame = 0

    for _nd in _nodes:
        _fr = max(0, int(_nd.get("frame", 0)))
        if _fr > _max_frame:
            _max_frame = _fr
        _mode = int(_nd.get("vfxMode", 0))
        _n_frame.append(_fr)
        _n_dx.append(int(_nd.get("dx", 0)) + OFFSET_BIAS)
        _n_dy.append(int(_nd.get("dy", 0)) + OFFSET_BIAS)
        _n_radius.append(max(0, int(_nd.get("radius", 0))))
        _n_dmg.append(max(0, int(_nd.get("dmgPct", 0))))
        _n_vfx_mode.append(_mode)
        _n_vfx_unit.append(_encode_vfx_target(_nd.get("vfxUnit", 0), _mode))
        _n_vfx_dur.append(max(0, int(_nd.get("vfxDur", 0))))
        _n_cc_type.append(int(_nd.get("ccType", 0)))
        _n_cc_val.append(max(0, int(_nd.get("ccVal", 0))))
        _n_sound.append(int(_nd.get("sound", 0)))

    _end = len(_n_frame)
    _skill_start.append(_start)
    _skill_end.append(_end)
    _skill_dur.append(_max_frame + 1)
    _skill_cd.append(max(0, int(_sk.get("cooldown", 0))))
    _skill_names.append(Db(str(_sk.get("name", _sid))))

# 빈 JSON 방어
if not _skill_start:
    _skill_start = [0]
    _skill_end   = [0]
    _skill_dur   = [1]
    _skill_cd    = [0]
    _skill_names = [Db("")]

if not _n_frame:
    _n_frame = [0]
    _n_dx = [OFFSET_BIAS]
    _n_dy = [OFFSET_BIAS]
    _n_radius = [0]
    _n_dmg = [0]
    _n_vfx_mode = [0]
    _n_vfx_unit = [0]
    _n_vfx_dur = [0]
    _n_cc_type = [0]
    _n_cc_val = [0]
    _n_sound = [0]

SKILL_NODE_START = EUDArray(_skill_start)
SKILL_NODE_END   = EUDArray(_skill_end)
SKILL_DURATION   = EUDArray(_skill_dur)
SKILL_COOLDOWN   = EUDArray(_skill_cd)
SKILL_NAME       = EUDArray(_skill_names)

NODE_FRAME    = EUDArray(_n_frame)
NODE_DX       = EUDArray(_n_dx)
NODE_DY       = EUDArray(_n_dy)
NODE_RADIUS   = EUDArray(_n_radius)
NODE_DMG_PCT  = EUDArray(_n_dmg)
NODE_VFX_MODE = EUDArray(_n_vfx_mode)
NODE_VFX_UNIT = EUDArray(_n_vfx_unit)
NODE_VFX_DUR  = EUDArray(_n_vfx_dur)
NODE_CC_TYPE  = EUDArray(_n_cc_type)
NODE_CC_VAL   = EUDArray(_n_cc_val)
NODE_SOUND    = EUDArray(_n_sound)
