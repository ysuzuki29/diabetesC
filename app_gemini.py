import streamlit as st
import google.generativeai as genai
import os

# --- 設定 ---
st.set_page_config(page_title="生活習慣病予防・食事提案アドバイザー", layout="centered")

# サイドバーでAPIキーを入力（または環境変数から読み込み）
api_key = st.sidebar.text_input("Gemini API Key", type="password")

if api_key:
    genai.configure(api_key=api_key)
else:
    st.warning("サイドバーにGemini APIキーを入力してください。")

# --- アプリケーションUI ---
st.title("🥗 生活習慣病予防アドバイザー")
st.write("あなたの基本情報と最近の食事内容をもとに、次に食べるべき最適なメニューを提案します。")

# ユーザー情報の入力
with st.form("user_profile"):
    col1, col2, col3 = st.columns(3)
    with col1:
        age = st.number_input("年齢", min_value=0, max_value=120, value=30)
    with col2:
        gender = st.selectbox("性別", ["男性", "女性", "その他"])
    with col3:
        weight = st.number_input("体重 (kg)", min_value=0.0, max_value=200.0, value=60.0, step=0.1)
    
    diet_history = st.text_area(
        "直前1週間の食事内容（覚えている範囲で具体的に）",
        placeholder="例：朝はパンとコーヒー、昼はコンビニ弁当が多い。夜は外食でラーメンや唐揚げをよく食べた。野菜が不足気味。"
    )
    
    submitted = st.form_submit_button("次の食事を提案してもらう")

# --- ロジック ---
if submitted:
    if not api_key:
        st.error("APIキーが設定されていません。")
    elif not diet_history:
        st.error("食事内容を入力してください。")
    else:
        with st.spinner("AI管理栄養士が献立を考えています..."):
            try:
                # Geminiへのプロンプト作成
                model = genai.GenerativeModel("gemini-1.5-flash")
                
                prompt = f"""
                あなたはプロの管理栄養士です。生活習慣病（高血圧、糖尿病、脂質異常症など）を予防するための食事アドバイスを行ってください。
                
                【ユーザー情報】
                年齢: {age}歳
                性別: {gender}
                体重: {weight}kg
                直前1週間の食事傾向: {diet_history}
                
                上記の情報に基づき、以下の3点を日本語で回答してください。
                1. 現在の食事傾向の分析（不足している栄養素や改善点）
                2. 次に摂るべき「具体的な食事メニュー」の提案
                3. そのメニューを選んだ理由と、生活習慣病予防のためのワンポイントアドバイス
                """
                
                response = model.generate_content(prompt)
                
                # 結果の表示
                st.markdown("---")
                st.subheader("📋 AI管理栄養士からの提案")
                st.markdown(response.text)
                
            except Exception as e:
                st.error(f"エラーが発生しました: {e}")

# 免責事項
st.info("※本アプリはAIによる提案であり、医学的な診断に代わるものではありません。持病のある方は医師の指示に従ってください。")
