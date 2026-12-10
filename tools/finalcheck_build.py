"""파이널 체크(시험 1주일 전) 페이지 만들기 — web_builder.py 가 부릅니다.

summary/12_파이널_체크.md 를 새로 씁니다. 내용은 모두 이미 원문 대조를 마친 자료에서 가져옵니다.
- 단원별 마지막 점검: 각 핵심노트 맨 위 '📌 시험 포인트 한눈에' 줄(교본 쪽 링크 포함) 그대로
- 기출 재출제 확인: tools/kichul_items.py 에서 2026 교본에 같은 내용(same)이 있는 기출 — 메모 그대로 + 2026 교본 원문
- 출제 비중: 2023–2025 기출 메모의 영역별 문항 수 (기출 페이지 표와 같은 계산)
- 소식지: 호별 목록 암기 수(summary/10)와 e-book 1면 링크
체크 표시는 화면(index.html의 finalChecks)이 이 기기에 저장합니다. 체크 칸의 key가 바뀌면 그 칸 기록은 사라집니다.
"""
import html
import re
from collections import Counter
from pathlib import Path

from kichul_build import UNIT_PAGES, item_html
from kichul_items import AREAS, ITEMS as KC_ITEMS, MEMO_END
from quiz_build import PAGE_NAMES, UNIT_TITLES

OUT_NAME = "summary/12_파이널_체크.md"
KICHUL_PAGE = "summary/08_역대기출분석_및_실전합격가이드.md"
NEWS_TOPICS = "summary/10_2026_소식지_주제별_모아보기.md"
ISSUES = range(977, 997)
SHORT = {1: "의료원 현황", 2: "역사·가치", 3: "보건의료 정책", 4: "인사·상벌", 5: "자산관리", 6: "의료법",
         7: "건강보험법", 8: "근로기준법"}


def esc(s):
    return html.escape(s, quote=False)


def md_inline(s):
    """핵심노트 한 줄(마크다운) → HTML. 쪽 링크(<a class="src">)는 그대로 둠."""
    parts = re.split(r"(<a class=\"src\"[^>]*>[^<]*</a>)", s)
    out = []
    for p in parts:
        if p.startswith("<a "):
            out.append(p)
        else:
            p = esc(p)
            p = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", p)
            out.append(p.replace("`", ""))
    return "".join(out).strip()


def key_points(md_text):
    lines = md_text.split("\n")
    start = next(i for i, l in enumerate(lines) if l.startswith('<div class="note-key">'))
    pts = []
    for l in lines[start + 1:]:
        if l.startswith("</div>"):
            break
        if l.startswith("- "):
            pts.append(l[2:].strip())
    return pts


def check(key, group, body, go=None):
    link = f' <a class="fc-go" href="{go}">열기 ➔</a>' if go else ""
    return (f'<div class="fc-item" data-fc="{key}" data-fc-group="{group}">'
            f'<span class="fc-box" role="checkbox" aria-checked="false" tabindex="0"></span>'
            f'<div class="fc-text">{body}{link}</div></div>')


def progress(group, label):
    return f'<div class="fc-progress" data-fc-group="{group}"><span>{label}</span><b>0 / 0</b><i><u></u></i></div>'


def area_counts():
    count = Counter((y, a) for y, _, _, _, a, _ in KC_ITEMS)
    years = sorted({y for y, *_ in KC_ITEMS})
    return years, count


def build(base: Path):
    years, count = area_counts()
    unit_total = {u: sum(count[(y, u)] for y in years) for u in range(1, 9)}
    total = len(KC_ITEMS)
    in_book = sum(unit_total.values())
    news_out = sum(count[(y, "NEWS")] for y in years)
    by_rank = sorted(range(1, 9), key=lambda u: -unit_total[u])

    def unit_link(u):
        return f"#/{UNIT_PAGES[u]}"

    def exam(set_id):
        return f"exam/#/set/{set_id}"

    out = [
        "<!-- 이 문서는 web_builder.py 가 tools/finalcheck_build.py 로 만듭니다. 고칠 때는 그 파일을 고치세요. -->",
        '<div class="lecture-header-box">',
        '  <span class="lecture-badge">파이널 체크 • 시험 1주일 전</span>',
        "  <h2>🏁 파이널 체크 (D-7)</h2>",
        "  <p>시험 전 마지막 1주일 동안 볼 것과 마지막으로 점검할 것을 한 페이지에 모았습니다. "
        "칸을 누르면 체크되고, 체크 기록은 이 기기에 저장됩니다.</p>",
        "</div>",
        "",
        "# 파이널 체크",
        "",
        '<div class="note-key"><ul>'
        "<li><b>공부 순서</b>(D-7 계획)는 2023–2025 기출 메모의 단원별 출제 수를 기준으로 짠 제안입니다. 순서는 바꿔도 됩니다.</li>"
        "<li><b>점검 내용</b>은 모두 2026 교본·소식지 원문과 기출 메모 그대로이며, 쪽 번호를 누르면 원본 지면이 열립니다.</li>"
        "<li>체크는 이 기기(브라우저)에만 저장됩니다. 맨 아래 <b>체크 모두 지우기</b>로 처음부터 다시 할 수 있습니다.</li>"
        "</ul></div>",
        "",
        progress("all", "전체 점검"),
        "",
        '<div data-tabs="panels" hidden></div>',
    ]

    # ── 1. D-7 계획 ── (단원 묶음은 고정, 묶음 제목의 기출 수는 계산값)
    def unit_tasks(*units):
        tasks = []
        for u in units:
            tasks += [(f"{u}강 {SHORT[u]} 핵심노트 — 📌 시험 포인트 · 🧠 숫자 암기표 · 🎯 기출 체크", unit_link(u)),
                      (f"{u}강 문제풀이 기본 문항", exam(f"unit{u:02d}")),
                      (f"{u}강 고난도", exam(f"hard-unit{u:02d}"))]
        return tasks

    def head(*units):
        return " · ".join(f"{u}강 {SHORT[u]}" for u in units) + f" (기출 {sum(unit_total[u] for u in units)}문항)"

    plan = [
        (7, head(6), unit_tasks(6)),
        (6, head(7, 8), unit_tasks(7, 8)),
        (5, head(4, 5), unit_tasks(4, 5)),
        (4, head(1, 2, 3), unit_tasks(1, 2, 3)),
        (3, f"소식지 977~986호 (기출 ‘의료원 소식’ {news_out}문항)", [
            ("소식지 주제별 모아보기 — 📋 목록 암기 977~986호", f"#/{NEWS_TOPICS}"),
            ("소식지 핵심노트 977~986호", "#/summary/09_2026_소식지_핵심노트.md"),
            ("문제풀이 소식지 977~986호 (아래 📰 탭의 호별 ‘문제’)", "exam/#/g/news"),
        ]),
        (2, "소식지 987~996호", [
            ("소식지 주제별 모아보기 — 📋 목록 암기 987~996호", f"#/{NEWS_TOPICS}"),
            ("소식지 핵심노트 987~996호", "#/summary/09_2026_소식지_핵심노트.md"),
            ("문제풀이 소식지 987~996호 (아래 📰 탭의 호별 ‘문제’)", "exam/#/g/news"),
            ("소식지 문제은행 — 목록 ‘아닌 것은?’", "#/quiz/08_2026_소식지_문제은행.md"),
        ]),
        (1, "전 범위 마무리", [
            ("파이널 숫자 암기노트 — 8개 단원 한 번에", "#/summary/00_간호사_승급시험_최종합격_핵심요약집.md"),
            ("실전 모의고사 1회", "#/mock/01_실전모의고사_1회.md"),
            ("실전 모의고사 2회", "#/mock/02_실전모의고사_2회.md"),
            ("실전 모의고사 3회", "#/mock/03_실전모의고사_3회.md"),
            ("아래 ‘✅ 단원별 마지막 점검’ 칸을 모두 체크", None),
        ]),
    ]
    out += ["", "## 📅 D-7 계획", "", progress("plan", "D-7 계획"), "",
            '<p class="fc-lead">하루에 한 묶음씩. 각 줄의 <b>열기 ➔</b>로 바로 이동합니다.</p>']
    for d, title, tasks in plan:
        out += ["", f'<div class="fc-day"><div class="fc-day-head"><span class="fc-dday">D-{d}</span> {esc(title)}</div>']
        out += [check(f"plan-d{d}-{i}", "plan", esc(t), go) for i, (t, go) in enumerate(tasks, 1)]
        out += ["</div>"]
    out += ["", '<div class="fc-day"><div class="fc-day-head"><span class="fc-dday">D-day</span> 시험 당일 아침</div>',
            check("plan-d0-1", "plan", "파이널 숫자 암기노트 한 번 훑기", "#/summary/00_간호사_승급시험_최종합격_핵심요약집.md"),
            check("plan-d0-2", "plan", "아래 ‘🏁 시험 전날·당일’ 점검", None),
            "</div>"]

    # ── 2. 출제 비중 ──
    memo_text, memo_page = MEMO_END
    out += ["", "## 📊 출제 비중", "",
            f'<p class="fc-lead">2023–2025 기출 메모 {total}문항을 영역별로 센 결과입니다. '
            f'교본 8개 단원에서 {in_book}문항, 소식지·의료원 소식에서 {news_out}문항이 나왔습니다.</p>', "",
            "| 순위 | 단원 | " + " | ".join(map(str, years)) + " | 합계 |",
            "| :---: | :--- | " + " | ".join(":---:" for _ in years) + " | :---: |"]
    for r, u in enumerate(by_rank, 1):
        cells = " | ".join(str(count[(y, u)]) for y in years)
        out.append(f"| {r} | [{u}강 {SHORT[u]}]({UNIT_PAGES[u]}) | {cells} | **{unit_total[u]}** |")
    cells = " | ".join(str(count[(y, "NEWS")]) for y in years)
    out.append(f"| — | [교본 밖 · 의료원 소식(소식지)](summary/09_2026_소식지_핵심노트.md) | {cells} | **{news_out}** |")
    out += ["",
            f'<div class="fc-memo">기출 메모 끝에 적힌 배점: “{esc(memo_text)}” '
            f'<a class="src" href="reader.html?doc=kichul&p={memo_page}">메모 p.{memo_page}</a></div>',
            "",
            f'<p class="fc-lead">영역별 전체 표(교본 밖 영역 포함)는 <a href="#/{KICHUL_PAGE}">2023–2025 기출 복원</a>에 있습니다.</p>']

    # ── 3. 단원별 마지막 점검 ──
    out += ["", "## ✅ 단원별 마지막 점검", "", progress("unit", "단원별 점검"), "",
            '<p class="fc-lead">각 핵심노트 맨 위 ‘📌 시험 포인트 한눈에’를 그대로 모았습니다. '
            "외웠으면 체크하세요. 쪽 번호를 누르면 교본 지면이 열립니다.</p>"]
    for u in range(1, 9):
        md = (base / UNIT_PAGES[u]).read_text(encoding="utf-8")
        pts = key_points(md)
        if not pts or not all("reader.html?doc=unit" in p for p in pts):
            raise SystemExit(f"❌ 파이널 체크: {u}강 시험 포인트를 찾지 못했거나 쪽 링크가 없는 줄이 있습니다")
        out += ["", f"### {u}강 {SHORT[u]}", "",
                f'<div class="fc-unit-links"><a href="{unit_link(u)}">📘 핵심노트</a> · '
                f'<a href="#/quiz/{PAGE_NAMES[u]}">✍️ 단원평가</a> · <a href="{exam(f"unit{u:02d}")}">🧪 문제풀이</a> · '
                f'<a href="{exam(f"hard-unit{u:02d}")}">🔥 고난도</a></div>']
        out += [check(f"unit{u}-{i}", "unit", md_inline(p)) for i, p in enumerate(pts, 1)]

    # ── 4. 기출 재출제 확인 ──
    same = {u: [] for u in range(1, 9)}
    for it in KC_ITEMS:
        year, no, text, mpage, area, refs = it
        if isinstance(area, int) and any(k == "same" and d.startswith("unit") for d, _, _, k in refs):
            same[area].append(it)
    n_same = sum(len(v) for v in same.values())
    out += ["", "## 🔁 기출 재출제 확인", "", progress("kichul", "기출 확인"), "",
            f'<p class="fc-lead">2023–2025 기출 중 <b>2026 교본에도 같은 내용이 있는 {n_same}문항</b>입니다. '
            "메모는 그대로, 아래에 2026 교본 원문을 붙였습니다. 다시 나와도 맞힐 수 있으면 체크하세요.</p>"]
    for u in sorted(same, key=lambda u: -len(same[u])):
        if not same[u]:
            continue
        out += ["", f"<details class=\"fc-kc\"><summary>{u}강 {SHORT[u]} · {len(same[u])}문항</summary>"]
        for year, no, text, mpage, area, refs in same[u]:
            key = f"kc-{year}-{re.sub(r'[^0-9a-z]', '', no.replace('+', 'b').replace('·', 'n'))}"
            out.append(check(key, "kichul", item_html(year, no, text, mpage, area, refs, with_year=True)))
        out.append("</details>")

    # ── 5. 소식지 마지막 점검 ──
    out += ["", "## 📰 소식지 마지막 점검", "", progress("news", "소식지 점검"), "",
            f'<p class="fc-lead">기출 메모의 ‘의료원 소식’ 문항은 {news_out}문항입니다. 호마다 목록(‘다음 중 아닌 것은?’에 나오는 나열)을 '
            f'<a href="#/{NEWS_TOPICS}">주제별 모아보기</a>에서 확인하고, 문제를 풀어 본 뒤 체크하세요.</p>']
    for issue in ISSUES:
        body = (f"<b>{issue}호</b> 목록·주요 기사 확인 "
                f'<a class="src" href="reader.html?doc=webzine-{issue}&p=1">1면 보기</a>'
                f' · <a href="exam/#/set/news{issue}">문제</a>')
        out.append(check(f"news-{issue}", "news", body))

    # ── 6. 시험 전날·당일 ──
    last = [
        ("파이널 숫자 암기노트를 처음부터 끝까지 한 번 읽기", "#/summary/00_간호사_승급시험_최종합격_핵심요약집.md"),
        ("문제풀이 공간에서 틀린 문제만 다시 풀어 0개 만들기", "exam/"),
        ("★ 표시한 문제 다시 풀기", "exam/"),
        ("‘✅ 단원별 마지막 점검’에서 체크 안 된 칸 다시 보기", None),
        ("‘🔁 기출 재출제 확인’에서 체크 안 된 칸 다시 보기", None),
        ("실전 모의고사 중 점수가 가장 낮았던 회차 다시 풀기", "#/mock/01_실전모의고사_1회.md"),
        ("시험 장소·시간·준비물은 교육 공지로 다시 확인", None),
    ]
    out += ["", "## 🏁 시험 전날·당일", "", progress("last", "마지막 점검"), ""]
    out += [check(f"last-{i}", "last", esc(t), go) for i, (t, go) in enumerate(last, 1)]
    out += ["", '<p class="fc-reset-wrap"><button type="button" class="fc-reset">체크 모두 지우기</button></p>',
            "", '<div class="lesson-footer-nav">',
            '  <a class="complete-btn secondary" href="#/summary/00_간호사_승급시험_최종합격_핵심요약집.md">🧠 파이널 숫자 암기노트</a>',
            f'  <a class="complete-btn" href="#/{KICHUL_PAGE}">🎯 2023–2025 기출 복원</a>',
            '  <a class="complete-btn" href="#/mock/01_실전모의고사_1회.md">📝 실전 모의고사 ➔</a>',
            "</div>", ""]
    (base / OUT_NAME).write_text("\n".join(out), encoding="utf-8")
    n_checks = sum(l.count('class="fc-item"') for l in out)
    print(f"🏁 파이널 체크: 체크 칸 {n_checks}개 (기출 재출제 {n_same}문항 · 단원 시험 포인트 · 소식지 {len(ISSUES)}개 호) → {OUT_NAME}")
