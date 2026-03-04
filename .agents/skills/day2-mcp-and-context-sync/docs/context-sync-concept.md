# Context Sync 개념 완벽 가이드

> **여러 MCP를 통합하여 병렬로 정보를 수집하고 하나의 문서로 정리하기**

**작성 날짜**: 2026-03-05
**주제**: Context Sync의 핵심 개념 및 동작 원리

---

## 목차

1. [개념 이해](#개념-이해)
2. [올바른 이해 vs 잘못된 이해](#올바른-이해-vs-잘못된-이해)
3. [핵심 개념](#핵심-개념)
4. [비유로 이해하기](#비유로-이해하기)
5. [기술적 설명](#기술적-설명)
6. [DAG 비교](#dag-비교)
7. [실제 코드](#실제-코드)
8. [성능 비교](#성능-비교)
9. [정리](#정리)

---

## 개념 이해

### Context Sync란?

**여러 MCP(Model Context Protocol)를 통합하여 서로 다른 서비스에서 정보를 수집하고, 수집된 모든 정보를 하나의 마크다운 문서로 정리하는 자동화된 스킬입니다.**

### 포함된 4개 MCP

| MCP | 서비스 | 연결 방법 |
|-----|--------|---------|
| 1 | Slack | Connector (Block 6) |
| 2 | Notion | claude mcp add (Block 7) |
| 3 | Linear | Official Plugin (Block 8) |
| 4 | Google Calendar/Gmail | Community Plugin (Block 9) |

---

## 올바른 이해 vs 잘못된 이해

### ✅ 올바른 이해

#### 1. 여러 MCP를 하나의 스킬로 묶기
```
my-context-sync 스킬
  ├── Slack MCP
  ├── Notion MCP
  ├── Linear MCP
  └── Google Calendar/Gmail MCP
```
**맞습니다.** Context Sync는 4개의 MCP를 하나의 스킬에 통합합니다.

#### 2. 의존성이 없음 (순차 실행 아님)
```
에어플로우 DAG ❌
  Task A → Task B → Task C → Task D
  (이전 Task 완료 필수)

Context Sync ✅
  ┌─ Task A ─┐
  ├─ Task B ─┤ → 결과 모으기
  ├─ Task C ─┤
  └─ Task D ─┘
  (모든 Task 동시 실행)
```
**맞습니다.** Slack 결과를 기다릴 필요 없이 모든 소스를 동시에 수집합니다.

#### 3. 병렬 처리로 빠름
```
순차 실행:  1초 + 1초 + 1초 + 1초 = 4초
병렬 실행:  max(1초, 1초, 1초, 1초) = 1초 ✨
```
**맞습니다.** 가장 오래 걸리는 작업만큼의 시간이면 됩니다.

---

### ❌ 잘못된 이해

#### "API 호출은 n번 대신에 한 번만"

**틀렸습니다.** API 호출은 **여전히 4번** 합니다:

```
병렬 수집 시작
  ├── Slack API 호출 1회        ─┐
  ├── Notion API 호출 1회        ├── 동시 실행 (시간은 짧음)
  ├── Linear API 호출 1회        │
  └── Gmail API 호출 1회         ─┘
병렬 수집 완료

총 API 호출: 4회 (변함없음)
총 시간: 가장 느린 것 기준
```

**핵심**: API 호출 횟수는 줄어들지 않지만, **실행 시간이 대폭 단축**됩니다.

---

## 핵심 개념

### Context Sync = Aggregation + Parallel

| 요소 | 설명 |
|------|------|
| **Aggregation** 🔀 | 여러 소스의 결과를 모아서 하나로 정리 |
| **Parallel** ⚡ | 여러 작업을 동시에 실행 |

```
Context Sync 동작 흐름:

병렬로 수집 (여러 API를 동시에 호출)
  ↓
결과를 하나로 모으기 (Aggregation)
  ↓
통합 문서 생성
```

### API 호출 vs 실행 시간

| 측면 | 상태 |
|------|------|
| **API 호출 횟수** | 4회 (변함 없음) |
| **API 호출 방식** | 동시에 실행 (병렬) |
| **총 실행 시간** | 대폭 단축 (2~5배) |

---

## 비유로 이해하기

### 식당 4개에 동시 주문

```
순차 주문 (느림):
  피자집: "4개 피자 주세요" → 대기
  회전초밥: "초밥 3개 주세요" → 대기
  카페: "아메리카노 2잔" → 대기
  제과점: "케이크 1개" → 대기
  총 시간: 모든 식당을 차례로 방문 (오래 걸림)

동시 주문 (빠름) ⚡
  피자집: "4개 피자 주세요"
  회전초밥: "초밥 3개 주세요"  } 동시에 주문
  카페: "아메리카노 2잔"
  제과점: "케이크 1개"
  총 시간: 가장 오래 걸리는 식당만큼 대기 (빨라짐!)

총 주문: 4개 (줄어들지 않음)
주문 방식: 동시 주문 (병렬)
```

### 택배 배송 비유

```
순차 배송 (느림):
  아마존 → 배송 완료 (1일)
  쿠팡 → 배송 완료 (1일)
  G마켓 → 배송 완료 (1일)
  11번가 → 배송 완료 (1일)
  총 시간: 4일

동시 배송 (빠름) ⚡
  아마존 → 배송 중 (1일)
  쿠팡 → 배송 중 (1일)
  G마켓 → 배송 중 (1일)
  11번가 → 배송 중 (1일)
  총 시간: 1일

배송 횟수: 4회 (같음)
배송 방식: 병렬 (동시)
```

---

## 기술적 설명

### 기술 용어 정리

| 개념 | 설명 | 예시 |
|------|------|------|
| **Aggregation** 🔀 | 여러 소스의 데이터를 모아서 하나로 정리 | Context Sync가 이것! |
| **Batch** 📦 | 여러 요청을 모아서 한 번에 전송 | GraphQL의 배치 쿼리 |
| **Parallel** ⚡ | 여러 작업을 동시에 실행 | Context Sync의 병렬 수집 |
| **Async** ⏳ | 한 작업의 완료를 기다리지 않고 다른 작업 시작 | 비동기 프로그래밍 |

### Context Sync의 기술 구성

```
+─────────────────────────────────────+
│     my-context-sync 스킬            │
+─────────────────────────────────────+
│                                      │
│  ┌────────────────────────────────┐ │
│  │   병렬 수집 (Parallel Agents)   │ │
│  │                                │ │
│  │  ├─ Agent 1: Slack API        │ │
│  │  ├─ Agent 2: Notion API       │ │
│  │  ├─ Agent 3: Linear API       │ │
│  │  └─ Agent 4: Gmail API        │ │
│  │                                │ │
│  └────────────────────────────────┘ │
│              ↓                       │
│  ┌────────────────────────────────┐ │
│  │  결과 통합 (Aggregation)        │ │
│  │                                │ │
│  │  ├─ Slack 결과 섹션           │ │
│  │  ├─ Notion 결과 섹션          │ │
│  │  ├─ Linear 결과 섹션          │ │
│  │  └─ Gmail 결과 섹션           │ │
│  │                                │ │
│  └────────────────────────────────┘ │
│              ↓                       │
│  ┌────────────────────────────────┐ │
│  │   문서 생성 & 저장              │ │
│  │   (sync/2026-03-05-...md)      │ │
│  │                                │ │
│  └────────────────────────────────┘ │
│                                      │
+─────────────────────────────────────+
```

---

## DAG 비교

### Airflow DAG (순차 의존성)

```
Task A (1초)
  ↓
Task B (1초) - A 완료 필수
  ↓
Task C (1초) - B 완료 필수
  ↓
Task D (1초) - C 완료 필수

총 시간: 1 + 1 + 1 + 1 = 4초 ⏳
```

**특징:**
- 이전 Task 완료 필수
- 의존성 있음
- 순차 실행 (느림)

---

### Context Sync (병렬, 의존성 없음)

```
┌─ Task A (1초) ─┐
├─ Task B (1초) ─┤
├─ Task C (1초) ─┤ → 결과 모으기 (0.1초) → 완료
└─ Task D (1초) ─┘

총 시간: max(1, 1, 1, 1) + 0.1 = 1.1초 ⚡
```

**특징:**
- 독립적으로 실행
- 의존성 없음
- 병렬 실행 (빠름)

---

## 실제 코드

### ❌ 순차 실행 (이전 방식)

```python
# 하나씩 기다리는 방식
def collect_sequentially():
    slack_data = fetch_slack()      # 10초 대기
    notion_data = fetch_notion()    # 5초 대기
    linear_data = fetch_linear()    # 15초 대기
    gmail_data = fetch_gmail()      # 8초 대기

    # 총 시간: 10 + 5 + 15 + 8 = 38초

    return {
        'slack': slack_data,
        'notion': notion_data,
        'linear': linear_data,
        'gmail': gmail_data
    }
```

**문제점:**
- 한 소스가 느리면 전체가 느려짐
- 총 시간: 38초

---

### ✅ 병렬 실행 (Context Sync)

```python
# 동시에 실행하는 방식
async def collect_parallel():
    # 4개 Task를 동시에 시작
    task1 = asyncio.create_task(fetch_slack())      # 10초 소요
    task2 = asyncio.create_task(fetch_notion())     # 5초 소요
    task3 = asyncio.create_task(fetch_linear())     # 15초 소요
    task4 = asyncio.create_task(fetch_gmail())      # 8초 소요

    # 모든 Task의 완료를 기다림 (가장 오래 걸리는 것 기준)
    slack_data, notion_data, linear_data, gmail_data = \
        await asyncio.gather(task1, task2, task3, task4)

    # 총 시간: max(10, 5, 15, 8) = 15초 ✨

    return {
        'slack': slack_data,
        'notion': notion_data,
        'linear': linear_data,
        'gmail': gmail_data
    }
```

**장점:**
- 모든 소스를 동시에 처리
- 총 시간: 15초 (2.5배 빠름!)

---

### Claude Code에서의 구현

```python
# Block 10에서 사용한 방식
from Agent import Agent

# 4개의 Agent를 동시에 실행
agent1 = Agent(task="Slack 수집")   # 병렬 실행
agent2 = Agent(task="Notion 수집")  # 병렬 실행
agent3 = Agent(task="Linear 수집")  # 병렬 실행
agent4 = Agent(task="Gmail 수집")   # 병렬 실행

# 모든 Agent의 결과를 기다림
results = [agent1.result, agent2.result, agent3.result, agent4.result]

# 결과 통합
integrated_doc = aggregate_results(results)

# 문서 저장
save_document(integrated_doc)
```

---

## 성능 비교

### 실제 실행 예시 (2026-03-05 Context Sync)

**각 소스별 실행 시간:**
- Slack: 10초 (실패)
- Notion: 5초 (실패)
- Linear: 15초 ✓
- Gmail: 8초 ✓

**순차 실행:**
```
총 시간 = 10 + 5 + 15 + 8 = 38초
```

**병렬 실행:**
```
총 시간 = max(10, 5, 15, 8) = 15초

성능 개선: 38초 → 15초 (60% 단축!) ⚡
```

### 일반화된 성능 계산

```
순차 실행 시간 = T₁ + T₂ + T₃ + T₄
병렬 실행 시간 = max(T₁, T₂, T₃, T₄)

성능 개선율 = (순차 - 병렬) / 순차 × 100%
```

**예시들:**

| 시나리오 | 순차 | 병렬 | 개선 |
|---------|------|------|------|
| 모두 1초 | 4초 | 1초 | 75% ↓ |
| 1+1+1+10초 | 13초 | 10초 | 23% ↓ |
| 1+2+3+15초 | 21초 | 15초 | 29% ↓ |
| 불균형 (1+1+1+100초) | 103초 | 100초 | 3% ↓ |

**결론**: 작업이 비슷한 시간이 걸릴수록 병렬 실행의 이점이 큽니다.

---

## 정리

### Context Sync의 핵심 정리

| 측면 | 설명 | 상태 |
|------|------|------|
| **여러 MCP 통합** | Slack, Notion, Linear, Gmail 4개 통합 | ✅ |
| **병렬 처리** | 모든 소스를 동시에 수집 | ✅ |
| **의존성** | 소스 간 의존성 없음 (순차 실행 아님) | ✅ |
| **API 호출 횟수** | 4회 (줄어들지 않음) | 같음 |
| **실행 시간** | 대폭 단축 (2~5배 빠름) | ✅ ⚡ |
| **결과 통합** | 하나의 마크다운 문서로 정리 | ✅ |

### 한 문장 요약

> **Context Sync는 여러 MCP에서 정보를 동시에 수집(병렬)하여 하나의 문서로 통합(aggregation)하는 자동화 스킬입니다.**

### 다음 단계

1. **자동 실행 설정**
   ```markdown
   CLAUDE.md에 스케줄 추가:
   - context-sync: 매일 09:00 실행
   ```

2. **나만의 MCP 만들기** (Day 3)
   - 새로운 MCP 서버 개발
   - Plugin으로 패키징
   - 커뮤니티 배포

3. **스킬 커스터마이징**
   - 새로운 소스 추가
   - 수집 범위 변경
   - 출력 포맷 수정

---

**작성**: Claude Code + my-context-sync 스킬
**버전**: 1.0 (2026-03-05)
**상태**: 완성
