#!/usr/bin/env python3
"""마지막 리뷰 (Last Review) v0.1.0 — Playwright E2E 검증

실행:
    python3 work/last-review/test_e2e.py

산출물:
    work/last-review/test-results.json    (검증 결과)
    work/last-review/test-results.md      (사람이 읽는 요약)
    downloads/last-review-shots/*.png     (데스크톱 1440×900 · 모바일 390×844)
"""
from __future__ import annotations

import datetime as dt
import json
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
HTML_PATH = HERE / "index.html"
HTML_URI = HTML_PATH.resolve().as_uri()
SHOTS_DIR = pathlib.Path(os.environ.get("LR_SHOTS_DIR", str(ROOT / "downloads" / "last-review-shots")))

# 이 실행 환경에는 Chromium 런타임 라이브러리가 따로 풀려 있다. 일반 PC에는 없어도 된다.
_LOCAL_LIBS = ROOT / ".browser-libs"
if _LOCAL_LIBS.exists():
    _lib_paths = [
        str(_LOCAL_LIBS / "usr" / "lib" / "x86_64-linux-gnu"),
        str(_LOCAL_LIBS / "lib" / "x86_64-linux-gnu"),
    ]
    _cur = os.environ.get("LD_LIBRARY_PATH", "")
    os.environ["LD_LIBRARY_PATH"] = ":".join(_lib_paths + ([_cur] if _cur else []))

from playwright.sync_api import sync_playwright  # noqa: E402

STORE_KEY = "last-review.v1"
EP_TITLES = [
    "새벽 4시의 별점 1점",
    "만점 앱이 하루아침에 사라진 이유",
    "닫힌 사진관의 예약 리뷰",
    "보관소가 문을 닫은 날",
]
# (reviews, replies, badges, day separators)
EP_STATS = {
    "ep1": (8, 5, 6, 7),
    "ep2": (8, 4, 4, 7),
    "ep3": (8, 3, 6, 8),
    "ep4": (8, 5, 4, 6),
}

results: list[dict] = []
console_errors: list[str] = []
page_errors: list[str] = []
external_requests: list[str] = []
screenshots: dict[str, str] = {}


def check(name: str, ok: bool, detail: str = "") -> bool:
    ok = bool(ok)
    results.append({"name": name, "pass": ok, "detail": str(detail)})
    print(("  PASS  " if ok else "  FAIL  ") + name + (f" — {detail}" if detail else ""))
    return ok


def attach_diagnostics(page, label: str, record_requests: list[str] | None = None):
    page.on("pageerror", lambda exc: page_errors.append(f"[{label}] {exc}"))
    page.on("console", lambda msg: console_errors.append(f"[{label}] {msg.text}") if msg.type == "error" else None)

    def _on_request(req):
        url = req.url
        if record_requests is not None:
            record_requests.append(url)
        if not (url == HTML_URI or url.startswith("data:") or url.startswith("blob:")):
            external_requests.append(f"[{label}] {url}")

    page.on("request", _on_request)


def goto(page, url: str | None = None):
    page.goto(url or HTML_URI)
    page.evaluate("() => document.fonts.ready")
    page.wait_for_timeout(380)


def shot(page, name: str, full: bool = False) -> pathlib.Path:
    SHOTS_DIR.mkdir(parents=True, exist_ok=True)
    p = SHOTS_DIR / f"{name}.png"
    page.screenshot(path=str(p), full_page=full)
    screenshots[name] = str(p)
    return p


def visible(page, sel: str) -> bool:
    loc = page.locator(sel)
    return loc.count() > 0 and loc.first.is_visible()


def overflow(page) -> dict:
    return page.evaluate("() => ({sw: document.documentElement.scrollWidth, iw: window.innerWidth})")


def no_overflow(page) -> bool:
    o = overflow(page)
    return o["sw"] <= o["iw"] + 1


def accent_borders(page, selectors: list[str]) -> list[str]:
    """좌·상단 컬러 강조선(비대칭 테두리) 검출. 카드류는 사방 테두리가 같아야 한다."""
    return page.evaluate(
        """(sels) => {
            const bad = [];
            for (const sel of sels) {
                for (const el of document.querySelectorAll(sel)) {
                    if (!el.offsetParent && getComputedStyle(el).position !== 'fixed') continue;
                    const cs = getComputedStyle(el);
                    const lw = parseFloat(cs.borderLeftWidth), rw = parseFloat(cs.borderRightWidth);
                    const tw = parseFloat(cs.borderTopWidth), bw = parseFloat(cs.borderBottomWidth);
                    if (lw > 0 && (Math.abs(lw - rw) > 0.01 || cs.borderLeftColor !== cs.borderRightColor)) bad.push(sel + ' L');
                    if (tw > 0 && (Math.abs(tw - bw) > 0.01 || cs.borderTopColor !== cs.borderBottomColor)) bad.push(sel + ' T');
                }
            }
            return bad;
        }""",
        selectors,
    )


def read_store(page):
    return page.evaluate(
        """(k) => { try { const raw = localStorage.getItem(k); return raw ? JSON.parse(raw) : null; } catch(e) { return null; } }""",
        STORE_KEY,
    )


def read_clipboard(page) -> str:
    try:
        return page.evaluate("() => navigator.clipboard.readText()")
    except Exception as exc:  # noqa: BLE001
        return f"__CLIPBOARD_ERR__{exc}"


def review_dates(page) -> list[str]:
    return [t.strip() for t in page.locator("#reviewList .rev-when").all_inner_texts()]


def text_of(page, sel: str) -> str:
    return page.locator(sel).first.inner_text().strip()


# ─────────────────────────────────────────────────────────────
def test_desktop(browser):
    print("\n[1] 데스크톱 1440×900 · 홈 → EP1 핀 → 오답 → 정답 → 복사 → reload 유지")
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
    try:
        ctx.grant_permissions(["clipboard-read", "clipboard-write"])
    except Exception:
        pass
    page = ctx.new_page()
    reqs: list[str] = []
    attach_diagnostics(page, "desktop", reqs)
    goto(page)

    # ── 홈
    check("홈: 문서 제목에 '마지막 리뷰'", "마지막 리뷰" in page.title(), page.title())
    check("홈: 마스트헤드 h1 == '마지막 리뷰'", text_of(page, ".mast-h1") == "마지막 리뷰", text_of(page, ".mast-h1"))
    check("홈: 에피소드 카드 4장", page.locator("#epGrid .ep-card").count() == 4, str(page.locator("#epGrid .ep-card").count()))
    titles = [t.strip() for t in page.locator("#epGrid .ep-title").all_inner_texts()]
    check("홈: 에피소드 제목 4편 일치", titles == EP_TITLES, str(titles))
    check("홈: 엔딩 도감 타일 4장(모두 잠김)", page.locator("#endingGrid .ending-tile").count() == 4 and page.locator("#endingGrid .is-locked").count() == 4, "")
    check("홈: 진행 표시 '해결 0 / 4'", text_of(page, "#mastProgress") == "해결 0 / 4", text_of(page, "#mastProgress"))
    check("홈: 가로 오버플로 없음", no_overflow(page), str(overflow(page)))
    body_fs = page.evaluate("() => parseFloat(getComputedStyle(document.body).fontSize)")
    check("홈: 본문 폰트 17px", body_fs >= 16.5, f"{body_fs}px")
    h1_ff = page.evaluate("() => getComputedStyle(document.querySelector('.mast-h1')).fontFamily")
    check("홈: 헤드라인 세리프", "Serif" in h1_ff or "Myeongjo" in h1_ff or "Batang" in h1_ff, h1_ff[:70])
    bad = accent_borders(page, [".ep-card", ".editor-note", ".ending-tile", ".ep-open"])
    check("홈: 디자인 가드 — 카드 좌·상단 강조선 0", len(bad) == 0, str(bad))
    shot(page, "desktop-start")

    # ── EP1 사건 파일
    page.locator('[data-open-ep="ep1"]').click()
    page.wait_for_timeout(320)
    check("EP1: 사건 화면 열림·홈 숨김", visible(page, "#view-case") and not visible(page, "#view-home"), "")
    check("EP1: 제목 일치", text_of(page, "#caseTitle") == EP_TITLES[0], text_of(page, "#caseTitle"))
    n_rev = page.locator("#reviewList .review").count()
    check("EP1: 리뷰 카드 8장", n_rev == 8, str(n_rev))
    dates = review_dates(page)
    check("EP1: 리뷰가 시간순 정렬", dates == sorted(dates) and len(dates) == 8, dates[0] + " … " + dates[-1])
    check("EP1: 사장님 답글 5개", page.locator("#reviewList .rev-reply").count() == 5, str(page.locator("#reviewList .rev-reply").count()))
    check("EP1: 첨부 단서 배지 6개", page.locator("#reviewList .badge").count() == 6, str(page.locator("#reviewList .badge").count()))
    check("EP1: 날짜 구분선 7개", page.locator("#reviewList .day-sep").count() == 7, str(page.locator("#reviewList .day-sep").count()))
    stars1 = page.locator('.review[data-id="r1"] .stars').get_attribute("aria-label")
    stars4 = page.locator('.review[data-id="r4"] .stars').get_attribute("aria-label")
    check("EP1: 별점 접근성 라벨(1점·2점)", stars1 == "별점 1점 (5점 만점)" and stars4 == "별점 2점 (5점 만점)", f"{stars1} / {stars4}")
    rev_fs = page.evaluate("() => parseFloat(getComputedStyle(document.querySelector('.rev-body')).fontSize)")
    check("EP1: 리뷰 본문 17px", rev_fs >= 16.5, f"{rev_fs}px")
    check("EP1: 가로 오버플로 없음", no_overflow(page), str(overflow(page)))
    bad = accent_borders(page, [".rev-card", ".brief", ".note-card", ".badge", ".rev-reply"])
    check("EP1: 디자인 가드 — 카드 좌·상단 강조선 0", len(bad) == 0, str(bad))
    shot(page, "desktop-case")

    # ── 핀 토글
    pin_r2 = page.locator('.review[data-id="r2"] .pin-btn')
    pin_r2.click()
    page.wait_for_timeout(120)
    check("핀: r2 꽂힘 — aria-pressed·문구·스탬프", pin_r2.get_attribute("aria-pressed") == "true"
          and "핀 뽑기" in pin_r2.inner_text()
          and page.locator('.review[data-id="r2"]').get_attribute("data-pinned") == "true"
          and visible(page, '.review[data-id="r2"] .pinned-stamp'), pin_r2.inner_text().strip())
    check("핀: 사이드바 카운트 1·작성자 표시", text_of(page, "#pinCount") == "1" and "불면증 직장인" in text_of(page, "#pinList") and text_of(page, "#pinSummary") == "핀 1개", text_of(page, "#pinList"))
    page.locator('.review[data-id="r7"] .pin-btn').click()
    page.wait_for_timeout(100)
    check("핀: r7 꽂음 → 카운트 2", text_of(page, "#pinCount") == "2" and text_of(page, "#pinSummary") == "핀 2개", page.locator("#pinList").inner_text().replace("\n", " | "))
    page.locator('.review[data-id="r2"] .pin-btn').click()
    page.wait_for_timeout(100)
    check("핀: r2 다시 클릭 → 해제·카운트 1", pin_r2.get_attribute("aria-pressed") == "false" and "핀 꽂기" in pin_r2.inner_text() and text_of(page, "#pinCount") == "1", pin_r2.inner_text().strip())
    page.locator('.review[data-id="r2"] .pin-btn').click()
    page.wait_for_timeout(100)
    st = read_store(page)
    pins_saved = sorted((st or {}).get("pins", {}).get("ep1", []))
    check("핀: localStorage에 핀 저장(r2·r7)", pins_saved == ["r2", "r7"], str(pins_saved))
    shot(page, "desktop-case-pinned")

    # ── reload 후 핀 유지
    page.reload()
    page.evaluate("() => document.fonts.ready")
    page.wait_for_timeout(350)
    page.locator('[data-open-ep="ep1"]').click()
    page.wait_for_timeout(300)
    check("reload: 핀 유지(r2 pinned·카운트 2)", page.locator('.review[data-id="r2"]').get_attribute("data-pinned") == "true" and text_of(page, "#pinCount") == "2", text_of(page, "#pinCount"))

    # ── 최종 추리: 오답
    page.locator("#openDeductSide").click()
    page.wait_for_timeout(260)
    check("추리: 모달 열림·원인 4개·근거 8개", visible(page, "#deduct") and page.locator("#causeOpts .cause-opt").count() == 4 and page.locator("#evList .ev-item").count() == 8, "")
    check("추리: 초기 제출 버튼 비활성", page.locator("#deductSubmit").is_disabled(), "")
    shot(page, "desktop-deduction")
    page.locator('#causeOpts [data-cause="a"]').click()
    page.locator('#evList [data-ev="r2"]').click()
    page.locator('#evList [data-ev="r7"]').click()
    page.wait_for_timeout(120)
    check("추리: 원인 1 + 근거 2 선택 → 2 / 2·제출 활성", text_of(page, "#evCount") == "2 / 2" and not page.locator("#deductSubmit").is_disabled()
          and page.locator('#causeOpts [data-cause="a"]').get_attribute("aria-checked") == "true", text_of(page, "#evCount"))
    page.locator('#evList [data-ev="r6"]').click()
    page.wait_for_timeout(80)
    check("추리: 3번째 근거 선택 차단 + 안내", text_of(page, "#evCount") == "2 / 2"
          and "2건까지" in text_of(page, "#evHint")
          and page.locator('#evList [data-ev="r6"]').get_attribute("aria-pressed") == "false", text_of(page, "#evHint"))
    page.locator("#deductSubmit").click()
    page.wait_for_timeout(280)
    fb_text = text_of(page, "#deductFeedback")
    check("오답 추리: C등급 피드백 표시", visible(page, "#deductFeedback") and "C등급" in fb_text and "어긋났어요" in fb_text, fb_text[:60].replace("\n", " "))
    check("오답 추리: 원인별 반박 문구", "자작이라면" in fb_text, "")
    check("오답 추리: 엔딩 미전환·클리어 미저장", not visible(page, "#view-ending")
          and ((read_store(page) or {}).get("clears", {}).get("ep1") is None)
          and (read_store(page) or {}).get("tries", {}).get("ep1") == 1, "")
    shot(page, "desktop-deduction-wrong")
    page.locator("[data-retry]").click()
    page.wait_for_timeout(120)
    check("오답 추리: '다시 추리하기' → 피드백 닫힘·선택 유지", not visible(page, "#deductFeedback") and text_of(page, "#evCount") == "2 / 2", text_of(page, "#evCount"))

    # ── 최종 추리: 정답(S)
    page.locator('#causeOpts [data-cause="b"]').click()
    page.wait_for_timeout(80)
    check("정답 추리: 원인 변경 → 선택 상태 갱신", page.locator('#causeOpts [data-cause="b"]').get_attribute("aria-checked") == "true"
          and page.locator('#causeOpts [data-cause="a"]').get_attribute("aria-checked") == "false", "")
    page.locator("#deductSubmit").click()
    page.wait_for_timeout(420)
    check("EP1 클리어: 엔딩 화면 전환·모달 닫힘", visible(page, "#view-ending") and not visible(page, "#deduct"), "")
    check("EP1 클리어: 등급 S 씰", text_of(page, "#endingSeal b") == "S" and "사건 해결" in text_of(page, "#endingKicker"), text_of(page, "#endingKicker"))
    check("EP1 클리어: 원인 문구 일치", text_of(page, "#endingCause") == "맞은편 경쟁 카페가 별점 대행에 의뢰한 조작 리뷰였다", text_of(page, "#endingCause"))
    weights = [w.strip() for w in page.locator("#endingEvidence .pe-weight").all_inner_texts()]
    check("EP1 클리어: 고른 근거 2건 모두 '핵심 근거'", weights == ["핵심 근거", "핵심 근거"] and text_of(page, "#endingEvCount") == "핵심 근거 2 / 2", str(weights))
    check("EP1 클리어: 해설 타임라인 9개", page.locator("#endingTimeline .tl-item").count() == 9, str(page.locator("#endingTimeline .tl-item").count()))
    check("EP1 클리어: 엔딩 카드 수집", text_of(page, "#endingCardTitle") == "새벽 4시의 빈 계산대" and "새로 수집" in text_of(page, "#endingCardKicker"), text_of(page, "#endingCardKicker"))
    stats = text_of(page, "#endingStats")
    check("EP1 클리어: 통계(핀 2·추리 2회·최고 S)", "핀 2개" in stats and "추리 2회" in stats and "최고 등급 S" in stats, stats)
    # 저장 확인
    st = read_store(page) or {}
    c1 = st.get("clears", {}).get("ep1", {})
    e1 = st.get("endings", {}).get("ep1", {})
    check("저장: clears.ep1(등급 S·근거 r2,r7·tries 2)", c1.get("grade") == "S" and c1.get("evidence") == ["r2", "r7"] and c1.get("tries") == 2 and c1.get("pins") == 2, json.dumps(c1, ensure_ascii=False)[:120])
    check("저장: endings.ep1 엔딩 도감 등록", e1.get("id") == "ending-ep1" and e1.get("grade") == "S" and e1.get("title") == "새벽 4시의 빈 계산대", json.dumps(e1, ensure_ascii=False)[:120])
    check("EP1 클리어: 가로 오버플로 없음", no_overflow(page), str(overflow(page)))
    shot(page, "desktop-ending")

    # ── 결과 텍스트 복사
    page.locator("#copyResult").click()
    page.wait_for_timeout(420)
    status = text_of(page, "#copyStatus")
    clip = read_clipboard(page)
    check("복사: 상태 문구 표시", "복사" in status and not clip.startswith("__CLIPBOARD_ERR__"), status + ("" if not clip.startswith("__CLIPBOARD_ERR__") else " / " + clip[:80]))
    if not clip.startswith("__CLIPBOARD_ERR__"):
        need = ["EP.01 새벽 4시의 별점 1점", "추리 등급: S (최고 기록 S)", "밝힌 원인: 맞은편 경쟁 카페가 별점 대행에 의뢰한 조작 리뷰였다",
                "1) 불면증 직장인 · 2026.11.03 04:02 · 별점 1 —", "[핵심 근거]", "엔딩 카드: 새벽 4시의 빈 계산대", "픽션"]
        missing = [n for n in need if n not in clip]
        check("복사: 클립보드에 결과 전문(원인·근거·해설·엔딩)", len(missing) == 0, f"{len(clip)}자" + (f" 누락={missing}" if missing else ""))
    check("복사: 버튼 '복사됨 ✓' 피드백", "복사됨" in text_of(page, "#copyResult"), text_of(page, "#copyResult"))

    # ── reload 후 클리어 도감 유지
    page.reload()
    page.evaluate("() => document.fonts.ready")
    page.wait_for_timeout(360)
    check("reload: 홈 '해결 1 / 4'", text_of(page, "#mastProgress") == "해결 1 / 4", text_of(page, "#mastProgress"))
    stamp_ep1 = text_of(page, '#epGrid [data-ep="ep1"] .grade-stamp b')
    check("reload: EP1 카드에 S 등급 씰", stamp_ep1 == "S", stamp_ep1)
    check("reload: 엔딩 도감 1개 열림·3개 잠김", page.locator("#endingGrid .is-open").count() == 1 and page.locator("#endingGrid .is-locked").count() == 3
          and "새벽 4시의 빈 계산대" in text_of(page, "#endingGrid .is-open"), "")
    shot(page, "desktop-home-full", full=True)

    # ── EP2: 등급 A 경로 (핵심 1 + 보조 1)
    page.locator('[data-open-ep="ep2"]').click()
    page.wait_for_timeout(300)
    check("EP2: 제목 일치·리뷰 8장", text_of(page, "#caseTitle") == EP_TITLES[1] and page.locator("#reviewList .review").count() == 8, text_of(page, "#caseTitle"))
    page.locator('.review[data-id="r6"] .pin-btn').click()
    page.locator("#openDeductSide").click()
    page.wait_for_timeout(240)
    page.locator('#causeOpts [data-cause="d"]').click()
    page.locator('#evList [data-ev="r6"]').click()
    page.locator('#evList [data-ev="r4"]').click()
    page.wait_for_timeout(100)
    page.locator("#deductSubmit").click()
    page.wait_for_timeout(360)
    w2 = [w.strip() for w in page.locator("#endingEvidence .pe-weight").all_inner_texts()]
    check("EP2 정답(A): 핵심 1 + 보조 1 → 등급 A", visible(page, "#view-ending") and text_of(page, "#endingSeal b") == "A" and w2 == ["핵심 근거", "보조 근거"]
          and text_of(page, "#endingEvCount") == "핵심 근거 1 / 2", text_of(page, "#endingSeal b") + " " + str(w2))
    check("EP2: 등급 안내 문구", "보조 근거 1건" in text_of(page, "#endingNote"), text_of(page, "#endingNote"))
    st = read_store(page) or {}
    check("저장: clears.ep2 등급 A·tries 1", st.get("clears", {}).get("ep2", {}).get("grade") == "A" and st.get("clears", {}).get("ep2", {}).get("tries") == 1, json.dumps(st.get("clears", {}).get("ep2", {}), ensure_ascii=False)[:100])
    page.locator("#toHome").click()
    page.wait_for_timeout(260)
    check("EP2 후 홈: '해결 2 / 4'·엔딩 2장 열림", text_of(page, "#mastProgress") == "해결 2 / 4" and page.locator("#endingGrid .is-open").count() == 2, text_of(page, "#mastProgress"))

    # ── EP4: 등급 B 경로 (핵심 0)
    page.locator('[data-open-ep="ep4"]').click()
    page.wait_for_timeout(300)
    check("EP4: 제목 일치·리뷰 8장·날짜 구분선 6개", text_of(page, "#caseTitle") == EP_TITLES[3] and page.locator("#reviewList .review").count() == 8 and page.locator("#reviewList .day-sep").count() == 6, text_of(page, "#caseTitle"))
    page.locator("#openDeductTop").click()
    page.wait_for_timeout(240)
    page.locator('#causeOpts [data-cause="c"]').click()
    page.locator('#evList [data-ev="r1"]').click()
    page.locator('#evList [data-ev="r2"]').click()
    page.wait_for_timeout(100)
    page.locator("#deductSubmit").click()
    page.wait_for_timeout(360)
    w4 = [w.strip() for w in page.locator("#endingEvidence .pe-weight").all_inner_texts()]
    check("EP4 정답(B): 약한 근거 2건 → 등급 B", visible(page, "#view-ending") and text_of(page, "#endingSeal b") == "B" and w4 == ["약한 근거", "약한 근거"], text_of(page, "#endingSeal b") + " " + str(w4))
    check("EP4: 다음 에피소드 버튼 숨김(마지막 편)", not visible(page, "#nextEp"), "")
    page.locator("#toHome").click()
    page.wait_for_timeout(240)
    check("EP4 후 홈: '해결 3 / 4'", text_of(page, "#mastProgress") == "해결 3 / 4", text_of(page, "#mastProgress"))

    # ── 기록 지우기 (2단계)
    page.locator("#resetRecords").click()
    page.wait_for_timeout(120)
    armed_text = text_of(page, "#resetRecords")
    check("초기화: 1차 클릭 → 확인 문구·아직 저장 유지", "한 번 더" in armed_text and read_store(page) is not None, armed_text)
    page.locator("#resetRecords").click()
    page.wait_for_timeout(160)
    check("초기화: 2차 클릭 → 저장 삭제·'해결 0 / 4'·엔딩 4장 잠김", read_store(page) is None and text_of(page, "#mastProgress") == "해결 0 / 4" and page.locator("#endingGrid .is-locked").count() == 4, "")

    # ── 카탈로그: 4편 모두 열어 카드 수·답글·배지·구분선 확인
    for ep_id in ["ep1", "ep2", "ep3", "ep4"]:
        page.locator(f'[data-open-ep="{ep_id}"]').click()
        page.wait_for_timeout(200)
        r, rep, bd, ds = EP_STATS[ep_id]
        got = (page.locator("#reviewList .review").count(), page.locator("#reviewList .rev-reply").count(),
               page.locator("#reviewList .badge").count(), page.locator("#reviewList .day-sep").count())
        check(f"카탈로그 {ep_id}: 리뷰 {r}·답글 {rep}·배지 {bd}·구분선 {ds}", got == (r, rep, bd, ds), str(got))
        page.locator("#backHome").click()
        page.wait_for_timeout(180)

    # ── 최종 진단
    d_ext = [u for u in reqs if not (u == HTML_URI)]
    check("데스크톱: 외부 요청 0 (로컬 index.html 외 없음)", all(u.startswith("data:") or u.startswith("blob:") for u in d_ext) and len(reqs) >= 1, f"{len(reqs)}건")
    check("데스크톱: 콘솔 에러 0", len([e for e in console_errors if e.startswith("[desktop]")]) == 0, str(console_errors[:3]))
    check("데스크톱: 페이지 에러 0", len([e for e in page_errors if e.startswith("[desktop]")]) == 0, str(page_errors[:3]))
    ctx.close()


# ─────────────────────────────────────────────────────────────
def test_mobile(browser):
    print("\n[2] 모바일 390×844 · 홈 1열 → EP3 핀 → 추리 → 클리어 → 복사 → reload 유지")
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    try:
        ctx.grant_permissions(["clipboard-read", "clipboard-write"])
    except Exception:
        pass
    page = ctx.new_page()
    reqs: list[str] = []
    attach_diagnostics(page, "mobile", reqs)
    goto(page)

    check("모바일 홈: h1 노출", visible(page, ".mast-h1"), "")
    check("모바일 홈: 가로 오버플로 없음", no_overflow(page), str(overflow(page)))
    cols = page.evaluate("() => getComputedStyle(document.getElementById('epGrid')).gridTemplateColumns.split(' ').length")
    ec = page.evaluate("() => getComputedStyle(document.getElementById('endingGrid')).gridTemplateColumns.split(' ').length")
    check("모바일 홈: 에피소드·엔딩 1열", cols == 1 and ec == 1, f"{cols} / {ec}")
    shot(page, "mobile-start")

    page.locator('[data-open-ep="ep3"]').tap()
    page.wait_for_timeout(320)
    check("모바일 EP3: 사건 화면 열림·리뷰 8장", visible(page, "#view-case") and page.locator("#reviewList .review").count() == 8, text_of(page, "#caseTitle"))
    check("모바일 EP3: 가로 오버플로 없음", no_overflow(page), str(overflow(page)))
    rev_fs = page.evaluate("() => parseFloat(getComputedStyle(document.querySelector('.rev-body')).fontSize)")
    check("모바일 EP3: 리뷰 본문 17px", rev_fs >= 16.5, f"{rev_fs}px")
    grid_cols = page.evaluate("() => getComputedStyle(document.querySelector('.case-grid')).gridTemplateColumns.split(' ').length")
    check("모바일 EP3: 사건 본문 1열", grid_cols == 1, str(grid_cols))
    excess = page.evaluate("""() => {
        const out = [];
        for (const el of document.querySelectorAll('.rev-card, .brief, .note-card')) {
            const r = el.getBoundingClientRect();
            if (r.right > 390.5 || r.left < -0.5) out.push(el.className.split(' ')[0] + ':' + Math.round(r.left) + '~' + Math.round(r.right));
            if (el.scrollWidth - el.clientWidth > 1) out.push(el.className.split(' ')[0] + ':inner+' + (el.scrollWidth - el.clientWidth));
        }
        return out;
    }""")
    check("모바일 EP3: 카드가 뷰포트를 넘지 않음·내부 넘침 0", len(excess) == 0, str(excess[:4]))

    page.locator('.review[data-id="r3"] .pin-btn').tap()
    page.wait_for_timeout(120)
    page.locator('.review[data-id="r4"] .pin-btn').tap()
    page.wait_for_timeout(140)
    check("모바일 EP3: 핀 2개 꽂힘", text_of(page, "#pinCount") == "2" and text_of(page, "#pinSummary") == "핀 2개", text_of(page, "#pinSummary"))
    page.locator('.review[data-id="r4"]').scroll_into_view_if_needed()
    page.wait_for_timeout(260)
    shot(page, "mobile-case")

    page.locator("#openDeductTop").tap()
    page.wait_for_timeout(280)
    check("모바일 추리: 모달 열림·시트가 뷰포트 안", visible(page, "#deduct")
          and page.evaluate("() => { const s=document.querySelector('.sheet'); const r=s.getBoundingClientRect(); return r.left >= -0.5 && r.right <= 390.5 && s.scrollWidth - s.clientWidth <= 1; }"), "")
    page.locator('#causeOpts [data-cause="b"]').tap()
    page.locator('#evList [data-ev="r3"]').tap()
    page.locator('#evList [data-ev="r4"]').tap()
    page.wait_for_timeout(120)
    check("모바일 추리: 선택 완료·제출 활성", text_of(page, "#evCount") == "2 / 2" and not page.locator("#deductSubmit").is_disabled(), text_of(page, "#evCount"))
    shot(page, "mobile-deduction")
    page.locator("#deductSubmit").tap()
    page.wait_for_timeout(400)
    check("모바일 EP3 클리어: 등급 S·엔딩 화면", visible(page, "#view-ending") and text_of(page, "#endingSeal b") == "S", text_of(page, "#endingKicker"))
    check("모바일 EP3: 가로 오버플로 없음", no_overflow(page), str(overflow(page)))
    excess2 = page.evaluate("""() => {
        const out = [];
        for (const el of document.querySelectorAll('.picked-ev, .ending-card, .tl-item, .ending-actions .btn')) {
            const r = el.getBoundingClientRect();
            if (r.right > 390.5 || r.left < -0.5) out.push(el.className.split(' ')[0] + ':' + Math.round(r.right));
        }
        return out;
    }""")
    check("모바일 엔딩: 카드·버튼이 뷰포트를 넘지 않음", len(excess2) == 0, str(excess2[:4]))
    shot(page, "mobile-ending")

    page.locator("#copyResult").scroll_into_view_if_needed()
    page.wait_for_timeout(200)
    page.locator("#copyResult").tap()
    page.wait_for_timeout(420)
    clip = read_clipboard(page)
    status = text_of(page, "#copyStatus")
    if clip.startswith("__CLIPBOARD_ERR__"):
        check("모바일 복사: 상태 문구 표시", "복사" in status, status + " / " + clip[:70])
    else:
        check("모바일 복사: 클립보드에 EP.03 결과·등급 S", "EP.03 닫힌 사진관의 예약 리뷰" in clip and "추리 등급: S" in clip and "목요일의 셔터" in clip and "복사" in status, f"{len(clip)}자")

    page.reload()
    page.evaluate("() => document.fonts.ready")
    page.wait_for_timeout(360)
    check("모바일 reload: '해결 1 / 4'·엔딩 1장 열림", text_of(page, "#mastProgress") == "해결 1 / 4" and page.locator("#endingGrid .is-open").count() == 1, text_of(page, "#mastProgress"))
    check("모바일 reload: 가로 오버플로 없음", no_overflow(page), str(overflow(page)))

    d_ext = [u for u in reqs if not (u == HTML_URI)]
    check("모바일: 외부 요청 0", all(u.startswith("data:") or u.startswith("blob:") for u in d_ext) and len(reqs) >= 1, f"{len(reqs)}건")
    check("모바일: 콘솔 에러 0", len([e for e in console_errors if e.startswith("[mobile]")]) == 0, str(console_errors[:3]))
    check("모바일: 페이지 에러 0", len([e for e in page_errors if e.startswith("[mobile]")]) == 0, str(page_errors[:3]))
    ctx.close()


def write_reports():
    passed = sum(1 for r in results if r["pass"])
    failed = len(results) - passed
    out = {
        "generatedAt": dt.datetime.now().isoformat(timespec="seconds"),
        "total": len(results),
        "passed": passed,
        "failed": failed,
        "consoleErrors": console_errors,
        "pageErrors": page_errors,
        "externalRequests": external_requests,
        "screenshots": screenshots,
        "checks": results,
    }
    (HERE / "test-results.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = [
        "# 마지막 리뷰 (Last Review) v0.1.0 — Playwright E2E 결과",
        "",
        f"- 실행: {out['generatedAt']}",
        f"- 결과: **{passed} / {len(results)} PASS** · failed={failed}",
        f"- 콘솔 에러: {len(console_errors)} · 페이지 에러: {len(page_errors)} · 외부 요청: {len(external_requests)}",
        "",
        "| # | 검증 항목 | 결과 | 비고 |",
        "|---:|---|---|---|",
    ]
    for i, r in enumerate(results, 1):
        detail = str(r["detail"]).replace("|", "\\|").replace("\n", " ")[:120]
        lines.append(f"| {i} | {r['name']} | {'PASS' if r['pass'] else 'FAIL'} | {detail} |")
    lines += ["", "## 스크린샷", ""]
    for k, v in screenshots.items():
        lines.append(f"- `{k}` — `{v}`")
    (HERE / "test-results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return passed, failed


def main():
    SHOTS_DIR.mkdir(parents=True, exist_ok=True)
    if not HTML_PATH.exists():
        print("index.html 없음:", HTML_PATH)
        sys.exit(1)
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--font-render-hinting=none"])
        try:
            test_desktop(browser)
            test_mobile(browser)
        finally:
            browser.close()
    passed, failed = write_reports()
    print(f"\n=== {passed}/{len(results)} PASS · failed={failed} ===")
    print(f"콘솔 에러 {len(console_errors)} · 페이지 에러 {len(page_errors)} · 외부 요청 {len(external_requests)}")
    sys.exit(0 if failed == 0 else 1)


if __name__ == "__main__":
    main()
