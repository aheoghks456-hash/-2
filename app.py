
import streamlit as st
import pandas as pd
from datetime import datetime
import os
import uuid # For generating unique IDs
import matplotlib.pyplot as plt # Import matplotlib for plotting

# User data for temporary login (username: password)
USERS = {
    "student1": "pass1",
    "student2": "pass2",
    "teacher": "adminpass"
}

# Initialize session state for login and user data if not already present
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
if 'username' not in st.session_state:
    st.session_state['username'] = None
if 'user_data' not in st.session_state:
    st.session_state['user_data'] = {}

# Initialize observations DataFrame if not already present in session state
if 'observations_df' not in st.session_state:
    st.session_state['observations_df'] = pd.DataFrame(columns=[
        'Tree Number', 'Location', 'Species', 'Height', 'Trunk Circumference',
        'Surface Condition', 'Observation Notes', 'Photo Path', 'Timestamp', 'Student Username'
    ])

# Initialize inquiry topics DataFrame if not already present in session state
if 'inquiry_topics_df' not in st.session_state:
    st.session_state['inquiry_topics_df'] = pd.DataFrame(columns=[
        'Topic ID', 'Topic Name', 'Student Username', 'Timestamp'
    ])

# Initialize experiment records DataFrame if not already present in session state
if 'experiment_records_df' not in st.session_state:
    st.session_state['experiment_records_df'] = pd.DataFrame(columns=[
        'Topic ID', 'Numerical Data', 'Experiment Photo Path', 'Experiment Notes', 'Student Username', 'Timestamp'
    ])

st.set_page_config(page_title="나무 관찰 시스템", page_icon="🌳", layout="wide")
st.title("🌳 나무 관찰 기록 및 탐구 활동 지원 시스템")
st.write("나무 관찰 시스템에 오신 것을 환영합니다!")

# Placeholder for login form and content based on login status
if not st.session_state['logged_in']:
    st.subheader("로그인")
    username_input = st.text_input("아이디")
    password_input = st.text_input("비밀번호", type="password")

    if st.button("로그인"):
        if username_input in USERS and USERS[username_input] == password_input:
            st.session_state['logged_in'] = True
            st.session_state['username'] = username_input
            st.success(f"환영합니다, {username_input}님!")
            st.experimental_rerun() # Rerun to show logged-in content
        else:
            st.error("잘못된 아이디 또는 비밀번호입니다.")
else:
    st.sidebar.write(f"로그인: {st.session_state['username']}")
    if st.sidebar.button("로그아웃"):
        st.session_state['logged_in'] = False
        st.session_state['username'] = None
        st.session_state['user_data'] = {} # Clear user data on logout
        st.experimental_rerun() # Rerun to show login form

    # Use tabs for different sections
    tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs(["관찰 기록", "관찰 기록 조회", "탐구 활동", "실험 분석", "데이터 시각화", "사진 갤러리", "보고서 및 학습 자료"])

    with tab1:
        st.write(f"{st.session_state['username']}님을 위한 콘텐츠입니다.")

        # Tree Observation Record Form
        st.subheader("🌲 나무 관찰 기록")
        with st.form("관찰 기록 폼", clear_on_submit=True):
            tree_number = st.text_input("나무 번호", help="도움말: 예) T-001")
            location = st.text_input("위치", help="도움말: 예) 학교 운동장, 공원 입구")
            species_options = ['참나무', '단풍나무', '소나무', '은행나무', '벚나무', '자작나무', '기타']
            species = st.selectbox("수종", species_options)
            height = st.number_input("높이 (m)", min_value=0.1, max_value=100.0, value=1.0, step=0.1)
            trunk_circumference = st.number_input("줄기 둘레 (cm)", min_value=1.0, max_value=1000.0, value=10.0, step=1.0)
            surface_condition_options = ['매끄러움', '거침', '갈라짐', '이끼 많음', '손상됨', '기타']
            surface_condition = st.selectbox("나무 표면 상태", surface_condition_options)

            uploaded_photo = st.file_uploader("사진 업로드", type=["png", "jpg", "jpeg"])
            photo_path = None
            if uploaded_photo is not None:
                os.makedirs('images', exist_ok=True)
                unique_filename = f"images/{st.session_state['username']}_{tree_number}_{datetime.now().strftime("%Y%m%d%H%M%S")}_{uploaded_photo.name}"
                with open(unique_filename, "wb") as f:
                    f.write(uploaded_photo.getbuffer())
                photo_path = unique_filename
                st.image(uploaded_photo, caption="업로드된 나무 사진", use_column_width=True)

            observation_notes = st.text_area("관찰 노트", help="도움말: 관찰 내용을 자세히 기록하세요.")

            submit_button = st.form_submit_button("관찰 기록 제출")

            if submit_button:
                new_observation = {
                    'Tree Number': tree_number,
                    'Location': location,
                    'Species': species,
                    'Height': height,
                    'Trunk Circumference': trunk_circumference,
                    'Surface Condition': surface_condition,
                    'Observation Notes': observation_notes,
                    'Photo Path': photo_path,
                    'Timestamp': datetime.now(),
                    'Student Username': st.session_state['username']
                }
                st.session_state['observations_df'] = pd.concat(
                    [st.session_state['observations_df'], pd.DataFrame([new_observation])],
                    ignore_index=True
                )
                st.success("관찰 기록이 성공적으로 제출되었습니다!")

    with tab2:
        st.subheader("📊 관찰 기록 조회")

        if not st.session_state['observations_df'].empty:
            df_display = st.session_state['observations_df'].copy()

            # Students only see their own records by default if not a teacher
            if st.session_state['username'] != 'teacher':
                df_display = df_display[
                    df_display['Student Username'] == st.session_state['username']
                ]

            # --- Filtering Options --- (moved from sidebar for better layout control within tab)
            st.markdown("### 기록 필터링")
            col_species, col_user = st.columns(2)
            with col_species:
                all_species = ['전체'] + list(df_display['Species'].unique())
                selected_species = st.selectbox("수종별 필터링", all_species)
            with col_user:
                all_users = ['전체'] + list(st.session_state['observations_df']['Student Username'].unique())
                selected_user = st.selectbox("학생별 필터링", all_users)

            if selected_species != '전체':
                df_display = df_display[df_display['Species'] == selected_species]
            if selected_user != '전체':
                # For students, only show their own records unless they are a teacher
                if st.session_state['username'] != 'teacher' and selected_user != st.session_state['username']:
                    st.warning("선생님이 아니면 본인 기록만 볼 수 있습니다.")
                    df_display = df_display[df_display['Student Username'] == st.session_state['username']]
                else:
                    df_display = df_display[df_display['Student Username'] == selected_user]
            # --- End Filtering Options ---

            st.dataframe(df_display)

            st.subheader("기록 수정/삭제 (향후 기능)")
            st.info("기록 수정 및 삭제 기능은 추후 구현될 예정입니다.")

        else:
            st.info("아직 관찰 기록이 없습니다. '관찰 기록' 탭에서 기록을 추가해주세요.")

    with tab3:
        st.subheader("🔬 탐구 활동")

        st.markdown("### 탐구 주제 설정")
        with st.form("탐구 주제 폼", clear_on_submit=True):
            inquiry_topic_name = st.text_input("탐구 주제 이름", help="도움말: 예) 특정 나무의 성장률 변화 관찰, 특정 지역 식생 다양성 조사")
            submit_topic_button = st.form_submit_button("탐구 주제 추가")

            if submit_topic_button:
                if inquiry_topic_name:
                    new_topic_id = str(uuid.uuid4()) # Generate unique Topic ID
                    new_topic = {
                        'Topic ID': new_topic_id,
                        'Topic Name': inquiry_topic_name,
                        'Student Username': st.session_state['username'],
                        'Timestamp': datetime.now()
                    }
                    st.session_state['inquiry_topics_df'] = pd.concat(
                        [st.session_state['inquiry_topics_df'], pd.DataFrame([new_topic])],
                        ignore_index=True
                    )
                    st.success(f"탐구 주제 '{inquiry_topic_name}'이(가) 추가되었습니다.")
                else:
                    st.error("탐구 주제 이름을 입력해주세요.")

        st.markdown("### 실험 데이터 기록")
        # Filter topics based on user (teacher sees all, students see their own)
        if st.session_state['username'] == 'teacher':
            available_topics_df = st.session_state['inquiry_topics_df']
        else:
            available_topics_df = st.session_state['inquiry_topics_df'][
                st.session_state['inquiry_topics_df']['Student Username'] == st.session_state['username']
            ]

        if not available_topics_df.empty:
            topic_options = available_topics_df.apply(lambda row: f"{row['Topic Name']} (ID: {row['Topic ID']})", axis=1).tolist()
            selected_topic_display = st.selectbox("탐구 주제 선택", topic_options)
            selected_topic_id = None
            if selected_topic_display:
                # Extract Topic ID from the display string
                selected_topic_id = selected_topic_display.split('(ID: ')[-1][:-1]

            with st.form("실험 기록 폼", clear_on_submit=True):
                numerical_data = st.number_input("수치 데이터 입력", value=0.0, step=0.1)
                experiment_photo = st.file_uploader("실험 사진 업로드", type=["png", "jpg", "jpeg"])
                experiment_notes = st.text_area("실험 메모", help="도움말: 실험 과정, 관찰 내용, 특이사항 등 자유롭게 기록하세요.")

                submit_experiment_button = st.form_submit_button("실험 데이터 기록")

                if submit_experiment_button:
                    if selected_topic_id:
                        experiment_photo_path = None
                        if experiment_photo is not None:
                            os.makedirs('experiment_images', exist_ok=True)
                            # Create unique filename for experiment photo
                            unique_exp_filename = f"experiment_images/{st.session_state['username']}_{selected_topic_id}_{datetime.now().strftime("%Y%m%d%H%M%S")}_{experiment_photo.name}"
                            with open(unique_exp_filename, "wb") as f:
                                f.write(experiment_photo.getbuffer())
                            experiment_photo_path = unique_exp_filename
                            st.image(experiment_photo, caption="업로드된 실험 사진", use_column_width=True)

                        new_experiment_record = {
                            'Topic ID': selected_topic_id,
                            'Numerical Data': numerical_data,
                            'Experiment Photo Path': experiment_photo_path,
                            'Experiment Notes': experiment_notes,
                            'Student Username': st.session_state['username'],
                            'Timestamp': datetime.now()
                        }
                        st.session_state['experiment_records_df'] = pd.concat(
                            [st.session_state['experiment_records_df'], pd.DataFrame([new_experiment_record])],
                            ignore_index=True
                        )
                        st.success("실험 데이터가 성공적으로 기록되었습니다!")
                    else:
                        st.error("실험 데이터를 기록할 탐구 주제를 선택해주세요.")
        else:
            st.info("아직 생성된 탐구 주제가 없습니다. 먼저 '탐구 주제 설정'에서 새로운 주제를 추가해주세요.")

        st.subheader("현재 탐구 주제 (디버그용)")
        st.dataframe(st.session_state['inquiry_topics_df'])
        st.subheader("현재 실험 기록 (디버그용)")
        st.dataframe(st.session_state['experiment_records_df'])

    with tab4:
        st.subheader("📈 실험 분석")

        if not st.session_state['inquiry_topics_df'].empty:
            # Filter topics based on user (teacher sees all, students see their own)
            if st.session_state['username'] == 'teacher':
                analysis_topics_df = st.session_state['inquiry_topics_df']
            else:
                analysis_topics_df = st.session_state['inquiry_topics_df'][
                    st.session_state['inquiry_topics_df']['Student Username'] == st.session_state['username']
                ]

            if not analysis_topics_df.empty:
                topic_options_analysis = ['탐구 주제 선택'] + analysis_topics_df.apply(lambda row: f"{row['Topic Name']} (ID: {row['Topic ID']})", axis=1).tolist()
                selected_topic_display_analysis = st.selectbox("분석할 탐구 주제 선택", topic_options_analysis, key="analysis_topic_selector")

                if selected_topic_display_analysis != '탐구 주제 선택':
                    selected_topic_id_analysis = selected_topic_display_analysis.split('(ID: ')[-1][:-1]

                    st.markdown(f"### 분석 대상: {selected_topic_display_analysis}")

                    # Filter experiment records for the selected topic
                    filtered_experiments_df = st.session_state['experiment_records_df'][
                        st.session_state['experiment_records_df']['Topic ID'] == selected_topic_id_analysis
                    ].copy()

                    if not filtered_experiments_df.empty:
                        st.markdown("#### 실험 기록")
                        st.dataframe(filtered_experiments_df)

                        st.markdown("#### 시간 경과에 따른 수치 데이터")
                        # Ensure 'Timestamp' is datetime for plotting
                        filtered_experiments_df['Timestamp'] = pd.to_datetime(filtered_experiments_df['Timestamp'])
                        # Sort by timestamp for proper line chart display
                        filtered_experiments_df = filtered_experiments_df.sort_values(by='Timestamp')

                        # Create a simple line chart for numerical data over time
                        st.line_chart(filtered_experiments_df.set_index('Timestamp')['Numerical Data'])

                        st.markdown("#### 실험 사진 및 메모")
                        for index, row in filtered_experiments_df.iterrows():
                            st.write(f"**기록 {index+1} ({row['Timestamp'].strftime('%Y-%m-%d %H:%M:%S')})**")
                            if row['Experiment Photo Path'] and os.path.exists(row['Experiment Photo Path']):
                                try:
                                    st.image(row['Experiment Photo Path'], caption=f"{row['Topic ID']}의 사진", use_column_width=True)
                                except Exception as e:
                                    st.warning(f"{row['Experiment Photo Path']}에서 이미지를 로드할 수 없습니다: {e}")
                            else:
                                st.info("사진이 업로드되지 않았거나 이미지 파일을 찾을 수 없습니다.")
                            st.text_area(f"기록 {index+1}에 대한 메모", value=row['Experiment Notes'], height=100, disabled=True)
                            st.markdown("--- ")

                    else:
                        st.info("이 탐구 주제에 대한 실험 기록이 없습니다.")
                else:
                    st.info("실험을 분석할 탐구 주제를 선택해주세요.")
            else:
                st.info("아직 생성된 탐구 주제가 없습니다. '탐구 활동'에서 추가해주세요.")
        else:
            st.info("분석할 탐구 주제가 없습니다. '탐구 활동' 탭에서 생성해주세요.")

    with tab5:
        st.subheader("📊 데이터 시각화")

        if not st.session_state['observations_df'].empty:
            st.markdown("### 나무 관찰 데이터 시각화")

            # Filter observations for the current user if not a teacher
            df_viz = st.session_state['observations_df'].copy()
            if st.session_state['username'] != 'teacher':
                df_viz = df_viz[
                    df_viz['Student Username'] == st.session_state['username']
                ]

            if not df_viz.empty:
                st.markdown("#### 수종별 평균 높이 (막대 그래프)")
                avg_height_by_species = df_viz.groupby('Species')['Height'].mean().reset_index()
                fig1, ax1 = plt.subplots(figsize=(10, 6))
                ax1.bar(avg_height_by_species['Species'], avg_height_by_species['Height'], color='skyblue')
                ax1.set_title('수종별 평균 나무 높이')
                ax1.set_xlabel('수종')
                ax1.set_ylabel('평균 높이 (m)')
                ax1.tick_params(axis='x', rotation=45)
                st.pyplot(fig1)
                plt.close(fig1) # Close figure to prevent warning

                st.markdown("#### 줄기 둘레 대 높이 (산점도)")
                fig2, ax2 = plt.subplots(figsize=(10, 6))
                ax2.scatter(df_viz['Trunk Circumference'], df_viz['Height'], alpha=0.7)
                ax2.set_title('줄기 둘레 대 높이')
                ax2.set_xlabel('줄기 둘레 (cm)')
                ax2.set_ylabel('높이 (m)')
                st.pyplot(fig2)
                plt.close(fig2) # Close figure to prevent warning

            else:
                st.info("귀하의 계정으로 시각화할 관찰 데이터가 없습니다. 관찰 기록을 추가해주세요.")

        else:
            st.info("시각화할 관찰 데이터가 없습니다. '관찰 기록' 탭에서 기록을 추가해주세요.")

    with tab6:
        st.subheader("📸 사진 갤러리")

        all_photos = []

        # Process observation photos
        if not st.session_state['observations_df'].empty:
            obs_df_filtered = st.session_state['observations_df'].copy()
            if st.session_state['username'] != 'teacher':
                obs_df_filtered = obs_df_filtered[
                    obs_df_filtered['Student Username'] == st.session_state['username']
                ]
            for index, row in obs_df_filtered.iterrows():
                if row['Photo Path']:
                    all_photos.append({
                        'type': 'observation',
                        'path': row['Photo Path'],
                        'caption': f"나무: {row['Tree Number']} ({row['Species']}) - {row['Student Username']}",
                        'notes': row['Observation Notes'],
                        'filter_key': row['Tree Number'] # Use tree number for filtering
                    })

        # Process experiment photos
        if not st.session_state['experiment_records_df'].empty and not st.session_state['inquiry_topics_df'].empty:
            exp_df_filtered = st.session_state['experiment_records_df'].copy()
            if st.session_state['username'] != 'teacher':
                exp_df_filtered = exp_df_filtered[
                    exp_df_filtered['Student Username'] == st.session_state['username']
                ]

            # Merge with inquiry topics to get topic names
            exp_df_filtered = pd.merge(
                exp_df_filtered,
                st.session_state['inquiry_topics_df'],
                on='Topic ID',
                how='left',
                suffixes=('', '_topic')
            )

            for index, row in exp_df_filtered.iterrows():
                if row['Experiment Photo Path']:
                    all_photos.append({
                        'type': 'experiment',
                        'path': row['Experiment Photo Path'],
                        'caption': f"실험: {row['Topic Name']} - {row['Student Username']}",
                        'notes': row['Experiment Notes'],
                        'filter_key': row['Topic Name'] # Use topic name for filtering
                    })

        if all_photos:
            st.markdown("### 사진 필터링")
            # Get unique filter keys for dropdowns
            tree_numbers = sorted(list(set([p['filter_key'] for p in all_photos if p['type'] == 'observation']))) or ['나무 번호 없음']
            inquiry_topics = sorted(list(set([p['filter_key'] for p in all_photos if p['type'] == 'experiment']))) or ['탐구 주제 없음']

            filter_option = st.selectbox(
                "필터링 기준",
                ['전체 보기', '나무 번호별', '탐구 주제별']
            )

            filtered_photos = all_photos

            if filter_option == '나무 번호별':
                selected_tree = st.selectbox("나무 번호 선택", ['전체'] + tree_numbers)
                if selected_tree != '전체':
                    filtered_photos = [p for p in filtered_photos if p['type'] == 'observation' and p['filter_key'] == selected_tree]
                else:
                    filtered_photos = [p for p in filtered_photos if p['type'] == 'observation'] # Show all observation photos
            elif filter_option == '탐구 주제별':
                selected_topic = st.selectbox("탐구 주제 선택", ['전체'] + inquiry_topics)
                if selected_topic != '전체':
                    filtered_photos = [p for p in filtered_photos if p['type'] == 'experiment' and p['filter_key'] == selected_topic]
                else:
                    filtered_photos = [p for p in filtered_photos if p['type'] == 'experiment'] # Show all experiment photos

            if filtered_photos:
                st.markdown("### 사진 표시")
                for photo in filtered_photos:
                    if photo['path'] and os.path.exists(photo['path']):
                        st.image(photo['path'], caption=photo['caption'], use_column_width=True)
                        st.write(f"_메모_: {photo['notes']}")
                        st.markdown("--- ")
                    else:
                        st.warning(f"{photo['caption']}에 대한 이미지 파일을 찾을 수 없습니다.")
            else:
                st.info("현재 필터 선택과 일치하는 사진이 없습니다.")
        else:
            st.info("아직 업로드된 사진이 없습니다. 관찰 또는 실험 기록 시 사진을 추가해주세요.")

    with tab7:
        st.subheader("📄 보고서 및 학습 자료")

        st.markdown("### 자동 보고서 생성")

        report_obs_df = st.session_state['observations_df'].copy()
        report_exp_df = st.session_state['experiment_records_df'].copy()

        # Filter data based on user role
        if st.session_state['username'] != 'teacher':
            report_obs_df = report_obs_df[
                report_obs_df['Student Username'] == st.session_state['username']
            ]
            report_exp_df = report_exp_df[
                report_exp_df['Student Username'] == st.session_state['username']
            ]

        if not report_obs_df.empty:
            st.markdown("#### 🌲 나무 관찰 보고서 요약")

            # Most observed species
            most_common_species = report_obs_df['Species'].mode().iloc[0] if not report_obs_df['Species'].empty else 'N/A'
            st.write(f"* 가장 많이 관찰된 나무 종은 **{most_common_species}** 입니다.")

            # Average height and trunk circumference
            avg_height = report_obs_df['Height'].mean()
            avg_trunk_circumference = report_obs_df['Trunk Circumference'].mean()
            st.write(f"* 관찰된 나무들의 평균 높이는 **{avg_height:.2f} m** 이고, 평균 줄기 둘레는 **{avg_trunk_circumference:.2f} cm** 입니다.")

            st.markdown("--- ")
        else:
            st.info("아직 관찰 기록이 없습니다. '관찰 기록' 탭에서 기록을 추가해주세요.")

        if not report_exp_df.empty and not st.session_state['inquiry_topics_df'].empty:
            st.markdown("#### 🔬 실험 결과 보고서 요약")

            # Merge with inquiry topics to get topic names
            report_exp_df_merged = pd.merge(
                report_exp_df,
                st.session_state['inquiry_topics_df'],
                on='Topic ID',
                how='left',
                suffixes=('', '_topic')
            )

            unique_topics = report_exp_df_merged['Topic Name'].unique()
            for topic_name in unique_topics:
                st.write(f"**탐구 주제: {topic_name}**")
                topic_experiments = report_exp_df_merged[
                    report_exp_df_merged['Topic Name'] == topic_name
                ].sort_values(by='Timestamp')

                if not topic_experiments.empty and 'Numerical Data' in topic_experiments.columns:
                    first_value = topic_experiments['Numerical Data'].iloc[0]
                    last_value = topic_experiments['Numerical Data'].iloc[-1]

                    if len(topic_experiments) > 1:
                        if last_value > first_value:
                            trend = "증가"
                        elif last_value < first_value:
                            trend = "감소"
                        else:
                            trend = "변화 없음"
                        st.write(f"* 이 주제에 대한 실험 데이터는 **{first_value:.2f}** 에서 시작하여 **{last_value:.2f}** 로 **{trend}**하는 추세를 보입니다.")
                    else:
                        st.write(f"* 이 주제에 대한 실험 데이터는 **{first_value:.2f}** 입니다. 추가적인 데이터가 필요합니다.")
                else:
                    st.write("* 이 주제에 대한 수치 데이터가 없습니다.")
                st.markdown("--- ")
        else:
            st.info("아직 실험 기록이 없습니다. '탐구 활동' 탭에서 기록을 추가해주세요.")

        st.markdown("### 연계 학습 자료")

        st.markdown("#### 🏙️ 도시 열섬 (Urban Heat Island)")
        st.write("도시 열섬 현상은 도시 지역이 주변 시골 지역보다 더 따뜻하게 나타나는 현상을 말합니다. 이는 아스팔트, 콘크리트와 같은 인공 구조물이 태양 에너지를 흡수하고 저장하며, 식물 부족, 차량 통행 및 건물에서 발생하는 열 등으로 인해 발생합니다. 도시 열섬은 에너지 소비 증가, 대기 오염 악화, 주민 건강 문제 등을 야기할 수 있습니다.")
        st.markdown("[더 알아보기](https://ko.wikipedia.org/wiki/%EB%8F%84%EC%8B%9C_%EC%97%B4%EC%84%AC%ED%98%84%EC%83%81)")
        st.markdown("--- ")

        st.markdown("#### 🌬️ 탄소 저장 (Carbon Storage)")
        st.write("탄소 저장은 대기 중의 이산화탄소를 포집하여 장기적으로 저장하는 과정을 의미합니다. 나무와 숲은 광합성을 통해 이산화탄소를 흡수하고 자신의 몸을 구성하는 유기물 형태로 탄소를 저장하는 중요한 역할을 합니다. 이는 기후 변화 완화에 기여하며, 숲이 많을수록 더 많은 탄소를 저장할 수 있습니다.")
        st.markdown("[더 알아보기](https://ko.wikipedia.org/wiki/%ED%83%84%EC%86%8C_%EA%B2%A9%EB%A6%AC)")
        st.markdown("--- ")

        st.markdown("#### 🦋 생물다양성 (Biodiversity)")
        st.write("생물다양성은 지구상의 모든 생명체와 그들이 살아가는 생태계의 다양성을 의미합니다. 이는 유전자, 종, 생태계 수준에서의 다양성을 포함하며, 지구의 건강과 인류의 삶에 필수적인 요소입니다. 나무와 숲은 수많은 생물종의 서식처를 제공하며 생물다양성 보전에 핵심적인 역할을 합니다.")
        st.markdown("[더 알아보기](https://ko.wikipedia.org/wiki/%EC%83%9D%EB%AC%BC_%EB%8B%A4%EC%96%91%EC%84%B1)")
        st.markdown("--- ")

