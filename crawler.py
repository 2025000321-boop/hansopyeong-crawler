import json
import re
from datetime import datetime, timezone, timedelta

KST = timezone(timedelta(hours=9))
today_str = datetime.now(KST).strftime("%Y년 %m월 %d일")

def parse_raw_fortune():
    zodiacs = ["쥐띠", "소띠", "호랑이띠", "토끼띠", "용띠", "뱀띠", "말띠", "양띠", "원숭이띠", "닭띠", "개띠", "돼지띠"]
    result_data = {
        "updated_date": today_str,
        "fortunes": {z: "운세 내용이 입력되지 않았습니다." for z in zodiacs}
    }

    with open("raw_fortune.txt", "r", encoding="utf-8") as f:
        full_text = f.read()

    # 첫 줄에 날짜(예: 2026년 12월 11일)가 적혀 있으면 그 날짜를 사용
    first_line = full_text.strip().splitlines()[0] if full_text.strip() else ""
    if "년" in first_line and "일" in first_line and len(first_line) < 25:
        result_data["updated_date"] = first_line.strip()

    for i, z in enumerate(zodiacs):
        next_z = zodiacs[i + 1] if i + 1 < len(zodiacs) else r"(?:▲|■|◆|한소평|무단전재|Copyright|$)"
        pattern = rf"(?:▲|■|◆|\s|^){z}\s*([\s\S]*?)(?=(?:▲|■|◆|\s){next_z})"
        match = re.search(pattern, full_text)
        if match:
            raw_block = match.group(1).strip()
            # 연도(47년생, 59년생 등) 앞에 자동으로 줄바꿈 정리
            formatted = re.sub(r"\s*(\d{2}년생)", r"\n\1", raw_block).strip()
            formatted = re.sub(r"[▲■◆]+", "", formatted).strip()
            if formatted:
                result_data["fortunes"][z] = formatted

    with open("fortune.json", "w", encoding="utf-8") as f:
        json.dump(result_data, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    parse_raw_fortune()
