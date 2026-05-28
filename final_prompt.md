# 코딩 AI 프롬프트 전문가 팀 (Sam, Jenny, Will) 최종 프롬프트

본 파일은 주식 가계부 사이트를 만들기 위해 최적화된 프롬프트입니다.

---

## 🎯 작업 목표
사용자가 주식 매수 기록(분야, 종목, 매수일, 매수가, 수량)을 입력 및 관리하고, 전체 포트폴리오를 표 형식으로 확인하며, 입력한 API Key와 지정된 Gemini 모델을 사용하여 자신의 포트폴리오에 대해 AI와 대화형 투자 상담을 나눌 수 있는 주식 가계부 Streamlit 웹 애플리케이션을 개발합니다.

## 📋 배경 컨텍스트
- 본 서비스는 가볍고 직관적인 자산 관리 도구로, 별도의 무거운 RDBMS 없이 로컬 JSON 파일을 데이터 저장소로 사용합니다.
- 사용자는 자신의 Gemini API Key를 화면에서 직접 입력하여 상담 기능을 활성화합니다.

## 🔧 기술 스택
- Backend/Frontend: Python 3.11+ & Streamlit
- Database: Local JSON file (`portfolio.json`)
- AI SDK: `google-generativeai` (Gemini API)
- AI Model: `gemini-2.5-flash` (사용자 요청에 따라 `gemini-3-flash-preview`도 대응 가능하도록 모델명 변수화)

## 📝 상세 요구사항

### 1. 데이터 입력 및 관리 (Portfolio Input)
- **입력 필드**:
  - Sector (분야: 예. Technology, Finance, Energy 등)
  - Stock Name / Ticker (종목명 또는 티커)
  - Purchase Date (매수일 - 날짜 선택기 사용)
  - Purchase Price (매수가 - 양수 검증 필요)
  - Quantity (매수 수량 - 양수 검증 필요)
- **동작**:
  - [Add Transaction] 버튼 클릭 시 입력 데이터를 `portfolio.json` 파일에 추가 저장합니다.
  - 데이터 추가 완료 시 `st.success()` 피드백을 제공하고 화면을 새로고침합니다.
  - [Clear All Data] 기능 또는 개별 항목 삭제 기능을 제공하여 데이터를 관리할 수 있게 합니다.

### 2. 포트폴리오 시각화 및 분석 (Portfolio View)
- `portfolio.json`에 저장된 전체 데이터를 읽어와 Pandas DataFrame을 활용하여 깔끔한 표(Table) 형식으로 보여줍니다.
- **계산 필드 표시**:
  - 종목별 총 투자 금액 (Total Investment = Purchase Price * Quantity)
  - 분야(Sector)별 투자 비중(%) 및 시각화 (Streamlit 기본 파이 차트 또는 바 차트 사용)

### 3. AI 투자 상담 챗봇 (AI Advisory Chatbot)
- **API Key 입력**: Sidebar 또는 상단 영역에 Password 타입의 텍스트 입력창을 배치하여 사용자가 직접 Gemini API Key를 입력할 수 있게 합니다.
- **동작 방식**:
  - API Key가 입력되지 않은 경우 챗봇 입력창을 비활성화하고 "Please enter your Gemini API Key in the sidebar to start consultation" 메시지를 노출합니다.
  - 상담 시작 시 시스템 프롬프트(System Instruction)로 "You are a professional financial advisor. You analyze the user's current stock portfolio and answer their questions professionally."를 지정합니다.
  - 사용자가 질문을 보낼 때, 현재 포트폴리오 데이터(`portfolio.json`)를 컨텍스트 텍스트로 가공하여 함께 API 요청에 포함합니다.
  - `st.chat_input`과 `st.chat_message`를 사용하여 대화형 인터페이스를 구현하고, 대화 기록은 `st.session_state`에 저장하여 유지합니다.

## ⚠️ 제약사항 및 주의사항
- **UI 언어**: 모든 UI 텍스트, 라벨, 플레이스홀더, 차트 제목 등은 100% 영어(English)로 작성되어야 합니다.
- **플레이스홀더 배제**: 생략 부호(`...`)나 주석 처리된 핵심 로직 없이 바로 실행 가능한 완전한 완성형 코드를 제공해야 합니다.
- **I/O 안전성**: `portfolio.json` 읽기/쓰기 시 파일이 존재하지 않는 경우를 대비한 `try-except` 예외 처리를 반드시 포함해야 합니다.
- **상태 관리**: 데이터 입력 및 삭제 후 변경 사항이 UI에 즉시 반영되도록 Streamlit Session State 및 리런(`st.rerun()`)을 적절히 활용합니다.

## 📐 파일 및 코드 구조
단일 파일에 모든 코드를 작성하지 않고 아래와 같이 모듈별로 명확히 분리합니다.
1. `data_manager.py`: JSON 파일 읽기, 쓰기, 포트폴리오 계산 로직 담당 (Type Hinting 적용)
2. `ai_advisor.py`: Gemini SDK 초기화, 시스템 프롬프트 설정, 포트폴리오 데이터 바인딩 및 API 통신 담당
3. `app.py`: Streamlit main layout, Sidebar, 데이터 입력 폼, 포트폴리오 테이블 렌더링, 챗봇 UI 렌더링 담당

## 📤 예상 출력 형식
- 작성된 3개 파일(`data_manager.py`, `ai_advisor.py`, `app.py`)의 전체 코드를 마크다운 코드 블록으로 구분하여 제공해 주세요.
