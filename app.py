import streamlit as st
import google.generativeai as genai
import json

# ==========================================
# ⬇️ 請將你的 API Key 貼在下面引號中 ⬇️
API_KEY = st.secrets["GEMINI_API_KEY"]
# ==========================================

genai.configure(api_key=API_KEY)

# --- 核心大腦 (Logic) ---

def generate_plan_logic(goal, level):
    # ✅ 已更新為你帳號專用的 2.5 Flash 模型
    model = genai.GenerativeModel("gemini-2.5-flash")
    
    prompt = f"""
    You are an expert language coach. Generate a 3-day Japanese plan.
    Goal: {goal}, Level: {level}.
    Constraints: Output strictly valid JSON.
    JSON Structure: {{ "days": [ {{ "day": 1, "topic": "...", "task": "..." }} ] }}
    """
    try:
        response = model.generate_content(prompt)
        text = response.text.replace("```json", "").replace("```", "").strip()
        return json.loads(text)
    except Exception as e:
        return {"error": str(e)}

def chat_drill_logic(history, user_input):
    # ✅ 已更新為你帳號專用的 2.5 Flash 模型
    model = genai.GenerativeModel("gemini-2.5-flash")
    
    system_instruction = """
    Role: Japanese Language Drill Sergeant.
    Task: 
    1. Ask short questions in Japanese about daily life.
    2. Wait for user reply.
    3. Correct errors briefly, then ask the next question immediately.
    """
    
    gemini_history = []
    for msg in history:
        role = "user" if msg["role"] == "user" else "model"
        gemini_history.append({"role": role, "parts": [msg["parts"][0]]})

    chat = model.start_chat(history=gemini_history)
    response = chat.send_message(f"{system_instruction} \n User input: {user_input}")
    return response.text

# --- 介面設計 (UI) ---
st.set_page_config(page_title="AI Jap Coach", layout="wide")

mode = st.sidebar.radio("選擇模式", ["📅 30天課表生成", "🗣️ 口說特訓"])

if mode == "📅 30天課表生成":
    st.title("🇯🇵 你的客製化學習路徑")
    user_goal = st.text_input("你的目標是？", "Order food in Tokyo")
    if st.button("生成計畫"):
        with st.spinner("AI 正在規劃中..."):
            data = generate_plan_logic(user_goal, "Beginner")
            if "error" in data:
                st.error(f"錯誤代碼: {data['error']}")
            else:
                for day in data.get('days', []):
                    st.success(f"Day {day['day']}: {day['topic']} - {day['task']}")

elif mode == "🗣️ 口說特訓":
    st.title("🔥 高強度口說對練")
    
    if "messages" not in st.session_state:
        st.session_state.messages = []
        st.session_state.messages.append({"role": "model", "parts": ["こんにちは！ (Hello!)"]})

    for msg in st.session_state.messages:
        role = "🤖 AI" if msg["role"] == "model" else "👤 你"
        with st.chat_message(role):
            st.write(msg["parts"][0])

    if prompt := st.chat_input("輸入日文..."):
        st.chat_message("👤 你").write(prompt)
        try:
            response = chat_drill_logic(st.session_state.messages, prompt)
            st.chat_message("🤖 AI").write(response)
            
            st.session_state.messages.append({"role": "user", "parts": [prompt]})
            st.session_state.messages.append({"role": "model", "parts": [response]})
        except Exception as e:
            st.error(f"對話錯誤: {e}")

