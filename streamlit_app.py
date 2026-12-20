"""분수 막대 탐험대 — 초등학교 5학년 '분수의 덧셈과 뺄셈' 수업용 Streamlit 앱."""

import math
import random
from fractions import Fraction

import streamlit as st

st.set_page_config(page_title="분수 막대 탐험대", page_icon="🍫", layout="centered")

BLUE = "#4C9AFF"
PINK = "#FF7EB6"
GREEN = "#36C5A0"


# ───────────────────────── 도우미 함수 ─────────────────────────
def bar_html(num: int, den: int, color: str, label: str = "") -> str:
    """분자 num, 분모 den 인 분수를 막대(초콜릿) 그림으로 그린다. 1보다 크면 막대를 여러 개 그린다."""
    wholes = max(1, math.ceil(num / den))
    rows = []
    left = num
    for _ in range(wholes):
        filled = min(left, den)
        left -= filled
        cells = "".join(
            '<div style="flex:1;height:42px;border:1px solid rgba(120,120,120,.75);'
            "background:" + (color if i < filled else "rgba(128,128,128,.10)") + ';"></div>'
            for i in range(den)
        )
        rows.append(
            '<div style="display:flex;border:2px solid rgba(120,120,120,.9);'
            'border-radius:6px;overflow:hidden;margin-bottom:6px;">' + cells + "</div>"
        )
    head = (
        '<div style="font-weight:600;margin:6px 0 4px 0;">' + label + "</div>" if label else ""
    )
    return '<div style="margin-bottom:10px;">' + head + "".join(rows) + "</div>"


def show_bar(num: int, den: int, color: str, label: str = "") -> None:
    st.markdown(bar_html(num, den, color, label), unsafe_allow_html=True)


def tex(num: int, den: int) -> str:
    """분수를 그대로(약분하지 않고) LaTeX 로."""
    return r"\dfrac{" + str(num) + "}{" + str(den) + "}"


def mixed_tex(value: Fraction) -> str:
    """기약분수·대분수 꼴의 LaTeX."""
    whole, rest = divmod(value.numerator, value.denominator)
    if rest == 0:
        return str(whole)
    if whole == 0:
        return tex(rest, value.denominator)
    return str(whole) + tex(rest, value.denominator)


def mixed_parts_tex(whole: int, num: int, den: int) -> str:
    return (str(whole) if whole else "") + tex(num, den)


# ───────────────────────── 머리말 ─────────────────────────
st.title("🍫 분수 막대 탐험대")
st.caption("초등학교 5학년 수학 · 분수의 덧셈과 뺄셈 — 분모가 다른 분수는 어떻게 더하고 뺄까요?")

with st.sidebar:
    st.header("🧭 탐험할 분수 고르기")
    st.write("탐험 1·2에서 쓸 두 분수를 정해요.")
    st.subheader("첫 번째 분수")
    d1 = st.slider("분모 ①", 2, 10, 2)
    n1 = st.slider("분자 ①", 1, d1 - 1, 1) if d1 > 2 else 1
    st.subheader("두 번째 분수")
    d2 = st.slider("분모 ②", 2, 10, 3)
    n2 = st.slider("분자 ②", 1, d2 - 1, 1) if d2 > 2 else 1
    st.divider()
    st.latex(tex(n1, d1) + r"\quad\text{와}\quad" + tex(n2, d2))

f1, f2 = Fraction(n1, d1), Fraction(n2, d2)
lcm = math.lcm(d1, d2)

tab1, tab2, tab3 = st.tabs(["🔍 탐험 1 · 칸 맞추기", "➕➖ 탐험 2 · 더하고 빼기", "🎯 탐험 3 · 도전 문제"])

# ───────────────────────── 탐험 1: 통분 발견하기 ─────────────────────────
with tab1:
    st.subheader("두 막대의 칸 크기를 똑같이 만들 수 있을까?")
    st.write(
        "두 분수는 한 칸의 크기가 달라서 바로 더하거나 뺄 수 없어요. "
        "막대를 **더 잘게 똑같이 나누어서** 두 막대의 칸 크기를 같게 만들어 보세요."
    )
    show_bar(n1, d1, BLUE, "첫 번째 분수 : " + str(d1) + "칸 중 " + str(n1) + "칸")
    show_bar(n2, d2, PINK, "두 번째 분수 : " + str(d2) + "칸 중 " + str(n2) + "칸")

    st.divider()
    pieces = st.slider(
        "막대 하나를 모두 몇 칸으로 나눠 볼까요?", 2, d1 * d2, max(d1, d2), key="pieces"
    )
    ok1, ok2 = pieces % d1 == 0, pieces % d2 == 0

    if ok1:
        k1 = pieces // d1
        show_bar(n1 * k1, pieces, BLUE, "첫 번째 분수를 " + str(pieces) + "칸으로 나누면")
        st.latex(
            tex(n1, d1) + "=" + r"\dfrac{" + str(n1) + r"\times" + str(k1) + "}{"
            + str(d1) + r"\times" + str(k1) + "}=" + tex(n1 * k1, pieces)
        )
    else:
        st.warning(
            "첫 번째 막대(" + str(d1) + "칸)는 " + str(pieces) + "칸으로 딱 맞게 나눌 수 없어요. "
            + str(pieces) + "은(는) " + str(d1) + "의 배수가 아니에요."
        )
    if ok2:
        k2 = pieces // d2
        show_bar(n2 * k2, pieces, PINK, "두 번째 분수를 " + str(pieces) + "칸으로 나누면")
        st.latex(
            tex(n2, d2) + "=" + r"\dfrac{" + str(n2) + r"\times" + str(k2) + "}{"
            + str(d2) + r"\times" + str(k2) + "}=" + tex(n2 * k2, pieces)
        )
    else:
        st.warning(
            "두 번째 막대(" + str(d2) + "칸)는 " + str(pieces) + "칸으로 딱 맞게 나눌 수 없어요. "
            + str(pieces) + "은(는) " + str(d2) + "의 배수가 아니에요."
        )

    if ok1 and ok2:
        st.success(
            "🎉 성공! 두 막대 모두 " + str(pieces) + "칸으로 나눌 수 있어요. "
            + str(pieces) + "은(는) " + str(d1) + "과(와) " + str(d2) + "의 **공배수**예요. "
            "이렇게 분모를 같게 만드는 것을 **통분**이라고 해요."
        )
        if pieces == lcm:
            st.info("💡 " + str(pieces) + "은(는) 가장 작은 공통분모, 즉 **최소공배수**예요!")
        else:
            st.info("💡 더 적은 칸으로도 맞출 수 있어요. 가장 작은 공통분모를 찾아볼까요?")

    with st.expander("🤔 생각해 보기"):
        st.write(
            "- 두 막대를 모두 나눌 수 있는 칸 수에는 어떤 규칙이 있나요?\n"
            "- 두 분모를 곱한 수(" + str(d1) + " × " + str(d2) + " = " + str(d1 * d2)
            + ")로는 항상 나눌 수 있을까요?\n"
            "- 칸 수가 달라져도 색칠한 부분의 크기는 그대로인가요?"
        )

# ───────────────────────── 탐험 2: 덧셈·뺄셈 과정 보기 ─────────────────────────
with tab2:
    st.subheader("통분한 다음 분자끼리 더하고 빼요")
    op = st.radio("어떤 계산을 해 볼까요?", ["덧셈 ( + )", "뺄셈 ( − )"], horizontal=True)
    is_add = op.startswith("덧셈")

    a_n, a_d, b_n, b_d = n1, d1, n2, d2
    if not is_add and f1 < f2:
        a_n, a_d, b_n, b_d = n2, d2, n1, d1
        st.caption("큰 수에서 작은 수를 빼도록 두 분수의 순서를 바꿨어요.")
    sign = "+" if is_add else "-"

    how = st.radio(
        "공통분모는 어떻게 정할까요?",
        ["두 분모의 최소공배수", "두 분모의 곱"],
        horizontal=True,
    )
    common = math.lcm(a_d, b_d) if how.startswith("두 분모의 최소") else a_d * b_d
    ka, kb = common // a_d, common // b_d
    ta, tb = a_n * ka, b_n * kb
    raw = ta + tb if is_add else ta - tb
    result = Fraction(raw, common)

    st.latex(tex(a_n, a_d) + sign + tex(b_n, b_d) + "= \\;?")

    st.markdown("#### 1단계 · 통분하기")
    st.write("공통분모는 **" + str(common) + "**(으)로 정해요.")
    show_bar(ta, common, BLUE)
    show_bar(tb, common, PINK)
    st.latex(
        tex(a_n, a_d) + "=" + tex(ta, common) + r",\qquad " + tex(b_n, b_d) + "=" + tex(tb, common)
    )

    if st.checkbox("2단계 보기 · 분자끼리 계산하기"):
        st.write("분모는 그대로 두고 **분자끼리** " + ("더해요." if is_add else "빼요."))
        st.latex(
            tex(ta, common) + sign + tex(tb, common) + "="
            + r"\dfrac{" + str(ta) + sign + str(tb) + "}{" + str(common) + "}="
            + tex(raw, common)
        )
        if raw > 0:
            show_bar(raw, common, GREEN, "계산 결과")
        else:
            st.write("두 분수의 크기가 같아서 남는 것이 없어요. 답은 0이에요.")

        if st.checkbox("3단계 보기 · 답을 간단하게 나타내기"):
            if raw == 0:
                st.success("답 : 0")
            else:
                notes = []
                if result.denominator != common:
                    g = common // result.denominator
                    notes.append("분모와 분자를 " + str(g) + "(으)로 나누어 **약분**해요.")
                if result > 1 and result.denominator != 1:
                    notes.append("가분수는 **대분수**로 바꿔요.")
                if not notes:
                    notes.append("더 약분할 수 없고 진분수이므로 그대로 답이에요.")
                for note in notes:
                    st.write("- " + note)
                st.latex(
                    tex(a_n, a_d) + sign + tex(b_n, b_d) + "=" + tex(raw, common)
                    + ("=" + mixed_tex(result) if mixed_tex(result) != tex(raw, common) else "")
                )
                st.success("답을 구했어요! 공통분모를 다르게 정해도 답이 같은지 확인해 보세요.")

# ───────────────────────── 탐험 3: 도전 문제 ─────────────────────────
LEVELS = {
    "1단계 · 진분수의 덧셈": "add",
    "2단계 · 진분수의 뺄셈": "sub",
    "3단계 · 대분수의 덧셈과 뺄셈": "mixed",
}


def new_problem(kind: str) -> dict:
    while True:
        da, db = random.sample(range(2, 10), 2)
        na, nb = random.randint(1, da - 1), random.randint(1, db - 1)
        if math.gcd(na, da) != 1 or math.gcd(nb, db) != 1:
            continue
        wa = wb = 0
        op_sign = "+"
        if kind == "sub":
            op_sign = "-"
        elif kind == "mixed":
            wa, wb = random.randint(1, 3), random.randint(1, 3)
            op_sign = random.choice(["+", "-"])
        va, vb = wa + Fraction(na, da), wb + Fraction(nb, db)
        if op_sign == "-" and va <= vb:
            continue
        answer = va + vb if op_sign == "+" else va - vb
        return {
            "a": (wa, na, da), "b": (wb, nb, db), "sign": op_sign,
            "answer": answer, "done": False, "id": random.random(),
        }


with tab3:
    st.subheader("배운 것을 문제로 확인해요")
    level = st.selectbox("단계를 골라요", list(LEVELS))
    kind = LEVELS[level]

    st.session_state.setdefault("score", 0)
    st.session_state.setdefault("tried", 0)
    if st.session_state.get("kind") != kind or "problem" not in st.session_state:
        st.session_state["kind"] = kind
        st.session_state["problem"] = new_problem(kind)
        st.session_state["feedback"] = None

    p = st.session_state["problem"]
    (wa, na, da), (wb, nb, db) = p["a"], p["b"]
    st.latex(
        r"\Large " + mixed_parts_tex(wa, na, da) + p["sign"] + mixed_parts_tex(wb, nb, db) + "= \\;?"
    )

    with st.form("answer_" + str(p["id"])):
        st.write("답을 써요. 자연수 부분이 없으면 0으로 두세요.")
        c1, c2, c3 = st.columns(3)
        ans_w = c1.number_input("자연수", min_value=0, max_value=20, value=0, step=1)
        ans_n = c2.number_input("분자", min_value=0, max_value=200, value=0, step=1)
        ans_d = c3.number_input("분모", min_value=1, max_value=200, value=1, step=1)
        submitted = st.form_submit_button("✅ 확인하기", disabled=p["done"])

    if submitted:
        mine = ans_w + Fraction(int(ans_n), int(ans_d))
        st.session_state["tried"] += 1
        if mine == p["answer"]:
            st.session_state["score"] += 1
            p["done"] = True
            tidy = math.gcd(int(ans_n), int(ans_d)) == 1 and ans_n < ans_d
            if tidy:
                st.session_state["feedback"] = ("success", "🎉 정답이에요! 아주 잘했어요.")
            else:
                st.session_state["feedback"] = (
                    "success",
                    "🎉 크기는 맞았어요! 약분하거나 대분수로 바꾸면 더 간단한 답이 돼요.",
                )
        else:
            st.session_state["feedback"] = (
                "error", "아쉬워요. 통분을 바르게 했는지 다시 살펴볼까요? 힌트를 열어 보세요."
            )
        st.rerun()

    fb = st.session_state.get("feedback")
    if fb:
        (st.success if fb[0] == "success" else st.error)(fb[1])
        if p["done"]:
            st.latex(r"\text{가장 간단한 답 : }" + mixed_tex(p["answer"]))

    with st.expander("💡 힌트 · 막대로 통분해 보기"):
        common = math.lcm(da, db)
        st.write("두 분모 " + str(da) + "과(와) " + str(db) + "의 최소공배수는 **" + str(common) + "**이에요.")
        show_bar(na * (common // da), common, BLUE, "앞 분수의 분수 부분")
        show_bar(nb * (common // db), common, PINK, "뒤 분수의 분수 부분")
        st.latex(
            tex(na, da) + "=" + tex(na * (common // da), common) + r",\qquad "
            + tex(nb, db) + "=" + tex(nb * (common // db), common)
        )
        if wa or wb:
            st.write("대분수는 **자연수는 자연수끼리, 분수는 분수끼리** 계산해요. 분수끼리 뺄 수 없으면 자연수에서 1을 받아내려요.")

    col_a, col_b = st.columns(2)
    if col_a.button("➡️ 새 문제"):
        st.session_state["problem"] = new_problem(kind)
        st.session_state["feedback"] = None
        st.rerun()
    col_b.metric("맞힌 문제 / 푼 횟수", str(st.session_state["score"]) + " / " + str(st.session_state["tried"]))
