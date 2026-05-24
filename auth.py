"""
인증 모듈 - 무료/유료 사용자 관리
"""

import streamlit as st
import hashlib
import json
import os
from datetime import datetime, timedelta

# ─────────────────────────────────────────────
# 데모용 사용자 DB (실제 운영 시 DB로 교체)
# ─────────────────────────────────────────────
DEMO_USERS = {
    "demo@hospital.com": {
        "password": hashlib.sha256("demo1234".encode()).hexdigest(),
        "name": "데모 병원",
        "tier": "free",
        "hospital": "데모 의원",
        "created": "2025-01-01"
    },
    "pro@hospital.com": {
        "password": hashlib.sha256("pro1234".encode()).hexdigest(),
        "name": "PRO 병원",
        "tier": "pro",
        "hospital": "프로 메디컬 센터",
        "created": "2025-01-01"
    }
}


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def check_auth() -> bool:
    return st.session_state.get('authenticated', False)


def get_user_tier() -> str:
    return st.session_state.get('user_tier', 'free')


def get_user_info() -> dict:
    return st.session_state.get('user_info', {})


def login_page():
    st.markdown("""
    <style>
    .login-container {
        max-width: 480px;
        margin: 60px auto;
        padding: 48px 40px;
        background: linear-gradient(145deg, #0f172a, #1e293b);
        border-radius: 24px;
        border: 1px solid rgba(100, 200, 255, 0.15);
        box-shadow: 0 32px 80px rgba(0,0,0,0.5);
    }
    .login-logo {
        text-align: center;
        font-size: 3rem;
        margin-bottom: 8px;
    }
    .login-title {
        text-align: center;
        color: #e2e8f0;
        font-size: 1.5rem;
        font-weight: 700;
        margin-bottom: 4px;
    }
    .login-subtitle {
        text-align: center;
        color: #64748b;
        font-size: 0.875rem;
        margin-bottom: 32px;
    }
    .demo-info {
        background: rgba(59, 130, 246, 0.1);
        border: 1px solid rgba(59, 130, 246, 0.3);
        border-radius: 12px;
        padding: 16px;
        margin-top: 20px;
    }
    </style>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown('<div class="login-logo">🏥</div>', unsafe_allow_html=True)
        st.markdown('<div class="login-title">MediIncentive Pro</div>', unsafe_allow_html=True)
        st.markdown('<div class="login-subtitle">병원 직원 인센티브 관리 시스템</div>', unsafe_allow_html=True)

        with st.form("login_form"):
            email = st.text_input("📧 이메일", placeholder="hospital@example.com")
            password = st.text_input("🔐 비밀번호", type="password", placeholder="••••••••")

            col_a, col_b = st.columns(2)
            with col_a:
                login_btn = st.form_submit_button("로그인", use_container_width=True, type="primary")
            with col_b:
                demo_btn = st.form_submit_button("무료 데모 체험", use_container_width=True)

        if login_btn:
            _handle_login(email, password)

        if demo_btn:
            _handle_login("demo@hospital.com", "demo1234")

        st.markdown("""
        <div class="demo-info">
        <b>🎯 데모 계정 안내</b><br>
        <span style="color:#94a3b8">무료: demo@hospital.com / demo1234</span><br>
        <span style="color:#f59e0b">PRO: pro@hospital.com / pro1234</span>
        </div>
        """, unsafe_allow_html=True)


def _handle_login(email: str, password: str):
    if not email or not password:
        st.error("이메일과 비밀번호를 입력해주세요.")
        return

    user = DEMO_USERS.get(email.strip().lower())
    if user and user['password'] == hash_password(password):
        st.session_state.authenticated = True
        st.session_state.user_tier = user['tier']
        st.session_state.user_info = {
            'email': email,
            'name': user['name'],
            'hospital': user['hospital'],
            'tier': user['tier']
        }
        st.success(f"✅ 환영합니다, {user['name']}님!")
        st.rerun()
    else:
        st.error("❌ 이메일 또는 비밀번호가 올바르지 않습니다.")


def logout():
    for key in ['authenticated', 'user_tier', 'user_info', 'uploaded_data',
                'analysis_result', 'ai_result']:
        if key in st.session_state:
            del st.session_state[key]
    st.rerun()
