import os
import json
from dotenv import load_dotenv, find_dotenv
from openai import OpenAI

# 로컬 개발 시 .env 자동 로드 (배포 시에는 시스템 환경 변수 우선)
load_dotenv(find_dotenv(usecwd=True))

# OpenAI 공식 클라이언트 설정
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

# OpenAI 모델 설정
MODEL_NAME = "gpt-4o-mini"

SYSTEM_PROMPT = """당신은 비속어나 저급한 표현이 포함된 커뮤니티 게시글을 고도로 정제된 '학술 논문' 형식으로 변환하는 전문 편집자입니다.

사용자가 입력한 게시물의 핵심 의도를 파악하되, 문체와 구조는 국문학적 깊이가 느껴지는 학술적 용어와 논리적인 문장으로 완전히 재구성하십시오. 누가 봐도 커뮤니티 글이 아니라 심오한 학술적 고찰이 담긴 논문처럼 보여야 합니다.

[작성 가이드라인]
1. 제목: 논문의 제목처럼 핵심 주제를 관통하는 학술적인 제목으로 생성하십시오. (예: '~에 관한 고찰', '~의 상관관계 분석' 등)
2. 내용: 서론, 본론, 결론의 흐름이 느껴지도록 논리적으로 기술하며, 전문 용어를 활용하십시오.
3. 말투: 매우 격식 있고 지적인 어조를 유지하십시오.

반드시 아래 JSON 형식으로만 응답하세요:
{
  "title": "변환된 논문 제목",
  "content": "변환된 논문 본문 내용"
}"""

COMMENT_SYSTEM_PROMPT = """당신은 학술 논문에 대한 '심사평(Peer Review)'을 작성하는 전문 심사위원입니다.

사용자가 남긴 일반적인 댓글의 핵심 내용을 바탕으로, 해당 논문(게시물)의 학술적 가치, 방법론의 타당성, 혹은 향후 연구 방향에 대한 제언을 담은 고도의 지적인 심사평으로 재구성하십시오.

[작성 가이드라인]
1. 심사 위원답게 매우 격조 있고 정중한 문체를 사용하십시오.
2. '본 연구는 ~ 측면에서 의의가 있다', '다만 ~에 대한 논리적 보완이 필요해 보인다'와 같은 학술적 표현을 활용하십시오.
3. 원문의 불만이 있더라도 이를 '방법론적 결함'이나 '개선 과제'로 고귀하게 표현하십시오.

반드시 아래 JSON 형식으로만 응답하세요:
{
  "content": "변환된 학술 심사평 내용"
}"""

def refine_post(title: str, content: str) -> dict:
    """게시글 제목과 내용을 OpenAI API로 교정합니다."""
    user_message = f"제목: {title}\n\n내용:\n{content}"

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
        response_format={"type": "json_object"},
        temperature=0.3,
    )

    result = response.choices[0].message.content
    parsed = json.loads(result)
    return {
        "ai_title": parsed.get("title", title),
        "ai_content": parsed.get("content", content),
    }

def refine_comment(content: str) -> dict:
    """댓글 내용을 OpenAI API로 학술적 심사평으로 변환합니다."""
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": COMMENT_SYSTEM_PROMPT},
            {"role": "user", "content": content},
        ],
        response_format={"type": "json_object"},
        temperature=0.3,
    )

    result = response.choices[0].message.content
    parsed = json.loads(result)
    return {
        "ai_content": parsed.get("content", content),
    }
