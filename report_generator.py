"""
보고서 생성 모듈 - 무료/PRO 보고서 HTML 생성
"""

import pandas as pd
import numpy as np
from datetime import datetime
import json


def generate_free_report(df, analysis: dict, hospital_name: str = "병원") -> str:
    """무료 기본 보고서 HTML 생성"""
    summary = analysis.get('summary', {})
    grade_dist = analysis.get('grade_distribution', {})
    top_performers = analysis.get('top_performers', [])
    incentive_calc = analysis.get('incentive_calc', {})
    now = datetime.now().strftime('%Y년 %m월 %d일')

    grade_rows = ''.join([
        f"<tr><td class='grade-{g}'><b>{g}등급</b></td><td>{c}명</td>"
        f"<td>{c/max(summary.get('total_employees',1),1)*100:.1f}%</td></tr>"
        for g, c in sorted(grade_dist.items())
    ])

    top_rows = ''.join([
        f"<tr><td>{i+1}</td><td>{p.get('name','-')}</td>"
        f"<td>{p.get('department','-')}</td>"
        f"<td class='grade-{p.get('incentive_grade','C')}'>{p.get('incentive_grade','C')}</td>"
        f"<td>{p.get('total_incentive_score',0):.1f}점</td></tr>"
        for i, p in enumerate(top_performers)
    ])

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>인센티브 기본 보고서 - {hospital_name}</title>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{ font-family: 'Malgun Gothic', '맑은 고딕', sans-serif; background: #f8fafc; color: #1e293b; }}
  .report-wrap {{ max-width: 900px; margin: 0 auto; padding: 40px 24px; }}
  .report-header {{ background: linear-gradient(135deg, #1e40af, #3b82f6); color: white;
    border-radius: 16px; padding: 40px; margin-bottom: 32px; text-align: center; }}
  .report-header h1 {{ font-size: 1.8rem; margin-bottom: 8px; }}
  .report-header p {{ opacity: 0.85; font-size: 0.95rem; }}
  .badge-free {{ background: rgba(255,255,255,0.2); border: 1px solid rgba(255,255,255,0.4);
    border-radius: 20px; padding: 4px 16px; font-size: 0.8rem; display: inline-block; margin-top: 12px; }}
  .section {{ background: white; border-radius: 12px; padding: 28px; margin-bottom: 24px;
    box-shadow: 0 1px 8px rgba(0,0,0,0.06); }}
  .section h2 {{ font-size: 1.1rem; color: #1e40af; border-left: 4px solid #3b82f6;
    padding-left: 12px; margin-bottom: 20px; }}
  .metrics-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }}
  .metric {{ background: #f1f5f9; border-radius: 10px; padding: 20px; text-align: center; }}
  .metric .val {{ font-size: 2rem; font-weight: 700; color: #1e40af; }}
  .metric .lbl {{ font-size: 0.8rem; color: #64748b; margin-top: 4px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.9rem; }}
  th {{ background: #f1f5f9; padding: 10px 14px; text-align: left; color: #475569; font-weight: 600; }}
  td {{ padding: 10px 14px; border-bottom: 1px solid #f1f5f9; }}
  tr:hover td {{ background: #f8fafc; }}
  .grade-S {{ color: #7c3aed; font-weight: 700; }}
  .grade-A {{ color: #059669; font-weight: 700; }}
  .grade-B {{ color: #2563eb; font-weight: 700; }}
  .grade-C {{ color: #d97706; font-weight: 700; }}
  .grade-D {{ color: #dc2626; font-weight: 700; }}
  .pro-blur {{ position: relative; }}
  .pro-blur .blur-content {{ filter: blur(6px); user-select: none; pointer-events: none; }}
  .pro-overlay {{ position: absolute; top: 50%; left: 50%; transform: translate(-50%,-50%);
    background: linear-gradient(135deg, #7c3aed, #a78bfa);
    color: white; border-radius: 12px; padding: 20px 32px; text-align: center;
    box-shadow: 0 8px 32px rgba(124,58,237,0.4); }}
  .footer {{ text-align: center; color: #94a3b8; font-size: 0.8rem; margin-top: 32px; }}
</style>
</head>
<body>
<div class="report-wrap">
  <div class="report-header">
    <h1>🏥 {hospital_name}</h1>
    <p>직원 인센티브 성과 보고서</p>
    <p style="margin-top:6px;font-size:0.85rem;opacity:0.7">{now} 생성</p>
    <span class="badge-free">📋 무료 기본 보고서</span>
  </div>

  <!-- 핵심 지표 -->
  <div class="section">
    <h2>📊 핵심 성과 지표</h2>
    <div class="metrics-grid">
      <div class="metric">
        <div class="val">{summary.get('total_employees', 0)}명</div>
        <div class="lbl">총 직원 수</div>
      </div>
      <div class="metric">
        <div class="val">{summary.get('avg_score', 0):.1f}점</div>
        <div class="lbl">평균 인센티브 점수</div>
      </div>
      <div class="metric">
        <div class="val">{summary.get('avg_satisfaction', '-')}</div>
        <div class="lbl">평균 환자만족도</div>
      </div>
    </div>
  </div>

  <!-- 등급 분포 -->
  <div class="section">
    <h2>🏆 인센티브 등급 분포</h2>
    <table>
      <thead><tr><th>등급</th><th>인원</th><th>비율</th></tr></thead>
      <tbody>{grade_rows}</tbody>
    </table>
  </div>

  <!-- 상위 직원 -->
  <div class="section">
    <h2>⭐ 성과 상위 5명</h2>
    <table>
      <thead><tr><th>순위</th><th>이름</th><th>부서</th><th>등급</th><th>점수</th></tr></thead>
      <tbody>{top_rows}</tbody>
    </table>
  </div>

  <!-- PRO 잠금 섹션 -->
  <div class="section pro-blur">
    <h2>🤖 AI 종합 진단 및 전략 방향</h2>
    <div class="blur-content">
      <p>이 섹션에는 GPT-4o, Gemini Pro, Claude의 종합 진단 결과가 포함됩니다.</p>
      <p>부서별 심층 분석, 이탈 위험 예측, 6개월 실행 로드맵, 개인별 코칭 방향이 제공됩니다.</p>
      <p>✦ 전략적 과제 3가지 ✦ 단계별 실행 계획 ✦ ROI 분석 ✦ 비금전적 인센티브 설계안</p>
    </div>
    <div class="pro-overlay">
      <div style="font-size:1.4rem;margin-bottom:8px">💎 PRO 전용</div>
      <div style="font-size:0.9rem;opacity:0.9">업그레이드 후 AI 정밀 진단 이용 가능</div>
    </div>
  </div>

  <div class="footer">
    MediIncentive Pro | 병원 인센티브 관리 시스템 | 무료 보고서
  </div>
</div>
</body>
</html>"""


def generate_pro_report(df, analysis: dict, ai_result: dict,
                        settings: dict, hospital_name: str = "병원") -> str:
    """PRO 전문 보고서 HTML 생성"""
    summary = analysis.get('summary', {})
    grade_dist = analysis.get('grade_distribution', {})
    top_performers = analysis.get('top_performers', [])
    bottom_performers = analysis.get('bottom_performers', [])
    dept_stats = analysis.get('department_stats', [])
    risks = analysis.get('risk_analysis', {})
    benchmarks = analysis.get('benchmarks', {})
    clusters = analysis.get('performance_clusters', {})
    recs = analysis.get('recommendations', [])
    incentive_calc = analysis.get('incentive_calc', {})
    kpi = analysis.get('kpi_breakdown', {})
    now = datetime.now().strftime('%Y년 %m월 %d일 %H:%M')

    # AI 분석 섹션 빌드
    ai_sections = _build_ai_sections(ai_result)

    # 부서별 통계 테이블
    dept_rows = ''
    if dept_stats:
        for d in dept_stats[:8]:
            name = d.get('department', '-')
            score = d.get('total_incentive_score_mean', '-')
            rev = d.get('revenue_sum', 0)
            sat = d.get('patient_satisfaction_mean', '-')
            cnt = d.get('total_incentive_score_count', 0)
            dept_rows += (
                f"<tr><td><b>{name}</b></td><td>{cnt}명</td>"
                f"<td>{score if score == '-' else f'{score:.1f}점'}</td>"
                f"<td>{sat if sat == '-' else f'{sat:.1f}점'}</td>"
                f"<td>{rev if rev == 0 else f'{rev:,.0f}원'}</td></tr>"
            )

    # 리스크 섹션
    risk_html = _build_risk_html(risks)

    # 클러스터 섹션
    cluster_html = _build_cluster_html(clusters)

    # 벤치마크 섹션
    benchmark_html = _build_benchmark_html(benchmarks)

    # 인센티브 계산 테이블
    incentive_rows = ''
    for emp in incentive_calc.get('by_employee', [])[:20]:
        incentive_rows += (
            f"<tr>"
            f"<td>{emp.get('name','-')}</td>"
            f"<td>{emp.get('department','-')}</td>"
            f"<td class='grade-{emp.get('grade','C')}'>{emp.get('grade','C')}</td>"
            f"<td>{emp.get('score',0):.1f}점</td>"
            f"<td>{emp.get('incentive_ratio',0)*100:.0f}%</td>"
            f"<td><b>{emp.get('incentive_amount',0):,.0f}원</b></td>"
            f"</tr>"
        )

    # 권고사항
    rec_html = ''
    for r in recs:
        priority_color = '#dc2626' if r.get('priority') == '높음' else '#d97706'
        rec_html += f"""
        <div class="rec-item">
          <div class="rec-header">
            <span class="rec-priority" style="background:{priority_color}">{r.get('priority','중간')}</span>
            <span class="rec-category">{r.get('category','')}</span>
          </div>
          <div class="rec-issue">⚠️ {r.get('issue','')}</div>
          <div class="rec-action">💡 {r.get('action','')}</div>
        </div>"""

    total_budget = incentive_calc.get('total_budget', 0)

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>인센티브 전문 보고서 - {hospital_name}</title>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{ font-family: 'Malgun Gothic', '맑은 고딕', sans-serif;
    background: #0f172a; color: #e2e8f0; }}
  .report-wrap {{ max-width: 1000px; margin: 0 auto; padding: 40px 24px; }}

  /* 헤더 */
  .report-header {{ background: linear-gradient(135deg, #4f46e5, #7c3aed, #a21caf);
    border-radius: 20px; padding: 48px 40px; margin-bottom: 32px;
    position: relative; overflow: hidden; }}
  .report-header::before {{ content: ''; position: absolute; top: -60px; right: -60px;
    width: 200px; height: 200px; border-radius: 50%;
    background: rgba(255,255,255,0.05); }}
  .report-header h1 {{ font-size: 2rem; font-weight: 800; margin-bottom: 8px; }}
  .report-header .subtitle {{ opacity: 0.85; font-size: 1rem; margin-bottom: 16px; }}
  .badge-pro {{ background: rgba(255,255,255,0.15); border: 1px solid rgba(255,255,255,0.3);
    border-radius: 20px; padding: 5px 18px; font-size: 0.85rem;
    display: inline-block; }}
  .meta {{ margin-top: 16px; font-size: 0.8rem; opacity: 0.7; }}

  /* 섹션 */
  .section {{ background: #1e293b; border-radius: 16px; padding: 28px 32px;
    margin-bottom: 24px; border: 1px solid rgba(255,255,255,0.06); }}
  .section h2 {{ font-size: 1.1rem; color: #a78bfa; margin-bottom: 20px;
    display: flex; align-items: center; gap: 8px; }}
  .section h2::after {{ content: ''; flex: 1; height: 1px; background: rgba(167,139,250,0.2); }}

  /* 지표 카드 */
  .metrics-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }}
  .metric {{ background: linear-gradient(135deg, #1e3a5f, #1e293b);
    border: 1px solid rgba(59,130,246,0.3); border-radius: 12px;
    padding: 20px; text-align: center; }}
  .metric .val {{ font-size: 2rem; font-weight: 800; color: #60a5fa; }}
  .metric .lbl {{ font-size: 0.78rem; color: #94a3b8; margin-top: 4px; }}
  .metric .sub {{ font-size: 0.72rem; color: #475569; margin-top: 2px; }}

  /* 테이블 */
  table {{ width: 100%; border-collapse: collapse; font-size: 0.88rem; }}
  th {{ background: #0f172a; padding: 10px 14px; text-align: left;
    color: #94a3b8; font-weight: 600; font-size: 0.8rem; }}
  td {{ padding: 10px 14px; border-bottom: 1px solid rgba(255,255,255,0.05); }}
  tr:hover td {{ background: rgba(255,255,255,0.03); }}

  /* 등급 색상 */
  .grade-S {{ color: #c084fc; font-weight: 800; }}
  .grade-A {{ color: #34d399; font-weight: 700; }}
  .grade-B {{ color: #60a5fa; font-weight: 700; }}
  .grade-C {{ color: #fbbf24; font-weight: 700; }}
  .grade-D {{ color: #f87171; font-weight: 700; }}

  /* AI 분석 */
  .ai-provider {{ background: #0f172a; border-radius: 12px;
    border: 1px solid rgba(255,255,255,0.08); margin-bottom: 20px; overflow: hidden; }}
  .ai-provider-header {{ padding: 16px 20px; display: flex; align-items: center;
    gap: 10px; border-bottom: 1px solid rgba(255,255,255,0.06); }}
  .ai-provider-body {{ padding: 20px; font-size: 0.88rem; line-height: 1.8;
    color: #cbd5e1; }}
  .ai-provider-body h2, .ai-provider-body h3 {{
    color: #a78bfa; margin: 16px 0 8px; font-size: 1rem; }}
  .ai-provider-body h3 {{ color: #60a5fa; font-size: 0.95rem; }}
  .ai-provider-body ul {{ margin-left: 20px; }}
  .ai-provider-body li {{ margin-bottom: 4px; }}
  .ai-provider-body table {{ margin: 12px 0; }}
  .ai-provider-body th {{ background: #1e293b; }}
  .ai-provider-body strong {{ color: #e2e8f0; }}
  .ai-provider-body hr {{ border: none; border-top: 1px solid rgba(255,255,255,0.1); margin: 16px 0; }}
  .demo-badge {{ background: #374151; color: #9ca3af;
    font-size: 0.72rem; padding: 2px 8px; border-radius: 4px; }}

  /* 리스크 */
  .risk-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px; }}
  .risk-card {{ background: #0f172a; border-radius: 10px; padding: 16px;
    border-left: 3px solid; }}
  .risk-high {{ border-color: #ef4444; }}
  .risk-medium {{ border-color: #f59e0b; }}
  .risk-card h4 {{ font-size: 0.85rem; margin-bottom: 8px; }}
  .risk-item {{ font-size: 0.8rem; color: #94a3b8; padding: 4px 0;
    border-bottom: 1px solid rgba(255,255,255,0.05); }}

  /* 클러스터 */
  .cluster-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }}
  .cluster-card {{ background: #0f172a; border-radius: 10px; padding: 16px; text-align: center; }}
  .cluster-icon {{ font-size: 1.8rem; margin-bottom: 8px; }}
  .cluster-count {{ font-size: 1.4rem; font-weight: 700; color: #60a5fa; }}
  .cluster-label {{ font-size: 0.78rem; color: #94a3b8; margin-top: 4px; }}

  /* 권고사항 */
  .rec-item {{ background: #0f172a; border-radius: 10px; padding: 16px;
    margin-bottom: 12px; border: 1px solid rgba(255,255,255,0.06); }}
  .rec-header {{ display: flex; gap: 8px; align-items: center; margin-bottom: 8px; }}
  .rec-priority {{ color: white; font-size: 0.75rem; padding: 3px 10px;
    border-radius: 10px; font-weight: 600; }}
  .rec-category {{ color: #94a3b8; font-size: 0.82rem; }}
  .rec-issue {{ color: #fbbf24; font-size: 0.85rem; margin-bottom: 6px; }}
  .rec-action {{ color: #86efac; font-size: 0.85rem; }}

  /* 벤치마크 */
  .bench-row {{ display: flex; align-items: center; gap: 12px;
    padding: 10px 0; border-bottom: 1px solid rgba(255,255,255,0.05); }}
  .bench-label {{ width: 120px; font-size: 0.82rem; color: #94a3b8; flex-shrink: 0; }}
  .bench-bar-wrap {{ flex: 1; background: #0f172a; border-radius: 4px; height: 8px; }}
  .bench-bar-top {{ background: #34d399; border-radius: 4px; height: 8px; }}
  .bench-bar-bot {{ background: #f87171; border-radius: 4px; height: 8px; }}
  .bench-val {{ width: 60px; text-align: right; font-size: 0.8rem; color: #e2e8f0; }}

  /* 페이지 구분 */
  .page-break {{ border: none; border-top: 1px dashed rgba(255,255,255,0.1);
    margin: 32px 0; }}

  /* 종합 요약 */
  .synthesis-box {{ background: linear-gradient(135deg, #1e1b4b, #1e293b);
    border: 1px solid rgba(167,139,250,0.3); border-radius: 14px; padding: 24px; }}
  .action-item {{ display: flex; gap: 12px; align-items: flex-start;
    padding: 10px 0; border-bottom: 1px solid rgba(255,255,255,0.05); }}
  .action-num {{ background: #4f46e5; color: white; border-radius: 50%;
    width: 24px; height: 24px; display: flex; align-items: center; justify-content: center;
    font-size: 0.78rem; font-weight: 700; flex-shrink: 0; }}
  .action-text {{ font-size: 0.85rem; }}
  .action-text .timeline {{ color: #a78bfa; font-size: 0.78rem; margin-top: 3px; }}

  .footer {{ text-align: center; color: #475569; font-size: 0.78rem;
    margin-top: 40px; padding-top: 24px;
    border-top: 1px solid rgba(255,255,255,0.06); }}
</style>
</head>
<body>
<div class="report-wrap">

  <!-- 헤더 -->
  <div class="report-header">
    <h1>🏥 {hospital_name}</h1>
    <div class="subtitle">직원 인센티브 종합 성과 분석 보고서</div>
    <span class="badge-pro">💎 PRO 전문 보고서</span>
    <div class="meta">생성일시: {now} &nbsp;|&nbsp;
      분석 AI: GPT-4o · Gemini 1.5 Pro · Claude 3.5 Sonnet</div>
  </div>

  <!-- 핵심 지표 -->
  <div class="section">
    <h2>📊 핵심 성과 지표</h2>
    <div class="metrics-grid">
      <div class="metric">
        <div class="val">{summary.get('total_employees', 0)}명</div>
        <div class="lbl">총 직원 수</div>
        <div class="sub">{summary.get('dept_count', 0)}개 부서</div>
      </div>
      <div class="metric">
        <div class="val">{summary.get('avg_score', 0):.1f}점</div>
        <div class="lbl">평균 인센티브 점수</div>
        <div class="sub">편차 ±{summary.get('score_std', 0):.1f}</div>
      </div>
      <div class="metric">
        <div class="val">{summary.get('avg_satisfaction', 0) or '-'}</div>
        <div class="lbl">평균 환자만족도</div>
      </div>
      <div class="metric">
        <div class="val">{total_budget:,.0f}</div>
        <div class="lbl">월 인센티브 총액(원)</div>
      </div>
    </div>
  </div>

  <!-- 부서별 분석 -->
  <div class="section">
    <h2>🏢 부서별 성과 분석</h2>
    <table>
      <thead><tr><th>부서</th><th>인원</th><th>평균 점수</th>
        <th>환자만족도</th><th>총 매출</th></tr></thead>
      <tbody>{dept_rows if dept_rows else '<tr><td colspan="5" style="text-align:center;color:#64748b">부서 데이터 없음</td></tr>'}</tbody>
    </table>
  </div>

  <!-- 인센티브 등급 및 금액 -->
  <div class="section">
    <h2>💰 인센티브 등급 및 지급액</h2>
    <table>
      <thead><tr><th>직원명</th><th>부서</th><th>등급</th>
        <th>점수</th><th>지급률</th><th>인센티브액</th></tr></thead>
      <tbody>{incentive_rows if incentive_rows else '<tr><td colspan="6" style="text-align:center;color:#64748b">데이터 없음</td></tr>'}</tbody>
    </table>
    <div style="text-align:right;margin-top:12px;color:#a78bfa;font-weight:700;font-size:0.95rem">
      총 지급 예산: {total_budget:,.0f}원
    </div>
  </div>

  <!-- 성과 군집 분석 -->
  <div class="section">
    <h2>👥 성과 군집 분석</h2>
    {cluster_html}
  </div>

  <!-- 리스크 분석 -->
  <div class="section">
    <h2>⚠️ 리스크 분석</h2>
    {risk_html}
  </div>

  <!-- 벤치마크 -->
  <div class="section">
    <h2>📏 내부 벤치마크 (상위 25% vs 하위 25%)</h2>
    {benchmark_html}
  </div>

  <hr class="page-break">

  <!-- AI 분석 섹션 -->
  <div class="section">
    <h2>🤖 멀티 AI 정밀 진단</h2>
    {ai_sections}
  </div>

  <!-- 통합 권고사항 -->
  <div class="section">
    <h2>🎯 우선순위 권고사항</h2>
    {rec_html if rec_html else '<p style="color:#64748b">분석된 권고사항이 없습니다.</p>'}
  </div>

  <!-- 즉시 실행 과제 -->
  {_build_action_items_html(ai_result)}

  <div class="footer">
    <p>MediIncentive Pro | 병원 인센티브 관리 시스템 | PRO 전문 보고서</p>
    <p style="margin-top:4px">본 보고서는 AI 분석 결과를 포함하며 경영 의사결정의 참고 자료로 활용하십시오.</p>
  </div>
</div>
</body>
</html>"""


# ─────────────────────────────────────────────
# 내부 헬퍼 함수
# ─────────────────────────────────────────────
def _build_ai_sections(ai_result: dict) -> str:
    if not ai_result:
        return '<p style="color:#64748b">AI 분석 결과가 없습니다. AI 정밀 진단을 먼저 실행하세요.</p>'

    provider_colors = {
        'gpt4': '#10b981', 'gemini': '#3b82f6', 'claude': '#f59e0b'
    }
    html = ''

    individual = ai_result.get('individual', {})
    for provider_key, data in individual.items():
        color = provider_colors.get(provider_key, '#a78bfa')
        icon = data.get('icon', '🤖')
        name = data.get('provider', provider_key)
        is_demo = data.get('is_demo', False)
        result = data.get('result', {})
        analysis_text = result.get('main_analysis', '분석 결과 없음')

        # 마크다운 → HTML 간단 변환
        analysis_html = _md_to_html(analysis_text)

        demo_badge = '<span class="demo-badge">데모 결과</span>' if is_demo else ''

        html += f"""
        <div class="ai-provider">
          <div class="ai-provider-header" style="background:linear-gradient(90deg,{color}22,transparent)">
            <span style="font-size:1.4rem">{icon}</span>
            <span style="font-weight:700;color:{color}">{name}</span>
            {demo_badge}
          </div>
          <div class="ai-provider-body">{analysis_html}</div>
        </div>"""

    # 통합 종합
    synthesis = ai_result.get('synthesis', {})
    if synthesis:
        exec_summary = _md_to_html(synthesis.get('executive_summary', ''))
        consensus = synthesis.get('consensus_points', [])
        consensus_html = ''.join([f'<li>{c}</li>' for c in consensus])

        html += f"""
        <div class="synthesis-box" style="margin-top:20px">
          <h3 style="color:#a78bfa;margin-bottom:16px">🔮 멀티 AI 통합 종합 결론</h3>
          <div style="font-size:0.88rem;line-height:1.8;color:#cbd5e1">
            {exec_summary}
          </div>
          <div style="margin-top:16px">
            <h4 style="color:#60a5fa;margin-bottom:8px;font-size:0.9rem">✅ 3개 AI 공통 권고사항</h4>
            <ul style="margin-left:20px;font-size:0.85rem;color:#94a3b8;line-height:1.8">
              {consensus_html}
            </ul>
          </div>
        </div>"""

    return html


def _build_action_items_html(ai_result: dict) -> str:
    if not ai_result:
        return ''

    synthesis = ai_result.get('synthesis', {})
    action_items = synthesis.get('action_items', [])
    if not action_items:
        return ''

    items_html = ''
    for item in action_items:
        items_html += f"""
        <div class="action-item">
          <div class="action-num">{item.get('priority', '')}</div>
          <div class="action-text">
            <div>{item.get('action', '')}</div>
            <div class="timeline">⏱ {item.get('timeline', '')} | 담당: {item.get('owner', '')}</div>
          </div>
        </div>"""

    return f"""
    <div class="section">
      <h2>🚀 즉시 실행 액션 아이템</h2>
      <div class="synthesis-box">
        {items_html}
      </div>
    </div>"""


def _build_risk_html(risks: dict) -> str:
    risk_config = {
        'high_turnover_risk': ('🚨 이탈 위험', 'risk-high'),
        'burnout_risk': ('🔥 번아웃 위험', 'risk-high'),
        'underperform_risk': ('📉 저성과 위험', 'risk-medium'),
        'satisfaction_risk': ('😟 만족도 위험', 'risk-medium'),
    }
    html = '<div class="risk-grid">'
    for key, (label, cls) in risk_config.items():
        items = risks.get(key, [])
        items_html = ''.join([
            f'<div class="risk-item">• {i.get("name","-")} ({i.get("department","-")}): {i.get("reason","")}</div>'
            for i in items[:4]
        ])
        count_color = '#ef4444' if items else '#334155'
        html += f"""
        <div class="risk-card {cls}">
          <h4>{label} <span style="color:{count_color}">({len(items)}명)</span></h4>
          {items_html if items_html else '<div class="risk-item" style="color:#475569">해당 없음</div>'}
        </div>"""
    html += '</div>'
    return html


def _build_cluster_html(clusters: dict) -> str:
    config = {
        'star_performer': ('⭐', '스타 직원', '#c084fc'),
        'steady_performer': ('🔄', '안정 직원', '#34d399'),
        'growth_needed': ('🌱', '성장 필요', '#fbbf24'),
        'burnout_risk': ('🔥', '번아웃 위험', '#f87171'),
        'hidden_gem': ('💎', '숨겨진 인재', '#60a5fa'),
    }
    html = '<div class="cluster-grid">'
    for key, (icon, label, color) in config.items():
        members = clusters.get(key, [])
        html += f"""
        <div class="cluster-card">
          <div class="cluster-icon">{icon}</div>
          <div class="cluster-count" style="color:{color}">{len(members)}명</div>
          <div class="cluster-label">{label}</div>
        </div>"""
    html += '</div>'
    return html


def _build_benchmark_html(benchmarks: dict) -> str:
    if not benchmarks:
        return '<p style="color:#64748b">벤치마크 데이터 없음 (revenue, patient_satisfaction 컬럼 필요)</p>'

    label_map = {
        'revenue': '매출액', 'patient_satisfaction': '환자만족도',
        'attendance_days': '출근일수', 'training_hours': '교육시간',
        'patient_count': '진료건수'
    }
    html = ''
    for col, data in benchmarks.items():
        label = label_map.get(col, col)
        top = data.get('top25_avg', 0)
        bot = data.get('bottom25_avg', 0)
        overall = data.get('overall_avg', 0)
        gap = data.get('gap_pct', 0)
        max_val = max(top, bot, 1)
        top_pct = int(top / max_val * 100)
        bot_pct = int(bot / max_val * 100)
        html += f"""
        <div class="bench-row">
          <div class="bench-label">{label}</div>
          <div style="flex:1">
            <div style="display:flex;align-items:center;gap:8px;margin-bottom:4px">
              <span style="font-size:0.72rem;color:#34d399;width:50px">상위 25%</span>
              <div class="bench-bar-wrap"><div class="bench-bar-top" style="width:{top_pct}%"></div></div>
              <span class="bench-val">{top:.1f}</span>
            </div>
            <div style="display:flex;align-items:center;gap:8px">
              <span style="font-size:0.72rem;color:#f87171;width:50px">하위 25%</span>
              <div class="bench-bar-wrap"><div class="bench-bar-bot" style="width:{bot_pct}%"></div></div>
              <span class="bench-val">{bot:.1f}</span>
            </div>
          </div>
          <div style="font-size:0.78rem;color:#a78bfa;width:70px;text-align:right">
            격차 {gap:.0f}%
          </div>
        </div>"""
    return html


def _md_to_html(text: str) -> str:
    """간단한 마크다운 → HTML 변환"""
    import re
    if not text:
        return ''

    # 헤딩
    text = re.sub(r'^## (.+)$', r'<h2>\1</h2>', text, flags=re.MULTILINE)
    text = re.sub(r'^### (.+)$', r'<h3>\1</h3>', text, flags=re.MULTILINE)
    text = re.sub(r'^#### (.+)$', r'<h4 style="color:#94a3b8;margin:12px 0 6px">\1</h4>', text, flags=re.MULTILINE)

    # 볼드/이탤릭
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'\*(.+?)\*', r'<em>\1</em>', text)

    # 수평선
    text = re.sub(r'^---+$', r'<hr>', text, flags=re.MULTILINE)

    # 테이블 (간단 처리)
    lines = text.split('\n')
    result = []
    in_table = False
    for line in lines:
        if '|' in line and not line.strip().startswith('<!--'):
            if not in_table:
                result.append('<table><tbody>')
                in_table = True
            if re.match(r'^\|[\s\-|]+\|$', line.strip()):
                continue
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            is_header = result and '<tbody>' in result[-1]
            tag = 'th' if is_header else 'td'
            row = ''.join([f'<{tag}>{c}</{tag}>' for c in cells])
            result.append(f'<tr>{row}</tr>')
        else:
            if in_table:
                result.append('</tbody></table>')
                in_table = False
            result.append(line)
    if in_table:
        result.append('</tbody></table>')
    text = '\n'.join(result)

    # 리스트
    text = re.sub(r'^- (.+)$', r'<li>\1</li>', text, flags=re.MULTILINE)
    text = re.sub(r'^(\d+)\. (.+)$', r'<li>\2</li>', text, flags=re.MULTILINE)

    # 줄바꿈 → <p>
    paragraphs = text.split('\n\n')
    final = []
    for p in paragraphs:
        p = p.strip()
        if not p:
            continue
        if p.startswith('<h') or p.startswith('<table') or p.startswith('<hr') or p.startswith('<li'):
            final.append(p)
        else:
            p = p.replace('\n', '<br>')
            final.append(f'<p>{p}</p>')
    return '\n'.join(final)
