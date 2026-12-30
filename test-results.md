# 마지막 리뷰 (Last Review) v0.1.0 — Playwright E2E 결과

- 실행: 2026-12-30T16:10:44
- 결과: **90 / 90 PASS** · failed=0
- 콘솔 에러: 0 · 페이지 에러: 0 · 외부 요청: 0

| # | 검증 항목 | 결과 | 비고 |
|---:|---|---|---|
| 1 | 홈: 문서 제목에 '마지막 리뷰' | PASS | 마지막 리뷰 (Last Review) — 사라진 가게들의 리뷰로 읽는 추리 잡지 |
| 2 | 홈: 마스트헤드 h1 == '마지막 리뷰' | PASS | 마지막 리뷰 |
| 3 | 홈: 에피소드 카드 4장 | PASS | 4 |
| 4 | 홈: 에피소드 제목 4편 일치 | PASS | ['새벽 4시의 별점 1점', '만점 앱이 하루아침에 사라진 이유', '닫힌 사진관의 예약 리뷰', '보관소가 문을 닫은 날'] |
| 5 | 홈: 엔딩 도감 타일 4장(모두 잠김) | PASS |  |
| 6 | 홈: 진행 표시 '해결 0 / 4' | PASS | 해결 0 / 4 |
| 7 | 홈: 가로 오버플로 없음 | PASS | {'sw': 1440, 'iw': 1440} |
| 8 | 홈: 본문 폰트 17px | PASS | 17px |
| 9 | 홈: 헤드라인 세리프 | PASS | "Noto Serif CJK KR", "Noto Serif KR", AppleMyungjo, "Nanum Myeongjo",  |
| 10 | 홈: 디자인 가드 — 카드 좌·상단 강조선 0 | PASS | [] |
| 11 | EP1: 사건 화면 열림·홈 숨김 | PASS |  |
| 12 | EP1: 제목 일치 | PASS | 새벽 4시의 별점 1점 |
| 13 | EP1: 리뷰 카드 8장 | PASS | 8 |
| 14 | EP1: 리뷰가 시간순 정렬 | PASS | 2026.11.02 23:41 … 2026.11.08 04:00 |
| 15 | EP1: 사장님 답글 5개 | PASS | 5 |
| 16 | EP1: 첨부 단서 배지 6개 | PASS | 6 |
| 17 | EP1: 날짜 구분선 7개 | PASS | 7 |
| 18 | EP1: 별점 접근성 라벨(1점·2점) | PASS | 별점 1점 (5점 만점) / 별점 2점 (5점 만점) |
| 19 | EP1: 리뷰 본문 17px | PASS | 17px |
| 20 | EP1: 가로 오버플로 없음 | PASS | {'sw': 1440, 'iw': 1440} |
| 21 | EP1: 디자인 가드 — 카드 좌·상단 강조선 0 | PASS | [] |
| 22 | 핀: r2 꽂힘 — aria-pressed·문구·스탬프 | PASS | 핀 뽑기 |
| 23 | 핀: 사이드바 카운트 1·작성자 표시 | PASS | 불면증 직장인 2026.11.03 04:02 |
| 24 | 핀: r7 꽂음 → 카운트 2 | PASS | 불면증 직장인 \| 2026.11.03 04:02 \| 데이브레이크 지원자 \| 2026.11.07 18:05 |
| 25 | 핀: r2 다시 클릭 → 해제·카운트 1 | PASS | 이 리뷰에 핀 꽂기 |
| 26 | 핀: localStorage에 핀 저장(r2·r7) | PASS | ['r2', 'r7'] |
| 27 | reload: 핀 유지(r2 pinned·카운트 2) | PASS | 2 |
| 28 | 추리: 모달 열림·원인 4개·근거 8개 | PASS |  |
| 29 | 추리: 초기 제출 버튼 비활성 | PASS |  |
| 30 | 추리: 원인 1 + 근거 2 선택 → 2 / 2·제출 활성 | PASS | 2 / 2 |
| 31 | 추리: 3번째 근거 선택 차단 + 안내 | PASS | 근거는 2건까지 고를 수 있어요. 하나를 해제한 뒤 다시 골라 주세요. |
| 32 | 오답 추리: C등급 피드백 표시 | PASS | 추리 결과 · C등급 (오답)  원인이 어긋났어요.  자작이라면 왜 세 개의 서로 다른 계정에 같은 카드(끝 |
| 33 | 오답 추리: 원인별 반박 문구 | PASS |  |
| 34 | 오답 추리: 엔딩 미전환·클리어 미저장 | PASS |  |
| 35 | 오답 추리: '다시 추리하기' → 피드백 닫힘·선택 유지 | PASS | 2 / 2 |
| 36 | 정답 추리: 원인 변경 → 선택 상태 갱신 | PASS |  |
| 37 | EP1 클리어: 엔딩 화면 전환·모달 닫힘 | PASS |  |
| 38 | EP1 클리어: 등급 S 씰 | PASS | 사건 해결 · EP. 01 |
| 39 | EP1 클리어: 원인 문구 일치 | PASS | 맞은편 경쟁 카페가 별점 대행에 의뢰한 조작 리뷰였다 |
| 40 | EP1 클리어: 고른 근거 2건 모두 '핵심 근거' | PASS | ['핵심 근거', '핵심 근거'] |
| 41 | EP1 클리어: 해설 타임라인 9개 | PASS | 9 |
| 42 | EP1 클리어: 엔딩 카드 수집 | PASS | 엔딩 도감 · 01 · 새로 수집 |
| 43 | EP1 클리어: 통계(핀 2·추리 2회·최고 S) | PASS | 의심 핀 2개 · 추리 2회 · 최고 등급 S |
| 44 | 저장: clears.ep1(등급 S·근거 r2,r7·tries 2) | PASS | {"grade": "S", "causeId": "b", "evidence": ["r2", "r7"], "pins": 2, "tries": 2, "clearedAt": "2026-12-30T07:10:32.972Z"} |
| 45 | 저장: endings.ep1 엔딩 도감 등록 | PASS | {"id": "ending-ep1", "title": "새벽 4시의 빈 계산대", "grade": "S", "clearedAt": "2026-12-30T07:10:32.972Z"} |
| 46 | EP1 클리어: 가로 오버플로 없음 | PASS | {'sw': 1440, 'iw': 1440} |
| 47 | 복사: 상태 문구 표시 | PASS | 결과 텍스트를 클립보드에 복사했어요. |
| 48 | 복사: 클립보드에 결과 전문(원인·근거·해설·엔딩) | PASS | 588자 |
| 49 | 복사: 버튼 '복사됨 ✓' 피드백 | PASS | 복사됨 ✓ |
| 50 | reload: 홈 '해결 1 / 4' | PASS | 해결 1 / 4 |
| 51 | reload: EP1 카드에 S 등급 씰 | PASS | S |
| 52 | reload: 엔딩 도감 1개 열림·3개 잠김 | PASS |  |
| 53 | EP2: 제목 일치·리뷰 8장 | PASS | 만점 앱이 하루아침에 사라진 이유 |
| 54 | EP2 정답(A): 핵심 1 + 보조 1 → 등급 A | PASS | A ['핵심 근거', '보조 근거'] |
| 55 | EP2: 등급 안내 문구 | PASS | 핵심 근거 1건과 보조 근거 1건을 짚었습니다. 정확한 추리입니다. |
| 56 | 저장: clears.ep2 등급 A·tries 1 | PASS | {"grade": "A", "causeId": "d", "evidence": ["r6", "r4"], "pins": 1, "tries": 1, "clearedAt": "2026-1 |
| 57 | EP2 후 홈: '해결 2 / 4'·엔딩 2장 열림 | PASS | 해결 2 / 4 |
| 58 | EP4: 제목 일치·리뷰 8장·날짜 구분선 6개 | PASS | 보관소가 문을 닫은 날 |
| 59 | EP4 정답(B): 약한 근거 2건 → 등급 B | PASS | B ['약한 근거', '약한 근거'] |
| 60 | EP4: 다음 에피소드 버튼 숨김(마지막 편) | PASS |  |
| 61 | EP4 후 홈: '해결 3 / 4' | PASS | 해결 3 / 4 |
| 62 | 초기화: 1차 클릭 → 확인 문구·아직 저장 유지 | PASS | 정말 지울까요? 한 번 더 누르기 |
| 63 | 초기화: 2차 클릭 → 저장 삭제·'해결 0 / 4'·엔딩 4장 잠김 | PASS |  |
| 64 | 카탈로그 ep1: 리뷰 8·답글 5·배지 6·구분선 7 | PASS | (8, 5, 6, 7) |
| 65 | 카탈로그 ep2: 리뷰 8·답글 4·배지 4·구분선 7 | PASS | (8, 4, 4, 7) |
| 66 | 카탈로그 ep3: 리뷰 8·답글 3·배지 6·구분선 8 | PASS | (8, 3, 6, 8) |
| 67 | 카탈로그 ep4: 리뷰 8·답글 5·배지 4·구분선 6 | PASS | (8, 5, 4, 6) |
| 68 | 데스크톱: 외부 요청 0 (로컬 index.html 외 없음) | PASS | 3건 |
| 69 | 데스크톱: 콘솔 에러 0 | PASS | [] |
| 70 | 데스크톱: 페이지 에러 0 | PASS | [] |
| 71 | 모바일 홈: h1 노출 | PASS |  |
| 72 | 모바일 홈: 가로 오버플로 없음 | PASS | {'sw': 390, 'iw': 390} |
| 73 | 모바일 홈: 에피소드·엔딩 1열 | PASS | 1 / 1 |
| 74 | 모바일 EP3: 사건 화면 열림·리뷰 8장 | PASS | 닫힌 사진관의 예약 리뷰 |
| 75 | 모바일 EP3: 가로 오버플로 없음 | PASS | {'sw': 390, 'iw': 390} |
| 76 | 모바일 EP3: 리뷰 본문 17px | PASS | 17px |
| 77 | 모바일 EP3: 사건 본문 1열 | PASS | 1 |
| 78 | 모바일 EP3: 카드가 뷰포트를 넘지 않음·내부 넘침 0 | PASS | [] |
| 79 | 모바일 EP3: 핀 2개 꽂힘 | PASS | 핀 2개 |
| 80 | 모바일 추리: 모달 열림·시트가 뷰포트 안 | PASS |  |
| 81 | 모바일 추리: 선택 완료·제출 활성 | PASS | 2 / 2 |
| 82 | 모바일 EP3 클리어: 등급 S·엔딩 화면 | PASS | 사건 해결 · EP. 03 |
| 83 | 모바일 EP3: 가로 오버플로 없음 | PASS | {'sw': 390, 'iw': 390} |
| 84 | 모바일 엔딩: 카드·버튼이 뷰포트를 넘지 않음 | PASS | [] |
| 85 | 모바일 복사: 클립보드에 EP.03 결과·등급 S | PASS | 626자 |
| 86 | 모바일 reload: '해결 1 / 4'·엔딩 1장 열림 | PASS | 해결 1 / 4 |
| 87 | 모바일 reload: 가로 오버플로 없음 | PASS | {'sw': 390, 'iw': 390} |
| 88 | 모바일: 외부 요청 0 | PASS | 2건 |
| 89 | 모바일: 콘솔 에러 0 | PASS | [] |
| 90 | 모바일: 페이지 에러 0 | PASS | [] |

## 스크린샷

- `desktop-start` — `/workspace/downloads/last-review-shots/desktop-start.png`
- `desktop-case` — `/workspace/downloads/last-review-shots/desktop-case.png`
- `desktop-case-pinned` — `/workspace/downloads/last-review-shots/desktop-case-pinned.png`
- `desktop-deduction` — `/workspace/downloads/last-review-shots/desktop-deduction.png`
- `desktop-deduction-wrong` — `/workspace/downloads/last-review-shots/desktop-deduction-wrong.png`
- `desktop-ending` — `/workspace/downloads/last-review-shots/desktop-ending.png`
- `desktop-home-full` — `/workspace/downloads/last-review-shots/desktop-home-full.png`
- `mobile-start` — `/workspace/downloads/last-review-shots/mobile-start.png`
- `mobile-case` — `/workspace/downloads/last-review-shots/mobile-case.png`
- `mobile-deduction` — `/workspace/downloads/last-review-shots/mobile-deduction.png`
- `mobile-ending` — `/workspace/downloads/last-review-shots/mobile-ending.png`
