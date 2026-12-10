import json
import re
from datetime import datetime, timezone, timedelta
import requests
from bs4 import BeautifulSoup

KST = timezone(timedelta(hours=9))
today_str = datetime.now(KST).strftime("%Y년 %m월 %d일")

def fetch_chosun_fortune():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7"
    }

    zodiacs = ["쥐띠", "소띠", "호랑이띠", "토끼띠", "용띠", "뱀띠", "말띠", "양띠", "원숭이띠", "닭띠", "개띠", "돼지띠"]
    result_data = {
        "updated_date": today_str,
        "fortunes": {z: "오늘의 운세 데이터를 불러오는 중이거나 신문 휴간일입니다." for z in zodiacs}
    }

    try:
        # 1. 조선일보 한소평 섹션 메인 페이지에서 최신 기사 링크 추출
        section_url = "https://www.chosun.com/opinion/hansopyeong/"
        res = requests.get(section_url, headers=headers, timeout=15)
        res.encoding = "utf-8"

        # HTML 소스에서 /opinion/hansopyeong/YYYY/MM/DD/... 형태의 최신 기사 경로 찾기
        links = re.findall(r'(/opinion/hansopyeong/\d{4}/\d{2}/\d{2}/[A-Za-z0-9_-]+/)', res.text)
        
        if not links:
            # 백업: 조선일보 전체 오피니언 또는 검색 RSS/HTML에서 한소평 기사 링크 탐색
            alt_res = requests.get("https://www.chosun.com/arc/outboundfeeds/rss/category/opinion/?outputType=xml", headers=headers, timeout=15)
            links = re.findall(r'https://www\.chosun\.com(/opinion/hansopyeong/[^<"]+)', alt_res.text)

        if links:
            # 중복 제거 후 가장 첫 번째(최신) 기사 접속
            latest_path = links[0]
            article_url = latest_path if latest_path.startswith("http") else "https://www.chosun.com" + latest_path
            print("Target Article URL:", article_url)

            art_res = requests.get(article_url, headers=headers, timeout=15)
            art_res.encoding = "utf-8"
            soup = BeautifulSoup(art_res.text, "html.parser")

            # 조선일보 본문은 script 태그 내부(Fusion.globalContent) 또는 p 태그에 담김
            # 1) 먼저 일반 텍스트 추출 시도
            paragraphs = [p.get_text(" ", strip=True) for p in soup.find_all(["p", "div", "section"])]
            full_text = "\n".join(paragraphs)

            # 2) 만약 본문 텍스트가 짧으면 Fusion JSON 데이터 안에서 본문 추출
            if "돼지띠" not in full_text:
                full_text = art_res.text

            # 각 띠별 운세 파싱
            for i, z in enumerate(zodiacs):
                next_z = zodiacs[i + 1] if i + 1 < len(zodiacs) else r"(?:▲|■|◆|한소평|무단전재|Copyright|관련기사|</p>|\")"
                pattern = rf"(?:▲|■|◆|>|\s){z}\s*(?:</[^>]+>|<[^>]+>|\s)*([\s\S]*?)(?=(?:▲|■|◆|>|\s){next_z})"
                match = re.search(pattern, full_text)
                if match:
                    raw_block = match.group(1)
                    # HTML 태그 및 이스케이프 문자 제거
                    clean_html = BeautifulSoup(raw_block, "html.parser").get_text(" ")
                    clean_html = clean_html.replace("\\n", " ").replace("\\r", " ")
                    # 연도(예: 47년생, 59년생, 36년생 등) 앞에서 줄바꿈
                    formatted = re.sub(r"\s*(\d{2}년생)", r"\n\1", clean_html).strip()
                    # 불필요한 잔여 특수문자 정리
                    formatted = re.sub(r"[▲■◆\"]+", "", formatted).strip()
                    
                    if len(formatted) > 10:
                        result_data["fortunes"][z] = formatted

    except Exception as e:
        print(f"Error: {e}")

    with open("fortune.json", "w", encoding="utf-8") as f:
        json.dump(result_data, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    fetch_chosun_fortune()
