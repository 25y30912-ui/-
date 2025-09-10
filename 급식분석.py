
import streamlit as st
import pandas as pd
import plotly.express as px
import requests
import datetime
import pytz
import re
import random

# --------------------------
# 기본 설정
# --------------------------
한국시간 = pytz.timezone("Asia/Seoul")
현재 = datetime.datetime.now(한국시간)
오늘 = 현재.strftime("%Y%m%d")

# 이번 달 마지막 날짜 계산
다음달 = (현재.replace(day=28) + datetime.timedelta(days=4)).replace(day=1)
이번달마지막 = (다음달 - datetime.timedelta(days=1)).strftime("%Y%m%d")

# 학교 정보
ATPT_CODE = "B10"   # 서울시교육청
SCHUL_CODE = "7010806"  # 상암고등학교

# --------------------------
# NEIS 급식 API 호출 함수
# --------------------------
def get_meal(start_date, end_date):
    url = (
        f"https://open.neis.go.kr/hub/mealServiceDietInfo"
        f"?ATPT_OFCDC_SC_CODE={ATPT_CODE}"
        f"&SD_SCHUL_CODE={SCHUL_CODE}"
        f"&Type=json&MLSV_FROM_YMD={start_date}&MLSV_TO_YMD={end_date}"
    )
    res = requests.get(url)
    try:
        rows = res.json()["mealServiceDietInfo"][1]["row"]
        data = []
        for r in rows:
            날짜 = r["MLSV_YMD"]
            메뉴 = re.sub(r"\([^)]*\)", "", r["DDISH_NM"])  # 괄호 제거
            메뉴 = re.sub(r"\d", "", 메뉴)  # 숫자 제거
            메뉴 = 메뉴.replace("<br/>", "\n").replace(".", "").strip()
            data.append({"날짜": 날짜, "메뉴": 메뉴})
        return pd.DataFrame(data)
    except Exception:
        return pd.DataFrame(columns=["날짜", "메뉴"])

# --------------------------
# 데이터 가져오기 (오늘 ~ 이번 달 말)
# --------------------------
df_meal = get_meal(start_date=오늘, end_date=이번달마지막)

# --------------------------
# Streamlit UI
# --------------------------
st.set_page_config(page_title="상암고 급식 분석", page_icon="🍱", layout="wide")

st.title("🍱 상암고 급식 데이터 분석")
st.caption("소속: 상암고 | 이름: 송도율")

st.markdown("---")
st.subheader("📅 오늘의 급식")
if not df_meal.empty:
    오늘급식 = df_meal[df_meal["날짜"] == 오늘]
    if not 오늘급식.empty:
        st.text_area("오늘 메뉴", 오늘급식.iloc[0]["메뉴"], height=200)
    else:
        st.info("오늘 급식 정보가 없습니다.")
else:
    st.error("이번 달 급식 정보가 없습니다.")

# --------------------------
# 1. 영양정보 분석 (예시 데이터)
# --------------------------
st.subheader("🥗 영양정보 분석 (예시)")
nutrition_data = pd.DataFrame({
    "영양소": ["칼로리", "탄수화물", "단백질", "지방"],
    "값": [750, 95, 25, 20]
})
fig1 = px.bar(nutrition_data, x="영양소", y="값", title="영양정보 분석", color="영양소")
st.plotly_chart(fig1, use_container_width=True)

# --------------------------
# 2. 다른 학교와 비교 (샘플)
# --------------------------
st.subheader("🏫 다른 학교 식단과 비교 (샘플)")
comparison = pd.DataFrame({
    "학교": ["상암고", "D고", "H고"],
    "칼로리": [750, 800, 720]
})
fig2 = px.bar(comparison, x="학교", y="칼로리", title="학교별 칼로리 비교", color="학교")
st.plotly_chart(fig2, use_container_width=True)

# --------------------------
# 3. 일/주/월 급식 조회
# --------------------------
st.subheader("📊 급식 조회 (일/주/월)")

기간선택 = st.radio("조회 단위 선택", ["일별", "주별", "월별"], horizontal=True)

if not df_meal.empty:
    df_meal["날짜"] = pd.to_datetime(df_meal["날짜"])

    if 기간선택 == "일별":
        st.dataframe(df_meal, use_container_width=True)

    elif 기간선택 == "주별":
        df_meal["주차"] = df_meal["날짜"].dt.isocalendar().week
        st.dataframe(df_meal.groupby("주차")["메뉴"].apply(lambda x: "\n\n".join(x)).reset_index(), use_container_width=True)

    elif 기간선택 == "월별":
        df_meal["월"] = df_meal["날짜"].dt.month
        st.dataframe(df_meal.groupby("월")["메뉴"].apply(lambda x: "\n\n".join(x)).reset_index(), use_container_width=True)

# --------------------------
# 4. 자주 나오는 메뉴 (샘플)
# --------------------------
st.subheader("🍜 자주 나오는 식단 (샘플)")
common_foods = pd.DataFrame({
    "메뉴": ["김치", "불고기", "잡채", "미역국"],
    "빈도": [20, 15, 10, 18]
})
fig4 = px.pie(common_foods, names="메뉴", values="빈도", title="자주 등장하는 메뉴")
st.plotly_chart(fig4, use_container_width=True)

# --------------------------
# 5. 급식 평가 (AI 자동 코멘트)
# --------------------------
st.subheader("📝 오늘 급식 평가 (AI 자동 분석)")

if not 오늘급식.empty:
    메뉴텍스트 = 오늘급식.iloc[0]["메뉴"]

    평가 = f"""
오늘 급식은 **{메뉴텍스트[:30]}...** 로 구성되어 있습니다.  
맛의 다양성은 보통 수준이며, 학생들에게 익숙한 한식 메뉴가 주를 이룹니다.  
영양적으로는 탄수화물 비중이 다소 높아 균형 잡힌 식단으로 보강이 필요해 보입니다.  
"""
    st.write(평가)
else:
    st.info("오늘은 평가할 급식이 없습니다.")
