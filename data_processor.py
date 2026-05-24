"""
데이터 처리 모듈 - 엑셀 데이터 업로드 및 전처리
"""

import pandas as pd
import numpy as np
import streamlit as st
from io import BytesIO
import re


# ─────────────────────────────────────────────
# 표준 컬럼 매핑 (한국어 → 내부 영문 키)
# ─────────────────────────────────────────────
COLUMN_MAPPING = {
    # 직원 기본정보
    '직원명': 'name', '이름': 'name',
    '직원번호': 'emp_id', '사번': 'emp_id',
    '부서': 'department', '진료과': 'department',
    '직급': 'position', '직종': 'position',
    '고용형태': 'employment_type', '근무형태': 'employment_type',
    '입사일': 'hire_date', '입사년월': 'hire_date',
    '근속년수': 'tenure_years',
    '기본급': 'base_salary', '기본급여': 'base_salary',

    # 실적 지표
    '진료건수': 'patient_count', '환자수': 'patient_count',
    '매출액': 'revenue', '실적매출': 'revenue',
    '목표매출': 'target_revenue', '목표액': 'target_revenue',
    '달성률': 'achievement_rate', '목표달성률': 'achievement_rate',
    '처방건수': 'prescription_count',
    '수술건수': 'surgery_count',
    '검사건수': 'exam_count',

    # 서비스 품질
    '환자만족도': 'patient_satisfaction', '만족도': 'patient_satisfaction',
    '고객만족도': 'patient_satisfaction',
    '불만건수': 'complaint_count', '컴플레인': 'complaint_count',
    '재진율': 'return_rate', '재방문율': 'return_rate',
    '추천지수': 'nps_score', 'NPS': 'nps_score',

    # 근태
    '출근일수': 'attendance_days', '근무일수': 'attendance_days',
    '지각횟수': 'late_count', '지각': 'late_count',
    '결근횟수': 'absent_count', '결근': 'absent_count',
    '초과근무시간': 'overtime_hours', '연장근무': 'overtime_hours',

    # 역량/교육
    '교육이수시간': 'training_hours', '교육시간': 'training_hours',
    '자격증취득': 'cert_count', '자격증': 'cert_count',
    '평가점수': 'eval_score', '인사고과': 'eval_score',

    # 기간
    '년도': 'year', '연도': 'year',
    '월': 'month',
    '분기': 'quarter',
}

REQUIRED_COLUMNS = ['name', 'department', 'position']
NUMERIC_COLUMNS = [
    'base_salary', 'patient_count', 'revenue', 'target_revenue',
    'achievement_rate', 'patient_satisfaction', 'complaint_count',
    'return_rate', 'attendance_days', 'late_count', 'absent_count',
    'training_hours', 'eval_score', 'tenure_years', 'nps_score'
]


def process_excel_data(uploaded_file) -> dict:
    """엑셀 파일을 처리하여 표준화된 DataFrame 반환"""
    try:
        # 시트 목록 확인
        xls = pd.ExcelFile(uploaded_file)
        sheet_names = xls.sheet_names

        result = {
            'sheets': {},
            'main_df': None,
            'sheet_names': sheet_names,
            'errors': [],
            'warnings': [],
            'column_mapping': {}
        }

        # 각 시트 처리
        for sheet in sheet_names:
            df_raw = pd.read_excel(uploaded_file, sheet_name=sheet, header=0)
            df_clean = _clean_dataframe(df_raw)
            df_mapped, mapping, unmapped = _map_columns(df_clean)
            result['sheets'][sheet] = {
                'raw': df_raw,
                'processed': df_mapped,
                'mapping': mapping,
                'unmapped': unmapped,
                'row_count': len(df_mapped),
                'col_count': len(df_mapped.columns)
            }

        # 메인 데이터 선택 (첫 번째 유효 시트)
        for sheet_name, sheet_data in result['sheets'].items():
            df = sheet_data['processed']
            if len(df) > 0 and _has_required_columns(df):
                result['main_df'] = df
                result['main_sheet'] = sheet_name
                break

        if result['main_df'] is None:
            # 첫 번째 시트를 기본으로
            first_sheet = list(result['sheets'].keys())[0]
            result['main_df'] = result['sheets'][first_sheet]['processed']
            result['main_sheet'] = first_sheet
            result['warnings'].append(
                "필수 컬럼(직원명, 부서, 직급)을 찾지 못했습니다. 컬럼 매핑을 확인해주세요."
            )

        # 파생 지표 계산
        result['main_df'] = _calculate_derived_metrics(result['main_df'])
        result['summary'] = _generate_summary(result['main_df'])

        return result

    except Exception as e:
        return {'error': str(e), 'main_df': None}


def _clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """기본 데이터 정제"""
    # 완전히 빈 행/열 제거
    df = df.dropna(how='all').dropna(axis=1, how='all')

    # 컬럼명 문자열 변환 및 공백 제거
    df.columns = [str(c).strip() for c in df.columns]

    # 인덱스 리셋
    df = df.reset_index(drop=True)

    return df


def _map_columns(df: pd.DataFrame) -> tuple:
    """컬럼명을 표준 내부 키로 매핑"""
    mapping = {}
    unmapped = []
    rename_dict = {}

    for col in df.columns:
        col_clean = col.strip()
        # 직접 매핑
        if col_clean in COLUMN_MAPPING:
            std_name = COLUMN_MAPPING[col_clean]
            rename_dict[col] = std_name
            mapping[col] = std_name
        else:
            # 부분 매핑 시도
            matched = False
            for kor, eng in COLUMN_MAPPING.items():
                if kor in col_clean or col_clean in kor:
                    rename_dict[col] = eng
                    mapping[col] = eng
                    matched = True
                    break
            if not matched:
                unmapped.append(col)

    df_mapped = df.rename(columns=rename_dict)

    # 숫자 컬럼 변환
    for col in NUMERIC_COLUMNS:
        if col in df_mapped.columns:
            df_mapped[col] = pd.to_numeric(
                df_mapped[col].astype(str).str.replace(',', '').str.replace('%', ''),
                errors='coerce'
            )

    return df_mapped, mapping, unmapped


def _has_required_columns(df: pd.DataFrame) -> bool:
    return any(col in df.columns for col in REQUIRED_COLUMNS)


def _calculate_derived_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """파생 지표 계산"""
    # 목표 달성률 계산 (없으면)
    if 'achievement_rate' not in df.columns:
        if 'revenue' in df.columns and 'target_revenue' in df.columns:
            df['achievement_rate'] = (
                df['revenue'] / df['target_revenue'] * 100
            ).round(1)

    # 인센티브 점수 기초 계산 (0~100점)
    score_cols = []
    weights = {}

    if 'achievement_rate' in df.columns:
        df['score_revenue'] = (df['achievement_rate'].clip(0, 150) / 150 * 40).round(1)
        score_cols.append('score_revenue')
        weights['매출달성'] = 40

    if 'patient_satisfaction' in df.columns:
        max_sat = df['patient_satisfaction'].max()
        if max_sat > 10:  # 100점 만점
            df['score_satisfaction'] = (df['patient_satisfaction'] / 100 * 30).round(1)
        else:  # 10점 만점
            df['score_satisfaction'] = (df['patient_satisfaction'] / 10 * 30).round(1)
        score_cols.append('score_satisfaction')
        weights['환자만족도'] = 30

    if 'attendance_days' in df.columns:
        max_att = df['attendance_days'].max()
        df['score_attendance'] = (df['attendance_days'] / max(max_att, 1) * 20).round(1)
        score_cols.append('score_attendance')
        weights['근태'] = 20

    if 'eval_score' in df.columns:
        max_eval = df['eval_score'].max()
        df['score_eval'] = (df['eval_score'] / max(max_eval, 1) * 10).round(1)
        score_cols.append('score_eval')
        weights['인사고과'] = 10

    if score_cols:
        df['total_incentive_score'] = df[score_cols].sum(axis=1).round(1)
        df['incentive_grade'] = df['total_incentive_score'].apply(_grade_score)

    # 지각/결근 패널티
    if 'late_count' in df.columns and 'total_incentive_score' in df.columns:
        df['total_incentive_score'] = (
            df['total_incentive_score'] - df['late_count'] * 0.5
        ).clip(0, 100).round(1)

    if 'absent_count' in df.columns and 'total_incentive_score' in df.columns:
        df['total_incentive_score'] = (
            df['total_incentive_score'] - df['absent_count'] * 2
        ).clip(0, 100).round(1)

    return df


def _grade_score(score: float) -> str:
    if pd.isna(score):
        return 'N/A'
    if score >= 90:
        return 'S'
    elif score >= 80:
        return 'A'
    elif score >= 70:
        return 'B'
    elif score >= 60:
        return 'C'
    else:
        return 'D'


def _generate_summary(df: pd.DataFrame) -> dict:
    """데이터 요약 통계"""
    summary = {
        'total_employees': len(df),
        'departments': [],
        'positions': [],
        'numeric_stats': {}
    }

    if 'department' in df.columns:
        summary['departments'] = df['department'].value_counts().to_dict()
    if 'position' in df.columns:
        summary['positions'] = df['position'].value_counts().to_dict()

    for col in NUMERIC_COLUMNS:
        if col in df.columns:
            summary['numeric_stats'][col] = {
                'mean': df[col].mean(),
                'median': df[col].median(),
                'std': df[col].std(),
                'min': df[col].min(),
                'max': df[col].max()
            }

    if 'total_incentive_score' in df.columns:
        summary['grade_distribution'] = df['incentive_grade'].value_counts().to_dict()
        summary['avg_score'] = df['total_incentive_score'].mean()

    return summary


def validate_data(df: pd.DataFrame) -> dict:
    """데이터 유효성 검사"""
    issues = []
    warnings = []

    if df is None or len(df) == 0:
        return {'valid': False, 'issues': ['데이터가 비어있습니다.'], 'warnings': []}

    # 중복 확인
    if 'name' in df.columns:
        dups = df[df.duplicated(subset=['name'], keep=False)]
        if len(dups) > 0:
            warnings.append(f"중복 직원명 {len(dups)}건 발견: {', '.join(dups['name'].unique()[:3])}")

    # 음수값 확인
    for col in ['revenue', 'patient_count', 'base_salary']:
        if col in df.columns:
            neg = df[df[col] < 0]
            if len(neg) > 0:
                issues.append(f"{col} 컬럼에 음수값 {len(neg)}건")

    # 이상치 확인 (IQR 방법)
    for col in ['revenue', 'patient_satisfaction']:
        if col in df.columns:
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            outliers = df[(df[col] < Q1 - 3*IQR) | (df[col] > Q3 + 3*IQR)]
            if len(outliers) > 0:
                warnings.append(f"{col}: {len(outliers)}건의 이상치 발견")

    return {
        'valid': len(issues) == 0,
        'issues': issues,
        'warnings': warnings,
        'row_count': len(df),
        'col_count': len(df.columns)
    }


def get_sample_excel() -> BytesIO:
    """샘플 엑셀 파일 생성"""
    import random

    departments = ['내과', '외과', '소아과', '산부인과', '피부과', '정형외과', '원무과', '간호부']
    positions = ['의사', '간호사', '간호조무사', '원무직원', '방사선사', '임상병리사', '물리치료사']
    emp_types = ['정규직', '계약직', '파트타임']

    random.seed(42)
    n = 30

    data = {
        '직원명': [f'직원{i+1:03d}' for i in range(n)],
        '직원번호': [f'EMP{2024001+i}' for i in range(n)],
        '부서': random.choices(departments, k=n),
        '직급': random.choices(positions, k=n),
        '고용형태': random.choices(emp_types, weights=[60, 30, 10], k=n),
        '근속년수': [round(random.uniform(0.5, 20), 1) for _ in range(n)],
        '기본급': [random.randint(2500, 8000) * 1000 for _ in range(n)],
        '진료건수': [random.randint(50, 500) for _ in range(n)],
        '매출액': [random.randint(3000, 50000) * 1000 for _ in range(n)],
        '목표매출': [random.randint(4000, 45000) * 1000 for _ in range(n)],
        '환자만족도': [round(random.uniform(70, 100), 1) for _ in range(n)],
        '불만건수': [random.randint(0, 5) for _ in range(n)],
        '재진율': [round(random.uniform(40, 95), 1) for _ in range(n)],
        '출근일수': [random.randint(18, 22) for _ in range(n)],
        '지각횟수': [random.randint(0, 3) for _ in range(n)],
        '결근횟수': [random.randint(0, 2) for _ in range(n)],
        '초과근무시간': [random.randint(0, 40) for _ in range(n)],
        '교육이수시간': [random.randint(0, 20) for _ in range(n)],
        '평가점수': [round(random.uniform(60, 100), 1) for _ in range(n)],
        '년도': [2025] * n,
        '월': [random.randint(1, 12) for _ in range(n)],
    }

    df = pd.DataFrame(data)

    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='직원실적현황', index=False)

        # 두 번째 시트: 부서별 요약
        dept_summary = df.groupby('부서').agg({
            '진료건수': 'sum',
            '매출액': 'sum',
            '환자만족도': 'mean',
        }).round(1).reset_index()
        dept_summary.to_excel(writer, sheet_name='부서별요약', index=False)

    output.seek(0)
    return output
