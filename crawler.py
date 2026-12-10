import json
import re
from datetime import datetime, timezone, timedelta

KST = timezone(timedelta(hours=9))
today_str = datetime.now(KST).strftime("%Y년 %m월 %d일")

def parse_raw_fortune():
    hanja_to_kor = {
        "子": "쥐띠", "丑": "소띠", "寅": "호랑이띠", "卯": "토끼띠",
        "辰": "용띠", "巳": "뱀띠", "말띠": "말띠", "午": "말띠",
        "未": "양띠", "申": "원숭이띠", "酉": "닭띠", "戌": "개띠", "亥": "돼지띠"
    }
    zodiac_order = ["쥐띠", "소띠", "호랑이띠", "토끼띠", "용띠", "뱀띠", "말띠", "양띠", "원숭이띠", "닭띠", "개띠", "돼지띠"]

    result_data = {
        "updated_date": today_str,
        "fortunes": {z: "운세 내용이 입력되지 않았습니다." for z in zodiac_order}
    }

    with open("raw_fortune.txt", "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f.readlines() if line.strip()]

    if lines and "년" in lines[0] and "일" in lines[0] and len(lines[0]) < 25:
        result_data["updated_date"] = lines[0]

    for line in lines:
        # 줄의 맨 첫 글자가 한자(子~亥)일 때만 해당 띠로 인식 (본문 속 '돼지띠' 단어 무시)
        first_char = line[0]
        if first_char in hanja_to_kor:
            kor_name = hanja_to_kor[first_char]
            content = line[1:].strip()

            year_items = re.findall(r"\d{2}년생[^.]*\.", content)
            if year_items:
                result_data["fortunes"][kor_name] = "\n".join(year_items)

    with open("fortune.json", "w", encoding="utf-8") as f:
        json.dump(result_data, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    parse_raw_fortune()
