"""
페이지 함수들 - 각 화면 구현
app.py에서 임포트하여 사용
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
import time

from data_processor import process_excel_data, validate_data, get_sample_excel
from analysis_engine import run_basic_analysis, run_advanced_analysis, get_default_settings
from ai_engine import run_ai_diagnosis, AI_PROVIDERS
from report_generator import generate_free_report, generate_pro_report
from ui_components import render_metric_cards, render_upgrade_banner, render_locked_feature

# ─────────────────────────────────────
# 공통 Plotly 테마
# ─────────────────────────────────────
PLOTLY_THEME = dict(
    plot_bgcolor='rgba(15,23,42,0.0)',
    paper_bgcolor='rgba(15,23,42,0.0)',
    font=dict(color='#94a3b8', family='Noto Sans KR, sans-serif'),
    xaxis=dict(gridcolor='rgba(255,255,255,0.05)', linecolor='rgba(255,255,255,0.1)'),
    yaxis=dict(gridcolor='rgba(255,255,255,0.05)', linecolor='rgba(255,255,255,0.1)'),
)
COLOR_SEQ = ['#a78bfa', '#60a5fa', '#34d399', '#fbbf24', '#f87171', '#fb923c', '#e879f9']


# ═══════════════════════════════════════════════════
# 1. 대시보드
# ═══════════════════════════════════════════════════
def show_dashboard(user_tier: str):
    st.markdown("## 🏠 대시보드")

    df = st.session_state.get('uploaded_data')
    analysis = st.session_state.get('analysis_result')

    if df is None:
        st.info("👆 먼저 **데이터 업로드** 메뉴에서 엑셀 파일을 업로드하세요.")
        st.markdown("---")
        _show_quick_start()
        return

    summary = analysis.get('summary', {}) if analysis else {}

    # 핵심 지표
    render_metric_cards([
        {'icon': '👥', 'label': '총 직원 수', 'value': f"{summary.get('total_employees', len(df))}명"},
        {'icon': '📊', 'label': '평균 점수', 'value': f"{summary.get('avg_score', 0):.1f}점"},
        {'icon': '😊', 'label': '평균 만족도', 'value': f"{summary.get('avg_satisfaction', '-')}점"},
        {'icon': '🏢', 'label': '부서 수', 'value': f"{summary.get('dept_count', 0)}개"},
    ])

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        # 등급 분포 도넛 차트
        if analysis and 'grade_distribution' in analysis:
            grade_dist = analysis['grade_distribution']
            if grade_dist:
                fig = go.Figure(go.Pie(
                    labels=list(grade_dist.keys()),
                    values=list(grade_dist.values()),
                    hole=0.55,
                    marker_colors=['#c084fc', '#34d399', '#60a5fa', '#fbbf24', '#f87171'],
                ))
                fig.update_layout(
                    title=dict(text='인센티브 등급 분포', font=dict(color='#e2e8f0', size=14)),
                    height=300,
                    showlegend=True,
                    legend=dict(font=dict(color='#94a3b8')),
                    **{k: v for k, v in PLOTLY_THEME.items() if k in ['plot_bgcolor', 'paper_bgcolor', 'font']}
                )
                fig.update_traces(textfont_color='white')
                st.plotly_chart(fig, use_container_width=True)

    with col2:
        # 부서별 평균 점수 바 차트
        if analysis and 'department_stats' in analysis and analysis['department_stats']:
            dept_data = analysis['department_stats']
            dept_df = pd.DataFrame(dept_data)
            score_col = [c for c in dept_df.columns if 'score' in c and 'mean' in c]
            if score_col and 'department' in dept_df.columns:
                dept_df = dept_df.sort_values(score_col[0], ascending=True).head(8)
                fig = go.Figure(go.Bar(
                    x=dept_df[score_col[0]],
                    y=dept_df['department'],
                    orientation='h',
                    marker=dict(
                        color=dept_df[score_col[0]],
                        colorscale=[[0, '#f87171'], [0.5, '#fbbf24'], [1, '#34d399']],
                    ),
                    text=dept_df[score_col[0]].apply(lambda x: f'{x:.1f}점'),
                    textposition='outside',
                    textfont=dict(color='#cbd5e1', size=11),
                ))
                fig.update_layout(
                    title=dict(text='부서별 평균 인센티브 점수', font=dict(color='#e2e8f0', size=14)),
                    height=300,
                    **PLOTLY_THEME
                )
                st.plotly_chart(fig, use_container_width=True)

    # 성과 분포 히스토그램
    if 'total_incentive_score' in df.columns:
        fig = px.histogram(
            df, x='total_incentive_score',
            nbins=15,
            color_discrete_sequence=['#a78bfa'],
            title='인센티브 점수 분포',
        )
        fig.update_layout(height=250, **PLOTLY_THEME,
                          xaxis_title='인센티브 점수', yaxis_title='인원 수')
        fig.update_traces(marker_line_color='rgba(255,255,255,0.1)', marker_line_width=1)
        st.plotly_chart(fig, use_container_width=True)

    # PRO 티저
    if user_tier == 'free':
        st.markdown("---")
        render_upgrade_banner()


def _show_quick_start():
    st.markdown("""
    <div style="background:rgba(30,41,59,0.8);border-radius:14px;padding:32px;text-align:center">
        <div style="font-size:2.5rem;margin-bottom:16px">🚀</div>
        <div style="font-size:1.2rem;font-weight:700;color:#e2e8f0;margin-bottom:8px">
            빠른 시작 가이드
        </div>
        <div style="color:#64748b;font-size:0.88rem;line-height:1.8">
            1️⃣ <b style="color:#a78bfa">데이터 업로드</b> → 엑셀 파일 업로드<br>
            2️⃣ <b style="color:#60a5fa">기본 분석</b> → 성과 지표 자동 계산<br>
            3️⃣ <b style="color:#34d399">AI 정밀 진단</b> → GPT/Gemini/Claude 복합 분석 (PRO)<br>
            4️⃣ <b style="color:#fbbf24">전문 보고서</b> → 경영진 보고용 리포트 출력 (PRO)
        </div>
    </div>
    """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════
# 2. 데이터 업로드
# ═══════════════════════════════════════════════════
def show_data_upload(user_tier: str):
    st.markdown("## 📂 데이터 업로드")
    st.markdown("직원 성과 데이터가 담긴 엑셀 파일(.xlsx, .xls)을 업로드하세요.")

    # 샘플 다운로드
    col1, col2 = st.columns([3, 1])
    with col2:
        sample_data = get_sample_excel()
        st.download_button(
            "📥 샘플 엑셀 다운로드",
            data=sample_data,
            file_name="병원_인센티브_샘플.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )

    uploaded = st.file_uploader(
        "엑셀 파일을 드래그하거나 클릭하여 업로드",
        type=['xlsx', 'xls'],
        help="직원명, 부서, 직급, 매출, 만족도 등의 컬럼을 포함한 엑셀 파일"
    )

    if uploaded:
        with st.spinner("📊 데이터를 처리 중입니다..."):
            result = process_excel_data(uploaded)

        if result.get('error'):
            st.error(f"❌ 파일 처리 오류: {result['error']}")
            return

        df = result.get('main_df')
        if df is None or len(df) == 0:
            st.error("데이터를 읽을 수 없습니다. 파일 형식을 확인해주세요.")
            return

        # 유효성 검사
        validation = validate_data(df)

        if validation.get('warnings'):
            for w in validation['warnings']:
                st.warning(f"⚠️ {w}")

        # 시트 정보
        st.success(f"✅ 파일 업로드 성공! "
                   f"**{result.get('main_sheet', '')}** 시트 기준 "
                   f"**{len(df)}행 × {len(df.columns)}열** 로드됨")

        # 컬럼 매핑 결과
        with st.expander("🔗 컬럼 매핑 결과 확인"):
            sheets_info = result.get('sheets', {})
            main_sheet = result.get('main_sheet', '')
            if main_sheet in sheets_info:
                mapping = sheets_info[main_sheet].get('mapping', {})
                unmapped = sheets_info[main_sheet].get('unmapped', [])
                col_a, col_b = st.columns(2)
                with col_a:
                    st.markdown("**✅ 인식된 컬럼**")
                    for orig, std in mapping.items():
                        st.markdown(f"- `{orig}` → `{std}`")
                with col_b:
                    if unmapped:
                        st.markdown("**⚠️ 미인식 컬럼 (원본 그대로 유지)**")
                        for u in unmapped:
                            st.markdown(f"- `{u}`")

        # 데이터 미리보기
        st.markdown("### 📋 데이터 미리보기")
        st.dataframe(
            df.head(10).style.background_gradient(
                subset=[c for c in ['total_incentive_score', 'revenue'] if c in df.columns],
                cmap='RdYlGn'
            ),
            use_container_width=True,
            height=300
        )

        # 세션에 저장
        st.session_state.uploaded_data = df
        st.session_state.data_result = result

        # 자동 분석 실행
        with st.spinner("🔍 기본 분석을 실행합니다..."):
            settings = st.session_state.get('incentive_settings', get_default_settings())
            if user_tier == 'pro':
                analysis = run_advanced_analysis(df, settings)
            else:
                analysis = run_basic_analysis(df, settings)
            st.session_state.analysis_result = analysis

        st.success("✅ 분석 완료! 왼쪽 메뉴에서 분석 결과를 확인하세요.")

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("총 직원 수", f"{len(df)}명")
        with col2:
            st.metric("분석 컬럼 수", f"{len(df.columns)}개")
        with col3:
            if 'total_incentive_score' in df.columns:
                st.metric("평균 점수", f"{df['total_incentive_score'].mean():.1f}점")


# ═══════════════════════════════════════════════════
# 3. 기본 분석
# ═══════════════════════════════════════════════════
def show_basic_analysis(user_tier: str):
    st.markdown("## 📊 기본 분석")

    df = st.session_state.get('uploaded_data')
    analysis = st.session_state.get('analysis_result')

    if df is None:
        st.info("먼저 데이터를 업로드해주세요.")
        return

    if analysis is None:
        with st.spinner("분석 중..."):
            analysis = run_basic_analysis(df)
            st.session_state.analysis_result = analysis

    summary = analysis.get('summary', {})
    tabs = st.tabs(["📈 성과 현황", "🏢 부서 분석", "👤 개인 순위", "💰 인센티브 계산"])

    # ── 탭 1: 성과 현황 ──
    with tabs[0]:
        render_metric_cards([
            {'icon': '📊', 'label': '평균 점수', 'value': f"{summary.get('avg_score', 0):.1f}점",
             'delta': f"±{summary.get('score_std', 0):.1f}"},
            {'icon': '😊', 'label': '평균 만족도', 'value': f"{summary.get('avg_satisfaction', '-')}"},
            {'icon': '💰', 'label': '평균 매출', 'value':
                f"{summary.get('avg_revenue', 0)/10000:.0f}만원" if summary.get('avg_revenue') else '-'},
            {'icon': '📅', 'label': '평균 출근일', 'value': f"{summary.get('avg_attendance', '-')}일"},
        ])
        st.markdown("<br>", unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            # 등급 분포
            grade_dist = analysis.get('grade_distribution', {})
            if grade_dist:
                fig = go.Figure(go.Bar(
                    x=list(grade_dist.keys()),
                    y=list(grade_dist.values()),
                    marker_color=COLOR_SEQ[:len(grade_dist)],
                    text=list(grade_dist.values()),
                    textposition='outside',
                    textfont=dict(color='white'),
                ))
                fig.update_layout(title='등급별 직원 분포', height=280, **PLOTLY_THEME)
                st.plotly_chart(fig, use_container_width=True)

        with col2:
            # 점수 박스플롯
            if 'total_incentive_score' in df.columns and 'department' in df.columns:
                fig = px.box(df, x='department', y='total_incentive_score',
                             color='department', color_discrete_sequence=COLOR_SEQ,
                             title='부서별 점수 분포')
                fig.update_layout(height=280, showlegend=False, **PLOTLY_THEME)
                st.plotly_chart(fig, use_container_width=True)

        # 산점도 (매출 vs 만족도)
        if 'revenue' in df.columns and 'patient_satisfaction' in df.columns:
            fig = px.scatter(
                df, x='revenue', y='patient_satisfaction',
                color='department' if 'department' in df.columns else None,
                size='total_incentive_score' if 'total_incentive_score' in df.columns else None,
                hover_name='name' if 'name' in df.columns else None,
                title='매출액 vs 환자만족도 (버블 크기: 인센티브 점수)',
                color_discrete_sequence=COLOR_SEQ,
                labels={'revenue': '매출액(원)', 'patient_satisfaction': '환자만족도'}
            )
            fig.update_layout(height=350, **PLOTLY_THEME)
            st.plotly_chart(fig, use_container_width=True)

    # ── 탭 2: 부서 분석 ──
    with tabs[1]:
        dept_stats = analysis.get('department_stats', [])
        if dept_stats:
            dept_df = pd.DataFrame(dept_stats)
            st.dataframe(dept_df, use_container_width=True)

            score_col = [c for c in dept_df.columns if 'score' in c and 'mean' in c]
            if score_col and 'department' in dept_df.columns:
                fig = px.bar(dept_df.sort_values(score_col[0], ascending=False),
                             x='department', y=score_col[0],
                             color=score_col[0],
                             color_continuous_scale=['#f87171', '#fbbf24', '#34d399'],
                             title='부서별 평균 인센티브 점수',
                             text=dept_df.sort_values(score_col[0], ascending=False)[score_col[0]].apply(
                                 lambda x: f'{x:.1f}'))
                fig.update_layout(height=350, **PLOTLY_THEME)
                fig.update_traces(textposition='outside', textfont_color='white')
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("부서 컬럼이 없거나 분석 데이터가 부족합니다.")

    # ── 탭 3: 개인 순위 ──
    with tabs[2]:
        top = analysis.get('top_performers', [])
        bottom = analysis.get('bottom_performers', [])

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("### ⭐ 성과 상위 5명")
            if top:
                for i, p in enumerate(top):
                    grade = p.get('incentive_grade', 'C')
                    score = p.get('total_incentive_score', 0)
                    colors = {'S': '#c084fc', 'A': '#34d399', 'B': '#60a5fa', 'C': '#fbbf24', 'D': '#f87171'}
                    c = colors.get(grade, '#94a3b8')
                    st.markdown(f"""
                    <div style="background:rgba(30,41,59,0.8);border-radius:10px;padding:12px 16px;
                         margin-bottom:8px;border-left:3px solid {c};">
                        <span style="color:#e2e8f0;font-weight:600">{i+1}. {p.get('name','-')}</span>
                        <span style="color:{c};float:right;font-weight:700">{grade} | {score:.1f}점</span>
                        <br><span style="color:#64748b;font-size:0.78rem">
                          {p.get('department','-')} · {p.get('position','-')}</span>
                    </div>""", unsafe_allow_html=True)

        with col2:
            st.markdown("### 📉 성과 하위 5명 (개선 필요)")
            if bottom:
                for i, p in enumerate(bottom):
                    grade = p.get('incentive_grade', 'D')
                    score = p.get('total_incentive_score', 0)
                    st.markdown(f"""
                    <div style="background:rgba(30,41,59,0.8);border-radius:10px;padding:12px 16px;
                         margin-bottom:8px;border-left:3px solid #f87171;">
                        <span style="color:#e2e8f0;font-weight:600">{p.get('name','-')}</span>
                        <span style="color:#f87171;float:right;font-weight:700">{grade} | {score:.1f}점</span>
                        <br><span style="color:#64748b;font-size:0.78rem">
                          {p.get('department','-')} · {p.get('position','-')}</span>
                    </div>""", unsafe_allow_html=True)

    # ── 탭 4: 인센티브 계산 ──
    with tabs[3]:
        incentive_calc = analysis.get('incentive_calc', {})
        by_emp = incentive_calc.get('by_employee', [])
        if by_emp:
            calc_df = pd.DataFrame(by_emp)
            total = incentive_calc.get('total_budget', 0)

            st.metric("💰 총 인센티브 예산", f"{total:,.0f}원", f"{total/10000:.0f}만원")
            st.markdown("<br>", unsafe_allow_html=True)

            grade_colors = {'S': '🟣', 'A': '🟢', 'B': '🔵', 'C': '🟡', 'D': '🔴'}
            calc_df['등급표시'] = calc_df['grade'].map(grade_colors)
            display_df = calc_df[['name', 'department', '등급표시', 'grade', 'score',
                                   'incentive_ratio', 'incentive_amount']].copy()
            display_df.columns = ['직원명', '부서', '', '등급', '점수', '지급률', '인센티브액(원)']
            display_df['지급률'] = display_df['지급률'].apply(lambda x: f"{x*100:.0f}%")
            display_df['인센티브액(원)'] = display_df['인센티브액(원)'].apply(lambda x: f"{x:,.0f}")
            st.dataframe(display_df, use_container_width=True, height=400)

            # 다운로드
            csv = calc_df.to_csv(index=False, encoding='utf-8-sig')
            st.download_button("📥 인센티브 계산 결과 CSV 다운로드", csv,
                               "인센티브계산결과.csv", "text/csv")
        else:
            st.info("인센티브 계산 결과가 없습니다. 점수 및 기본급 데이터를 확인해주세요.")


# ═══════════════════════════════════════════════════
# 4. AI 정밀 진단 (PRO)
# ═══════════════════════════════════════════════════
def show_ai_diagnosis(user_tier: str):
    st.markdown("## 🤖 AI 정밀 진단")

    if user_tier != 'pro':
        render_locked_feature("AI 정밀 진단 (PRO 전용)")
        render_upgrade_banner()
        return

    df = st.session_state.get('uploaded_data')
    if df is None:
        st.info("먼저 데이터를 업로드해주세요.")
        return

    analysis = st.session_state.get('analysis_result')
    if analysis is None:
        analysis = run_advanced_analysis(df)
        st.session_state.analysis_result = analysis

    # AI 설정 패널
    with st.expander("⚙️ AI 진단 설정", expanded=True):
        st.markdown("##### 사용할 AI 선택 (복수 선택 가능)")
        col1, col2, col3 = st.columns(3)
        with col1:
            use_gpt = st.checkbox("🟢 GPT-4o (전략 분석)", value=True)
        with col2:
            use_gemini = st.checkbox("🔵 Gemini 1.5 Pro (데이터 예측)", value=True)
        with col3:
            use_claude = st.checkbox("🟠 Claude 3.5 Sonnet (HR 심층)", value=True)

        st.markdown("##### API 키 입력 (미입력 시 데모 결과 제공)")
        col_a, col_b, col_c = st.columns(3)
        with col_a:
            openai_key = st.text_input("OpenAI API Key", type="password",
                                       placeholder="sk-...", key="openai_key")
        with col_b:
            gemini_key = st.text_input("Google Gemini API Key", type="password",
                                       placeholder="AIza...", key="gemini_key")
        with col_c:
            claude_key = st.text_input("Anthropic API Key", type="password",
                                       placeholder="sk-ant-...", key="claude_key")

        st.caption("💡 API 키를 입력하지 않으면 고품질 데모 분석 결과가 제공됩니다. "
                   "실제 운영 시 각 AI의 API 키를 입력하세요.")

    providers = []
    if use_gpt:
        providers.append('gpt4')
    if use_gemini:
        providers.append('gemini')
    if use_claude:
        providers.append('claude')

    if not providers:
        st.warning("최소 1개 이상의 AI를 선택해주세요.")
        return

    run_btn = st.button("🚀 AI 정밀 진단 실행", type="primary", use_container_width=True)

    if run_btn:
        api_keys = {
            'gpt4': openai_key.strip() if openai_key else '',
            'gemini': gemini_key.strip() if gemini_key else '',
            'claude': claude_key.strip() if claude_key else '',
        }
        settings = st.session_state.get('incentive_settings', get_default_settings())

        progress = st.progress(0, "AI 진단을 시작합니다...")
        status = st.empty()

        for i, provider in enumerate(providers):
            pname = AI_PROVIDERS[provider]['name']
            status.markdown(f"🔄 **{pname}** 분석 중...")
            progress.progress((i + 1) / len(providers) * 0.8)
            time.sleep(0.3)

        status.markdown("🔄 멀티 AI 결과 통합 중...")

        ai_result = run_ai_diagnosis(
            df, analysis, settings,
            providers=providers, api_keys=api_keys
        )
        st.session_state.ai_result = ai_result
        progress.progress(1.0)
        status.empty()
        st.success("✅ AI 정밀 진단 완료!")

    # 결과 표시
    ai_result = st.session_state.get('ai_result')
    if ai_result:
        _display_ai_results(ai_result)


def _display_ai_results(ai_result: dict):
    st.markdown("---")
    st.markdown("### 📋 AI 정밀 진단 결과")

    individual = ai_result.get('individual', {})
    provider_tab_labels = [
        f"{data.get('icon','')} {data.get('provider','')}"
        for data in individual.values()
    ]
    synthesis_tab = ["🔮 통합 종합 결론"]
    all_tabs = provider_tab_labels + synthesis_tab

    if not all_tabs:
        return

    tabs = st.tabs(all_tabs)

    for i, (provider_key, data) in enumerate(individual.items()):
        with tabs[i]:
            is_demo = data.get('is_demo', False) or data.get('result', {}).get('is_demo', False)
            if is_demo:
                st.caption("ℹ️ 데모 결과입니다 (API 키 미입력). 실제 API 키 입력 시 맞춤형 분석 제공.")

            result = data.get('result', {})
            analysis_text = result.get('main_analysis', '')
            if analysis_text:
                st.markdown(analysis_text)

            if result.get('tokens_used'):
                st.caption(f"토큰 사용: {result['tokens_used']:,} | 모델: {result.get('model','')}")

    # 통합 종합 탭
    with tabs[-1]:
        synthesis = ai_result.get('synthesis', {})
        if synthesis:
            exec_sum = synthesis.get('executive_summary', '')
            if exec_sum:
                st.markdown(exec_sum)

            consensus = synthesis.get('consensus_points', [])
            if consensus:
                st.markdown("### ✅ 3개 AI 공통 권고사항")
                for c in consensus:
                    st.markdown(f"- {c}")

            st.markdown("### 📋 즉시 실행 액션 아이템")
            action_items = synthesis.get('action_items', [])
            for item in action_items:
                p_color = '#ef4444' if item.get('priority', 5) <= 2 else '#fbbf24'
                st.markdown(f"""
                <div style="background:rgba(30,41,59,0.8);border-radius:10px;padding:14px 18px;
                     margin-bottom:10px;border-left:3px solid {p_color};">
                    <span style="color:#e2e8f0;font-weight:600">
                      #{item.get('priority','')} {item.get('action','')}</span><br>
                    <span style="color:#64748b;font-size:0.8rem">
                      ⏱ {item.get('timeline','')} &nbsp;|&nbsp; 담당: {item.get('owner','')}</span>
                </div>""", unsafe_allow_html=True)

            # 신뢰도 게이지
            confidence = synthesis.get('ai_confidence', {})
            if confidence:
                st.markdown("### 📊 AI 분석 신뢰도")
                cols = st.columns(len(confidence))
                conf_labels = {
                    'overall': '종합 신뢰도', 'strategy': '전략 분석',
                    'prediction': '예측 정확도', 'hr_insight': 'HR 인사이트'
                }
                for col, (key, val) in zip(cols, confidence.items()):
                    with col:
                        label = conf_labels.get(key, key)
                        color = '#34d399' if val >= 80 else '#fbbf24' if val >= 65 else '#f87171'
                        st.markdown(f"""
                        <div style="text-align:center;background:rgba(30,41,59,0.8);
                             border-radius:10px;padding:16px">
                            <div style="font-size:1.6rem;font-weight:800;color:{color}">{val}%</div>
                            <div style="color:#64748b;font-size:0.78rem;margin-top:4px">{label}</div>
                        </div>""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════
# 5. 인센티브 시뮬레이터 (PRO)
# ═══════════════════════════════════════════════════
def show_simulator(user_tier: str):
    st.markdown("## 📈 인센티브 시뮬레이터")

    if user_tier != 'pro':
        render_locked_feature("인센티브 시뮬레이터 (PRO 전용)")
        render_upgrade_banner()
        return

    df = st.session_state.get('uploaded_data')
    if df is None:
        st.info("먼저 데이터를 업로드해주세요.")
        return

    settings = st.session_state.get('incentive_settings', get_default_settings())

    st.markdown("인센티브 파라미터를 조정하면 실시간으로 지급액과 분포가 변경됩니다.")

    col1, col2 = st.columns([1, 2])

    with col1:
        st.markdown("### ⚙️ 파라미터 설정")

        pool = st.number_input("💰 월 인센티브 풀 (원)", value=int(settings.get('incentive_pool', 10_000_000)),
                               step=500_000, min_value=0, format="%d")

        st.markdown("**등급별 지급률 (%)**")
        grade_ratios = settings.get('grade_ratios', {})
        s_rate = st.slider("S등급", 0, 50, int(grade_ratios.get('S', 0.25) * 100), 1)
        a_rate = st.slider("A등급", 0, 40, int(grade_ratios.get('A', 0.18) * 100), 1)
        b_rate = st.slider("B등급", 0, 30, int(grade_ratios.get('B', 0.12) * 100), 1)
        c_rate = st.slider("C등급", 0, 20, int(grade_ratios.get('C', 0.06) * 100), 1)
        d_rate = st.slider("D등급", 0, 10, int(grade_ratios.get('D', 0.0) * 100), 1)

        st.markdown("**KPI 가중치 (%)**")
        w_rev = st.slider("매출 달성률", 0, 60, int(settings.get('weights', {}).get('revenue', 40)), 5)
        w_sat = st.slider("환자만족도", 0, 60, int(settings.get('weights', {}).get('satisfaction', 30)), 5)
        w_att = st.slider("근태", 0, 40, int(settings.get('weights', {}).get('attendance', 20)), 5)
        w_eval = st.slider("인사고과", 0, 30, int(settings.get('weights', {}).get('eval', 10)), 5)

        total_weight = w_rev + w_sat + w_att + w_eval
        if total_weight != 100:
            st.warning(f"⚠️ 가중치 합계: {total_weight}% (100%가 되도록 조정하세요)")

        apply_btn = st.button("▶ 시뮬레이션 실행", type="primary", use_container_width=True)

    with col2:
        st.markdown("### 📊 시뮬레이션 결과")

        new_settings = {
            'incentive_pool': pool,
            'grade_ratios': {
                'S': s_rate / 100, 'A': a_rate / 100, 'B': b_rate / 100,
                'C': c_rate / 100, 'D': d_rate / 100
            },
            'weights': {
                'revenue': w_rev, 'satisfaction': w_sat,
                'attendance': w_att, 'eval': w_eval
            },
            'targets': settings.get('targets', {})
        }

        if apply_btn or True:  # 실시간 반영
            from data_processor import _calculate_derived_metrics
            sim_df = df.copy()
            sim_analysis = run_advanced_analysis(sim_df, new_settings)
            incentive_calc = sim_analysis.get('incentive_calc', {})
            by_emp = incentive_calc.get('by_employee', [])

            if by_emp:
                calc_df = pd.DataFrame(by_emp)
                total = incentive_calc.get('total_budget', 0)

                # 요약 지표
                render_metric_cards([
                    {'icon': '💰', 'label': '총 지급액', 'value': f"{total/10000:.0f}만원"},
                    {'icon': '📊', 'label': '1인 평균', 'value': f"{total/max(len(calc_df),1)/10000:.0f}만원"},
                    {'icon': '👑', 'label': 'S등급 최대', 'value':
                        f"{calc_df[calc_df['grade']=='S']['incentive_amount'].max()/10000:.0f}만원"
                        if len(calc_df[calc_df['grade'] == 'S']) > 0 else '-'},
                    {'icon': '⚖️', 'label': '가중치 합계', 'value': f"{total_weight}%"},
                ])
                st.markdown("<br>", unsafe_allow_html=True)

                # 등급별 지급액 분포
                fig = px.bar(
                    calc_df.groupby('grade')['incentive_amount'].sum().reset_index(),
                    x='grade', y='incentive_amount',
                    color='grade',
                    color_discrete_map={
                        'S': '#c084fc', 'A': '#34d399', 'B': '#60a5fa', 'C': '#fbbf24', 'D': '#f87171'
                    },
                    title='등급별 총 인센티브 지급액',
                    text='incentive_amount',
                )
                fig.update_traces(texttemplate='%{text:,.0f}원', textposition='outside',
                                  textfont_color='white')
                fig.update_layout(height=280, **PLOTLY_THEME, showlegend=False)
                st.plotly_chart(fig, use_container_width=True)

                # 개인별 인센티브 바 차트
                top20 = calc_df.nlargest(15, 'incentive_amount')
                fig2 = px.bar(top20, x='name', y='incentive_amount',
                              color='grade',
                              color_discrete_map={
                                  'S': '#c084fc', 'A': '#34d399', 'B': '#60a5fa',
                                  'C': '#fbbf24', 'D': '#f87171'
                              },
                              title='개인별 인센티브 지급액 (상위 15명)')
                fig2.update_layout(height=300, **PLOTLY_THEME)
                st.plotly_chart(fig2, use_container_width=True)

                # 저장
                if apply_btn:
                    st.session_state.incentive_settings = new_settings
                    st.session_state.analysis_result = sim_analysis
                    st.success("✅ 설정이 저장되었습니다.")


# ═══════════════════════════════════════════════════
# 6. 전문 보고서 (PRO)
# ═══════════════════════════════════════════════════
def show_report(user_tier: str):
    st.markdown("## 📋 전문 보고서")

    if user_tier != 'pro':
        render_locked_feature("전문 보고서 생성 (PRO 전용)")
        render_upgrade_banner()
        return

    df = st.session_state.get('uploaded_data')
    analysis = st.session_state.get('analysis_result')
    ai_result = st.session_state.get('ai_result')

    if df is None or analysis is None:
        st.info("먼저 데이터를 업로드하고 분석을 실행해주세요.")
        return

    col1, col2 = st.columns([2, 1])
    with col1:
        hospital_name = st.text_input("🏥 병원명 입력", value="우리 병원")
    with col2:
        report_type = st.selectbox("보고서 유형", ["PRO 전문 보고서", "기본 보고서"])

    if ai_result is None and report_type == "PRO 전문 보고서":
        st.warning("⚠️ AI 정밀 진단 결과가 없습니다. AI 진단 없이 보고서를 생성하면 AI 분석 섹션이 비어있습니다.")

    gen_btn = st.button("📄 보고서 생성", type="primary", use_container_width=True)

    if gen_btn:
        with st.spinner("📊 전문 보고서 생성 중..."):
            settings = st.session_state.get('incentive_settings', get_default_settings())
            if report_type == "PRO 전문 보고서":
                html = generate_pro_report(df, analysis, ai_result or {}, settings, hospital_name)
            else:
                html = generate_free_report(df, analysis, hospital_name)
            st.session_state.report_html = html
            st.success("✅ 보고서 생성 완료!")

    report_html = st.session_state.get('report_html')
    if report_html:
        st.download_button(
            "⬇️ HTML 보고서 다운로드",
            data=report_html.encode('utf-8'),
            file_name=f"인센티브_보고서_{hospital_name}.html",
            mime="text/html",
            use_container_width=True
        )
        st.markdown("### 👀 보고서 미리보기")
        st.components.v1.html(report_html, height=900, scrolling=True)


# ═══════════════════════════════════════════════════
# 7. 인센티브 설정 (PRO)
# ═══════════════════════════════════════════════════
def show_settings(user_tier: str):
    st.markdown("## ⚙️ 인센티브 설정")

    if user_tier != 'pro':
        st.info("일부 설정은 PRO 플랜에서만 사용 가능합니다.")

    settings = st.session_state.get('incentive_settings', get_default_settings())

    tabs = st.tabs(["💰 기본 설정", "🎯 KPI 목표치", "📐 가중치 설정", "🏷️ 등급 기준"])

    with tabs[0]:
        st.markdown("#### 인센티브 기본 설정")
        pool = st.number_input("월 인센티브 총 풀 (원)",
                               value=int(settings.get('incentive_pool', 10_000_000)),
                               step=500_000, min_value=0)
        calc_method = st.selectbox("인센티브 계산 방식",
                                   ["등급별 기본급 비율", "점수 비례 분배", "혼합형"])
        st.caption("등급별 기본급 비율: 각 등급에 기본급의 일정 % 지급\n"
                   "점수 비례 분배: 총 풀을 점수 비율로 분배\n"
                   "혼합형: 두 방식의 혼합")

    with tabs[1]:
        st.markdown("#### KPI 목표치 설정")
        targets = settings.get('targets', {})
        t_rev = st.number_input("목표 달성률 기준 (%)",
                                value=int(targets.get('achievement_rate', 100)), min_value=50, max_value=200)
        t_sat = st.number_input("목표 환자만족도 (점)",
                                value=int(targets.get('patient_satisfaction', 85)), min_value=0, max_value=100)
        t_att = st.number_input("기준 출근일수 (일/월)",
                                value=int(targets.get('attendance_days', 21)), min_value=15, max_value=25)

    with tabs[2]:
        st.markdown("#### KPI 가중치 설정")
        weights = settings.get('weights', {})
        st.info("각 KPI의 가중치를 설정합니다. 합계가 100%가 되어야 합니다.")
        w_rev = st.slider("매출/목표달성률 가중치 (%)", 0, 70, weights.get('revenue', 40), 5)
        w_sat = st.slider("환자만족도 가중치 (%)", 0, 60, weights.get('satisfaction', 30), 5)
        w_att = st.slider("근태 가중치 (%)", 0, 40, weights.get('attendance', 20), 5)
        w_eval = st.slider("인사고과 가중치 (%)", 0, 30, weights.get('eval', 10), 5)
        total_w = w_rev + w_sat + w_att + w_eval
        color = "🟢" if total_w == 100 else "🔴"
        st.markdown(f"{color} **가중치 합계: {total_w}%** {'(정상)' if total_w == 100 else '(100%로 맞춰주세요)'}")

    with tabs[3]:
        st.markdown("#### 등급 구간 기준")
        st.info("인센티브 점수(0~100점) 기준으로 등급을 나눕니다.")
        col1, col2 = st.columns(2)
        with col1:
            s_min = st.slider("S등급 최저점", 80, 99, 90)
            a_min = st.slider("A등급 최저점", 70, 89, 80)
            b_min = st.slider("B등급 최저점", 60, 79, 70)
            c_min = st.slider("C등급 최저점", 50, 69, 60)
        with col2:
            st.markdown(f"""
            <div style="background:rgba(30,41,59,0.8);border-radius:10px;padding:16px;margin-top:28px">
                <div style="color:#c084fc;font-weight:700">S등급: {s_min}점 이상</div>
                <div style="color:#34d399;font-weight:700;margin-top:4px">A등급: {a_min}~{s_min-1}점</div>
                <div style="color:#60a5fa;font-weight:700;margin-top:4px">B등급: {b_min}~{a_min-1}점</div>
                <div style="color:#fbbf24;font-weight:700;margin-top:4px">C등급: {c_min}~{b_min-1}점</div>
                <div style="color:#f87171;font-weight:700;margin-top:4px">D등급: {c_min}점 미만</div>
            </div>""", unsafe_allow_html=True)

    if st.button("💾 설정 저장", type="primary"):
        new_settings = {
            'incentive_pool': pool,
            'calc_method': calc_method,
            'grade_ratios': settings.get('grade_ratios', {}),
            'weights': {
                'revenue': w_rev, 'satisfaction': w_sat,
                'attendance': w_att, 'eval': w_eval
            },
            'targets': {
                'achievement_rate': t_rev,
                'patient_satisfaction': t_sat,
                'attendance_days': t_att
            },
            'grade_thresholds': {
                'S': s_min, 'A': a_min, 'B': b_min, 'C': c_min
            }
        }
        st.session_state.incentive_settings = new_settings
        if st.session_state.get('uploaded_data') is not None:
            df = st.session_state.uploaded_data
            new_analysis = run_advanced_analysis(df, new_settings)
            st.session_state.analysis_result = new_analysis
        st.success("✅ 설정이 저장되었습니다. 분석 결과가 업데이트됩니다.")


# ═══════════════════════════════════════════════════
# 8. PRO 업그레이드 페이지
# ═══════════════════════════════════════════════════
def show_upgrade_page():
    st.markdown("## 💎 PRO 플랜 업그레이드")

    render_upgrade_banner()

    st.markdown("### 무료 vs PRO 기능 비교")

    comparison = {
        "기능": [
            "데이터 업로드 (엑셀)", "기본 성과 분석", "등급 분포 시각화",
            "개인 순위 확인", "기본 인센티브 계산", "기본 보고서 (HTML)",
            "── PRO 전용 기능 ──",
            "GPT-4o 전략 분석", "Gemini 데이터 예측", "Claude HR 심층 분석",
            "멀티 AI 통합 종합 결론", "성과 군집 분석 (5유형)",
            "이탈/번아웃 리스크 분석", "개인별 강점/약점 백분위 분석",
            "인센티브 시뮬레이터 (실시간)", "전문 보고서 (HTML 다운로드)",
            "벤치마크 분석 (상위 vs 하위 25%)", "부서별 심층 분석",
            "즉시 실행 액션 아이템", "KPI 가중치 커스터마이징"
        ],
        "FREE": [
            "✅", "✅", "✅", "✅", "✅", "✅",
            "",
            "❌", "❌", "❌", "❌", "❌",
            "❌", "❌", "❌", "❌", "❌", "❌", "❌", "❌"
        ],
        "PRO 💎": [
            "✅", "✅", "✅", "✅", "✅", "✅",
            "",
            "✅", "✅", "✅", "✅", "✅",
            "✅", "✅", "✅", "✅", "✅", "✅", "✅", "✅"
        ]
    }

    comp_df = pd.DataFrame(comparison)
    st.dataframe(comp_df, use_container_width=True, hide_index=True, height=500)

    st.markdown("---")
    st.markdown("### 💳 요금제")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
        <div style="background:rgba(30,41,59,0.8);border-radius:14px;padding:24px;text-align:center">
            <div style="font-size:1.1rem;color:#94a3b8;margin-bottom:8px">FREE</div>
            <div style="font-size:2.5rem;font-weight:800;color:#e2e8f0">무료</div>
            <div style="color:#64748b;margin:12px 0;font-size:0.85rem">기본 분석 및 보고서</div>
        </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div style="background:linear-gradient(135deg,#4f46e5,#7c3aed);border-radius:14px;
             padding:24px;text-align:center;box-shadow:0 8px 32px rgba(79,70,229,0.4)">
            <div style="font-size:1.1rem;color:rgba(255,255,255,0.8);margin-bottom:8px">PRO 월정액</div>
            <div style="font-size:2.5rem;font-weight:800;color:white">₩99,000</div>
            <div style="color:rgba(255,255,255,0.7);margin:12px 0;font-size:0.85rem">
              멀티 AI 진단 + 전문 보고서<br>무제한 사용</div>
        </div>""", unsafe_allow_html=True)
    with col3:
        st.markdown("""
        <div style="background:rgba(30,41,59,0.8);border-radius:14px;padding:24px;text-align:center">
            <div style="font-size:1.1rem;color:#94a3b8;margin-bottom:8px">PRO 연간</div>
            <div style="font-size:2.5rem;font-weight:800;color:#fbbf24">₩79,000<span style="font-size:1rem">/월</span></div>
            <div style="color:#64748b;margin:12px 0;font-size:0.85rem">연간 결제 시 20% 할인<br>(₩948,000/년)</div>
        </div>""", unsafe_allow_html=True)

    st.info("🔑 테스트: `pro@hospital.com` / `pro1234` 로 로그인하면 PRO 기능을 체험할 수 있습니다.")
