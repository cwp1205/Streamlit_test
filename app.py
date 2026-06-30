import re
import time
import pandas as pd
import requests
import streamlit as st
from bs4 import BeautifulSoup

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


SEOUL_MAIN_URL = "https://www.seoul.go.kr/main/index.jsp"
EVENT_PLUS_SELECTOR = 'a[href="/eventreqst/list.do"]'


# 문제 1)
def crawl_news_bs(page_url: str = SEOUL_MAIN_URL) -> pd.DataFrame:
    resp = requests.get(page_url, headers={"User-Agent": "Mozilla/5.0"}, timeout=20)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    section = soup.select_one("section.board.board2")
    if not section:
        return pd.DataFrame(columns=["카테고리", "제목", "url"])

    rows = []
    for li in section.select("div.txt_area ul li"):
        cat_a = li.select_one("a:has(b)")
        if not cat_a:
            continue

        item_a = None
        for a in li.find_all("a", href=True):
            if a is cat_a:
                continue
            if a.get_text(strip=True):
                item_a = a
                break
        if not item_a:
            continue

        rows.append({
            "category": cat_a.get_text(strip=True),
            "title": item_a.get_text(strip=True),
            "url": item_a["href"],
        })

    return pd.DataFrame(rows)


def get_driver() -> webdriver.Chrome:
    if "driver" in st.session_state and st.session_state["driver"] is not None:
        try:
            _ = st.session_state["driver"].current_url
            return st.session_state["driver"]
        except Exception:
            st.session_state["driver"] = None

    options = Options()
    # Streamlit Cloud 배포용 필수 옵션
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1280,900")
    options.add_argument("user-agent=Mozilla/5.0")

    driver = webdriver.Chrome(options=options)
    st.session_state["driver"] = driver
    return driver


def extract_year_month(date_text: str):
    m = re.search(r"(20\d{2})-(\d{2})", date_text or "")
    if not m:
        return None, None
    return int(m.group(1)), int(m.group(2))


# 문제 2
def crawl_events_selenium_bs() -> pd.DataFrame:
    driver = get_driver()
    wait = WebDriverWait(driver, 15)

    driver.get(SEOUL_MAIN_URL)
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "section.board.board2")))

    # 버튼 클릭
    plus_btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, EVENT_PLUS_SELECTOR)))
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", plus_btn)
    time.sleep(0.2)
    plus_btn.click()

    wait.until(EC.url_contains("/eventreqst/list.do"))

    soup = BeautifulSoup(driver.page_source, "html.parser")

    rows = []
    for item in soup.select("div.item"):
        subject_el = item.select_one("em.subject")
        date_el = item.select_one("em.date")
        if not subject_el or not date_el:
            continue

        title = subject_el.get_text(strip=True)
        date_text = date_el.get_text(" ", strip=True)

        year, month = extract_year_month(date_text)
        if year is None:
            continue

        rows.append({"제목": title, "연도": year, "월": month})

    return pd.DataFrame(rows).drop_duplicates().reset_index(drop=True)


st.set_page_config(page_title="서울특별시 정보수집", layout="centered")
st.title("서울특별시 정보수집")

with st.container(border=True):
    if st.button("BeautifulSoup - 서울소식 정보 수집"):
        try:
            df1 = crawl_news_bs(SEOUL_MAIN_URL)
            st.dataframe(df1, use_container_width=True)
        except Exception as e:
            st.error(f"실패: {e}")


with st.container(border=True):
    if st.button("Selenium & BeautifulSoup - 서울소식 이벤트 정보 수집"):
        try:
            df2 = crawl_events_selenium_bs()
            st.dataframe(df2, use_container_width=True)
        except Exception as e:
            st.error(f"실패: {e}")
