"""DeepSeek API 封装。"""

import json
import os
import re
from typing import Any

from openai import OpenAI


def get_client() -> OpenAI:
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        raise ValueError(
            "未配置 DEEPSEEK_API_KEY。请在 .env 文件中设置，"
            "或在 HuggingFace Space 的 Settings → Secrets 中添加。"
        )
    return OpenAI(api_key=api_key, base_url="https://api.deepseek.com")


def _extract_json(text: str) -> dict[str, Any]:
    """从模型回复中提取 JSON 对象。"""
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{[\s\S]*\}", text)
        if match:
            return json.loads(match.group())
        raise ValueError("AI 返回格式异常，请重试。")


def _chat(system: str, user: str, temperature: float = 0.3) -> str:
    client = get_client()
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=temperature,
    )
    return response.choices[0].message.content or ""


def analyze_job_match(resume: str, target_job: str) -> dict[str, Any]:
    """分析简历与目标岗位的匹配度。"""
    system = (
        "你是资深 HR 与职业规划顾问，擅长简历诊断与岗位匹配分析。"
        "请严格以 JSON 格式回复，不要包含 markdown 代码块。"
    )
    user = f"""请分析以下简历与目标岗位的匹配情况。

【目标岗位】
{target_job}

【简历内容】
{resume}

请返回 JSON，字段如下：
{{
  "match_score": 0-100 的整数，岗位匹配度,
  "resume_score": 0-100 的整数，简历整体质量评分,
  "strengths": ["优势1", "优势2", ...],
  "missing_skills": ["缺失技能1", "缺失技能2", ...],
  "suggestions": ["优化建议1", "优化建议2", ...],
  "summary": "一句话总结"
}}"""
    return _extract_json(_chat(system, user))


def optimize_resume(resume: str, target_job: str) -> dict[str, Any]:
    """生成优化后的简历。"""
    system = (
        "你是专业简历优化顾问，擅长用 STAR 法则和量化成果改写简历。"
        "请严格以 JSON 格式回复，不要包含 markdown 代码块。"
    )
    user = f"""请针对目标岗位优化以下简历，保留真实信息，不虚构经历。

【目标岗位】
{target_job}

【原始简历】
{resume}

请返回 JSON，字段如下：
{{
  "optimized_resume": "完整优化后的简历文本（Markdown 格式）",
  "key_changes": ["主要改动1", "主要改动2", ...]
}}"""
    return _extract_json(_chat(system, user, temperature=0.5))


def generate_interview_question(resume: str, target_job: str, history: list[dict]) -> str:
    """生成下一道模拟面试题。"""
    system = "你是面试官，针对候选人的简历和目标岗位进行专业面试。每次只问一个问题。"
    history_text = ""
    for item in history:
        history_text += f"面试官：{item['question']}\n候选人：{item['answer']}\n\n"
    user = f"""【目标岗位】{target_job}

【简历摘要】
{resume[:2000]}

【已有问答】
{history_text or "（尚无）"}

请提出下一道面试问题，只输出问题本身，不要其他内容。"""
    return _chat(system, user, temperature=0.7).strip()


def evaluate_interview_answer(
    question: str, answer: str, target_job: str
) -> dict[str, Any]:
    """评估面试回答。"""
    system = (
        "你是专业面试评估官，从专业度、表达能力和 STAR 结构三个维度打分。"
        "请严格以 JSON 格式回复，不要包含 markdown 代码块。"
    )
    user = f"""【目标岗位】{target_job}

【面试问题】{question}

【候选人回答】{answer}

请返回 JSON：
{{
  "professionalism": 0-100 整数，专业度,
  "expression": 0-100 整数，表达能力,
  "star_structure": 0-100 整数，STAR 结构运用,
  "feedback": "具体改进建议",
  "overall_comment": "一句话总评"
}}"""
    return _extract_json(_chat(system, user))
