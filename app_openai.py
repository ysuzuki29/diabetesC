import streamlit as st
from openai import OpenAI

# ページ設定
st.set_page_config(page_title="生活習慣病予防 AIコーチ", page_icon="🥗")

# サイドバーでAPIキーの設定（実際の運用時は環境変数などが望ましい）
with st.sidebar:
    st.title("設定")
    api_key = st.text_input("OpenAI API Keyを入力してください", type="password")
    st.info("※このアプリは生活習慣病予防のアドバイスを目的にしています。診断には医師の指示を仰いでください。")

st.title("🥗 生活習慣病予防 AIコーチ")
st.write("あなたの基本情報と最近の食事から、次に食べるべき最適なメニューを提案します。")

# --- ユーザー情報入力エリア ---
st.header("1. 基本情報の入力")
col1, col2, col3 = st.columns(3)

with col1:
    age = st.number_input("年齢", min_value=0, max_value=120, value=40)
with col2:
    gender = st.selectbox("性別", ["男性", "女性", "回答しない"])
with col3:
    weight = st.number_input("体重 (kg)", min_value=30.0, max_value=200.0, value=65.0, step=0.1)

# --- 食事履歴入力エリア ---
st.header("2. 直近1週間の食事内容")
meals_history = st.text_area(
    "覚えている範囲で記入してください（例：朝はパン、昼は外食のラーメンが多い、夜は自炊だが野菜不足など）",
    placeholder="例：月曜日：朝食なし、昼食は牛丼、夕食はコンビニ弁当。火曜日：...全体的に炭水化物が多く、野菜をあまり食べていません。"
)

# --- 次の食事の提案ロジック ---
if st.button("次の食事の提案を受ける"):
    if not api_key:
        st.error("APIキーを入力してください。")
    elif not meals_history:
        st.warning("食事履歴を入力してください。")
    else:
        with st.spinner("AI管理栄養士があなたの履歴を分析中..."):
            try:
                client = OpenAI(api_key=api_key)
                
                # プロンプトの構築
                prompt = f"""
                あなたは高度な知識を持つ管理栄養士です。生活習慣病（高血圧、糖尿病、脂質異常症）の予防を目的としています。
                以下のユーザー情報と食事履歴を分析し、**「次の1食」**に何を食べるべきか具体的に提案してください。

                【ユーザー属性】
                年齢: {age}歳
                性別: {gender}
                体重: {weight}kg

                【直近1週間の食事履歴】
                {meals_history}

                【回答の構成】
                1. 履歴の分析（現在の課題点：塩分、糖質、脂質、食物繊維などの観点から）
                2. 次の食事の具体的な提案（メニュー名と主な食材）
                3. そのメニューを選んだ理由（予防の観点から）
                4. ワンポイントアドバイス
                """

                response = client.chat.completions.create(
                    model="gpt-4o",  # または gpt-3.5-turbo
                    messages=[{"role": "system", "content": "あなたは親切でプロフェッショナルな管理栄養士です。"},
                              {"role": "user", "content": prompt}]
                )

                answer = response.choices[0].message.content
                
                # 結果表示
                st.success("分析が完了しました！")
                st.markdown("---")
                st.markdown(answer)
                
            except Exception as e:
                st.error(f"エラーが発生しました: {e}")

# フッター
st.markdown("---")
st.caption("Powered by Streamlit & OpenAI. データの保存は行われません。")
