"""
병원 직원 인센티브 관리 시스템 (Hospital Staff Incentive Management System)
메인 앱 파일 - Streamlit
"""

import streamlit as st
import pandas as pd
import numpy as np

# ─── 페이지 설정 (반드시 첫 번째) ───
st.set_page_config(
    page_title="MediIncentive Pro | 병원 인센티브 관리",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── 모듈 임포트 ───
from auth import check_auth, login_page, get_user_tier
from ui_components import apply_custom_css, render_header, render_sidebar
from pages import (
    show_dashboard, show_data_upload, show_basic_analysis,
    show_ai_diagnosis, show_simulator, show_report,
    show_settings, show_upgrade_page
)


def main():
    apply_custom_css()

    # 세션 상태 초기화
    defaults = {
        'authenticated': False,
        'user_tier': 'free',
        'uploaded_data': None,
        'analysis_result': None,
        'ai_result': None,
        'incentive_settings': None,
        'report_html': None,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

    # 인증 확인
    if not st.session_state.authenticated:
        login_page()
        return

    user_tier = st.session_state.user_tier  # 'free' or 'pro'

    # 사이드바 (메뉴 선택 반환)
    page = render_sidebar(user_tier)

    # 메인 헤더
    render_header(user_tier)

    # 페이지 라우팅
    route_map = {
        "🏠 대시보드": lambda: show_dashboard(user_tier),
        "📂 데이터 업로드": lambda: show_data_upload(user_tier),
        "📊 기본 분석": lambda: show_basic_analysis(user_tier),
        "🤖 AI 정밀 진단": lambda: show_ai_diagnosis(user_tier),
        "📈 인센티브 시뮬레이터": lambda: show_simulator(user_tier),
        "📋 전문 보고서": lambda: show_report(user_tier),
        "⚙️ 인센티브 설정": lambda: show_settings(user_tier),
        "💎 PRO 업그레이드": show_upgrade_page,
    }

    handler = route_map.get(page, lambda: show_dashboard(user_tier))
    handler()


if __name__ == "__main__":
    main()
