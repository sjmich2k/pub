# pub

공개용 정적 파일 모음.

## kg.js — 선수 지식 그래프 엔진

Claude 대화창 위젯에서 쓰는 인터랙티브 선수 지식 그래프 렌더러입니다.
엔진은 이 파일에 고정되어 있고, 위젯에는 그래프 데이터만 넣으면 됩니다.

### 사용법

```html
<div id="kg-root"></div>
<script src="https://cdn.jsdelivr.net/gh/<github-id>/pub@v2/kg.js"></script>
<script>
KG.render({
  target: "sd",
  topic: "Stable Diffusion",
  lang: "ko",
  rows: ["기초", "빌딩 블록", "핵심 모듈", "결합 방식", "목표"],
  nodes: [
    { id: "clip", label: "CLIP", full: "Contrastive Language-Image Pre-training",
      sub: "텍스트 인코더", lv: 2, col: 2, desc: "...",
      ascii: R`
 text --> [Text Enc] --> t
`, tex: String.raw`...`, why: "..." }
  ],
  edges: [["attn", "clip"]]
});
</script>
```

### 노드 필드

| 필드 | 필수 | 설명 |
|---|---|---|
| `id` | O | 고유 id |
| `label` | O | 노드 제목 (16자 이하) |
| `full` | 줄임말이면 O | 풀네임. 상세 패널 제목 아래와 노드 툴팁에 표시 |
| `sub` | O | 부제 |
| `lv` | O | 층 (0 = 기초, 최댓값 = 목표) |
| `col` |  | 가로 칸 0–3 (0.5 단위 가능) |
| `desc` | O | 1–2문장 설명 |
| `ascii` | O | 아스키 그림. `R` 태그 사용 |
| `tex` |  | KaTeX 수식. `String.raw` 사용 |
| `why` | O | 목표와의 관계 |

### 그래프 옵션

- `target`: 목표 노드 id
- `topic`: 새 채팅 프롬프트에 쓰이는 주제 이름
- `lang`: `"ko"`(기본) 또는 `"en"`
- `rows`: 층별 캡션
- `KG.render(G, root)`: `root`를 생략하면 `#kg-root`에 그립니다.

수식이 있으면 KaTeX를 cdnjs에서 자동으로 불러옵니다.

### 버전

새 버전은 새 태그(`v2`, `v3` …)로 올리고, 스킬의 주소도 같은 태그로 바꿉니다.

## prereq-knowledge-graph 스킬 (Claude 플러그인)

`kg.js`를 쓰는 스킬이 `plugins/prereq-knowledge-graph/`에 있고, 이 repo 자체가 플러그인 마켓플레이스입니다.

Claude Code에서 설치:

```
/plugin marketplace add sjmich2k/pub
/plugin install prereq-knowledge-graph@sjmich2k-pub
```

스킬 본문만 필요하면 `plugins/prereq-knowledge-graph/skills/prereq-knowledge-graph/SKILL.md`를
`~/.claude/skills/prereq-knowledge-graph/SKILL.md`에 복사해도 됩니다.
엔진 태그를 올리면(`v3` …) SKILL.md 템플릿의 주소와 `plugin.json`/`marketplace.json`의 `version`도 같이 올립니다.

## schutt-style-architecture 스킬 (Claude 플러그인)

PaiNN 논문(Schütt et al., ICML 2021) Fig. 2 스타일로 모델 아키텍처 그림을 그리는 스킬입니다. 이름은 PaiNN 1저자에서 따왔습니다.
결과물은 브라우저로 여는 HTML 한 파일입니다. 패널 a에 전체 모델, b·c…에 내부 블록을 그리고, 회색 레이어 크기 표기, 논문식 캡션, 모든 변수·블록·연산자의 hover 툴팁(커서 위쪽)을 넣습니다.

- `plugins/schutt-style-architecture/skills/schutt-style-architecture/SKILL.md`: 작업 순서. 논문 → 공개 코드/config → weight shape 순으로 크기를 확인하고, parameter 수로 교차 검증한 뒤 그립니다.
- `plugins/schutt-style-architecture/skills/schutt-style-architecture/scripts/schutt.py`: 스타일, 툴팁 스크립트, 그리기 함수(`box`, `linear`, `oplus`, `residual`, `loop`, `edge`, `cell` …).
- `plugins/schutt-style-architecture/skills/schutt-style-architecture/examples/triangle_attention.py`: 그래프·블록·행렬 패널을 모두 쓰는 예시.

설치:

```
/plugin marketplace add sjmich2k/pub
/plugin install schutt-style-architecture@sjmich2k-pub
```
