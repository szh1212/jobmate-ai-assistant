---
title: JobMate AI 求职助手
emoji: 💼
colorFrom: blue
colorTo: green
sdk: streamlit
sdk_version: "1.40.0"
app_file: app.py
pinned: false
license: mit
---

# JobMate AI 求职助手

智能岗位匹配 · 简历优化 · 模拟面试，帮助学生高效求职。

## 在线体验

部署后访问：`https://<your-username>-jobmate.hf.space`

## 功能

- **岗位匹配分析**：上传 PDF 或粘贴简历，输入目标岗位，获取匹配度、缺失技能与优化建议
- **简历一键优化**：针对目标岗位生成 STAR 法则优化版简历，支持下载
- **AI 模拟面试**：基于简历与岗位进行多轮面试，评估专业度、表达力与 STAR 结构

## 本地运行

```bash
git clone <your-repo-url>
cd JobMate
pip install -r requirements.txt
cp .env.example .env
# 编辑 .env，填入 DEEPSEEK_API_KEY
streamlit run app.py
```

## HuggingFace Space 部署

1. 在 [HuggingFace](https://huggingface.co/) 注册账号
2. 新建 Space，选择 **Streamlit** SDK
3. 将本项目推送到 Space 关联的 Git 仓库
4. 在 Space **Settings → Secrets** 中添加：
   - `DEEPSEEK_API_KEY` = 你的 DeepSeek API Key
5. 等待自动构建，完成后即可公网访问

## 环境变量

| 变量名 | 说明 |
|--------|------|
| `DEEPSEEK_API_KEY` | DeepSeek API 密钥，[申请地址](https://platform.deepseek.com/) |

## 技术栈

- 前端：Streamlit
- 后端：Python
- AI：DeepSeek API（deepseek-chat）
- PDF 解析：PyMuPDF
