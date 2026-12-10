import json
import re
from datetime import datetime, timezone, timedelta
import requests
from bs4 import BeautifulSoup

KST = timezone(timedelta(hours=9))
today_str = datetime.now(KST).strftime("%Y년 %m월 %d일")

def fetch_chosun_fortune():
    headers = {
        "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1",
        "Referer": "https://m.search.naver.com/"
    }

    zodiacs = ["쥐띠", "소띠", "호랑이띠", "토끼띠", "용띠", "뱀띠", "말띠", "양띠", "원숭이띠", "닭띠", "개띠", "돼지띠"]
    result_data = {
        "updated_date": today_str,
        "fortunes": {z: "오늘의 운세 데이터를 불러오는 중이거나 신문 휴간일입니다." for z in zodiacs}
    }

    try:
        # 1. 네이버 모바일 뉴스 검색으로 최신 조선일보 '오늘의 운세 한소평' 기사 URL 확보 (차단 우회)
        naver_search_url = "https://m.search.naver.com/search.naver?where=m_news&query=%EC%A1%B0%EC%84%A0%EC%9D%BC%EB%B3%B4+%EC%98%A4%EB%8A%98%EC%9D%98+%EC%9A%B4%EC%84%B8+%ED%95%9C%EC%86%8C%ED%8F%89&sort=1"
        n_res = requests.get(naver_search_url, headers=headers, timeout=15)
        
        # 검색 결과에서 chosun.com 기사 링크 추출
        chosun_links = re.findall(r'https://www\.chosun\.com/opinion/hansopyeong/\d{4}/\d{2}/\d{2}/[A-Za-z0-9_-]+/', n_res.text)
        if not chosun_links:
            chosun_links = re.findall(r'https://www\.chosun\.com/[^"\'<>]+hansopyeong[^"\'<>]+', n_res.text)

        print("Found links:", chosun_links[:3])

        if chosun_links:
            article_url = chosun_links[0]
            art_res = requests.get(article_url, headers=headers, timeout=15)
            art_res.encoding = "utf-8"
            html_text = art_res.text

            # 각 띠별 운세 추출 (조선일보 HTML 내 JSON 및 본문 동시 대응)
            for i, z in enumerate(zodiacs):
                next_z = zodiacs[i + 1] if i + 1 < len(zodiacs) else r"(?:▲|■|◆|한소평|무단전재|Copyright|관련기사|</p>|\")"
                pattern = rf"(?:▲|■|◆|>|\s|\"){z}\s*(?:</[^>]+>|<[^>]+>|\s)*([\s\S]*?)(?=(?:▲|■|◆|>|\s|\"){next_z})"
                match = re.search(pattern, html_text)
                if match:
                    raw_block = match.group(1)
                    clean_text = BeautifulSoup(raw_block, "html.parser").get_text(" ")
                    clean_text = clean_text.replace("\\n", " ").replace("\\r", " ")
                    formatted = re.sub(r"\s*(\d{2}년생)", r"\n\1", clean_text).strip()
                    formatted = re.sub(r"[▲■◆\"\\]+", "", formatted).strip()

                    if len(formatted) > 10:
                        result_data["fortunes"][z] = formatted

    except Exception as e:
        print(f"Error: {e}")

    with open("fortune.json", "w", encoding="utf-8") as f:
        json.dump(result_data, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    fetch_chosun_fortune()
