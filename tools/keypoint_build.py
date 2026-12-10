"""최종 적중 키포인트 페이지 만들기 — web_builder.py 가 부릅니다.

tools/key_*.py 의 키포인트(K)·헷갈림 주의(C)를 원문과 대조한 뒤 summary/13_최종_적중_키포인트.md 를 새로 씁니다.
- 근거 원문: 교본 original/0N_*.md · 소식지 data/extracted/webzine/*.txt (띄어쓰기·따옴표·가운뎃점 무시)
- 키포인트에 쓴 숫자는 모두 근거 원문 안에 있어야 합니다(숫자를 만들어 넣지 않도록).
- kc(기출)는 tools/kichul_items.py 에 있는 (연도, 번호)여야 합니다.
하나라도 어긋나면 빌드를 멈춥니다. 확인만: python3 tools/keypoint_build.py
"""
import html
import importlib
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exam_check  # noqa: E402
import webzine_build  # noqa: E402
from kichul_build import UNIT_PAGES, item_id, load_sources, no_label  # noqa: E402
from kichul_items import ITEMS as KC_ITEMS  # noqa: E402

MODULES = ("key_u06_u05", "key_u07_u08", "key_u01_u04", "key_news")
OUT_NAME = "summary/13_최종_적중_키포인트.md"
KICHUL_PAGE = "summary/08_역대기출분석_및_실전합격가이드.md"
NAMES = {1: "의료원 현황", 2: "역사·가치", 3: "보건의료 정책", 4: "인사·상벌", 5: "자산관리", 6: "의료법",
         7: "건강보험법", 8: "근로기준법", "news": "2026 소식지"}
ICONS = {1: "🏢", 2: "⛪", 3: "🏛️", 4: "👥", 5: "📦", 6: "⚕️", 7: "📑", 8: "⚖️", "news": "📰"}
NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")


def load():
    items, confuse = [], []
    for name in MODULES:
        try:
            mod = importlib.import_module(name)
        except ModuleNotFoundError as e:
            if e.name != name:
                raise
            continue
        items += [dict(x, mod=name) for x in mod.ITEMS]
        confuse += [dict(x, mod=name) for x in getattr(mod, "CONFUSE", [])]
    return items, confuse


def quote_missing(pages, doc, p, text):
    if doc.startswith("webzine-"):
        return webzine_build.missing(pages, int(doc[-3:]), p, text)
    src = exam_check.page_text(pages, doc, p)
    if src is None:
        return [f"{doc} p.{p} 원문 없음"]
    ok = {exam_check.wnorm(x) for x in exam_check.IMG_OK.get((doc, p), [])}
    return [s for s in text.split(" … ") if exam_check.wnorm(s) and exam_check.wnorm(s) not in src
            and exam_check.wnorm(s) not in ok]


def doc_ok(area, doc):
    return doc.startswith("webzine-") if area == "news" else doc == f"unit{area:02d}"


def nums(s):
    return {n.replace(",", "") for n in NUM.findall(re.sub(r"<[^>]+>", "", s))}


def verify(items, confuse, pages):
    errors = []
    kc_keys = {(y, n): a for y, n, _, _, a, _ in KC_ITEMS}
    seen = set()
    for i, it in enumerate(items, 1):
        tag = f"{it['mod']} #{i} ({it['point'][:24]}…)"
        if it["area"] not in NAMES:
            errors.append(f"{tag}: area 오류 {it['area']}")
            continue
        key = re.sub(r"\W", "", it["point"])
        if key in seen:
            errors.append(f"{tag}: 같은 키포인트 중복")
        seen.add(key)
        if not it["topic"] or not it["point"].strip() or not 1 <= len(it["quotes"]) <= 3:
            errors.append(f"{tag}: 주제·키포인트·근거(1~3개) 필요")
        src_nums = set()
        for q in it["quotes"]:
            if not doc_ok(it["area"], q["doc"]):
                errors.append(f"{tag}: 영역과 맞지 않는 근거 문서 {q['doc']}")
            for seg in quote_missing(pages, q["doc"], q["p"], q["text"]):
                errors.append(f"{tag}: {q['doc']} p.{q['p']} 원문에 없음 → {seg}")
            src_nums |= nums(q["text"])
        extra = nums(it["point"]) - src_nums
        if extra:
            errors.append(f"{tag}: 근거 원문에 없는 숫자 {sorted(extra)}")
        for y, n in it["kc"]:
            if (y, n) not in kc_keys:
                errors.append(f"{tag}: 기출 ({y}, {n}) 없음")
    for c in confuse:
        tag = f"{c['mod']} 헷갈림 '{c['title']}'"
        if not 2 <= len(c["rows"]) <= 8:
            errors.append(f"{tag}: 2~8줄 필요")
        for r in c["rows"]:
            if not doc_ok(c["area"], r["doc"]):
                errors.append(f"{tag}: 영역과 맞지 않는 근거 문서 {r['doc']}")
            for seg in quote_missing(pages, r["doc"], r["p"], r["text"]):
                errors.append(f"{tag}: {r['doc']} p.{r['p']} 원문에 없음 → {seg}")
            extra = nums(r["value"] + " " + r["label"]) - nums(r["text"])
            if extra:
                errors.append(f"{tag}: '{r['label']}' 근거 원문에 없는 숫자 {sorted(extra)}")
    return errors


def esc(s):
    return html.escape(s, quote=False)


def fmt(s):
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", esc(s))


def src(doc, p):
    label = f"p.{p}" if doc.startswith("unit") else f"{doc[-3:]}호 p.{p}"
    return f'<a class="src" href="reader.html?doc={doc}&p={p}">{label}</a>'


def kc_link(y, n):
    return (f'<a class="kp-kc" href="#/{KICHUL_PAGE}?id={item_id(y, n)}">기출 {y}·{no_label(n)}</a>')


def item_html(it):
    pages = []
    for q in it["quotes"]:
        if (q["doc"], q["p"]) not in pages:
            pages.append((q["doc"], q["p"]))
    links = " ".join(src(d, p) for d, p in pages)
    kcs = " ".join(kc_link(y, n) for y, n in it["kc"])
    star = '<span class="kp-star" title="출제 적중 1순위">★</span>' if it["hit"] else ""
    quotes = "".join(f'<blockquote><p>{esc(q["text"])}</p><cite>{src(q["doc"], q["p"])}</cite></blockquote>'
                     for q in it["quotes"])
    cls = "kp-item is-hit" if it["hit"] else "kp-item"
    return (f'<div class="{cls}"><div class="kp-point">{star}{fmt(it["point"])} {links}'
            f'{(" " + kcs) if kcs else ""}</div>'
            f'<details class="kp-src"><summary>원문</summary>{quotes}</details></div>')


def confuse_html(c):
    rows = "".join(f'<tr><td>{fmt(r["label"])}</td><td><b>{fmt(r["value"])}</b></td><td>{src(r["doc"], r["p"])}</td></tr>'
                   for r in c["rows"])
    return (f'<div class="kp-confuse"><div class="kp-confuse-title">⚠️ {esc(c["title"])}</div>'
            f'<table><tbody>{rows}</tbody></table></div>')


def build(base: Path):
    items, confuse = load()
    pages, _ = load_sources(base)
    errors = verify(items, confuse, pages)
    if errors:
        raise SystemExit("❌ 최종 적중 키포인트 검증 실패:\n" + "\n".join(errors))
    unit_kc = Counter(a for *_, a, _ in KC_ITEMS if isinstance(a, int))
    news_kc = sum(1 for *_, a, _ in KC_ITEMS if a == "NEWS")
    order = sorted(range(1, 9), key=lambda u: -unit_kc[u])
    order.insert(1, "news")  # 소식지(의료원 소식)는 기출 수가 의료법 다음 수준
    count = {a: Counter() for a in NAMES}
    for it in items:
        count[it["area"]]["all"] += 1
        count[it["area"]]["hit"] += it["hit"]
    n_hit = sum(c["hit"] for c in count.values())

    out = [
        "<!-- 이 문서는 web_builder.py 가 tools/key_*.py 로 만듭니다(원문 대조). 고칠 때는 그 파일을 고치세요. -->",
        '<div class="lecture-header-box">',
        '  <span class="lecture-badge">최종 정리 • 출제 적중</span>',
        "  <h2>🎯 최종 적중 키포인트</h2>",
        f"  <p>시험 직전에 이것만 보면 되도록 8개 단원과 2026 소식지에서 나올 것만 골랐습니다. "
        f"키포인트 {len(items)}개 · ★ 적중 1순위 {n_hit}개 · 헷갈림 주의 {len(confuse)}묶음.</p>",
        "</div>",
        "",
        "# 최종 적중 키포인트",
        "",
        '<div class="note-key"><ul>'
        "<li><b>★</b> = 출제 적중 1순위입니다. 2023–2025 기출에 나왔고 2026 교본에도 그대로 있는 내용, 숫자·기한, ‘아닌 것은?’ 단골 목록이 여기에 들어갑니다. "
        "시간이 없으면 <b>★만 보기</b>를 켜고 이것부터 보세요.</li>"
        "<li><b>기출</b> 표시는 그 내용이 나온 2023–2025 기출입니다. 누르면 메모 원문으로 갑니다.</li>"
        "<li>모든 줄은 2026 교본·소식지 원문 그대로 줄인 것입니다. <b>원문</b>을 누르면 근거 문장이, 쪽 번호를 누르면 원본 지면이 열립니다.</li>"
        "<li>탭 순서는 기출 출제 수 순서입니다. 마지막 탭 <b>⚠️ 헷갈림 주의</b>에 바꿔 내기 좋은 숫자·주체를 모았습니다.</li>"
        "</ul></div>",
        "",
        '<div class="kp-tools"><button type="button" class="kp-filter" aria-pressed="false">★만 보기</button>'
        '<button type="button" class="kp-open" aria-pressed="false">원문 모두 펼치기</button></div>',
        "",
        '<div data-tabs="panels" hidden></div>',
    ]
    for a in order:
        its = [it for it in items if it["area"] == a]
        if not its:
            continue
        kc_n = news_kc if a == "news" else unit_kc[a]
        title = f"{a}강 {NAMES[a]}" if a != "news" else NAMES[a]
        home = (f'<a href="#/{UNIT_PAGES[a]}">📘 핵심노트</a>' if a != "news"
                else '<a href="#/summary/10_2026_소식지_주제별_모아보기.md">📋 주제별 모아보기</a>')
        out += ["", f"## {ICONS[a]} {title}", "",
                f'<p class="kp-lead">키포인트 {count[a]["all"]}개 · ★ {count[a]["hit"]}개 · '
                f'2023–2025 기출 {kc_n}문항 · {home}</p>']
        topics = []
        for it in its:
            if it["topic"] not in topics:
                topics.append(it["topic"])
        for t in topics:
            out += ["", f'<div class="kp-topic"><div class="kp-topic-title">{esc(t)}</div>']
            out += [item_html(it) for it in its if it["topic"] == t]
            out += ["</div>"]
    if confuse:
        out += ["", "## ⚠️ 헷갈림 주의", "",
                '<p class="kp-lead">시험에서 숫자·주체만 바꿔 ‘틀린 것은?’으로 내기 좋은 것들입니다. 표의 값을 가리고 말해 보세요.</p>']
        for a in order:
            for c in confuse:
                if c["area"] == a:
                    out.append(confuse_html(c))
    out += ["", '<div class="lesson-footer-nav">',
            '  <a class="complete-btn secondary" href="#/summary/00_간호사_승급시험_최종합격_핵심요약집.md">🧠 파이널 숫자 암기노트</a>',
            '  <a class="complete-btn" href="exam/#/g/hard">🔥 고난도 문제로 확인</a>',
            '  <a class="complete-btn" href="#/mock/01_실전모의고사_1회.md">📝 실전 모의고사 ➔</a>',
            "</div>", ""]
    (base / OUT_NAME).write_text("\n".join(out), encoding="utf-8")
    print(f"🎯 최종 적중 키포인트: {len(items)}개(★ {n_hit}) · 헷갈림 주의 {len(confuse)}묶음 원문 대조 통과 → {OUT_NAME}")


if __name__ == "__main__":
    base = Path(__file__).resolve().parents[1]
    items, confuse = load()
    pages, _ = load_sources(base)
    errs = verify(items, confuse, pages)
    print(f"{len(items)}개 · 헷갈림 {len(confuse)}묶음 · 영역 {dict(Counter(str(i['area']) for i in items))}")
    print("\n".join(errs) if errs else "✅ 원문 대조·형식 검증 통과")
    sys.exit(1 if errs else 0)
