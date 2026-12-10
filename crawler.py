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

    # 첫 줄에 날짜가 있으면 상단 날짜로 반영
    lines = [line.strip() for line in full_text.strip().splitlines() if line.strip()]
    if lines and "년" in lines[0] and "일" in lines[0] and len(lines[0]) < 25:
        result_data["updated_date"] = lines[0]

    for i, (kor_name, hanja) in enumerate(zodiac_pairs):
        if i + 1 < len(zodiac_pairs):
            next_hanja = zodiac_pairs[i + 1][1]
            # 한자(예: 卯) 바로 뒤에 숫자가 오는 지점부터 다음 한자(예: 辰) 바로 앞까지만 추출
            pattern = rf"{hanja}\s*(\d{{2}}년생[\s\S]*?)(?={next_hanja}\s*\d{{2}}년생)"
        else:
            # 마지막 돼지띠(亥)는 '亥' 뒤의 나이별 문장들만 추출
            pattern = rf"{hanja}\s*(\d{{2}}년생[\s\S]*)$"

        match = re.search(pattern, full_text)
        if match:
            raw_block = match.group(1).strip()
            # 'OO년생 ~.' 패턴만 깔끔하게 리스트로 뽑음 (뒤에 붙는 잡문구 자동 제거)
            year_items = re.findall(r"\d{2}년생[^.\n]*\.", raw_block)
            if year_items:
                result_data["fortunes"][kor_name] = "\n".join(year_items)

    with open("fortune.json", "w", encoding="utf-8") as f:
        json.dump(result_data, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    parse_raw_fortune()
