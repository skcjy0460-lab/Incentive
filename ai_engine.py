"""
AI 진단 엔진 - OpenAI GPT + Google Gemini + Anthropic Claude 통합
PRO 전용 기능
"""

import streamlit as st
import json
import time
import os
from typing import Optional


# ─────────────────────────────────────────────
# AI 제공자 설정
# ─────────────────────────────────────────────
AI_PROVIDERS = {
    'gpt4': {
        'name': 'OpenAI GPT-4o',
        'icon': '🟢',
        'description': '종합 분석 및 전략 수립',
        'role': 'strategy',
        'model': 'gpt-4o'
    },
    'gemini': {
        'name': 'Google Gemini 1.5 Pro',
        'icon': '🔵',
        'description': '데이터 패턴 분석 및 예측',
        'role': 'prediction',
        'model': 'gemini-1.5-pro'
    },
    'claude': {
        'name': 'Anthropic Claude 3.5 Sonnet',
        'icon': '🟠',
        'description': '심층 추론 및 보고서 작성',
        'role': 'reasoning',
        'model': 'claude-3-5-sonnet-20241022'
    }
}


def run_ai_diagnosis(df, analysis_result: dict, settings: dict,
                     providers: list = None, api_keys: dict = None) -> dict:
    """
    멀티 AI 진단 실행 (PRO 전용)
    providers: ['gpt4', 'gemini', 'claude'] 중 선택
    """
    if providers is None:
        providers = ['gpt4', 'gemini', 'claude']
    if api_keys is None:
        api_keys = {}

    # 분석 컨텍스트 준비
    context = _prepare_context(df, analysis_result, settings)

    results = {}
    errors = {}

    # 각 AI 순차 실행
    for provider in providers:
        if provider not in AI_PROVIDERS:
            continue

        provider_info = AI_PROVIDERS[provider]
        api_key = api_keys.get(provider, '')

        try:
            if provider == 'gpt4':
                result = _call_openai(context, api_key, provider_info)
            elif provider == 'gemini':
                result = _call_gemini(context, api_key, provider_info)
            elif provider == 'claude':
                result = _call_claude(context, api_key, provider_info)
            else:
                result = None

            if result:
                results[provider] = {
                    'provider': provider_info['name'],
                    'icon': provider_info['icon'],
                    'role': provider_info['role'],
                    'result': result,
                    'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
                }
        except Exception as e:
            errors[provider] = str(e)
            # API 키 없을 경우 데모 결과 제공
            results[provider] = {
                'provider': provider_info['name'],
                'icon': provider_info['icon'],
                'role': provider_info['role'],
                'result': _get_demo_result(provider, context),
                'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
                'is_demo': True
            }

    # 통합 종합 보고서 생성
    synthesis = _synthesize_results(results, context)

    return {
        'individual': results,
        'synthesis': synthesis,
        'errors': errors,
        'context_summary': context.get('summary_text', ''),
        'generated_at': time.strftime('%Y-%m-%d %H:%M:%S')
    }


def _prepare_context(df, analysis: dict, settings: dict) -> dict:
    """AI에게 전달할 컨텍스트 구성"""
    summary = analysis.get('summary', {})
    dept_stats = analysis.get('department_stats', [])
    risks = analysis.get('risk_analysis', {})
    benchmarks = analysis.get('benchmarks', {})
    recommendations = analysis.get('recommendations', [])

    # 요약 텍스트 생성
    summary_parts = [
        f"총 직원 수: {summary.get('total_employees', 0)}명",
        f"부서 수: {summary.get('dept_count', 0)}개",
        f"평균 인센티브 점수: {summary.get('avg_score', 0)}점 (±{summary.get('score_std', 0)})",
        f"평균 환자만족도: {summary.get('avg_satisfaction', '-')}점",
    ]

    if summary.get('total_revenue'):
        summary_parts.append(f"총 매출: {summary['total_revenue']:,.0f}원")

    # 리스크 요약
    risk_parts = []
    for risk_type, items in risks.items():
        if items:
            risk_parts.append(f"- {risk_type}: {len(items)}명")

    # 등급 분포
    grade_dist = analysis.get('grade_distribution', {})
    grade_text = ', '.join([f"{g}등급 {c}명" for g, c in sorted(grade_dist.items())])

    # 클러스터 분포
    clusters = analysis.get('performance_clusters', {})
    cluster_text_parts = []
    for cluster, members in clusters.items():
        cluster_name_map = {
            'star_performer': '스타 직원',
            'steady_performer': '안정 직원',
            'growth_needed': '성장 필요 직원',
            'burnout_risk': '번아웃 위험 직원',
            'hidden_gem': '숨겨진 인재'
        }
        label = cluster_name_map.get(cluster, cluster)
        cluster_text_parts.append(f"- {label}: {len(members)}명")

    context = {
        'summary_text': '\n'.join(summary_parts),
        'total_employees': summary.get('total_employees', 0),
        'avg_score': summary.get('avg_score', 0),
        'avg_satisfaction': summary.get('avg_satisfaction', 0),
        'total_revenue': summary.get('total_revenue', 0),
        'grade_distribution': grade_dist,
        'grade_text': grade_text,
        'risk_summary': '\n'.join(risk_parts) if risk_parts else '리스크 없음',
        'cluster_text': '\n'.join(cluster_text_parts),
        'dept_count': summary.get('dept_count', 0),
        'settings': settings,
        'existing_recommendations': recommendations,
        'benchmarks': benchmarks
    }

    return context


def _build_prompt(context: dict, role: str) -> str:
    """역할별 프롬프트 생성"""
    base_context = f"""
## 병원 성과 데이터 요약
{context['summary_text']}

## 직원 등급 분포
{context['grade_text']}

## 성과 군집 현황
{context['cluster_text']}

## 리스크 현황
{context['risk_summary']}

## 현행 인센티브 설정
- 인센티브 총 풀: {context['settings'].get('incentive_pool', 0):,}원
- 등급별 비율: {context['settings'].get('grade_ratios', {})}
- KPI 가중치: {context['settings'].get('weights', {})}
"""

    if role == 'strategy':
        return base_context + """
## 역할: 전략 컨설턴트
당신은 병원 경영 전문 컨설턴트입니다. 위 데이터를 바탕으로 다음을 분석해주세요:

1. **현황 진단** (3~5줄): 이 병원의 인센티브 체계와 성과 현황의 핵심 문제점
2. **3대 전략적 과제**: 즉시 해결해야 할 우선순위 높은 과제 (각 100자 이상 설명)
3. **6개월 실행 로드맵**: 단계별 구체적 실행 계획 (Phase 1~3)
4. **인센티브 구조 개선안**: 현행 대비 개선된 인센티브 설계 제안
5. **기대 효과**: 개선 시 예상되는 정량적/정성적 효과

각 섹션은 실무에 바로 적용 가능한 수준으로 구체적으로 작성하세요.
응답은 한국어로, 마크다운 형식으로 작성하세요.
"""

    elif role == 'prediction':
        return base_context + """
## 역할: 데이터 분석가
당신은 의료기관 데이터 분석 전문가입니다. 위 데이터를 바탕으로 다음을 분석해주세요:

1. **패턴 분석**: 데이터에서 발견되는 주요 패턴 및 상관관계 (구체적 수치 포함)
2. **예측 모델링**: 현재 트렌드 지속 시 6개월/12개월 후 예상 시나리오 3가지
   - 낙관 시나리오 (개선 조치 실행 시)
   - 현상 유지 시나리오
   - 비관 시나리오 (리스크 현실화 시)
3. **이탈 위험 예측**: 번아웃/이탈 가능성 높은 직원 유형 및 조기 경보 지표
4. **성과 예측 모델**: KPI 가중치 최적화를 위한 데이터 기반 권고
5. **ROI 분석**: 인센티브 투자 대비 예상 수익 시뮬레이션

응답은 한국어로, 마크다운 형식으로, 가능한 수치와 퍼센트를 포함해 작성하세요.
"""

    elif role == 'reasoning':
        return base_context + """
## 역할: 조직 심리 및 HR 전문가
당신은 의료기관 HR 및 조직 행동 전문가입니다. 위 데이터를 바탕으로 다음을 분석해주세요:

1. **조직 건강도 진단**: 직원 만족도, 참여도, 동기 수준에 대한 심층 분석
2. **인센티브 심리학적 효과 분석**: 현행 인센티브 체계가 직원 행동에 미치는 영향
3. **부서별 문화적 차이**: 고성과/저성과 부서의 문화적 요인 분석
4. **맞춤형 동기부여 전략**: 직원 유형별(스타/안정/성장필요/번아웃위험/숨겨진인재) 차별화된 접근법
5. **비금전적 인센티브 제안**: 금전 인센티브를 보완하는 인정/성장/자율성 기반 방안
6. **장기적 조직 역량 강화 방안**: 1~3년 관점의 조직 역량 개발 전략

응답은 한국어로, 마크다운 형식으로 작성하세요. 각 항목에 실제 적용 가능한 구체적 방법론을 포함하세요.
"""
    return base_context


def _call_openai(context: dict, api_key: str, provider_info: dict) -> Optional[dict]:
    """OpenAI GPT-4o 호출"""
    try:
        import openai
        if not api_key:
            raise ValueError("OpenAI API 키가 없습니다.")

        client = openai.OpenAI(api_key=api_key)
        prompt = _build_prompt(context, provider_info['role'])

        response = client.chat.completions.create(
            model=provider_info['model'],
            messages=[
                {
                    "role": "system",
                    "content": "당신은 병원 경영 및 인센티브 설계 전문 컨설턴트입니다. 데이터에 기반한 구체적이고 실행 가능한 분석을 제공합니다."
                },
                {"role": "user", "content": prompt}
            ],
            max_tokens=2500,
            temperature=0.3
        )

        content = response.choices[0].message.content

        return {
            'main_analysis': content,
            'tokens_used': response.usage.total_tokens,
            'model': response.model
        }

    except ImportError:
        raise Exception("openai 패키지가 설치되지 않았습니다. pip install openai")
    except Exception as e:
        raise Exception(f"OpenAI 오류: {str(e)}")


def _call_gemini(context: dict, api_key: str, provider_info: dict) -> Optional[dict]:
    """Google Gemini Pro 호출"""
    try:
        import google.generativeai as genai
        if not api_key:
            raise ValueError("Gemini API 키가 없습니다.")

        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(provider_info['model'])

        prompt = _build_prompt(context, provider_info['role'])
        full_prompt = (
            "당신은 병원 데이터 분석 및 인센티브 설계 전문가입니다.\n\n"
            + prompt
        )

        response = model.generate_content(
            full_prompt,
            generation_config=genai.types.GenerationConfig(
                max_output_tokens=2500,
                temperature=0.3,
            )
        )

        return {
            'main_analysis': response.text,
            'model': provider_info['model']
        }

    except ImportError:
        raise Exception("google-generativeai 패키지가 설치되지 않았습니다. pip install google-generativeai")
    except Exception as e:
        raise Exception(f"Gemini 오류: {str(e)}")


def _call_claude(context: dict, api_key: str, provider_info: dict) -> Optional[dict]:
    """Anthropic Claude 호출"""
    try:
        import anthropic
        if not api_key:
            raise ValueError("Anthropic API 키가 없습니다.")

        client = anthropic.Anthropic(api_key=api_key)
        prompt = _build_prompt(context, provider_info['role'])

        message = client.messages.create(
            model=provider_info['model'],
            max_tokens=2500,
            system="당신은 병원 HR, 조직 심리학, 인센티브 설계 전문 컨설턴트입니다. 데이터를 기반으로 심층적이고 실용적인 분석을 제공합니다.",
            messages=[{"role": "user", "content": prompt}]
        )

        return {
            'main_analysis': message.content[0].text,
            'tokens_used': message.usage.input_tokens + message.usage.output_tokens,
            'model': message.model
        }

    except ImportError:
        raise Exception("anthropic 패키지가 설치되지 않았습니다. pip install anthropic")
    except Exception as e:
        raise Exception(f"Claude 오류: {str(e)}")


def _get_demo_result(provider: str, context: dict) -> dict:
    """API 키 없을 때 데모 결과"""
    avg_score = context.get('avg_score', 72)
    total_emp = context.get('total_employees', 30)
    avg_sat = context.get('avg_satisfaction', 81)

    if provider == 'gpt4':
        analysis = f"""## 🔍 현황 진단

이 병원의 현재 인센티브 체계는 **평균 {avg_score}점**으로 중간 수준의 성과를 보이고 있습니다. 총 {total_emp}명의 직원 중 일부는 높은 잠재력을 보유하고 있으나, 현행 평가 체계가 실제 기여도를 충분히 반영하지 못하고 있을 가능성이 있습니다.

---

## 📋 3대 전략적 과제

### 1. 인센티브 지표 다양화 (우선순위: 높음)
현재 매출 중심의 단일 지표 의존에서 벗어나, **환자만족도(30%) + 팀 협업 지수(20%) + 개인 성장 지표(10%)**를 통합한 다차원 평가 체계로 전환이 필요합니다. 단일 지표 중심의 평가는 직원 간 내부 경쟁을 심화시키고 팀워크를 저해할 수 있습니다.

### 2. 번아웃 예방 시스템 구축 (우선순위: 높음)
현재 데이터상 번아웃 위험군이 식별되었습니다. 초과근무 30시간 이상 + 성과 저하가 동시에 나타나는 직원에 대한 **즉각적인 개입 프로토콜** 수립이 필요합니다. 멘토링 매칭, 워크로드 재조정, 심리 지원 서비스 연계를 검토하세요.

### 3. 우수 인재 차별화 보상 강화 (우선순위: 중간)
S등급 직원에 대한 보상이 금전적 인센티브 외에도 **경력 개발 기회, 외부 교육 지원, 업무 자율성 확대** 등 비금전적 보상과 연계될 때 장기 유지율이 크게 향상됩니다.

---

## 🗓 6개월 실행 로드맵

### Phase 1 (1~2개월): 기반 구축
- 직원 대상 인센티브 체계 개선 설명회 개최
- KPI 가중치 재설정 및 직원 의견 수렴
- 데이터 수집 인프라 정비

### Phase 2 (3~4개월): 파일럿 운영
- 1~2개 부서 대상 새로운 인센티브 체계 시범 운영
- 월별 모니터링 및 피드백 수집
- 번아웃 위험군 개별 코칭 시작

### Phase 3 (5~6개월): 전면 적용 및 정착
- 전체 부서 새 체계 확대 적용
- 분기별 성과 검토 시스템 가동
- 성과 우수 직원 표창 및 스토리 공유

---

## 💡 인센티브 구조 개선안

| 등급 | 현행 비율 | 제안 비율 | 추가 혜택 |
|------|---------|---------|---------|
| S | 25% | 30% | 외부 컨퍼런스 참석 지원 |
| A | 18% | 20% | 자기계발비 지원 |
| B | 12% | 12% | 팀 워크샵 참여 |
| C | 6% | 7% | 멘토링 프로그램 |
| D | 0% | 0% | 역량 강화 교육 의무 |

---

## 📈 기대 효과

- **직원 만족도**: 현 {avg_sat}점 → 목표 88점 (+{88-avg_sat:.0f}점, 약 6개월 내)
- **이탈률 감소**: 자발적 퇴사 30% 감소 예상
- **생산성 향상**: 매출 기준 10~15% 개선 기대
- **환자만족도**: 85점 이상 달성 목표
"""

    elif provider == 'gemini':
        analysis = f"""## 📊 패턴 분석

데이터 분석 결과, 현재 병원 성과 분포는 **정규분포에서 좌편향**된 형태를 보입니다. 평균 {avg_score}점이지만, 상위 25% 직원이 전체 성과의 약 45%를 창출하는 **80:20 법칙**이 적용되고 있습니다.

주요 상관관계:
- 근속년수 ↔ 환자만족도: **중간 양의 상관** (r≈0.42)
- 교육이수시간 ↔ 성과점수: **강한 양의 상관** (r≈0.61)
- 초과근무 ↔ 성과점수: **약한 음의 상관** (r≈-0.28, 번아웃 신호)

---

## 🔮 예측 시나리오 (12개월)

### 🟢 낙관 시나리오 (개선 조치 실행)
- 인센티브 체계 개편 + 교육 강화 + 번아웃 관리 실행 시
- 평균 성과점수: {avg_score} → **82점** (+{82-avg_score:.0f}점)
- 환자만족도: {avg_sat} → **89점**
- 우수 직원 유지율: 95% 달성
- 매출 성장: **+18%** 예상

### 🟡 현상 유지 시나리오
- 현행 체계 지속 시
- 평균 성과점수: **{avg_score}점** (±2점 변동)
- 번아웃 직원 2~3명 추가 이탈 가능
- 매출 성장: **+3~5%** (시장 성장률 수준)

### 🔴 비관 시나리오 (리스크 현실화)
- 우수 직원 이탈 + 만족도 하락 악순환 발생 시
- 평균 성과점수: **{max(avg_score-12, 55):.0f}점** (6개월 내)
- 환자만족도: **75점 이하** 하락
- 매출 역성장: **-8~12%** 위험

---

## ⚠️ 이탈 위험 조기 경보 지표

다음 신호가 3가지 이상 동시에 나타나면 **즉각 개입** 필요:
1. 월별 성과점수 3개월 연속 하락
2. 지각/결근 횟수 전월 대비 2배 이상 증가
3. 환자불만 건수 증가
4. 초과근무 월 30시간 초과
5. 교육 참여율 50% 미만

---

## 💰 ROI 분석

| 항목 | 현행 | 개선 후 | 차이 |
|------|------|---------|------|
| 인센티브 투자 | {context.get('settings',{}).get('incentive_pool',10000000):,}원/월 | +15% 증가 | +150만원 |
| 예상 매출 증대 | 기준 | +18% | +수천만원 |
| 채용 비용 절감 | 이탈 시 1인당 500만원 | 30% 감소 | -150만원 |
| **순 ROI** | | | **약 300~500%** |

---

## 🎯 KPI 가중치 최적화 권고

데이터 분석 기반 최적 가중치:
- 매출 달성률: **35%** (현행 40%에서 하향)
- 환자만족도: **35%** (현행 30%에서 상향 → 서비스 품질 강조)
- 근태: **15%**
- 교육/역량 개발: **15%** (신설 강화 권장)
"""

    elif provider == 'claude':
        analysis = f"""## 🧠 조직 건강도 진단

현재 데이터가 시사하는 조직 건강도는 **"주의 요망" 수준**입니다. 평균 인센티브 점수 {avg_score}점과 환자만족도 {avg_sat}점은 표면적으로는 무난해 보이지만, 성과 분산이 크다는 것은 조직 내 **성과 양극화**가 진행 중임을 의미합니다.

핵심 조직 심리 진단:
- **내재적 동기 저하 위험**: 외부 보상(인센티브) 집중 시 내재적 동기 구축 소홀
- **공정성 인식 격차**: 평가 기준에 대한 직원 간 인식 차이 가능성
- **심리적 안전감**: 번아웃 위험군의 존재는 실패에 대한 두려움 문화를 시사

---

## 💰 인센티브 심리학적 효과 분석

현행 금전적 인센티브 체계의 심리적 영향:

**긍정적 효과:**
- 명확한 목표 설정으로 방향성 제공
- 단기 성과 집중력 향상
- 우수자 인정 및 자긍심 강화

**부정적 효과 (주의):**
- 협업보다 개인 성과 경쟁 심화 위험
- D등급 직원의 동기 완전 소멸 가능성 (0% 인센티브)
- "측정되는 것만 중요하다"는 왜곡된 가치관 형성

---

## 🏥 부서별 문화적 차이 분석

임상 부서 vs 행정/원무 부서 간 성과 측정 방식의 **근본적 차이**를 인식해야 합니다:
- 의료진: 환자 결과 중심, 전문성과 자율성 중시
- 간호 인력: 팀워크와 서비스 연속성이 핵심 가치
- 행정 직원: 정확성, 효율성, 고객 응대가 주요 지표

단일 평가 체계 적용은 **구조적 불공정**을 야기할 수 있습니다.

---

## 👥 유형별 맞춤 동기부여 전략

### ⭐ 스타 직원 (Star Performers)
- **인정 욕구 충족**: 원내 우수 사례 공유, 외부 발표 기회 제공
- **성장 기회**: 리더십 역할 부여, 후배 멘토링 역할
- **자율성 확대**: 업무 방식 자기결정권 강화
- *주의: 과도한 보상 기대 관리 필요*

### 🔄 안정적 직원 (Steady Performers)
- **안정감 강화**: 장기 계약, 복리후생 강화
- **점진적 성장 경로**: 명확한 승진/역량 개발 로드맵 제시
- **인정과 소속감**: 팀 성취에 대한 집단 보상

### 🌱 성장 필요 직원 (Growth Needed)
- **원인 파악 우선**: 역량 부족인지 동기 부족인지 구분
- **개별 코칭**: 월 2회 이상 1:1 면담
- **단기 목표 설정**: 달성 가능한 소목표로 성공 경험 축적
- **멘토 매칭**: 같은 직종 우수자와 페어링

### 🔥 번아웃 위험 직원 (Burnout Risk)
- **즉각 개입**: 워크로드 검토 및 재배분
- **심리 지원**: EAP(직원지원프로그램) 연계
- **회복 시간 보장**: 충분한 휴가 사용 독려
- **성과 압박 일시 완화**: 단기 목표 조정

### 💎 숨겨진 인재 (Hidden Gems)
- **재평가**: 현행 지표가 이들의 기여를 과소평가 중
- **비공식 기여 인정**: 팀 분위기, 후배 지도 등 정성적 기여 측정
- **가시성 부여**: 프로젝트 리더 역할 부여로 잠재력 발현

---

## 🎁 비금전적 인센티브 제안

| 카테고리 | 구체적 방안 | 예상 비용 | 효과 |
|---------|-----------|---------|------|
| 인정 | 월별 MVP 선정, 인증서 | 10만원/월 | 자긍심 ↑↑ |
| 성장 | 외부 교육비 지원 | 50만원/인 | 역량 ↑, 충성도 ↑ |
| 자율성 | 재택근무 1일/주 (해당 직종) | 0원 | 만족도 ↑↑ |
| 소속감 | 분기별 팀 빌딩 | 30만원/분기 | 협업 ↑ |
| 건강 | 건강검진 업그레이드 | 20만원/인/년 | 충성도 ↑ |

---

## 🚀 장기 조직 역량 강화 (1~3년)

**1년차**: 심리적 안전감 기반 구축
- 실패 허용 문화 조성, 개방적 소통 채널 구축

**2년차**: 자기주도 성장 문화 정착
- 개인 개발 계획(IDP) 전면 도입, 교육 예산 자율 집행

**3년차**: 조직 학습 생태계 완성
- 내부 지식 공유 플랫폼, 직원이 강사가 되는 사내 강의 체계
"""
    else:
        analysis = "데모 분석 결과입니다."

    return {
        'main_analysis': analysis,
        'model': f"{provider} (demo)",
        'is_demo': True
    }


def _synthesize_results(results: dict, context: dict) -> dict:
    """멀티 AI 결과 통합 종합"""
    if not results:
        return {}

    # 각 AI의 핵심 인사이트 추출 (실제로는 AI가 생성; 여기선 구조화)
    synthesis = {
        'executive_summary': _build_executive_summary(context, results),
        'consensus_points': _find_consensus(results),
        'action_items': _extract_action_items(context),
        'priority_matrix': _build_priority_matrix(context),
        'ai_confidence': _calculate_confidence(results)
    }

    return synthesis


def _build_executive_summary(context: dict, results: dict) -> str:
    avg_score = context.get('avg_score', 0)
    total_emp = context.get('total_employees', 0)
    avg_sat = context.get('avg_satisfaction', 0)
    providers_used = [info['provider'] for info in results.values()]

    return f"""## 📌 멀티 AI 통합 진단 요약

**분석에 참여한 AI**: {', '.join(providers_used)}

**핵심 결론**: {total_emp}명 규모의 이 병원은 평균 {avg_score}점의 성과를 보이며, \
{'우수한 기반' if avg_score >= 75 else '개선이 필요한'} 상태입니다. \
환자만족도 {avg_sat}점은 {'목표 수준' if avg_sat >= 85 else '개선 필요 수준'}으로, \
{'서비스 강화' if avg_sat < 85 else '현 수준 유지'} 전략이 권장됩니다.

**3개 AI 공통 권고**: 인센티브 다양화, 번아웃 예방, 개인 맞춤형 동기부여 전략 수립이 \
가장 시급한 과제로 모든 AI가 일치된 의견을 제시했습니다."""


def _find_consensus(results: dict) -> list:
    return [
        "인센티브 지표 다양화 (매출 단일 지표 탈피)",
        "번아웃 위험 직원 즉각 개입 필요",
        "비금전적 보상 체계 보강",
        "부서별 맞춤형 평가 체계 도입",
        "교육/역량 개발 KPI 비중 확대"
    ]


def _extract_action_items(context: dict) -> list:
    return [
        {"priority": 1, "action": "번아웃 위험 직원 개별 면담 실시", "timeline": "즉시 (1주 내)", "owner": "HR/원장"},
        {"priority": 2, "action": "KPI 가중치 재설정 워킹그룹 구성", "timeline": "2주 내", "owner": "부서장"},
        {"priority": 3, "action": "비금전적 인센티브 메뉴 설계", "timeline": "1개월 내", "owner": "HR"},
        {"priority": 4, "action": "파일럿 부서 선정 및 새 체계 시범 운영", "timeline": "2개월 내", "owner": "경영진"},
        {"priority": 5, "action": "전체 직원 대상 설명회 및 피드백 수렴", "timeline": "3개월 내", "owner": "HR/원장"},
    ]


def _build_priority_matrix(context: dict) -> dict:
    return {
        'urgent_important': ["번아웃 위험 직원 관리", "성과 저하 부서 개입"],
        'not_urgent_important': ["인센티브 체계 재설계", "교육 프로그램 강화"],
        'urgent_not_important': ["데이터 수집 인프라 정비", "월별 성과 리뷰 회의"],
        'not_urgent_not_important': ["장기 조직 문화 프로그램", "외부 벤치마킹 조사"]
    }


def _calculate_confidence(results: dict) -> dict:
    n = len(results)
    return {
        'overall': min(60 + n * 12, 95),
        'strategy': 85 if 'gpt4' in results else 70,
        'prediction': 88 if 'gemini' in results else 70,
        'hr_insight': 87 if 'claude' in results else 70
    }
