# 긴급재난문자 수집 및 저장 시스템

이 프로젝트는 행정안전부의 OpenAPI를 이용해 긴급재난문자 데이터를 수집하여, PostgreSQL 데이터베이스에 저장하는 시스템입니다. 90초마다 데이터를 수신하고, 중복 데이터를 제외하여 새로운 재난 경보만 저장합니다.

## 주요 기능
- 행정안전부 OpenAPI로부터 긴급재난문자 데이터를 수집
- PostgreSQL 데이터베이스에 저장
- 중복 경보를 방지하고 새로운 경보만 데이터베이스에 저장

## 파일 구조

```bash
.
├── main.py                  # 주 실행 파일 (API 데이터를 주기적으로 수집)
├── app/
│   ├── config.py            # 환경 변수 및 설정 관리 (API 키, DB 정보)
│   ├── db.py                # DB 연결 및 데이터 저장 관련 함수
│   ├── models.py            # DB 테이블 생성 스크립트
├── .env                     # 환경 변수 파일 (서비스 키, DB 연결 정보 등)
├── .gitignore               # Git에 포함되지 않을 파일 목록
└── README.md                # 프로젝트 설명
```

## 설치 및 실행 방법

### 1. 필수 요구 사항
- Python 3.7 이상
- PostgreSQL 12 이상
- `requests` 라이브러리
- `psycopg2` 라이브러리
- `.env` 파일을 설정하여 API 키 및 DB 정보를 저장

### 2. 환경 설정 (.env)
프로젝트 디렉토리에 `.env` 파일을 생성하여, 아래와 같이 API 키와 DB 연결 정보를 설정합니다:

```bash
SERVICE_KEY=YOUR_API_SERVICE_KEY
BASE_URL=YOUR_API_BASE_URL
DB_HOST=YOUR_DB_HOST
DBUSER=YOUR_DB_USERNAME
DBPASSWORD=YOUR_DB_PASSWORD
DBNAME=YOUR_DB_NAME
DBPORT=YOUR_DB_PORT
```

### 3. 의존성 설치

다음 명령어를 통해 필요한 Python 패키지를 설치합니다:

```bash
pip install -r requirements.txt
```

### 4. 데이터베이스 테이블 생성

PostgreSQL에 필요한 테이블을 생성하려면 `app/models.py`를 실행합니다:

```bash
python app/models.py
```

### 5. 프로젝트 실행

메인 스크립트 `main.py`를 실행하여 90초마다 재난 문자를 수집하고 DB에 저장합니다:

```bash
python main.py
```

## 데이터베이스 구조

`disaster_alerts` 테이블 구조는 다음과 같습니다:

| Column          | Type              | Description             |
|-----------------|-------------------|-------------------------|
| id              | SERIAL PRIMARY KEY | 고유 식별자              |
| sn              | VARCHAR(50) UNIQUE | 알림 고유 번호           |
| message         | TEXT               | 재난 메시지              |
| region          | TEXT               | 발생 지역                |
| created_at      | TIMESTAMP          | 경보 생성 날짜 및 시간    |
| emergency_level | VARCHAR(50)        | 비상 단계                |
| alert_type      | VARCHAR(50)        | 경보 유형                |

## 개발 및 배포

- **주기적 호출:** `main.py`는 90초마다 API 호출을 수행하여 데이터를 수집합니다.
- **중복 처리:** 기존의 재난 경보를 확인하여 중복되지 않은 새 경보만 DB에 저장합니다.

## 기여

이 프로젝트는 자유롭게 기여할 수 있습니다. 이슈 및 PR을 통해 개선점을 제안해 주세요.

## 라이센스

MIT License   
[행정안전부_긴급재난문자](https://www.safetydata.go.kr/disaster-data/view?dataSn=228)