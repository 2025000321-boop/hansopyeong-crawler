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
            pattern = rf"(?:▲|■|◆|\s|^)(?:{hanja}|{kor_name})\s*([\s\S]*?)(?=(?:▲|■|◆|\s)(?:{next_hanja}|{next_kor}))"
        else:
            # 마지막 돼지띠(亥)는 그 줄의 끝(\n) 또는 마지막 문장 마침표(.)까지만 딱 자름
            pattern = rf"(?:▲|■|◆|\s|^)(?:{hanja}|{kor_name})\s*([^\n]+)"

        match = re.search(pattern, full_text)
        
        if match:
            raw_block = match.group(1).strip()
            # 혹시 같은 줄 뒤에 다른 문구가 붙었으면 마지막 'OO년생 ~.' 까지만 남기기
            year_matches = list(re.finditer(r"\d{2}년생[^.]*\.", raw_block))
            if year_matches:
                raw_block = raw_block[:year_matches[-1].end()]

            # 연도(35년생, 47년생 등) 앞에서 줄바꿈 정리
            formatted = re.sub(r"\s*(\d{2}년생)", r"\n\1", raw_block).strip()
            formatted = re.sub(r"[▲■◆]+", "", formatted).strip()
            if formatted:
                result_data["fortunes"][kor_name] = formatted

    with open("fortune.json", "w", encoding="utf-8") as f:
        json.dump(result_data, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    parse_raw_fortune()
