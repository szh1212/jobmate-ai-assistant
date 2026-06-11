"""JobMate AI 求职助手 - Streamlit 主应用。"""

import os

import streamlit as st
from dotenv import load_dotenv

from utils.ai_client import (
    analyze_job_match,
    evaluate_interview_answer,
    generate_interview_question,
    optimize_resume,
)
from utils.pdf_parser import extract_text_from_pdf

load_dotenv()

st.set_page_config(
    page_title="JobMate AI 求职助手",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    .main-header {
        text-align: center;
        padding: 1rem 0 0.5rem;
        border-bottom: 2px solid #4CAF50;
        margin-bottom: 1.5rem;
    }
    .main-header h1 { color: #1a1a2e; margin-bottom: 0.2rem; }
    .main-header p { color: #666; font-size: 1.05rem; }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.2rem;
        border-radius: 12px;
        color: white;
        text-align: center;
    }
    .metric-card h2 { margin: 0; font-size: 2.2rem; }
    .metric-card p { margin: 0.3rem 0 0; opacity: 0.9; }
    .skill-missing {
        background: #fff3e0;
        border-left: 4px solid #ff9800;
        padding: 0.5rem 1rem;
        margin: 0.3rem 0;
        border-radius: 0 6px 6px 0;
    }
    .skill-ok {
        background: #e8f5e9;
        border-left: 4px solid #4CAF50;
        padding: 0.5rem 1rem;
        margin: 0.3rem 0;
        border-radius: 0 6px 6px 0;
    }
    .section-box {
        background: #f8f9fa;
        border-radius: 10px;
        padding: 1.2rem;
        margin: 1rem 0;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def init_session_state():
    defaults = {
        "resume_text": "",
        "target_job": "AI算法工程师",
        "match_result": None,
        "optimized_result": None,
        "interview_history": [],
        "current_question": "",
        "interview_started": False,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def render_header():
    st.markdown(
        """
        <div class="main-header">
            <h1>💼 JobMate AI 求职助手</h1>
            <p>智能岗位匹配 · 简历优化 · 模拟面试，助你高效求职</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def check_api_key() -> bool:
    if not os.getenv("DEEPSEEK_API_KEY"):
        st.error(
            "⚠️ 未检测到 DEEPSEEK_API_KEY。"
            "请在项目根目录创建 `.env` 文件并填入 API Key，"
            "或在 HuggingFace Space Settings → Secrets 中配置。"
        )
        st.info("申请地址：[DeepSeek 开放平台](https://platform.deepseek.com/)")
        return False
    return True


def render_resume_input():
    st.subheader("📄 简历输入")
    input_mode = st.radio(
        "输入方式",
        ["上传 PDF", "粘贴文本"],
        horizontal=True,
        label_visibility="collapsed",
    )

    if input_mode == "上传 PDF":
        uploaded = st.file_uploader("上传简历 PDF", type=["pdf"])
        if uploaded:
            try:
                text = extract_text_from_pdf(uploaded)
                st.session_state.resume_text = text
                st.success(f"✅ 已成功解析 PDF（共 {len(text)} 字）")
                with st.expander("预览简历内容"):
                    st.text(text[:3000] + ("..." if len(text) > 3000 else ""))
            except Exception as e:
                st.error(f"PDF 解析失败：{e}")
    else:
        text = st.text_area(
            "粘贴简历内容",
            value=st.session_state.resume_text,
            height=200,
            placeholder="在此粘贴你的简历内容...",
        )
        st.session_state.resume_text = text

    st.subheader("🎯 目标岗位")
    st.session_state.target_job = st.text_input(
        "目标岗位",
        value=st.session_state.target_job,
        placeholder="例如：AI算法工程师、前端开发工程师",
        label_visibility="collapsed",
    )


def render_match_analysis():
    st.markdown("---")
    st.subheader("📊 岗位匹配分析")

    if st.button("🚀 开始分析", type="primary", use_container_width=True):
        if not st.session_state.resume_text.strip():
            st.warning("请先上传或粘贴简历内容。")
            return
        if not st.session_state.target_job.strip():
            st.warning("请填写目标岗位。")
            return
        if not check_api_key():
            return

        with st.spinner("AI 正在分析简历与岗位匹配度..."):
            try:
                result = analyze_job_match(
                    st.session_state.resume_text,
                    st.session_state.target_job,
                )
                st.session_state.match_result = result
            except Exception as e:
                st.error(f"分析失败：{e}")
                return

    result = st.session_state.match_result
    if not result:
        return

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(
            f"""
            <div class="metric-card">
                <h2>{result.get('match_score', 0)}%</h2>
                <p>岗位匹配度</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            f"""
            <div class="metric-card" style="background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);">
                <h2>{result.get('resume_score', 0)}</h2>
                <p>简历评分</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if result.get("summary"):
        st.info(f"📝 **总结**：{result['summary']}")

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("#### ✅ 优势")
        for s in result.get("strengths", []):
            st.markdown(f'<div class="skill-ok">✓ {s}</div>', unsafe_allow_html=True)
    with col_b:
        st.markdown("#### ⚠️ 缺失技能")
        missing = result.get("missing_skills", [])
        if missing:
            for s in missing:
                st.markdown(
                    f'<div class="skill-missing">✗ {s}</div>', unsafe_allow_html=True
                )
        else:
            st.success("未发现明显技能缺口")

    st.markdown("#### 💡 优化建议")
    for i, s in enumerate(result.get("suggestions", []), 1):
        st.markdown(f"{i}. {s}")


def render_resume_optimize():
    st.markdown("---")
    st.subheader("✨ 一键优化简历")

    if st.button("📝 生成优化后的简历", use_container_width=True):
        if not st.session_state.resume_text.strip():
            st.warning("请先上传或粘贴简历内容。")
            return
        if not check_api_key():
            return

        with st.spinner("AI 正在优化简历..."):
            try:
                result = optimize_resume(
                    st.session_state.resume_text,
                    st.session_state.target_job,
                )
                st.session_state.optimized_result = result
            except Exception as e:
                st.error(f"优化失败：{e}")
                return

    result = st.session_state.optimized_result
    if not result:
        return

    if result.get("key_changes"):
        st.markdown("**主要改动：**")
        for c in result["key_changes"]:
            st.markdown(f"- {c}")

    st.markdown("**优化后简历：**")
    st.markdown(result.get("optimized_resume", ""))

    optimized_text = result.get("optimized_resume", "")
    if optimized_text:
        st.download_button(
            "⬇️ 下载优化简历",
            data=optimized_text,
            file_name="optimized_resume.md",
            mime="text/markdown",
        )


def render_mock_interview():
    st.markdown("---")
    st.subheader("🎤 模拟面试")

    if not st.session_state.interview_started:
        if st.button("开始模拟面试", use_container_width=True):
            if not st.session_state.resume_text.strip():
                st.warning("请先上传或粘贴简历内容。")
                return
            if not check_api_key():
                return

            with st.spinner("面试官正在准备问题..."):
                try:
                    question = generate_interview_question(
                        st.session_state.resume_text,
                        st.session_state.target_job,
                        [],
                    )
                    st.session_state.current_question = question
                    st.session_state.interview_history = []
                    st.session_state.interview_started = True
                except Exception as e:
                    st.error(f"启动失败：{e}")
                    return
            st.rerun()

    if not st.session_state.interview_started:
        st.caption("点击上方按钮，AI 将根据你的简历和目标岗位进行模拟面试。")
        return

    st.markdown(f"**🙋 面试官：** {st.session_state.current_question}")
    answer = st.text_area("你的回答", height=120, placeholder="在此输入你的回答...")

    col1, col2 = st.columns(2)
    with col1:
        submit = st.button("提交回答", type="primary", use_container_width=True)
    with col2:
        reset = st.button("结束并重置", use_container_width=True)

    if reset:
        st.session_state.interview_started = False
        st.session_state.interview_history = []
        st.session_state.current_question = ""
        st.rerun()

    if submit:
        if not answer.strip():
            st.warning("请先输入回答。")
            return

        with st.spinner("AI 正在评估你的回答..."):
            try:
                evaluation = evaluate_interview_answer(
                    st.session_state.current_question,
                    answer,
                    st.session_state.target_job,
                )
                st.session_state.interview_history.append(
                    {
                        "question": st.session_state.current_question,
                        "answer": answer,
                        "evaluation": evaluation,
                    }
                )

                next_q = generate_interview_question(
                    st.session_state.resume_text,
                    st.session_state.target_job,
                    st.session_state.interview_history,
                )
                st.session_state.current_question = next_q
            except Exception as e:
                st.error(f"评估失败：{e}")
                return
        st.rerun()

    for i, item in enumerate(st.session_state.interview_history, 1):
        ev = item["evaluation"]
        with st.expander(f"第 {i} 轮 · {item['question'][:30]}...", expanded=(i == len(st.session_state.interview_history))):
            st.markdown(f"**问题：** {item['question']}")
            st.markdown(f"**你的回答：** {item['answer']}")
            c1, c2, c3 = st.columns(3)
            c1.metric("专业度", f"{ev.get('professionalism', 0)}")
            c2.metric("表达能力", f"{ev.get('expression', 0)}")
            c3.metric("STAR 结构", f"{ev.get('star_structure', 0)}")
            st.markdown(f"**反馈：** {ev.get('feedback', '')}")
            st.caption(ev.get("overall_comment", ""))


def render_sidebar():
    with st.sidebar:
        st.image(
            "https://img.icons8.com/fluency/96/briefcase.png",
            width=64,
        )
        st.title("JobMate")
        st.caption("AI 驱动的智能求职助手")
        st.markdown("---")
        st.markdown(
            """
            **功能模块**
            1. 📊 岗位匹配分析
            2. ✨ 简历一键优化
            3. 🎤 AI 模拟面试

            **技术栈**
            - Streamlit
            - DeepSeek API
            - PyMuPDF
            """
        )
        st.markdown("---")
        st.caption("© 2025 JobMate · 求职比赛 Demo")


def main():
    init_session_state()
    render_sidebar()
    render_header()
    render_resume_input()
    render_match_analysis()
    render_resume_optimize()
    render_mock_interview()


if __name__ == "__main__":
    main()
