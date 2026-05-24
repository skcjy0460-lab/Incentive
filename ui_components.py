"""
UI 컴포넌트 모듈 - CSS, 사이드바, 헤더, 공통 컴포넌트
"""

import streamlit as st
from auth import get_user_info, logout


def apply_custom_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300;400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Noto Sans KR', sans-serif;
    }

    /* 전체 배경 */
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1a1f35 100%);
    }

    /* 사이드바 */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%) !important;
        border-right: 1px solid rgba(255,255,255,0.06) !important;
    }
    [data-testid="stSidebar"] .stRadio label {
        color: #cbd5e1 !important;
        font-size: 0.9rem !important;
    }

    /* 메인 컨텐츠 */
    .main .block-container {
        padding: 1.5rem 2rem;
        max-width: 1200px;
    }

    /* 버튼 */
    .stButton > button {
        border-radius: 8px !important;
        font-weight: 600 !important;
        font-size: 0.88rem !important;
        transition: all 0.2s ease !important;
    }
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #4f46e5, #7c3aed) !important;
        border: none !important;
        color: white !important;
        box-shadow: 0 4px 15px rgba(79,70,229,0.4) !important;
    }
    .stButton > button[kind="primary"]:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 6px 20px rgba(79,70,229,0.5) !important;
    }

    /* 파일 업로더 */
    [data-testid="stFileUploadDropzone"] {
        background: rgba(30,41,59,0.8) !important;
        border: 2px dashed rgba(99,102,241,0.5) !important;
        border-radius: 12px !important;
        color: #94a3b8 !important;
    }

    /* 메트릭 */
    [data-testid="stMetric"] {
        background: rgba(30,41,59,0.8);
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 12px;
        padding: 16px 20px;
    }
    [data-testid="stMetric"] label {
        color: #94a3b8 !important;
        font-size: 0.8rem !important;
    }
    [data-testid="stMetricValue"] {
        color: #e2e8f0 !important;
        font-size: 1.6rem !important;
        font-weight: 700 !important;
    }

    /* 탭 */
    .stTabs [data-baseweb="tab-list"] {
        background: rgba(15,23,42,0.8);
        border-radius: 10px;
        padding: 4px;
        gap: 4px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px !important;
        color: #94a3b8 !important;
        font-size: 0.85rem !important;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #4f46e5, #7c3aed) !important;
        color: white !important;
    }

    /* 익스팬더 */
    .streamlit-expanderHeader {
        background: rgba(30,41,59,0.8) !important;
        border-radius: 8px !important;
        color: #cbd5e1 !important;
    }

    /* 데이터프레임 */
    .stDataFrame {
        border-radius: 10px;
        overflow: hidden;
    }

    /* selectbox */
    .stSelectbox > div > div {
        background: rgba(30,41,59,0.9) !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        border-radius: 8px !important;
        color: #e2e8f0 !important;
    }

    /* 인풋 */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input {
        background: rgba(30,41,59,0.9) !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        border-radius: 8px !important;
        color: #e2e8f0 !important;
    }

    /* 슬라이더 */
    .stSlider [data-baseweb="slider"] {
        margin-top: 8px;
    }

    /* 숨기기 */
    #MainMenu, footer, header { visibility: hidden; }

    /* 커스텀 카드 */
    .custom-card {
        background: rgba(30,41,59,0.8);
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 14px;
        padding: 20px 24px;
        margin-bottom: 16px;
    }
    .custom-card h3 {
        color: #a78bfa;
        font-size: 0.95rem;
        margin-bottom: 10px;
    }

    /* PRO 뱃지 */
    .pro-badge {
        background: linear-gradient(135deg, #7c3aed, #a21caf);
        color: white;
        font-size: 0.72rem;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 10px;
        display: inline-block;
        margin-left: 8px;
    }
    .free-badge {
        background: rgba(71,85,105,0.5);
        color: #94a3b8;
        font-size: 0.72rem;
        font-weight: 600;
        padding: 3px 10px;
        border-radius: 10px;
        display: inline-block;
        margin-left: 8px;
    }
    </style>
    """, unsafe_allow_html=True)


def render_header(user_tier: str):
    user_info = get_user_info()
    tier_badge = (
        '<span class="pro-badge">💎 PRO</span>'
        if user_tier == 'pro'
        else '<span class="free-badge">FREE</span>'
    )
    hospital = user_info.get('hospital', '병원')
    name = user_info.get('name', '사용자')

    st.markdown(f"""
    <div style="display:flex; align-items:center; justify-content:space-between;
         padding: 16px 0 24px; border-bottom: 1px solid rgba(255,255,255,0.06); margin-bottom: 24px;">
        <div>
            <span style="font-size:1.5rem;font-weight:800;color:#e2e8f0">MediIncentive</span>
            <span style="font-size:1.5rem;font-weight:800;
              background:linear-gradient(135deg,#a78bfa,#60a5fa);
              -webkit-background-clip:text;-webkit-text-fill-color:transparent">Pro</span>
            {tier_badge}
        </div>
        <div style="text-align:right;color:#64748b;font-size:0.82rem">
            🏥 {hospital} &nbsp;|&nbsp; {name}
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_sidebar(user_tier: str) -> str:
    with st.sidebar:
        st.markdown("""
        <div style="text-align:center; padding: 16px 0 24px;">
            <div style="font-size:2.5rem">🏥</div>
            <div style="font-weight:800;font-size:1.1rem;color:#e2e8f0;margin-top:6px">MediIncentive</div>
            <div style="font-size:0.75rem;color:#64748b">병원 인센티브 관리</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")

        # 무료 메뉴
        st.markdown('<div style="font-size:0.7rem;color:#475569;font-weight:600;'
                    'text-transform:uppercase;letter-spacing:1px;margin-bottom:8px">'
                    'FREE 메뉴</div>', unsafe_allow_html=True)

        free_menu = ["🏠 대시보드", "📂 데이터 업로드", "📊 기본 분석"]
        pro_menu = ["🤖 AI 정밀 진단", "📈 인센티브 시뮬레이터", "📋 전문 보고서", "⚙️ 인센티브 설정"]

        all_options = free_menu.copy()

        if user_tier == 'pro':
            st.markdown('<div style="font-size:0.7rem;color:#7c3aed;font-weight:600;'
                        'text-transform:uppercase;letter-spacing:1px;margin:12px 0 8px">'
                        '💎 PRO 메뉴</div>', unsafe_allow_html=True)
            all_options += pro_menu
        else:
            all_options += pro_menu  # 표시는 하되 잠금 처리

        selected = st.radio("메뉴", all_options, label_visibility="collapsed")

        # PRO 전용 메뉴 잠금 안내
        if user_tier == 'free' and selected in pro_menu:
            st.warning("💎 PRO 전용 기능입니다.")
            all_options.append("💎 PRO 업그레이드")
            selected = "💎 PRO 업그레이드"

        st.markdown("---")

        # 사용자 정보
        user_info = get_user_info()
        tier_color = "#a78bfa" if user_tier == 'pro' else "#64748b"
        tier_label = "PRO" if user_tier == 'pro' else "FREE"
        st.markdown(f"""
        <div style="background:rgba(15,23,42,0.8);border-radius:10px;padding:12px 14px;">
            <div style="font-size:0.8rem;color:#cbd5e1;font-weight:600">
                {user_info.get('hospital','병원')}
            </div>
            <div style="font-size:0.75rem;color:#64748b;margin-top:2px">
                {user_info.get('email','')}
            </div>
            <div style="font-size:0.72rem;color:{tier_color};margin-top:6px;font-weight:700">
                ● {tier_label} 플랜
            </div>
        </div>
        """, unsafe_allow_html=True)

        if user_tier == 'free':
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("💎 PRO 업그레이드", use_container_width=True, type="primary"):
                selected = "💎 PRO 업그레이드"
                st.rerun()

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🚪 로그아웃", use_container_width=True):
            logout()

    return selected


def render_metric_cards(metrics: list):
    """metrics: [{'label': str, 'value': str, 'delta': str, 'icon': str}]"""
    cols = st.columns(len(metrics))
    for col, m in zip(cols, metrics):
        with col:
            delta = m.get('delta')
            if delta:
                st.metric(
                    label=f"{m.get('icon','')} {m.get('label','')}",
                    value=m.get('value', '-'),
                    delta=delta
                )
            else:
                st.metric(
                    label=f"{m.get('icon','')} {m.get('label','')}",
                    value=m.get('value', '-')
                )


def render_upgrade_banner():
    st.markdown("""
    <div style="background:linear-gradient(135deg,#4f46e5,#7c3aed,#a21caf);
         border-radius:16px;padding:32px 40px;text-align:center;margin:24px 0;">
        <div style="font-size:1.8rem;margin-bottom:12px">💎</div>
        <div style="font-size:1.3rem;font-weight:800;color:white;margin-bottom:8px">
            PRO 플랜으로 업그레이드
        </div>
        <div style="color:rgba(255,255,255,0.8);font-size:0.9rem;margin-bottom:20px">
            GPT-4o · Gemini Pro · Claude AI 통합 정밀 진단 | 전문 보고서 | 무제한 분석
        </div>
        <div style="display:flex;justify-content:center;gap:16px;flex-wrap:wrap;
             font-size:0.85rem;color:rgba(255,255,255,0.9)">
            <span>✅ 멀티 AI 정밀 진단</span>
            <span>✅ 개인별 상세 분석</span>
            <span>✅ 전문 PDF 보고서</span>
            <span>✅ 시뮬레이터 무제한</span>
            <span>✅ 리스크 예측 분석</span>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_locked_feature(feature_name: str):
    st.markdown(f"""
    <div style="background:rgba(124,58,237,0.1);border:1px solid rgba(124,58,237,0.3);
         border-radius:12px;padding:32px;text-align:center;margin:16px 0;">
        <div style="font-size:2rem;margin-bottom:12px">🔒</div>
        <div style="color:#a78bfa;font-size:1.1rem;font-weight:700;margin-bottom:8px">
            {feature_name}
        </div>
        <div style="color:#64748b;font-size:0.85rem">
            이 기능은 PRO 플랜 전용입니다. 업그레이드 후 이용하세요.
        </div>
    </div>
    """, unsafe_allow_html=True)
