
import json
from pathlib import Path
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

# 1. 페이지 제목 및 담당자
st.title("부산광역시 공중화장실 위치 안내")
st.caption("담당: 소이산(지리교육과)")

st.caption(
    "시설 정보 출처: 행안부 공중화장실정보 / "
    "위치 정보 출처: 부산광역시 도로명주소 정보(2026. 4. 21.)"
)

# 2. 데이터 파일 경로 설정
# 단독 실행 및 pages 폴더 내 실행을 모두 지원
HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data" if HERE.name == "pages" else HERE / "data"

SOURCE = DATA / "restrooms_joined.csv"
HTML = DATA / "restroom_map.html"

# 데이터 파일 존재 여부 확인
if not SOURCE.is_file() or not HTML.is_file():
    st.error("data 폴더에 필요한 CSV 및 HTML 파일을 넣어 주세요.")
    st.stop()

# 3. 공중화장실 데이터 불러오기
@st.cache_data
def load_data(path, modified):
    return pd.read_csv(
        path,
        encoding="utf-8-sig",
        dtype=str
    ).fillna("")

df = load_data(SOURCE, SOURCE.stat().st_mtime)

# 좌표가 확보된 공중화장실 추출
mapped = df[df["좌표매칭상태"] == "주소 일치"]

# 4. 공중화장실 데이터 현황
a, b, c = st.columns(3)

a.metric("전체 공중화장실", f"{len(df):,}개소")
b.metric("지도 표시 가능", f"{len(mapped):,}개소")
c.metric("주소 일치율", f"{len(mapped) / len(df):.2%}")

st.info(
    "본 지도는 부산광역시의 공식 도로명주소 좌표를 활용합니다. "
    "지도에 표시된 위치는 실제 화장실 출입구와 다를 수 있습니다. "
    "동일한 주소에 여러 화장실이 있는 경우 하나의 지도 표식에 표시됩니다."
)

# 5. 지도에 표시할 시설 정보
fields = [
    "소재지도로명주소",
    "소재지지번주소",
    "구분명",
    "개방시간",
    "개방시간상세",
    "관리기관명",
    "전화번호",
    "남성용-장애인용대변기수",
    "남성용-장애인용소변기수",
    "여성용-장애인용대변기수",
    "비상벨설치여부",
    "화장실입구CCTV설치유무",
    "기저귀교환대유무",
    "데이터기준일자"
]

# 지도에 전달할 위치 및 시설 정보 생성
locations = []

for _, r in mapped.iterrows():
    locations.append({
        "name": r["화장실명"],
        "lat": float(r["위도"]),
        "lon": float(r["경도"]),
        "info": (
            r["개방시간상세"]
            or r["개방시간"]
            or "개방시간 미기재"
        ),
        "details": {f: r[f] for f in fields}
    })

# 지도에서 사용할 JSON 데이터 생성
payload = (
    json.dumps(locations, ensure_ascii=True)
    .replace("<", "\\u003c")
    .replace(">", "\\u003e")
    .replace("&", "\\u0026")
)

# 6. 공중화장실 지도 표시
template = HTML.read_text(encoding="utf-8")

components.html(
    template.replace("__LOCAL_COORDINATES__", payload),
    height=720,
    scrolling=False
)

st.caption(
    "※ 표시된 거리는 직선거리를 기준으로 합니다. "
    "현재 위치를 확인할 수 없는 경우, 지도에서 원하는 위치를 직접 선택하세요. "
    "배경 지도를 표시하려면 인터넷 연결이 필요합니다."
)

# 7. 공중화장실 시설 정보 검색
st.subheader("공중화장실 시설 현황 및 검색")

keyword = st.text_input(
    "화장실 명칭 또는 주소를 입력하세요."
)

mode = st.radio(
    "검색 범위",
    ["전체", "좌표 확보", "좌표 미확보"],
    horizontal=True
)

# 검색 범위에 따른 데이터 분류
if mode == "전체":
    shown = df

elif mode == "좌표 확보":
    shown = mapped

else:
    shown = df[df["좌표매칭상태"] != "주소 일치"]

# 화장실 명칭 및 주소 검색
if keyword.strip():
    shown = shown[
        shown[
            [
                "화장실명",
                "소재지도로명주소",
                "소재지지번주소"
            ]
        ].apply(
            lambda col: col.str.contains(
                keyword.strip(),
                case=False,
                regex=False
            )
        ).any(axis=1)
    ]

# 8. 검색 결과 표시
st.write(f"검색 결과: {len(shown):,}건")

st.dataframe(
    shown[
        ["화장실명"]
        + fields
        + ["좌표매칭상태", "위도", "경도"]
    ],
    hide_index=True,
    use_container_width=True
)

# 9. 검색 결과 CSV 다운로드
st.download_button(
    label="검색 결과 CSV 다운로드",
    data=shown.to_csv(index=False).encode("utf-8-sig"),
    file_name="부산광역시_공중화장실_검색결과.csv",
    mime="text/csv"
)
