# =============================================================
#  [메인 페이지]  담당: 팀장
#  실행 방법:  streamlit run app.py
#
#  팀장은 아래 "✏️ 여기만 바꾸세요" 부분의 글자만 바꾸면 됩니다.
#  팀원 페이지를 합칠 때는 4) 페이지 목록에 한 줄씩 추가하세요.
#  코드는 고치지 않아도 됩니다.
# =============================================================
from pathlib import Path

import streamlit as st

# ✏️ 여기만 바꾸세요 ------------------------------------------

# 1) 앱 이름과 한 줄 소개
PROJECT_TITLE = "🚻 부산광역시 공중화장실 안내"
ONE_LINE = "부산의 공중화장실 위치와 시설 정보를 확인하고, 클래식 음악을 추천받을 수 있는 앱입니다."

# 2) 목표 한 문장
GOAL = "부산 시민과 방문객이 / 공중화장실을 찾고 잠깐의 휴식에 어울리는 음악을 추천받으려고 / 이 앱을 씁니다."

# 3) 팀원 소개: (역할, 이름, 학과, 담당 페이지)
TEAM = [
    ("팀장", "허지훈", "사학과", "메인 페이지"),
    ("팀원", "소이산", "지리교육과", "부산광역시 공중화장실 위치 안내"),
    ("팀원", "이진세", "지리교육과", "화장실에서 우아하게, 클래식 한 곡"),
]

# 4) 페이지 목록
PAGES = [
    ("pages/03_restroom_map.py", "🚻", "부산광역시 공중화장실 위치 안내", "공중화장실 위치와 시설 정보를 확인하고 검색합니다."),
    ("pages/app_classic_recommend.py", "🎵", "화장실에서 우아하게, 클래식 한 곡", "작곡가와 분위기에 맞는 클래식 음악을 추천받고 감상합니다."),
]

# 5) 데이터 출처
DATA_SOURCES = [
    "시설 정보: 행정안전부 공중화장실정보",
    "위치 정보: 부산광역시 도로명주소 정보(2026. 4. 21.)",
    "클래식 음악: csv파일(작곡가 이름, 테마, 유튜브 링크 등)",
]

# ------------------------------------------------------------


def show_header():
    st.title(PROJECT_TITLE)
    st.write(ONE_LINE)
    st.info(f"🎯 **목표**  \n{GOAL}")


def show_team():
    st.subheader("👥 팀원 소개")
    rows = [
        {"역할": role, "이름": name, "학과": major, "담당": page}
        for role, name, major, page in TEAM
    ]
    st.dataframe(rows, hide_index=True)


def show_pages():
    st.subheader("🗂️ 페이지 안내")
    st.caption("왼쪽 메뉴에서 페이지를 고르세요.")
    for _, icon, name, desc in PAGES:
        st.markdown(f"- {icon} **{name}**: {desc}")


def show_sources():
    st.subheader("📚 데이터 출처")
    for src in DATA_SOURCES:
        st.markdown(f"- {src}")


def home():
    show_header()
    show_team()
    show_pages()
    show_sources()


# ---------------- 여기부터는 바꾸지 마세요 ----------------
# 왼쪽 메뉴를 만들고, 고른 페이지를 보여 줍니다.
def main():
    st.set_page_config(page_title=PROJECT_TITLE, page_icon="🏠", layout="wide")
    here = Path(__file__).resolve().parent
    menu = [st.Page(home, title="메인", icon="🏠", default=True)]
    for path, icon, name, _ in PAGES:
        if (here / path).exists():
            menu.append(st.Page(path, title=name, icon=icon))
        else:
            st.sidebar.warning(f"파일이 없어요: {path}")
    st.navigation(menu).run()


main()
