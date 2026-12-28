# SC-epScript-Utils

스타크래프트 리마스터(EUD / epScript) 맵 제작용 개인 라이브러리 및 웹 에디터 모음입니다.

## 🌐 웹 에디터 바로가기

| 도구 | 웹 에디터 링크 | 설명 |
| --- | --- | --- |
| **통합 허브** | [메인 대시보드 열기](https://ddussstar.github.io/SC-epScript-Utils/) | 모든 웹 에디터 선택 화면 |
| **SC-MouseUI** | [MouseUI 에디터 열기](https://ddussstar.github.io/SC-epScript-Utils/mouse-ui/) | 채팅창 텍스트 UI·버튼·토글·입력칸 배치 (`ui_layout.json`) |
| **SC-DataSet** | [DataSet 에디터 열기](https://ddussstar.github.io/SC-epScript-Utils/dataset/) | 엑셀 없는 데이터 테이블 관리 (`game_data.json`, `Ctrl+S` 덮어쓰기) |
| **SC-SkillEditor** | [SkillEditor 열기](https://ddussstar.github.io/SC-epScript-Utils/skill-editor/) | 2D 캔버스·24fps 타임라인 스킬 장판·이펙트 제작 (`skills.json`) |

> **팁:** 크롬(Chrome) 또는 엣지(Edge)에서 열면 로컬 JSON 파일에 `Ctrl+S`로 바로 덮어쓰기할 수 있습니다.

---

## 📁 저장소 구조

```text
SC-epScript-Utils/
├── index.html            # 웹 에디터 통합 허브 (3종 바로가기)
├── README.md             # 사용 설명서 및 바로가기
├── .gitignore            # 빌드 임시파일 제외
├── mouse-ui/
│   ├── index.html        # MouseUI 비주얼 에디터
│   └── src/
│       ├── MouseUI.eps
│       ├── UIInputBox.eps
│       └── uiLoader.py
├── dataset/
│   ├── index.html        # DataSet 테이블 에디터
│   └── src/
│       └── dataLoader.py
└── skill-editor/
    ├── index.html        # SkillEditor 캔버스/타임라인 에디터
    ├── README.md
    ├── src/
    │   ├── SkillEngine.eps
    │   └── skillLoader.py
    └── example/
        ├── skills.json
        └── main.eps
```

---

## 🛠️ 맵 프로젝트(`TriggerEditor`) 배치 추천

`main.eps`는 반드시 **`TriggerEditor` 최상단**에 두어야 `PluginVariables` 로드 에러가 나지 않습니다.

```text
TriggerEditor/
├── main.eps              # 진입점 (반드시 최상단 유지)
├── lib/
│   ├── MouseUI.eps
│   ├── UIInputBox.eps    # 입력칸 사용 시 (상단 import .MouseUI as ui;)
│   ├── uiLoader.py
│   ├── dataLoader.py     # ../data/game_data.json 자동 탐색
│   ├── SkillEngine.eps   # lib/ 배치 시 상단 import .skillLoader as skData;
│   └── skillLoader.py    # ../data/skills.json 자동 탐색
└── data/
    ├── ui_layout.json
    ├── game_data.json
    └── skills.json
```

---

## ⚡ 빠른 설정 메모 (복붙용)

### 1. MouseUI 필수 MSQC 설정 (4줄)
```text
readMode.Exactly(1); MouseDown(L) : mouseClick, 1
readMode.Exactly(1); MouseDown(L); val, 0x6CDDC4 : mouseUserX
readMode.Exactly(1); MouseDown(L); val, 0x6CDDC8 : mouseUserY
readMode.Exactly(1); MouseDown(L); val, screenSizeX : screenUserX
```
* **입력칸(`UIInputBox.eps`) 추가 시 MSQC 1줄:** `ibSendPkt.AtLeast(1); val, ibSendPkt : ibRecvPkt`
* **맵별 확인 3가지 (`MouseUI.eps` 상단):** `MAP_HALF_SIZE`, `checkScreen` 로케이션, `TEXT_BASE_Y`

### 2. DataSet 기본 호출 (`main.eps`)
```eps
import lib.dataLoader as db; // 같은 폴더면 import dataLoader as db;

// 이름으로 조회 (컴파일 타임, 부하 0)
const hp  = db.Units.ROW["신병 마린"].HP;
const idx = db.Units.IDX["신병 마린"];

// 인덱스로 조회 (런타임 EUDArray)
const unitId = db.Units.UNIT_ID[idx];
println(ptr2s(db.Items.COLOR[0]), ptr2s(db.Items.NAME[0]));
```

### 3. SkillEditor 필수 설정 & 호출 (`main.eps`)
* **필수 로케이션 2개:** 맵에 `skillLoc`, `skillLoc2` 배치
* **맵별 확인 (`SkillEngine.eps` 상단):** `MAP_W`, `MAP_H`, `TARGET_MODE`(0=PvE, 1=PvP), `ENEMY_PLAYER`(기본 P8)
* **EUD 터보 필수:** `beforeTriggerExec()`에 터보가 있어야 24fps로 정상 재생됩니다.

```eps
import lib.SkillEngine as sk;
import lib.skillLoader as skData;

function beforeTriggerExec() {
    SetMemory(0x6509A0, SetTo, 0); // EUD 터보 (필수)
}

function afterTriggerExec() {
    sk.update(); // 매 프레임 1회 갱신 (필수)
}

// 스킬 발동 (좌표 시전 / 유닛 제자리 시전)
// sk.castAt(cp, targetX, targetY, skData.SKILL_METEOR, heroAtk);
// sk.castOnUnit(cp, heroEpd, skData.SKILL_SPIRAL_NOVA, heroAtk);
```