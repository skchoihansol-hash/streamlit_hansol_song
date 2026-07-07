import streamlit as st
from openai import OpenAI

st.set_page_config(
    page_title="🎵 노래 추천 AI",
    page_icon="🎵",
    layout="centered",
)

st.title("🎵 AI 노래 추천 서비스")
st.caption("몇 가지 설문에 답하면 딱 맞는 노래를 추천해드려요!")

# ── API KEY 입력 ──────────────────────────────────────────────
with st.expander("🔑 OpenAI API Key 설정", expanded=not st.session_state.get("api_key")):
    api_key_input = st.text_input(
        "OpenAI API Key를 입력하세요",
        type="password",
        placeholder="sk-...",
        value=st.session_state.get("api_key", ""),
    )
    if st.button("저장"):
        if api_key_input.startswith("sk-"):
            st.session_state["api_key"] = api_key_input
            st.success("API Key가 저장되었습니다!")
        else:
            st.error("올바른 OpenAI API Key 형식이 아닙니다.")

if not st.session_state.get("api_key"):
    st.info("먼저 위에서 OpenAI API Key를 입력해주세요.")
    st.stop()

st.divider()

# ── 설문 조사 ─────────────────────────────────────────────────
st.subheader("📋 설문 조사")

col1, col2 = st.columns(2)

with col1:
    mood = st.selectbox(
        "지금 기분이 어떠세요?",
        ["😊 행복하고 즐거운", "😢 슬프고 감성적인", "😤 신나고 에너지 넘치는",
         "😌 차분하고 여유로운", "😰 스트레스 받는", "🥰 설레고 두근거리는"],
    )

    genre = st.multiselect(
        "선호하는 장르를 모두 선택하세요",
        ["팝 (Pop)", "K-POP", "R&B / 소울", "힙합 / 랩", "록 / 밴드",
         "발라드", "재즈", "클래식", "일렉트로닉 / EDM", "인디"],
        default=["K-POP"],
    )

with col2:
    situation = st.selectbox(
        "어떤 상황에서 들을 예정인가요?",
        ["혼자 드라이브하면서", "운동하면서", "공부 / 집중할 때", "친구들과 파티에서",
         "자기 전 잠들기 전에", "카페에서 여유롭게", "출퇴근 길에", "슬픔을 달래고 싶을 때"],
    )

    lang = st.radio(
        "선호하는 노래 언어",
        ["한국어 (K-POP/발라드)", "영어", "둘 다 상관없어요"],
        horizontal=True,
    )

era = st.select_slider(
    "선호하는 노래 시대",
    options=["1990년대", "2000년대", "2010년대", "2015년 이후", "최신 (2020년대)"],
    value="2015년 이후",
)

extra = st.text_area(
    "추가로 원하는 분위기나 아티스트가 있으면 알려주세요 (선택)",
    placeholder="예) BTS 느낌, 잔잔한 피아노 멜로디, 가사가 위로가 되는 노래 등",
    height=80,
)

num_songs = st.slider("추천받고 싶은 노래 수", min_value=3, max_value=10, value=5)

st.divider()

# ── 추천 요청 ─────────────────────────────────────────────────
if st.button("🎵 노래 추천받기", type="primary", use_container_width=True):
    genre_str = ", ".join(genre) if genre else "장르 무관"

    prompt = f"""당신은 음악 전문가입니다. 아래 사용자 설문 결과를 바탕으로 노래 {num_songs}곡을 추천해주세요.

[설문 결과]
- 현재 기분: {mood}
- 선호 장르: {genre_str}
- 듣는 상황: {situation}
- 선호 언어: {lang}
- 선호 시대: {era}
- 추가 요청: {extra if extra else '없음'}

[출력 형식]
번호. 아티스트 - 노래 제목 (발매년도)
   ▸ 추천 이유: 왜 이 노래가 위 상황에 어울리는지 한두 문장으로 설명

모든 추천은 실제로 존재하는 노래여야 합니다. 한국어로 답변해주세요."""

    client = OpenAI(api_key=st.session_state["api_key"])

    with st.spinner("AI가 노래를 고르는 중... 🎧"):
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "당신은 다양한 장르에 정통한 음악 큐레이터입니다."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.8,
            )
            result = response.choices[0].message.content

            st.subheader("🎶 추천 결과")
            st.markdown(result)

            st.balloons()

            with st.expander("📊 내 설문 요약 보기"):
                st.markdown(f"""
| 항목 | 선택 |
|------|------|
| 기분 | {mood} |
| 장르 | {genre_str} |
| 상황 | {situation} |
| 언어 | {lang} |
| 시대 | {era} |
| 추가 요청 | {extra if extra else '-'} |
""")

        except Exception as e:
            st.error(f"오류가 발생했습니다: {e}")
