import json
import re
from datetime import datetime, timezone, timedelta

KST = timezone(timedelta(hours=9))
today_str = datetime.now(KST).strftime("%Y년 %m월 %d일")

def parse_raw_fortune():
    # (한글 띠 이름, 한자 시작 글자) 매핑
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

    # 첫 줄에 날짜가 적혀 있으면 상단 날짜로 사용
    lines = [line.strip() for line in full_text.strip().splitlines() if line.strip()]
    if lines and "년" in lines[0] and "일" in lines[0] and len(lines[0]) < 25:
        result_data["updated_date"] = lines[0]

    for i, (kor_name, hanja) in enumerate(zodiac_pairs):
        if i + 1 < len(zodiac_pairs):
            next_kor, next_hanja = zodiac_pairs[i + 1]
            next_pattern = rf"(?:{next_hanja}|{next_kor})"
        else:
            next_pattern = r"(?:▲|■|◆|한소평|무단전재|Copyright|$)"

        # 한자(예: 亥) 또는 한글(예: 돼지띠)로 시작해서 다음 띠 전까지 추출
        pattern = rf"(?:▲|■|◆|\s|^)(?:{hanja}|{kor_name})\s*([\s\S]*?)(?=(?:▲|■|◆|\s){next_pattern})"
        match = re.search(pattern, full_text)
        
        if match:
            raw_block = match.group(1).strip()
            # 연도(35년생, 47년생, 59년생, 00년생 등) 앞에서 자동으로 줄바꿈 처리
            formatted = re.sub(r"\s*(\d{2}년생)", r"\n\1", raw_block).strip()
            formatted = re.sub(r"[▲■◆]+", "", formatted).strip()
            if formatted:
                result_data["fortunes"][kor_name] = formatted

    with open("fortune.json", "w", encoding="utf-8") as f:
        json.dump(result_data, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    parse_raw_fortune()
