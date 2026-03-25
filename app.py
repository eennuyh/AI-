import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="일정 관리", layout="wide")

# ======================
# 데이터 초기화
# ======================
if "data" not in st.session_state:
    st.session_state.data = pd.DataFrame(columns=["업무명", "마감일", "중요도", "완료"])

df = st.session_state.data

# ======================
# 입력 영역
# ======================
# 헤더 섹션
st.title("📅 AI 일정 관리 시스템")

with st.container():
    col1, col2, col3, col4 = st.columns([4, 2, 2, 1])

    with col1:
        task = st.text_input("업무 입력", placeholder="어떤 일을 해야 하나요?", label_visibility="collapsed")
    with col2:
        due_date = st.date_input("마감일", label_visibility="collapsed")
    with col3:
        priority = st.selectbox("우선순위", ["상", "중", "하"], label_visibility="collapsed")
    with col4:
        add_btn = st.button("추가", use_container_width=True)

    if add_btn and task:
        new_row = pd.DataFrame({
            "업무명": [task],
            "마감일": [pd.to_datetime(due_date)],
            "중요도": [priority],
            "완료": [False]
        })
        st.session_state.data = pd.concat([st.session_state.data, new_row], ignore_index=True)
        st.rerun() # 추가 후 즉시 반영을 위해 리런

# ======================
# 데이터 가공 및 통계
# ======================
today = pd.to_datetime(datetime.now().date())

# 통계 계산을 위한 임시 데이터프레임
temp_df = st.session_state.data.copy()
if not temp_df.empty:
    temp_df["마감일"] = pd.to_datetime(temp_df["마감일"]).dt.normalize()
    temp_df["남은일"] = (temp_df["마감일"] - today).dt.days
    
    total = len(temp_df)
    today_count = len(temp_df[(temp_df["남은일"] == 0) & (temp_df["완료"] == False)])
    soon_count = len(temp_df[(temp_df["남은일"] > 0) & (temp_df["남은일"] <= 3) & (temp_df["완료"] == False)])
    done_count = len(temp_df[temp_df["완료"] == True])
else:
    total = today_count = soon_count = done_count = 0

# ======================
# 대시보드 (오타 방지를 위해 명확하게 작성)
# ======================
st.write("---")
c1, c2, c3, c4 = st.columns(4)
c1.metric(label="전체 일정", value=total)
c2.metric(label="오늘 마감", value=today_count, delta_color="inverse")
c3.metric(label="마감 임박", value=soon_count)
c4.metric(label="완료됨", value=done_count) # '꼭' 대신 '완료됨'으로 명시

# 알림창
if today_count > 0:
    st.error(f"🔥 오늘 마감될 업무가 {today_count}건 있습니다!")
elif soon_count > 0:
    st.warning(f"⚠️ 3일 내 마감 예정 업무가 {soon_count}건 있습니다.")

# ======================
# 일정 리스트 표시
# ======================
st.subheader("📋 현재 할 일 목록")

if not st.session_state.data.empty:
    # 완료되지 않은 항목만 정렬해서 표시
    display_df = st.session_state.data.copy()
    display_df["마감일"] = pd.to_datetime(display_df["마감일"])
    display_df["남은일"] = (display_df["마감일"].dt.normalize() - today).dt.days
    
    # 미완료 항목 우선 순위 정렬
    display_df = display_df[display_df["완료"] == False].sort_values(by="마감일")

    for i, row in display_df.iterrows():
        col_task, col_date, col_prio, col_check = st.columns([5, 3, 2, 1])
        
        # 날짜 및 D-day 계산
        d_day = row["남은일"]
        d_text = "D-Day" if d_day == 0 else (f"D-{d_day}" if d_day > 0 else f"D+{abs(d_day)}")
        d_color = "red" if d_day <= 1 else "orange" if d_day <= 3 else "#333"

        # 중요도 색상
        p_color = {"상": "🔴", "중": "🟠", "하": "🟢"}.get(row["중요도"], "⚪")

        col_task.write(f"**{row['업무명']}**")
        col_date.markdown(f"<span style='color:{d_color}; font-weight:bold;'>{row['마감일'].strftime('%Y-%m-%d')} ({d_text})</span>", unsafe_allow_html=True)
        col_prio.write(f"{p_color} {row['중요도']}")
        
        if col_check.button("완료", key=f"btn_{i}"):
            st.session_state.data.at[i, "완료"] = True
            st.rerun()
else:
    st.info("등록된 일정이 없습니다. 위에서 새 업무를 추가해보세요!")