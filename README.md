# SC-epScript-Utils

스타크래프트 리마스터(EUD / epScript) 맵 제작용 개인 라이브러리 및 웹 에디터 모음입니다.

## 🌐 웹 에디터 바로가기

| 도구 | 웹 에디터 링크 | 설명 |
| --- | --- | --- |
| **통합 허브** | [메인 대시보드 열기](https://ddussstar.github.io/SC-epScript-Utils/) | 모든 웹 에디터 선택 화면 |
| **SC-MouseUI** | [MouseUI 에디터 열기](https://ddussstar.github.io/SC-epScript-Utils/mouse-ui/) | 채팅창 텍스트 UI·버튼·토글·입력칸 배치 (`ui_layout.json`) |
| **SC-DataSet** | [DataSet 에디터 열기](https://ddussstar.github.io/SC-epScript-Utils/dataset/) | 엑셀 없는 데이터 테이블 관리 (`game_data.json`, `Ctrl+S` 덮어쓰기) |

> **팁:** 크롬(Chrome) 또는 엣지(Edge)에서 열면 로컬 JSON 파일에 `Ctrl+S`로 바로 덮어쓰기할 수 있습니다.

---

## 📁 저장소 구조

```text
SC-epScript-Utils/
├── index.html            # 웹 에디터 통합 허브
├── README.md             # 사용 설명서 및 바로가기
├── .gitignore            # 빌드 임시파일 제외
├── mouse-ui/
│   ├── index.html        # MouseUI 비주얼 에디터
│   └── src/
│       ├── MouseUI.eps
│       ├── UIInputBox.eps
│       └── uiLoader.py
└── dataset/
    ├── index.html        # DataSet 테이블 에디터
    └── src/
        └── dataLoader.py
```

---

## 🛠️ 맵 프로젝트(`TriggerEditor`) 배치 추천

```text
TriggerEditor/
├── main.eps
├── lib/
│   ├── MouseUI.eps
│   ├── UIInputBox.eps    # 입력칸 사용 시 (상단 import .MouseUI as ui;)
│   ├── uiLoader.py
│   └── dataLoader.py     # ../data/game_data.json 자동 탐색
└── data/
    ├── ui_layout.json
    └── game_data.json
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
* **입력칸 추가 시 ChatEvent 기본 주소 켜기:** `58D900 / 58D904 / 58D908 / 58D90C`
* **맵별 확인 3가지 (`MouseUI.eps` 상단):** `MAP_HALF_SIZE`, `checkScreen` 로케이션, `TEXT_BASE_Y = 111`

### 2. DataSet 기본 호출 (`main.eps`)
```eps
import lib.dataLoader as db; // 같은 폴더면 import dataLoader as db;

// 이름으로 조회 (컴파일 타임)
const hp = db.Units.ROW["신병 마린"].HP;
const idx = db.Units.IDX["신병 마린"];

// 인덱스로 조회 (런타임 EUDArray)
const unitId = db.Units.UNIT_ID[idx];
println(ptr2s(db.Items.COLOR[0]), ptr2s(db.Items.NAME[0]));
```