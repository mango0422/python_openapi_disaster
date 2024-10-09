# 긴급재난문자 수집 및 저장 시스템

이 프로젝트는 행정안전부의 OpenAPI를 이용해 긴급재난문자 데이터를 수집하여 PostgreSQL 데이터베이스에 저장하고, RabbitMQ를 통해 새로운 재난 경보 정보를 전달하는 시스템입니다. 90초마다 데이터를 수신하고, 중복 데이터를 제외한 새로운 경보만 저장 및 전달합니다.

## 주요 기능

- 행정안전부 OpenAPI로부터 긴급재난문자 데이터를 비동기로 수집
- PostgreSQL에 비동기로 데이터를 저장
- 중복된 재난 경보를 방지하고, 새로운 경보만 RabbitMQ로 전달

## 프로젝트 구조

```bash
.
├── Dockerfile               # (Optional) Docker를 사용할 경우의 설정 파일
├── LICENSE                  # 라이선스 파일
├── app                      # 애플리케이션 로직이 포함된 폴더
│   ├── __init__.py
│   ├── api.py
│   ├── background_tasks.py   # Redis에 이벤트를 게시하는 백그라운드 작업
│   ├── cache.py              # Redis 관련 캐시 처리
│   ├── config.py             # 환경변수 및 설정 파일 로드
│   ├── database.py           # PostgreSQL DB와의 상호작용
│   ├── gps.py                # GPS 데이터 처리 관련
│   ├── log_file.py           # 로그 파일 관리
│   ├── models.py             # SQLAlchemy 모델 정의
│   ├── producer.py           # Spring Boot로 데이터 전송하는 로직
│   ├── redis_listener.py     # Redis Pub/Sub 구독을 처리하는 로직
│   ├── scheduler.py          # 주기적으로 작업 실행하는 스케줄러
│   ├── utils.py              # 유틸리티 함수들
│   └── validator.py          # 데이터 유효성 검사
├── main.py                  # FastAPI 서버 엔트리 포인트
└── requirements.txt         # 의존성 목록
```

## 설치 및 실행 방법

### 1. 필수 요구 사항

- Python 3.12 이상
- PostgreSQL 12 이상
- RabbitMQ
- `asyncpg`, `aiohttp`, `pika`, `SQLAlchemy` 등의 라이브러리
- `.env` 파일을 설정하여 API 키, DB, RabbitMQ 정보를 저장

### 2. 환경 설정 (.env)

프로젝트 디렉토리에 `.env` 파일을 생성하고, 아래와 같이 API 키, PostgreSQL 및 RabbitMQ 연결 정보를 설정합니다:

```bash
SERVICE_KEY=YOUR_API_SERVICE_KEY
BASE_URL=https://www.safetydata.go.kr
DB_HOST=postgres
DBUSER=mango
DBPASSWORD=mango
DBNAME=sourcedb
DBPORT=5432
RABBITMQ_HOST=rabbitmq
RABBITMQ_QUEUE=alerts
```

### 3. 의존성 설치

다음 명령어를 사용해 필요한 Python 패키지를 설치합니다:

```bash
pip install -r requirements.txt
```

### 4. 도커를 이용한 프로젝트 실행

도커 환경에서 PostgreSQL, RabbitMQ, Python 애플리케이션을 모두 실행하려면 `docker-compose.yaml` 파일을 사용하여 컨테이너를 실행합니다:

```bash
docker-compose up --build
```

### 5. 수동 실행 (Docker 미사용 시)

#### 1) PostgreSQL 설정 후 테이블 생성

PostgreSQL에 테이블을 생성하려면 `app/models.py`에서 정의된 모델을 기반으로 테이블을 만듭니다:

```python
from app.database import engine
from app.models import Base

Base.metadata.create_all(engine)
```

#### 2) 주 실행 파일 실행

메인 스크립트 `main.py`를 실행하여 90초마다 데이터를 수집하고 RabbitMQ로 전송합니다:

```bash
python main.py
```

## 데이터베이스 구조

`disaster_alerts` 테이블의 구조는 다음과 같습니다:

| Column          | Type       | Description            |
|-----------------|------------|------------------------|
| SN              | VARCHAR(50)| 고유 식별자            |
| MSG_CN          | TEXT       | 재난 메시지             |
| RCPTN_RGN_NM    | TEXT       | 발생 지역              |
| CRT_DT          | TIMESTAMP  | 경보 생성 날짜 및 시간  |
| EMRG_STEP_NM    | VARCHAR(50)| 비상 단계              |
| DST_SE_NM       | VARCHAR(50)| 경보 유형              |

## 주요 기능 설명

- **주기적 호출**: `main.py`는 90초마다 행정안전부 API로부터 재난 데이터를 비동기적으로 수집합니다.
- **중복 처리**: 새로운 데이터만 PostgreSQL에 저장하고, 중복된 경보는 저장되지 않습니다.
- **RabbitMQ 전송**: 새로운 경보가 발견되면 RabbitMQ를 통해 메시지를 전송합니다.

## 개발 및 배포

- **Docker**: 도커를 통해 PostgreSQL, RabbitMQ, Python 애플리케이션을 모두 쉽게 실행할 수 있습니다.
- **로컬 실행**: 도커 없이도 PostgreSQL과 RabbitMQ를 설정한 후 로컬에서 애플리케이션을 실행할 수 있습니다.

## 기여

이 프로젝트는 자유롭게 기여할 수 있으며, 이슈 및 PR을 통해 제안과 수정 요청을 남길 수 있습니다.

## 라이센스

MIT License  
[행정안전부 긴급재난문자 데이터](https://www.safetydata.go.kr/disaster-data/view?dataSn=228)
