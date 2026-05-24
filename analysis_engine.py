"""
분석 엔진 - 기본/고급 통계 분석 및 인센티브 계산
"""

import pandas as pd
import numpy as np
from scipy import stats
import warnings
warnings.filterwarnings('ignore')


# ─────────────────────────────────────────────
# 무료 기본 분석
# ─────────────────────────────────────────────
def run_basic_analysis(df: pd.DataFrame, settings: dict = None) -> dict:
    """기본 분석 (무료 제공)"""
    if settings is None:
        settings = get_default_settings()

    result = {
        'summary': {},
        'department_stats': {},
        'grade_distribution': {},
        'top_performers': [],
        'bottom_performers': [],
        'charts_data': {}
    }

    # 1. 전체 요약
    result['summary'] = _basic_summary(df)

    # 2. 부서별 통계
    if 'department' in df.columns:
        result['department_stats'] = _department_stats(df)

    # 3. 등급 분포
    if 'incentive_grade' in df.columns:
        result['grade_distribution'] = df['incentive_grade'].value_counts().to_dict()

    # 4. 상위/하위 직원
    if 'total_incentive_score' in df.columns and 'name' in df.columns:
        sorted_df = df.sort_values('total_incentive_score', ascending=False)
        result['top_performers'] = sorted_df.head(5)[
            ['name', 'department', 'position', 'total_incentive_score', 'incentive_grade']
        ].to_dict('records')
        result['bottom_performers'] = sorted_df.tail(5)[
            ['name', 'department', 'position', 'total_incentive_score', 'incentive_grade']
        ].to_dict('records')

    # 5. 인센티브 금액 기초 계산
    result['incentive_calc'] = _calculate_basic_incentive(df, settings)

    return result


# ─────────────────────────────────────────────
# PRO 고급 분석
# ─────────────────────────────────────────────
def run_advanced_analysis(df: pd.DataFrame, settings: dict = None) -> dict:
    """고급 분석 (PRO 전용)"""
    if settings is None:
        settings = get_default_settings()

    basic = run_basic_analysis(df, settings)

    advanced = {
        **basic,
        'correlation_matrix': {},
        'performance_clusters': {},
        'trend_analysis': {},
        'benchmarks': {},
        'risk_analysis': {},
        'recommendations': [],
        'kpi_breakdown': {},
        'individual_reports': {}
    }

    # 1. 상관관계 분석
    advanced['correlation_matrix'] = _correlation_analysis(df)

    # 2. 성과 클러스터링 (K-means 유사 분류)
    advanced['performance_clusters'] = _cluster_analysis(df)

    # 3. 트렌드 분석 (월별 데이터가 있을 경우)
    if 'month' in df.columns:
        advanced['trend_analysis'] = _trend_analysis(df)

    # 4. 벤치마크 비교
    advanced['benchmarks'] = _benchmark_analysis(df)

    # 5. 리스크 분석 (이탈 위험, 번아웃 위험 등)
    advanced['risk_analysis'] = _risk_analysis(df)

    # 6. KPI 세부 분석
    advanced['kpi_breakdown'] = _kpi_breakdown(df, settings)

    # 7. 개인별 상세 보고서 데이터
    advanced['individual_reports'] = _individual_analysis(df, settings)

    # 8. 경영진 권고사항 (AI 전 기초 추천)
    advanced['recommendations'] = _generate_basic_recommendations(df, advanced)

    return advanced


# ─────────────────────────────────────────────
# 내부 분석 함수들
# ─────────────────────────────────────────────
def _basic_summary(df: pd.DataFrame) -> dict:
    summary = {
        'total_employees': len(df),
        'avg_score': None,
        'score_std': None,
        'dept_count': 0,
        'avg_revenue': None,
        'avg_satisfaction': None,
        'avg_attendance': None,
    }

    if 'total_incentive_score' in df.columns:
        summary['avg_score'] = round(df['total_incentive_score'].mean(), 1)
        summary['score_std'] = round(df['total_incentive_score'].std(), 1)
        summary['score_max'] = round(df['total_incentive_score'].max(), 1)
        summary['score_min'] = round(df['total_incentive_score'].min(), 1)

    if 'department' in df.columns:
        summary['dept_count'] = df['department'].nunique()

    if 'revenue' in df.columns:
        summary['avg_revenue'] = round(df['revenue'].mean(), 0)
        summary['total_revenue'] = round(df['revenue'].sum(), 0)

    if 'patient_satisfaction' in df.columns:
        summary['avg_satisfaction'] = round(df['patient_satisfaction'].mean(), 1)

    if 'attendance_days' in df.columns:
        summary['avg_attendance'] = round(df['attendance_days'].mean(), 1)

    return summary


def _department_stats(df: pd.DataFrame) -> dict:
    dept_cols = {}
    agg_dict = {}

    if 'total_incentive_score' in df.columns:
        agg_dict['total_incentive_score'] = ['mean', 'std', 'count']
    if 'revenue' in df.columns:
        agg_dict['revenue'] = 'sum'
    if 'patient_satisfaction' in df.columns:
        agg_dict['patient_satisfaction'] = 'mean'
    if 'achievement_rate' in df.columns:
        agg_dict['achievement_rate'] = 'mean'

    if not agg_dict:
        return {}

    dept_df = df.groupby('department').agg(agg_dict).round(1)

    # 컬럼 평탄화
    dept_df.columns = ['_'.join(col).strip('_') if isinstance(col, tuple) else col
                       for col in dept_df.columns]
    dept_df = dept_df.reset_index()

    return dept_df.to_dict('records')


def _calculate_basic_incentive(df: pd.DataFrame, settings: dict) -> dict:
    """인센티브 금액 계산"""
    result = {'by_employee': [], 'total_budget': 0, 'grade_summary': {}}

    if 'total_incentive_score' not in df.columns:
        return result

    pool = settings.get('incentive_pool', 10000000)  # 기본 1천만원
    grade_ratios = settings.get('grade_ratios', {
        'S': 0.20, 'A': 0.15, 'B': 0.10, 'C': 0.05, 'D': 0.0
    })

    records = []
    for _, row in df.iterrows():
        grade = row.get('incentive_grade', 'C')
        base = row.get('base_salary', 3000000)
        ratio = grade_ratios.get(grade, 0.05)
        incentive_amt = round(base * ratio, -3)  # 천원 단위 반올림

        records.append({
            'name': row.get('name', '-'),
            'department': row.get('department', '-'),
            'grade': grade,
            'score': row.get('total_incentive_score', 0),
            'base_salary': base,
            'incentive_ratio': ratio,
            'incentive_amount': incentive_amt
        })

    result['by_employee'] = records
    result['total_budget'] = sum(r['incentive_amount'] for r in records)

    # 등급별 요약
    grade_df = pd.DataFrame(records)
    if len(grade_df) > 0:
        result['grade_summary'] = grade_df.groupby('grade').agg({
            'name': 'count',
            'incentive_amount': ['sum', 'mean']
        }).round(0).to_dict()

    return result


def _correlation_analysis(df: pd.DataFrame) -> dict:
    """주요 지표 간 상관관계"""
    numeric_cols = [
        col for col in [
            'total_incentive_score', 'revenue', 'patient_count',
            'patient_satisfaction', 'achievement_rate', 'attendance_days',
            'training_hours', 'eval_score', 'tenure_years'
        ]
        if col in df.columns
    ]

    if len(numeric_cols) < 2:
        return {}

    corr_matrix = df[numeric_cols].corr().round(3)
    return {
        'matrix': corr_matrix.to_dict(),
        'columns': numeric_cols
    }


def _cluster_analysis(df: pd.DataFrame) -> dict:
    """성과 기반 직원 군집 분류"""
    if 'total_incentive_score' not in df.columns:
        return {}

    score_col = 'total_incentive_score'
    sat_col = 'patient_satisfaction' if 'patient_satisfaction' in df.columns else None
    rev_col = 'revenue' if 'revenue' in df.columns else None

    clusters = {
        'star_performer': [],     # 고성과 고만족
        'steady_performer': [],   # 중간 균형
        'growth_needed': [],      # 저성과
        'burnout_risk': [],       # 고성과 저만족 (추정)
        'hidden_gem': [],         # 저점수 고만족
    }

    for _, row in df.iterrows():
        score = row.get(score_col, 50)
        sat = row.get(sat_col, 80) if sat_col else 80
        name = row.get('name', '-')
        dept = row.get('department', '-')

        emp_data = {'name': name, 'department': dept, 'score': score}

        if score >= 80 and sat >= 85:
            clusters['star_performer'].append(emp_data)
        elif score >= 70:
            clusters['steady_performer'].append(emp_data)
        elif score < 60 and sat >= 85:
            clusters['hidden_gem'].append(emp_data)
        elif score >= 80 and sat < 70:
            clusters['burnout_risk'].append(emp_data)
        else:
            clusters['growth_needed'].append(emp_data)

    return clusters


def _trend_analysis(df: pd.DataFrame) -> dict:
    """월별 트렌드 분석"""
    if 'month' not in df.columns:
        return {}

    trend = {}
    for col in ['revenue', 'patient_count', 'patient_satisfaction', 'total_incentive_score']:
        if col in df.columns:
            monthly = df.groupby('month')[col].mean().round(1)
            trend[col] = monthly.to_dict()

    return trend


def _benchmark_analysis(df: pd.DataFrame) -> dict:
    """내부 벤치마크 - 상위 25% vs 하위 25% 비교"""
    if 'total_incentive_score' not in df.columns:
        return {}

    q75 = df['total_incentive_score'].quantile(0.75)
    q25 = df['total_incentive_score'].quantile(0.25)

    top_group = df[df['total_incentive_score'] >= q75]
    bottom_group = df[df['total_incentive_score'] <= q25]

    benchmark = {}
    for col in ['revenue', 'patient_satisfaction', 'attendance_days',
                'training_hours', 'patient_count']:
        if col in df.columns:
            benchmark[col] = {
                'top25_avg': round(top_group[col].mean(), 1),
                'bottom25_avg': round(bottom_group[col].mean(), 1),
                'overall_avg': round(df[col].mean(), 1),
                'gap_pct': round(
                    (top_group[col].mean() - bottom_group[col].mean()) /
                    max(bottom_group[col].mean(), 1) * 100, 1
                )
            }

    return benchmark


def _risk_analysis(df: pd.DataFrame) -> dict:
    """리스크 분석"""
    risks = {
        'high_turnover_risk': [],
        'burnout_risk': [],
        'underperform_risk': [],
        'satisfaction_risk': []
    }

    for _, row in df.iterrows():
        name = row.get('name', '-')
        dept = row.get('department', '-')

        # 이탈 위험: 낮은 점수 + 긴 근속
        score = row.get('total_incentive_score', 70)
        tenure = row.get('tenure_years', 3)
        absent = row.get('absent_count', 0)
        overtime = row.get('overtime_hours', 0)
        sat = row.get('patient_satisfaction', 80)

        risk_info = {'name': name, 'department': dept, 'score': score}

        if score < 65 and tenure > 3:
            risks['high_turnover_risk'].append({**risk_info,
                'reason': f'근속 {tenure}년 대비 낮은 성과점수 ({score}점)'})

        if overtime > 30 and score < 70:
            risks['burnout_risk'].append({**risk_info,
                'reason': f'초과근무 {overtime}h 과다 + 성과 저하'})

        if score < 60:
            risks['underperform_risk'].append({**risk_info,
                'reason': f'전반적 성과 부진 ({score}점)'})

        if sat < 75:
            risks['satisfaction_risk'].append({**risk_info,
                'reason': f'환자만족도 {sat}점 (기준 75점 미만)'})

    return risks


def _kpi_breakdown(df: pd.DataFrame, settings: dict) -> dict:
    """KPI 세부 분석"""
    kpis = {}
    weights = settings.get('weights', {
        'revenue': 40, 'satisfaction': 30, 'attendance': 20, 'eval': 10
    })

    for kpi, weight in weights.items():
        col_map = {
            'revenue': 'achievement_rate',
            'satisfaction': 'patient_satisfaction',
            'attendance': 'attendance_days',
            'eval': 'eval_score'
        }
        col = col_map.get(kpi)
        if col and col in df.columns:
            kpis[kpi] = {
                'weight': weight,
                'avg': round(df[col].mean(), 1),
                'top_dept': df.groupby('department')[col].mean().idxmax()
                            if 'department' in df.columns else '-',
                'distribution': {
                    'excellent': len(df[df[col] >= df[col].quantile(0.75)]),
                    'good': len(df[(df[col] >= df[col].quantile(0.5)) & (df[col] < df[col].quantile(0.75))]),
                    'fair': len(df[(df[col] >= df[col].quantile(0.25)) & (df[col] < df[col].quantile(0.5))]),
                    'poor': len(df[df[col] < df[col].quantile(0.25)])
                }
            }

    return kpis


def _individual_analysis(df: pd.DataFrame, settings: dict) -> dict:
    """개인별 상세 분석"""
    individuals = {}

    for _, row in df.iterrows():
        name = row.get('name', '-')
        score = row.get('total_incentive_score', 0)

        # 각 지표의 백분위 계산
        percentiles = {}
        for col in ['revenue', 'patient_satisfaction', 'attendance_days',
                    'total_incentive_score', 'achievement_rate']:
            if col in df.columns and not pd.isna(row.get(col)):
                val = row[col]
                pct = stats.percentileofscore(df[col].dropna(), val)
                percentiles[col] = round(pct, 0)

        # 강점/약점 식별
        strengths = []
        weaknesses = []
        for col, pct in percentiles.items():
            label_map = {
                'revenue': '매출 실적',
                'patient_satisfaction': '환자만족도',
                'attendance_days': '근태',
                'total_incentive_score': '종합 성과',
                'achievement_rate': '목표달성률'
            }
            label = label_map.get(col, col)
            if pct >= 75:
                strengths.append(f"{label} ({pct:.0f}%ile)")
            elif pct <= 25:
                weaknesses.append(f"{label} ({pct:.0f}%ile)")

        individuals[name] = {
            'score': score,
            'grade': row.get('incentive_grade', '-'),
            'department': row.get('department', '-'),
            'position': row.get('position', '-'),
            'percentiles': percentiles,
            'strengths': strengths,
            'weaknesses': weaknesses,
        }

    return individuals


def _generate_basic_recommendations(df: pd.DataFrame, analysis: dict) -> list:
    """기초 권고사항 생성"""
    recs = []

    summary = analysis.get('summary', {})
    avg_score = summary.get('avg_score', 70)
    avg_satisfaction = summary.get('avg_satisfaction', 80)

    if avg_score < 65:
        recs.append({
            'priority': '높음',
            'category': '전반적 성과',
            'issue': f'전체 평균 인센티브 점수 {avg_score}점으로 낮음',
            'action': '성과 기준 재검토 및 직원 역량 강화 프로그램 도입 필요'
        })

    risk = analysis.get('risk_analysis', {})
    if len(risk.get('high_turnover_risk', [])) > 2:
        recs.append({
            'priority': '높음',
            'category': '직원 유지',
            'issue': f'이탈 위험 직원 {len(risk["high_turnover_risk"])}명 발견',
            'action': '개별 면담 및 맞춤형 동기부여 방안 수립 시급'
        })

    if avg_satisfaction and avg_satisfaction < 80:
        recs.append({
            'priority': '중간',
            'category': '서비스 품질',
            'issue': f'평균 환자만족도 {avg_satisfaction}점 (목표 80점 미만)',
            'action': '서비스 교육 강화 및 만족도 향상 인센티브 연계 검토'
        })

    clusters = analysis.get('performance_clusters', {})
    if len(clusters.get('hidden_gem', [])) > 0:
        recs.append({
            'priority': '중간',
            'category': '인재 발굴',
            'issue': f'숨겨진 인재 {len(clusters["hidden_gem"])}명 (환자만족도 높으나 점수 저평가)',
            'action': '현행 지표 가중치 재검토 및 다면 평가 도입 권장'
        })

    return recs


def get_default_settings() -> dict:
    return {
        'incentive_pool': 10_000_000,
        'grade_ratios': {'S': 0.25, 'A': 0.18, 'B': 0.12, 'C': 0.06, 'D': 0.0},
        'weights': {'revenue': 40, 'satisfaction': 30, 'attendance': 20, 'eval': 10},
        'targets': {
            'achievement_rate': 100,
            'patient_satisfaction': 85,
            'attendance_days': 21
        }
    }
