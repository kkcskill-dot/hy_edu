"""최종 적중 키포인트(summary/13) 작성용 공통 형식 — 검증·빌드: tools/keypoint_build.py

각 파일(tools/key_*.py)은 ITEMS(키포인트)와 CONFUSE(헷갈림 주의 묶음)를 정의한다.

K(area, topic, point, quotes, kc=(), hit=False)
  area    1~8(교본 단원) 또는 "news"(2026 소식지)
  topic   작은 주제 이름 (같은 area 안에서 이 순서대로 묶어 보여 줌)
  point   한 줄 키포인트. 원문 표현·숫자·조건을 그대로 쓰고 줄이기만 한다. **굵게**로 외울 말 표시.
  quotes  [(문서, 쪽, "원문 그대로"), …] 1~3개. 문서는 "unit06"·"webzine-977" 처럼 e-book id, 쪽은 PDF 쪽.
          떨어진 부분은 " … " 로 잇는다. 빌드할 때 원문 텍스트와 대조한다(띄어쓰기·따옴표·가운뎃점 무시).
  kc      이 내용으로 나온 2023–2025 기출 [(연도, "번호"), …] — tools/kichul_items.py 의 (연도, 번호) 그대로
  hit     True = 출제 적중 1순위(기출 반복·숫자·목록 '아닌 것은?' 단골) — ★ 표시

C(area, title, rows)   헷갈림 주의 — 비슷해서 바꿔 내기 좋은 숫자·주체를 한 표로
  rows    [("항목", "값", 문서, 쪽, "원문 그대로"), …] 2~8줄
"""


def K(area, topic, point, quotes, kc=(), hit=False):
    return {"area": area, "topic": topic, "point": point,
            "quotes": [{"doc": d, "p": p, "text": t} for d, p, t in quotes],
            "kc": [tuple(x) for x in kc], "hit": bool(hit)}


def C(area, title, rows):
    return {"area": area, "title": title,
            "rows": [{"label": a, "value": b, "doc": d, "p": p, "text": t} for a, b, d, p, t in rows]}
