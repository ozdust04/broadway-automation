# main.py
import os
import json
import datetime
from bs4 import BeautifulSoup
from openai import OpenAI

# [보안 프로토콜] 실제 서비스 시에는 가상환경 변수에서 가져오지만, 
# 여기서는 구조 증명을 위해 가상의 플레이스홀더 키를 넣거나 시뮬레이션 모드로 작동시킵니다.
API_KEY = os.environ.get("OPENAI_API_KEY", "MOCK_API_KEY_FOR_TESTING")

def step1_and_2_fetch_and_clean():
    """
    1~2단계: 보안 및 차단 이슈를 우회하기 위해 로컬의 HTML 스냅샷을 읽어와 정제합니다.
    """
    print("\n[시스템] 1~2단계: 일자별 가상 데이터 수집 및 본문 정제 시작...")
    
    # 실제 크롤링(requests.get) 대신 미리 준비한 html 파일을 읽어옵니다.
    with open("sample_news.html", "r", encoding="utf-8") as f:
        html_content = f.read()
        
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # 필요한 핵심 태그만 쏙쏙 골라냅니다 (토큰 절약 기술)
    title = soup.find('h1', class_='story-title').text.strip()
    body = soup.find('div', class_='story-body').text.strip()
    date = soup.find('div', class_='news-card')['data-date']
    url = soup.find('a', class_='story-link')['href']
    
    print(f" 성공적으로 정제됨! (일자: {date} / 제목: {title[:15]}...)")
    return {"date": date, "title": title, "body": body, "url": url}


def step3_ai_analysis(cleaned_data):
    """
    3단계: 정제된 텍스트를 AI에게 전달하여 구조화된 요약본을 받아옵니다.
    """
    print("[시스템] 3단계: 지능형 AI 요약 엔진 가동...")
    
    # 만약 실제 OpenAI API 키가 없다면 시스템 작동 구조만 보여주기 위해 가상 답변(Mock)을 생성합니다.
    if API_KEY == "MOCK_API_KEY_FOR_TESTING":
        print(" (안내: API 키가 설정되지 않아 내부 시뮬레이션 엔진으로 대체합니다.)")
        mock_ai_response = {
            "title": cleaned_data["title"],
            "keywords": ["위키드", "20주년", "특별공연"],
            "summary": "뮤지컬 '위키드'가 20주년을 맞아 오리지널 캐스트인 크리스틴 체노웨스, 이디나 멘젤과 함께 특별 공연을 진행하며, 오늘 10시 티켓 예매가 시작됩니다."
        }
        return mock_ai_response

    # 실제 API 키가 등록되어 있다면 아래 로직이 작동합니다.
    client = OpenAI(api_key=API_KEY)
    prompt = f"아래 뉴스를 요약하고 핵심 키워드 3개를 추출해 JSON 형식으로 답해줘.\n\n제목: {cleaned_data['title']}\n본문: {cleaned_data['body']}"
    
    response = client.chat.completions.create(
        model="gpt-4o-mini", # 비용이 가장 저렴한 경량 모델 선택
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"}
    )
    return json.loads(response.choices[0].message.content)


def step4_morning_report(ai_report, original_url):
    """
    4단계: 매일 아침 8시 배포를 가정한 최종 요약 보고서 출력 (슬랙/메시지 전송 직전 단계)
    """
    print("[시스템] 4단계: 오전 08:00 데일리 브리핑 리포트 발행 완료\n")
    print("=" * 50)
    print(f"📢 [Broadway.com Daily Intel] - 발행일자: {datetime.date.today()}")
    print("=" * 50)
    print(f"📌 기사 제목 : {ai_report['title']}")
    print(f"🏷️ 핵심 키워드: {', '.join(['#' + kw for kw in ai_report['keywords']])}")
    print(f"📝 AI 본문 요약:\n   {ai_report['summary']}")
    print(f"🔗 원문 링크 : {original_url}")
    print("=" * 50)


# 전체 파이프라인 가동
if __name__ == "__main__":
    # 1~2단계 진행
    news_data = step1_and_2_fetch_and_clean()
    # 3단계 진행
    report = step3_ai_analysis(news_data)
    # 4단계 진행
    step4_morning_report(report, news_data["url"])