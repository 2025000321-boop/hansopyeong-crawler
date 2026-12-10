import json
import re
from datetime import datetime, timezone, timedelta
import requests
from bs4 import BeautifulSoup

# 한국 시간(KST) 기준 오늘 날짜
KST = timezone(timedelta(hours=9))
today_str = datetime.now(KST).strftime("%Y년 %m월 %d일")

def fetch_chosun_fortune():
    # 조선일보 한소평(오늘의 운세) 검색 및 최신 기사 링크 탐색
    search_url = "https://www.chosun.com/nsearch/?query=%EC%98%A4%EB%8A%98%EC%9D%98%20%EC%9A%B4%EC%84%B8%20%ED%95%9C%EC%86%8C%ED%8F%89&sort=1"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    # 기본 폴백 구조 (혹시 주말/휴간일 등으로 새 기사가 없을 때 대비)
    zodiacs = ["쥐띠", "소띠", "호랑이띠", "토끼띠", "용띠", "뱀띠", "말띠", "양띠", "원숭이띠", "닭띠", "개띠", "돼지띠"]
    result_data = {
        "updated_date": today_str,
        "fortunes": {z: "오늘의 운세 데이터를 불러오는 중이거나 신문 휴간일입니다." for z in zodiacs}
    }

    try:
        # 조선일보 오피니언/한소평 섹션 또는 Arc API 엔드포인트에서 최신 한소평 기사 조회
        api_url = "https://www.chosun.com/pf/api/v3/content/fetch/story-feed?query=%7B%22feedOffset%22%3A0%2C%22feedSize%22%3A5%2C%22includeSections%22%3A%22%2Fopinion%2Fhansopyeong%22%7D"
        res = requests.get(api_url, headers=headers, timeout=10)
        
        if res.status_code == 200:
            data = res.json()
            elements = data.get("content_elements", [])
            if elements:
                latest_article = elements[0]
                article_url = "https://www.chosun.com" + latest_article.get("canonical_url", "")
                
                # 최신 한소평 기사 본문 요청
                art_res = requests.get(article_url, headers=headers, timeout=10)
                soup = BeautifulSoup(art_res.text, "html.parser")
                
                # 조선일보 기사 본문(Fusion script 또는 본문 텍스트)에서 띠별 텍스트 추출
                full_text = soup.get_text("\n")
                
                # 각 띠별로 텍스트 파싱
                for i, z in enumerate(zodiacs):
                    # 예: "쥐띠" 혹은 "▲쥐띠" 패턴부터 다음 띠 전까지 추출
                    next_z = zodiacs[i + 1] if i + 1 < len(zodiacs) else r"(?:▲|■|◆|한소평|무단전재|Copyright|$)"
                    pattern = rf"(?:▲|■|◆|\s|^){z}\s*([\s\S]*?)(?=(?:▲|■|◆|\s){next_z})"
                    match = re.search(pattern, full_text)
                    if match:
                        raw_block = match.group(1).strip()
                        # 연도(예: 47년생, 59년생 등) 앞에 줄바꿈 정리
                        cleaned = re.sub(r"\s*(\d{2}년생)", r"\n\1", raw_block).strip()
                        if len(cleaned) > 10:
                            result_data["fortunes"][z] = cleaned

    except Exception as e:
        print(f"Error fetching fortune: {e}")

    # 결과를 fortune.json 파일로 저장
    with open("fortune.json", "w", encoding="utf-8") as f:
        json.dump(result_data, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    fetch_chosun_fortune()
