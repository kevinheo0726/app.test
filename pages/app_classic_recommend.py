
# 화장실에서 우아하게, 클래식 한 곡
# 무작위 추천과 직접 검색을 분리한 클래식 감상 앱

from pathlib import Path
import csv
import random
import streamlit as st


# ==========================================
# 1. 페이지 제목 및 소개
# ==========================================

st.title("화장실에서 우아하게, 클래식 한 곡")
st.caption("담당: 이진세(지리교육과)")

st.markdown(
    "*잠깐의 휴식에도 품격을. "
    "오늘의 작은 음악회에 오신 것을 환영합니다!*"
)


# ==========================================
# 2. CSV 데이터 불러오기
# ==========================================

@st.cache_data
def load_music():

    path = (
        Path(__file__).resolve().parent.parent
        / "data"
        / "classic_music_100.csv"
    )

    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


try:
    songs = load_music()

except (OSError, UnicodeError):
    st.error("classic_music_100.csv 파일을 data 폴더에 두세요.")
    st.stop()


st.caption(f"총 {len(songs)}곡의 클래식 음악 수록")


# ==========================================
# 3. 감상곡 정보를 표시하는 함수
# ==========================================

def show_music(song):

    st.divider()

    st.subheader(song["곡명"])

    duration = int(song["재생시간_초"])

    st.write(f"작곡가: {song['작곡가']}")
    st.write(f"분위기: {song['분위기']}")

    st.write(
        f"재생 시간: 약 {duration // 60}분 "
        f"{duration % 60:02d}초"
    )

    # 유튜브 영상을 앱 내부에서 재생
    st.video(
        song["유튜브영상링크"],
        start_time=int(song["시작_초"]),
        end_time=int(song["종료_초"])
    )

    st.caption(f"영상 출처: {song['채널']}")

    # 앱에서 재생되지 않을 경우 이용할 링크
    st.link_button(
        "유튜브에서 직접 감상하기",
        song["유튜브구간링크"]
    )


# ==========================================
# 4. 추천과 검색을 별도의 탭으로 분리
# ==========================================

recommend_tab, search_tab = st.tabs([
    "🎲 무작위 추천",
    "🔎 직접 검색 및 감상"
])


# ==========================================
# 5. 무작위 추천 기능
# ==========================================

with recommend_tab:

    st.subheader("오늘의 클래식 추천")

    st.write(
        "오늘의 분위기에 어울리는 클래식 음악을 "
        "무작위로 추천합니다."
    )

    # 음악의 분위기 선택
    mood = st.selectbox(
        "분위기 선택",
        ["전체", "우아한", "차분한", "경쾌한"],
        key="recommend_mood"
    )

    # 짧은 작품 선택
    short = st.checkbox(
        "3분 이내의 짧은 작품만 추천"
    )

    # 추천 조건에 맞는 작품 추출
    pool = [
        s for s in songs

        if (
            mood == "전체"
            or s["분위기"] == mood
        )

        and (
            not short
            or int(s["재생시간_초"]) <= 180
        )
    ]

    st.caption(f"추천 가능한 작품: {len(pool)}곡")

    # 추천 조건이 변경되면 이전 결과 초기화
    filters = (mood, short)

    if st.session_state.get("recommend_filters") != filters:

        st.session_state.recommend_filters = filters
        st.session_state.recommended_song = None

    # 무작위 추천 버튼
    if st.button(
        "오늘의 클래식 추천받기",
        type="primary",
        disabled=not pool,
        key="recommend_button"
    ):

        previous = st.session_state.get("recommended_song")

        # 같은 작품의 연속 추천 방지
        choices = [
            s for s in pool
            if s != previous
        ] or pool

        st.session_state.recommended_song = random.choice(
            choices
        )

    # 추천 결과 및 영상 표시
    recommended = st.session_state.get("recommended_song")

    if recommended:

        st.caption("오늘의 추천곡")
        show_music(recommended)

    else:

        st.info("추천 버튼을 눌러 오늘의 클래식을 만나보세요.")


# ==========================================
# 6. 직접 검색 및 감상 기능
# ==========================================

with search_tab:

    st.subheader("원하는 클래식 찾아 듣기")

    st.write(
        "작곡가 이름이나 작품명을 입력하여 "
        "원하는 음악을 감상하세요."
    )

    # 작곡가 또는 작품명 검색
    query = st.text_input(
        "작곡가 또는 작품명 검색",
        placeholder="예: 베토벤, 차이콥스키, 왈츠"
    ).strip()

    # 검색어가 변경되면 이전 감상 결과 초기화
    if st.session_state.get("last_search_query") != query:

        st.session_state.last_search_query = query
        st.session_state.searched_song = None

    # 입력한 단어가 작곡가명 또는 작품명에
    # 포함되어 있는 모든 작품을 추출
    results = [
        s for s in songs

        if (
            query.casefold() in s["작곡가"].casefold()

            or query.casefold() in s["곡명"].casefold()
        )
    ]

    st.caption(f"검색 결과: {len(results)}곡")

    if results:

        song_by_id = {
            s["번호"]: s
            for s in results
        }

        # 검색 결과에서 작품을 직접 선택
        selected_id = st.selectbox(
            "감상할 작품",
            list(song_by_id),
            index=None,
            placeholder="감상할 작품을 선택하세요",

            format_func=lambda n: (
                f"{song_by_id[n]['작곡가']} — "
                f"{song_by_id[n]['곡명']}"
            ),

            key="search_song_select"
        )

        # 선택한 작품 감상
        if st.button(
            "선택한 작품 듣기",
            type="primary",
            disabled=selected_id is None,
            key="search_play_button"
        ):

            st.session_state.searched_song = (
                song_by_id[selected_id]
            )

        # 선택한 작품의 정보와 영상 표시
        searched_song = st.session_state.get("searched_song")

        if searched_song:

            show_music(searched_song)

    else:

        st.info(
            "검색 결과가 없습니다. "
            "다른 작곡가나 작품명을 입력해 주세요."
        )


# ==========================================
# 7. 전체 수록 작품 목록
# ==========================================

st.divider()

with st.expander("전체 수록 작품 목록"):

    st.dataframe(
        [
            {
                "작곡가": s["작곡가"],
                "곡명": s["곡명"],
                "분위기": s["분위기"]
            }

            for s in songs
        ],
        hide_index=True
    )


# ==========================================
# 8. 이용 안내
# ==========================================

st.caption(
    "공용 화장실에서는 이어폰을 사용하고, "
    "감상하느라 꾸물대지 마세요!."
)
