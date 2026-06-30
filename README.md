# 서울특별시 정보수집 대시보드

서울시 공식 홈페이지에서 **서울소식** 및 **이벤트 정보**를 실시간으로 수집하는 Streamlit 앱입니다.

## 기능

- **BeautifulSoup 크롤링**: 서울소식 카테고리·제목·URL 수집
- **Selenium + BeautifulSoup**: 이벤트 신청 페이지 동적 크롤링 (연도·월 파싱)

## 기술 스택

- Python / Streamlit
- BeautifulSoup4
- Selenium (headless Chrome)

## 로컬 실행

```bash
pip install -r requirements.txt
streamlit run app.py
```
