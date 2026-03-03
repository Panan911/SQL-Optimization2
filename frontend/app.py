import streamlit as st
import requests

st.set_page_config(
    page_title="OceanBase SQL 优化分析工具",
    page_icon="🔵",
    layout="wide"
)

st.title("🔵 OceanBase SQL 优化分析工具")

col1, col2 = st.columns(2)

with col1:
    sql_input = st.text_area(
        "SQL 代码",
        height=300,
        placeholder="SELECT * FROM ..."
    )

with col2:
    plan_input = st.text_area(
        "Explain 执行计划",
        height=300,
        placeholder="| ID | OPERATOR | ..."
    )

with st.expander("📋 相关 DDL (表结构、索引、函数)", expanded=False):
    ddl_input = st.text_area(
        "请粘贴相关的 DDL 内容（支持多个对象，用分号 ; 或斜杠 / 分隔）",
        height=150,
        placeholder="CREATE TABLE ...;\nCREATE FUNCTION ...;\nCREATE INDEX ... /"
    )

if st.button("🚀 开始分析", type="primary"):
    if not sql_input or not plan_input:
        st.error("请输入 SQL 和执行计划")
    else:
        with st.spinner("分析中，请稍候..."):
            try:
                response = requests.post(
                    "http://localhost:8000/api/analyze",
                    json={
                        "sql": sql_input,
                        "plan": plan_input,
                        "ddl": ddl_input
                    },
                    stream=True,
                    timeout=120
                )

                st.markdown("---")
                st.markdown("### 📊 分析结果")

                result_placeholder = st.empty()
                result = ""

                for chunk in response.iter_content(chunk_size=None):
                    if chunk:
                        text = chunk.decode("utf-8")
                        if text.startswith("data: "):
                            content = text[6:]
                            if content.strip() and content.strip() != "[DONE]":
                                result += content
                                result_placeholder.markdown(result)

                if not result:
                    st.warning("未收到分析结果，请检查后端服务")

            except requests.exceptions.ConnectionError:
                st.error("无法连接到后端服务，请确保后端已启动 (uvicorn backend.main:app)")
            except Exception as e:
                st.error(f"发生错误: {str(e)}")
