"""율이네 피자 가게 · 분수 탐험 — 초등학교 5학년 '분수의 덧셈과 뺄셈' 수업용 Streamlit 앱.

수업 흐름 그대로 4단계로 진행한다.
  1. 미션 만나기(도입)  2. 막대로 탐험하기(전개 1)
  3. 학습지로 익히기(전개 2)  4. 미션 해결하기(정리)
"""

import base64
import math
from fractions import Fraction

import streamlit as st

st.set_page_config(page_title="율이네 피자 가게 · 분수 탐험", page_icon="🍕", layout="centered")

RED, BLUE = "#C2410C", "#2F6FEB"

STEPS = [
    ("미션 만나기", "도입 · 5분"),
    ("막대로 탐험하기", "전개 1 · 12분"),
    ("학습지로 익히기", "전개 2 · 15분"),
    ("미션 해결하기", "정리 · 8분"),
]

# 손님: (이모지, 이름)
BEAR, RABBIT, CAT, SQUIRREL, PENGUIN = ("🐻", "몽실이"), ("🐰", "콩콩이"), ("🐱", "나비"), ("🐿️", "도토"), ("🐧", "뽀득이")

# (손님과 주문 말풍선 목록, 요리사가 풀 질문, 첫 번째 분수, 두 번째 분수, 연산, 그림 이름 1, 그림 이름 2)
# 말풍선 안의 {a}, {b} 자리에 두 분수가 들어간다.
MISSIONS = [
    ([(BEAR, "배고파요! 피자 한 판의 {a}만큼 주세요."), (RABBIT, "저는 같은 크기 피자 한 판의 {b}만큼이요!")],
     "두 손님이 주문한 피자는 모두 한 판의 얼마일까요?", Fraction(1, 2), Fraction(1, 3), "+", "몽실이의 피자", "콩콩이의 피자"),
    ([(CAT, "저는 조금만 먹을래요. 한 판의 {a}만큼 주세요."), (SQUIRREL, "저는 많이 먹을 거예요! 한 판의 {b}만큼이요.")],
     "두 손님이 주문한 피자는 모두 한 판의 얼마일까요?", Fraction(1, 4), Fraction(2, 3), "+", "나비의 피자", "도토의 피자"),
    ([(PENGUIN, "진열대에 피자가 한 판의 {a}만큼 있네요. 그중 한 판의 {b}만큼만 포장해 주세요.")],
     "뽀득이가 사 가면 진열대에 남는 피자는 한 판의 얼마일까요?", Fraction(3, 4), Fraction(1, 6), "-", "진열대의 피자", "뽀득이가 사 간 피자"),
    ([(RABBIT, "또 왔어요! 이번에는 한 판의 {a}만큼 주세요."), (CAT, "저도요. 저는 한 판의 {b}만큼 먹을래요.")],
     "두 손님이 주문한 피자는 모두 한 판의 얼마일까요?", Fraction(2, 5), Fraction(1, 2), "+", "콩콩이의 피자", "나비의 피자"),
    ([(BEAR, "치즈 피자가 한 판의 {a}만큼 남았군요. 한 판의 {b}만큼은 제가 먹고 갈게요!")],
     "몽실이가 먹고 나면 남는 치즈 피자는 한 판의 얼마일까요?", Fraction(5, 6), Fraction(1, 4), "-", "남아 있던 피자", "몽실이가 먹은 피자"),
]

# 학습지 문항: (id, 첫 번째 분수, 연산, 두 번째 분수)
WS_CALC = [
    ("c1", Fraction(1, 2), "+", Fraction(1, 3)),
    ("c2", Fraction(3, 4), "-", Fraction(1, 6)),
    ("c3", Fraction(2, 5), "+", Fraction(1, 4)),
    ("c4", Fraction(5, 6), "-", Fraction(3, 8)),
]
WS_CONVERT = [("t1", Fraction(3, 4), 12), ("t2", Fraction(2, 3), 12)]
CIRCLED = ["①", "②", "③", "④"]


# ───────────────────────── 도우미 함수 ─────────────────────────
def bar_html(num: int, den: int, color: str, label: str = "") -> str:
    cells = "".join(
        '<div style="flex:1;height:42px;border:1px solid rgba(120,120,120,.75);'
        "background:" + (color if i < num else "rgba(128,128,128,.10)") + ';"></div>'
        for i in range(den)
    )
    head = '<div style="font-weight:600;margin:6px 0 4px 0;">' + label + "</div>" if label else ""
    return (
        '<div style="margin-bottom:10px;">' + head
        + '<div style="display:flex;border:2px solid rgba(120,120,120,.9);border-radius:6px;overflow:hidden;">'
        + cells + "</div></div>"
    )


def show_bar(num: int, den: int, color: str, label: str = "") -> None:
    st.markdown(bar_html(num, den, color, label), unsafe_allow_html=True)


def pizza_svg(value: Fraction, pieces: int, color: str) -> str:
    """피자를 pieces 조각으로 자른 그림(SVG). 주문한 조각은 진하게, 나머지는 흐리게 그린다.
    그림이 나타날 때 조각들이 바깥으로 벌어지며 '쪼개지는' 모습이 보인다."""
    cx = cy = 110
    filled = int(value * pieces)
    gap = 6 if pieces <= 12 else 3

    def pt(angle, r):
        rad = math.radians(angle)
        return str(round(cx + r * math.cos(rad), 2)) + " " + str(round(cy + r * math.sin(rad), 2))

    def wedge(a0, a1, r):
        return "M" + str(cx) + " " + str(cy) + " L" + pt(a0, r) + " A" + str(r) + " " + str(r) + " 0 0 1 " + pt(a1, r) + " Z"

    step = 360 / pieces
    parts = []
    for i in range(pieces):
        a0 = -90 + step * i
        a1 = a0 + step
        mid = math.radians((a0 + a1) / 2)
        dx, dy = round(gap * math.cos(mid), 2), round(gap * math.sin(mid), 2)
        rp = max(2.5, min(11, 54 * math.sin(math.pi / pieces) * 0.5))
        tops = '<circle cx="' + str(round(cx + 54 * math.cos(mid), 2)) + '" cy="' + str(round(cy + 54 * math.sin(mid), 2)) \
            + '" r="' + str(round(rp, 2)) + '" fill="#B5362A" stroke="#7F1D1D" stroke-width="1"/>'
        if pieces <= 8:
            tops += '<circle cx="' + str(round(cx + 28 * math.cos(mid), 2)) + '" cy="' + str(round(cy + 28 * math.sin(mid), 2)) \
                + '" r="' + str(round(rp * 0.6, 2)) + '" fill="#B5362A" stroke="#7F1D1D" stroke-width="1"/>'
        if pieces <= 4:
            for off, r in ((-step / 4, 64), (step / 4, 40)):
                ang = mid + math.radians(off)
                tops += '<circle cx="' + str(round(cx + r * math.cos(ang), 2)) + '" cy="' + str(round(cy + r * math.sin(ang), 2)) \
                    + '" r="6" fill="#4D7C0F"/>'
        ordered = i < filled
        outline = '<path d="' + wedge(a0, a1, 92) + '" fill="none" stroke="' + color + '" stroke-width="4" stroke-linejoin="round"/>' if ordered else ""
        parts.append(
            '<g opacity="' + ("1" if ordered else "0.3") + '">'
            '<animateTransform attributeName="transform" type="translate" from="0 0" to="' + str(dx) + " " + str(dy)
            + '" begin="0.25s" dur="0.7s" fill="freeze"/>'
            '<path d="' + wedge(a0, a1, 92) + '" fill="#C98A3D" stroke="#8A5A1F" stroke-width="1.5" stroke-linejoin="round"/>'
            '<path d="' + wedge(a0, a1, 80) + '" fill="#F8CF5A"/>'
            + tops + outline + "</g>"
        )
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 220 220">' + "".join(parts) + "</svg>"


def show_pizza(value: Fraction, color: str, label: str, pieces: int = 0, size: int = 170) -> None:
    pieces = pieces or value.denominator
    data = base64.b64encode(pizza_svg(value, pieces, color).encode()).decode()
    st.markdown(
        '<div style="display:flex;flex-direction:column;align-items:center;gap:4px;">'
        '<img alt="' + label + '" src="data:image/svg+xml;base64,' + data + '" width="' + str(size) + '" height="' + str(size) + '">'
        '<div style="font-weight:600;text-align:center;">' + label + "</div></div>",
        unsafe_allow_html=True,
    )


def hfrac(value: Fraction) -> str:
    """말풍선 안에 넣는 세로 분수(HTML)."""
    return (
        '<span style="display:inline-flex;flex-direction:column;align-items:center;'
        'vertical-align:middle;line-height:1.1;font-weight:700;margin:0 3px;">'
        '<span style="border-bottom:2px solid #1F2A44;padding:0 5px;">' + str(value.numerator) + "</span>"
        '<span style="padding:0 5px;">' + str(value.denominator) + "</span></span>"
    )


def show_shop(lines) -> None:
    """피자 가게 장면: 손님들이 계산대 앞에서 말풍선으로 이야기한다. lines = [((이모지, 이름), 말)]"""
    rows = ""
    for (emoji, name), speech in lines:
        rows += (
            '<div style="display:flex;align-items:flex-end;gap:14px;">'
            '<div style="text-align:center;min-width:84px;">'
            '<div style="font-size:64px;line-height:1.1;">' + emoji + "</div>"
            '<div style="font-weight:700;color:#1F2A44;">' + name + "</div></div>"
            '<div style="flex:1;background:#FFFFFF;border:3px solid #1F2A44;border-radius:18px 18px 18px 4px;'
            'padding:14px 18px;font-size:19px;line-height:1.9;color:#1F2A44;margin-bottom:26px;">' + speech + "</div></div>"
        )
    st.markdown(
        '<div style="background:#FFE8CC;border:3px solid #1F2A44;border-radius:18px;overflow:hidden;margin-bottom:14px;">'
        '<div style="padding:18px 20px 6px 20px;display:flex;flex-direction:column;gap:6px;">' + rows + "</div>"
        '<div style="height:20px;border-top:3px solid #1F2A44;'
        'background:repeating-linear-gradient(90deg,#C2410C 0 26px,#FFF3D6 26px 52px);"></div></div>',
        unsafe_allow_html=True,
    )


def order_lines(mission):
    customers, _, f1, f2 = mission[:4]
    return [(who, speech.format(a=hfrac(f1), b=hfrac(f2))) for who, speech in customers]


def tex(num, den) -> str:
    return r"\dfrac{" + str(num) + "}{" + str(den) + "}"


def ftex(value: Fraction) -> str:
    return tex(value.numerator, value.denominator)


def box(value) -> str:
    """식 안의 빈칸: 입력한 값이 있으면 그 값을, 없으면 네모를 보여 준다."""
    return r"\square" if value is None else str(int(value))


def num_box(label: str, key: str, saved: dict):
    return st.number_input(
        label, min_value=0, max_value=999, step=1, value=saved.get(key), key=key, placeholder="?"
    )


def same(num, den, target: Fraction) -> bool:
    return num is not None and den not in (None, 0) and Fraction(int(num), int(den)) == target


def go(step: int) -> None:
    st.session_state["step"] = step
    st.rerun()


# ───────────────────────── 상태 ─────────────────────────
ss = st.session_state
ss.setdefault("step", 1)
ss.setdefault("stars", set())
ss.setdefault("mission", 0)
ss.setdefault("ws_saved", {})
ss.setdefault("ws_marks", None)
ss.setdefault("guess", None)
ss.setdefault("accepted", set())

# ───────────────────────── 머리말과 단계 이동 ─────────────────────────
top_l, top_r = st.columns([4, 1])
top_l.title("🍕 율이네 피자 가게")
top_l.caption("5학년 수학 · 분수의 덧셈과 뺄셈 — 나는 피자 가게의 꼬마 요리사! 손님의 주문을 해결해요.")
top_r.metric("모은 별", "⭐ " + str(len(ss["stars"])))

nav = st.columns(4)
for i, (name, sub) in enumerate(STEPS):
    clicked = nav[i].button(
        str(i + 1) + ". " + name,
        key="nav" + str(i),
        type="primary" if ss["step"] == i + 1 else "secondary",
        use_container_width=True,
    )
    nav[i].caption(sub)
    if clicked and ss["step"] != i + 1:
        go(i + 1)
st.divider()

step = ss["step"]

# ───────────────────────── 1단계 · 미션 만나기 ─────────────────────────
if step == 1:
    _, question, f1, f2, _, n1, n2 = MISSIONS[0]
    st.subheader("딸랑딸랑! 첫 손님이 왔어요")
    show_shop(order_lines(MISSIONS[0]))
    st.markdown("**오늘의 미션** · " + question)
    c1, c2, c3 = st.columns([2, 1, 2])
    with c1:
        show_pizza(f1, RED, n1)
    c2.markdown("<div style='text-align:center;font-size:48px;padding-top:36px;'>+</div>", unsafe_allow_html=True)
    with c3:
        show_pizza(f2, BLUE, n2)

    st.markdown("#### 먼저 예상해 보기")
    options = ["2/5쯤일 것 같아요", "5/6쯤일 것 같아요", "아직 잘 모르겠어요"]
    guess = st.radio(
        "두 손님이 주문한 피자는 모두 얼마일까요?",
        options,
        index=options.index(ss["guess"]) if ss["guess"] in options else None,
    )
    if guess:
        ss["guess"] = guess
        st.info(
            "좋아요! 예상이 맞는지는 탐험을 마친 뒤에 확인해요. "
            "두 피자는 조각의 크기가 달라서 바로 더하기가 어려워요. 어떻게 하면 좋을까요?"
        )
    if st.button("다음 단계 · 막대로 탐험하기 →", type="primary"):
        go(2)

# ───────────────────────── 2단계 · 막대로 탐험하기 ─────────────────────────
elif step == 2:
    st.subheader("두 막대의 칸 크기를 똑같이 만들 수 있을까?")
    st.write("막대를 **더 잘게 똑같이 나누어서** 두 막대의 칸 크기를 같게 만들어 보세요.")

    with st.expander("다른 분수로 바꿔서 탐험하기"):
        e1, e2 = st.columns(2)
        d1 = e1.slider("첫 번째 분수의 분모", 2, 10, 2)
        n1 = e1.slider("첫 번째 분수의 분자", 1, d1 - 1, 1) if d1 > 2 else 1
        d2 = e2.slider("두 번째 분수의 분모", 2, 10, 3)
        n2 = e2.slider("두 번째 분수의 분자", 1, d2 - 1, 1) if d2 > 2 else 1
    lcm = math.lcm(d1, d2)

    show_bar(n1, d1, RED, "첫 번째 분수 : " + str(d1) + "칸 중 " + str(n1) + "칸")
    show_bar(n2, d2, BLUE, "두 번째 분수 : " + str(d2) + "칸 중 " + str(n2) + "칸")

    pieces = st.slider("막대 하나를 모두 몇 칸으로 나눠 볼까요?", 2, d1 * d2, max(d1, d2))
    ok1, ok2 = pieces % d1 == 0, pieces % d2 == 0
    for ok, n, d, color, order in ((ok1, n1, d1, RED, "첫 번째"), (ok2, n2, d2, BLUE, "두 번째")):
        if ok:
            k = pieces // d
            show_bar(n * k, pieces, color, order + " 분수를 " + str(pieces) + "칸으로 나누면")
            st.latex(
                tex(n, d) + "=" + r"\dfrac{" + str(n) + r"\times" + str(k) + "}{"
                + str(d) + r"\times" + str(k) + "}=" + tex(n * k, pieces)
            )
        else:
            st.warning(
                order + " 막대(" + str(d) + "칸)는 " + str(pieces) + "칸으로 딱 맞게 나눌 수 없어요. "
                + str(pieces) + "은(는) " + str(d) + "의 배수가 아니에요."
            )
    if ok1 and ok2:
        st.success(
            "성공! 두 막대 모두 " + str(pieces) + "칸으로 나눌 수 있어요. "
            + str(pieces) + "은(는) " + str(d1) + "과(와) " + str(d2) + "의 **공배수**예요."
        )
        if pieces != lcm:
            st.info("더 적은 칸으로도 맞출 수 있어요. 가장 작은 칸 수를 찾아볼까요?")

    st.markdown("#### 학습지에 적기 · 알게 된 것")
    with st.form("explore_form"):
        st.latex(
            tex(n1, d1) + "=" + tex(r"\square", lcm) + r",\qquad " + tex(n2, d2) + "=" + tex(r"\square", lcm)
        )
        a, b = st.columns(2)
        x1 = a.number_input("첫 번째 빈칸", min_value=0, max_value=999, step=1, value=None, placeholder="?")
        x2 = b.number_input("두 번째 빈칸", min_value=0, max_value=999, step=1, value=None, placeholder="?")
        word = st.text_input("분모를 같게 만드는 것을 무엇이라고 할까요?", placeholder="두 글자")
        if st.form_submit_button("확인하기"):
            right = same(x1, lcm, Fraction(n1, d1)) and same(x2, lcm, Fraction(n2, d2))
            if right and word.strip() == "통분":
                ss["stars"].add("explore")
                ss["explore_msg"] = ("success", "정답이에요! 분모를 같게 만드는 것을 통분이라고 해요. 별 1개를 얻었어요.")
            elif right:
                ss["explore_msg"] = ("warning", "빈칸의 수는 맞았어요. 분모를 같게 만드는 것의 이름을 다시 떠올려 보세요.")
            else:
                ss["explore_msg"] = ("error", "다시 살펴볼까요? 위에서 막대를 " + str(lcm) + "칸으로 나누고 색칠한 칸을 세어 보세요.")
            st.rerun()
    msg = ss.get("explore_msg")
    if msg:
        getattr(st, msg[0])(msg[1])

    if st.button("다음 단계 · 학습지로 익히기 →", type="primary"):
        go(3)

# ───────────────────────── 3단계 · 학습지로 익히기 ─────────────────────────
elif step == 3:
    st.subheader("분모가 다른 분수의 덧셈과 뺄셈")
    saved = ss["ws_saved"]
    with st.form("worksheet"):
        st.text_input("이름", value=saved.get("ws_name", ""), key="ws_name")

        st.markdown("#### 활동 1 · 통분하기")
        cols = st.columns(2)
        for i, (qid, value, den) in enumerate(WS_CONVERT):
            with cols[i]:
                st.latex(CIRCLED[i] + r"\;\;" + ftex(value) + "=" + tex(r"\square", den))
                num_box(CIRCLED[i] + " 빈칸에 알맞은 수", "ws_" + qid, saved)

        st.markdown("#### 활동 2 · 통분하여 계산하기")
        st.caption("답은 분자와 분모를 나누어 써요.")
        for row in (WS_CALC[:2], WS_CALC[2:]):
            cols = st.columns(2)
            for col, (qid, a, op, b) in zip(cols, row):
                i = [q[0] for q in WS_CALC].index(qid)
                with col:
                    st.latex(CIRCLED[i] + r"\;\;" + ftex(a) + op + ftex(b) + "=")
                    na, nb = st.columns(2)
                    with na:
                        num_box(CIRCLED[i] + " 분자", "ws_" + qid + "_n", saved)
                    with nb:
                        num_box(CIRCLED[i] + " 분모", "ws_" + qid + "_d", saved)

        st.markdown("#### 활동 3 · 생활 속 문제")
        st.markdown(
            "물병에 주스가 $\\frac{2}{3}$ L 있었습니다. 그중 $\\frac{1}{4}$ L를 마셨다면 남은 주스는 몇 L일까요?"
        )
        st.text_area("풀이 과정", value=saved.get("ws_story_work", ""), key="ws_story_work")
        sa, sb = st.columns(2)
        with sa:
            num_box("답의 분자", "ws_story_n", saved)
        with sb:
            num_box("답의 분모", "ws_story_d", saved)

        if st.form_submit_button("채점하기", type="primary"):
            for key in list(ss.keys()):
                if str(key).startswith("ws_") and key not in ("ws_saved", "ws_marks"):
                    saved[key] = ss[key]
            marks = {}
            for qid, value, den in WS_CONVERT:
                marks[qid] = same(saved.get("ws_" + qid), den, value)
            for qid, a, op, b in WS_CALC:
                target = a + b if op == "+" else a - b
                marks[qid] = same(saved.get("ws_" + qid + "_n"), saved.get("ws_" + qid + "_d"), target)
            marks["story"] = same(saved.get("ws_story_n"), saved.get("ws_story_d"), Fraction(2, 3) - Fraction(1, 4))
            ss["ws_marks"] = marks
            for qid, good in marks.items():
                if good:
                    ss["stars"].add("ws_" + qid)
            st.rerun()

    marks = ss["ws_marks"]
    if marks:
        names = {"t1": "활동 1 ①", "t2": "활동 1 ②", "c1": "활동 2 ①", "c2": "활동 2 ②",
                 "c3": "활동 2 ③", "c4": "활동 2 ④", "story": "활동 3"}
        good = [names[q] for q, v in marks.items() if v]
        again = [names[q] for q, v in marks.items() if not v]
        st.success("맞은 문제 " + str(len(good)) + " / " + str(len(marks)) + (" : " + ", ".join(good) if good else ""))
        if again:
            st.warning("다시 풀어 볼 문제 : " + ", ".join(again) + " — 고친 뒤 다시 채점할 수 있어요.")
        else:
            st.balloons()

    with st.expander("정답 보기 (선생님용)"):
        st.latex(r"\text{활동 1 : }" + tex(9, 12) + r",\;" + tex(8, 12))
        st.latex(
            r"\text{활동 2 : }"
            + r",\;".join(ftex(a + b if op == "+" else a - b) for _, a, op, b in WS_CALC)
        )
        st.latex(r"\text{활동 3 : }" + ftex(Fraction(2, 3) - Fraction(1, 4)) + r"\text{ L}")

    if st.button("다음 단계 · 미션 해결하기 →", type="primary"):
        go(4)

# ───────────────────────── 4단계 · 미션 해결하기 ─────────────────────────
else:
    idx = ss["mission"]
    total = len(MISSIONS)

    if idx >= total:
        st.subheader("모든 주문을 완성했어요!")
        st.balloons()
        st.success("피자 가게 미션 " + str(total) + "개를 모두 해결했어요. 모은 별은 " + str(len(ss["stars"])) + "개예요.")
        if ss["guess"]:
            st.info("처음 예상은 「" + ss["guess"] + "」였어요. 첫 미션의 답은 5/6이었지요. 예상과 같았나요?")
        st.text_area("오늘 알게 된 것을 한 문장으로 써 보세요.", key="reflection")
        if st.button("미션 처음부터 다시 하기"):
            ss["mission"] = 0
            ss["accepted"] = set()
            st.rerun()
    else:
        customers, question, f1, f2, op, name1, name2 = MISSIONS[idx]
        answer = f1 + f2 if op == "+" else f1 - f2
        lcm = math.lcm(f1.denominator, f2.denominator)
        done = ("m" + str(idx)) in ss["stars"]

        st.progress(idx / total, text="미션 " + str(idx + 1) + " / " + str(total))
        if done:
            thanks = ["냠냠! 딱 맞게 나왔어요. 고마워요, 요리사님!", "우와, 정말 맛있어요!"]
            show_shop([(who, thanks[i % 2]) for i, (who, _) in enumerate(customers)])
        else:
            show_shop(order_lines(MISSIONS[idx]))
        if idx not in ss["accepted"]:
            if st.button("오케이! 주문 받기", type="primary", key="accept" + str(idx)):
                ss["accepted"].add(idx)
                st.rerun()
            st.stop()

        st.markdown("**요리사의 문제** · " + question)
        c1, c2, c3 = st.columns([2, 1, 2])
        with c1:
            show_pizza(f1, RED, name1)
        c2.markdown(
            "<div style='text-align:center;font-size:48px;padding-top:36px;'>" + ("+" if op == "+" else "−") + "</div>",
            unsafe_allow_html=True,
        )
        with c3:
            show_pizza(f2, BLUE, name2)

        st.markdown("#### 1단계 · 막대로 조각 크기 맞추기")
        pieces = st.slider(
            "피자를 모두 몇 조각으로 나눌까요?", 2, f1.denominator * f2.denominator,
            max(f1.denominator, f2.denominator), key="cut" + str(idx),
        )
        fits = pieces % f1.denominator == 0 and pieces % f2.denominator == 0
        k1, k2 = st.columns(2)
        with k1:
            show_pizza(f1, RED, name1 + (" · " + str(pieces) + "조각" if fits else ""), pieces if fits else 0, 150)
        with k2:
            show_pizza(f2, BLUE, name2 + (" · " + str(pieces) + "조각" if fits else ""), pieces if fits else 0, 150)
        if fits:
            show_bar(f1.numerator * pieces // f1.denominator, pieces, RED, name1)
            show_bar(f2.numerator * pieces // f2.denominator, pieces, BLUE, name2)
            st.caption("두 막대의 조각 크기가 같아졌어요. 이제 조각 수를 세어 주문서를 써 보세요.")
        else:
            show_bar(f1.numerator, f1.denominator, RED, name1)
            show_bar(f2.numerator, f2.denominator, BLUE, name2)
            st.caption(str(pieces) + "조각으로는 두 피자를 똑같이 나눌 수 없어요. 다른 수로 바꿔 보세요.")

        st.markdown("#### 2단계 · 주문서에 적기")
        q1, q2, q3, q4 = st.columns(4)
        k = str(idx)
        den = q1.number_input("통분한 분모", min_value=1, max_value=999, step=1, value=None, placeholder="?", key="den" + k)
        x = q2.number_input("첫 번째 분자", min_value=0, max_value=999, step=1, value=None, placeholder="?", key="x" + k)
        y = q3.number_input("두 번째 분자", min_value=0, max_value=999, step=1, value=None, placeholder="?", key="y" + k)
        z = q4.number_input("답의 분자", min_value=0, max_value=999, step=1, value=None, placeholder="?", key="z" + k)
        st.latex(
            ftex(f1) + op + ftex(f2) + "=" + tex(box(x), box(den)) + op + tex(box(y), box(den))
            + "=" + tex(box(z), box(den))
        )

        b1, b2 = st.columns(2)
        if b1.button("주문 완성하기", type="primary", key="check" + k):
            if None in (den, x, y, z):
                st.warning("빈칸을 모두 채운 뒤 눌러 주세요.")
            elif same(x, den, f1) and same(y, den, f2) and same(z, den, answer):
                ss["stars"].add("m" + k)
                st.rerun()
            elif not (same(x, den, f1) and same(y, den, f2)):
                st.error("통분을 다시 살펴볼까요? 두 분수를 분모가 같은 분수로 바르게 바꿨는지 막대로 확인해 보세요.")
            else:
                st.error("통분은 잘했어요! 분모는 그대로 두고 분자끼리 다시 계산해 보세요.")
        with b2.popover("힌트 보기"):
            st.write(
                "두 분모 " + str(f1.denominator) + "과(와) " + str(f2.denominator)
                + "의 최소공배수는 **" + str(lcm) + "**이에요. 피자를 " + str(lcm) + "조각으로 나눠 보세요."
            )

        if done:
            simple = ""
            if den and answer.denominator != int(den):
                simple = " 약분하면 " + str(answer.numerator) + "/" + str(answer.denominator) + "이에요."
            st.success("주문 완성! 별 1개를 얻었어요." + simple)
            label = "다음 미션 →" if idx + 1 < total else "결과 보기 →"
            if st.button(label, key="next" + k):
                ss["mission"] = idx + 1
                st.rerun()
