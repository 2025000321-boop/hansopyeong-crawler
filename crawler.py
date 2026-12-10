import json
import re
from datetime import datetime, timezone, timedelta

KST = timezone(timedelta(hours=9))
today_str = datetime.now(KST).strftime("%Y년 %m월 %d일")

def parse_raw_fortune():
    zodiac_pairs = [
        ("쥐띠", "子"), ("소띠", "丑"), ("호랑이띠", "寅"), ("토끼띠", "卯"),
        ("용띠", "辰"), ("뱀띠", "巳"), ("말띠", "午"), ("양띠", "未"),
        ("원숭이띠", "申"), ("닭띠", "酉"), ("개띠", "戌"), ("돼지띠", "亥")
    ]
    
    result_data = {
        "updated_date": today_str,
        "fortunes": {z[0]: "운세 내용이 입력되지 않았습니다." for z in zodiac_pairs}
    }

    with open("raw_fortune.txt", "r", encoding="utf-8") as f:
        full_text = f.read()

    lines = [line.strip() for line in full_text.strip().splitlines() if line.strip()]
    if lines and "년" in lines[0] and "일" in lines[0] and len(lines[0]) < 25:
        result_data["updated_date"] = lines[0]

    for i, (kor_name, hanja) in enumerate(zodiac_pairs):
        if i + 1 < len(zodiac_pairs):
            next_kor, next_hanja = zodiac_pairs[i + 1]
            # 반드시 '한자/띠이름 + 숫자2자리년생'으로 시작해서 다음 띠 바로 앞까지만 추출
            pattern = rf"(?:{hanja}|{kor_name})\s*(\d{{2}}년생[\s\S]*?)(?=(?:▲|■|◆|\s)(?:{next_hanja}|{next_kor})\s*\d{{2}}년생)"
        else:
            # 돼지띠(亥)는 한 줄 안에서 '35년생'부터 '95년생 ... 마침표(.)'까지만 정확히 추출
            pattern = rf"(?:{hanja}|{kor_name})\s*(\d{{2}}년생[^\n]*)"

        match = re.search(pattern, full_text)
        
        if match:
            raw_block = match.group(1).strip()
            
            # 6개 나이대(예: 35, 47, 59, 71, 83, 95년생) 이후에 붙은 기자명/저작권 문구 완벽 제거
            year_items = re.findall(r"\d{2}년생[^.]*\.", raw_block)
            if year_items:
                # 최대 6개 나이대만 취하고 그 뒤는 전부 버림
                raw_block = " ".join(year_items[:6])

            # 연도 앞에서 줄바꿈 정리
            formatted = re.sub(r"\s*(\d{2}년생)", r"\n\1", raw_block).strip()
            if formatted:
                result_data["fortunes"][kor_name] = formatted

    with open("fortune.json", "w", encoding="utf-8") as f:
        json.dump(result_data, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    parse_raw_fortune()
