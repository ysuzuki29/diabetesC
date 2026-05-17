import streamlit as st
import anthropic
import json
from datetime import datetime, timedelta

# ─── ページ設定 ───────────────────────────────────────────────
st.set_page_config(
    page_title="🥗 生活習慣予防アプリ",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── カスタムCSS ───────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@300;400;500;700&family=Playfair+Display:wght@600&display=swap');

/* 全体背景 */
html, body, [data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #f0faf4 0%, #e8f5e9 50%, #f3e5f5 100%);
    font-family: 'Noto Sans JP', sans-serif;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1b5e20 0%, #2e7d32 60%, #388e3c 100%) !important;
}

[data-testid="stSidebar"] * {
    color: #ffffff !important;
}

[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stNumberInput label,
[data-testid="stSidebar"] .stSlider label {
    color: #c8e6c9 !important;
    font-weight: 500;
    font-size: 0.9rem;
}

/* ヘッダー */
.app-header {
    background: linear-gradient(135deg, #2e7d32, #1b5e20);
    color: white;
    padding: 2rem 2.5rem;
    border-radius: 16px;
    margin-bottom: 1.5rem;
    box-shadow: 0 8px 32px rgba(46,125,50,0.3);
    position: relative;
    overflow: hidden;
}
.app-header::before {
    content: "";
    position: absolute;
    top: -40px; right: -40px;
    width: 180px; height: 180px;
    background: rgba(255,255,255,0.07);
    border-radius: 50%;
}
.app-header h1 {
    font-family: 'Playfair Display', serif;
    font-size: 2.2rem;
    margin: 0 0 0.3rem 0;
    letter-spacing: 1px;
}
.app-header p {
    opacity: 0.85;
    font-size: 0.95rem;
    margin: 0;
}

/* セクションカード */
.section-card {
    background: white;
    border-radius: 14px;
    padding: 1.5rem 1.8rem;
    margin-bottom: 1.2rem;
    box-shadow: 0 4px 16px rgba(0,0,0,0.07);
    border-left: 5px solid #4caf50;
}
.section-title {
    font-size: 1.1rem;
    font-weight: 700;
    color: #1b5e20;
    margin-bottom: 1rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}

/* 食事入力エリア */
.meal-day {
    background: #f9fbe7;
    border-radius: 10px;
    padding: 0.8rem 1rem;
    margin-bottom: 0.7rem;
    border: 1px solid #dce775;
}
.meal-day-label {
    font-weight: 600;
    color: #33691e;
    font-size: 0.9rem;
    margin-bottom: 0.4rem;
}

/* 提案カード */
.suggestion-card {
    background: linear-gradient(135deg, #e8f5e9, #f1f8e9);
    border-radius: 14px;
    padding: 1.8rem 2rem;
    box-shadow: 0 6px 24px rgba(46,125,50,0.12);
    border: 1px solid #a5d6a7;
    margin-top: 1rem;
}
.suggestion-title {
    font-family: 'Playfair Display', serif;
    font-size: 1.4rem;
    color: #1b5e20;
    margin-bottom: 1rem;
    border-bottom: 2px solid #a5d6a7;
    padding-bottom: 0.6rem;
}

/* ボタン */
.stButton > button {
    background: linear-gradient(135deg, #2e7d32, #43a047) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.7rem 2rem !important;
    font-size: 1rem !important;
    font-weight: 600 !important;
    font-family: 'Noto Sans JP', sans-serif !important;
    box-shadow: 0 4px 12px rgba(46,125,50,0.35) !important;
    transition: all 0.2s ease !important;
    cursor: pointer !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 18px rgba(46,125,50,0.45) !important;
}

/* テキストエリア */
.stTextArea textarea {
    border-radius: 8px !important;
    border: 1.5px solid #a5d6a7 !important;
    font-family: 'Noto Sans JP', sans-serif !important;
    font-size: 0.9rem !important;
}
.stTextArea textarea:focus {
    border-color: #2e7d32 !important;
    box-shadow: 0 0 0 3px rgba(46,125,50,0.12) !important;
}

/* プログレス */
.health-score {
    display: flex;
    align-items: center;
    gap: 1rem;
    padding: 1rem;
    background: #e8f5e9;
    border-radius: 10px;
    margin-bottom: 1rem;
}
.score-value {
    font-size: 2.5rem;
    font-weight: 700;
    color: #2e7d32;
}
.score-label {
    color: #388e3c;
    font-size: 0.85rem;
}
</style>
""", unsafe_allow_html=True)

# ─── ヘッダー ───────────────────────────────────────────────
st.markdown("""
<div class="app-header">
    <h1>🥗 生活習慣予防アプリ</h1>
    <p>あなたの食生活を分析し、健康的な食事をAIが提案します</p>
</div>
""", unsafe_allow_html=True)

# ─── サイドバー：プロフィール ───────────────────────────────────
with st.sidebar:
    st.markdown("## 👤 プロフィール入力")
    st.markdown("---")

    age = st.number_input("年齢", min_value=10, max_value=100, value=35, step=1)
    gender = st.selectbox("性別", ["男性", "女性", "その他"])
    weight = st.number_input("体重 (kg)", min_value=20.0, max_value=200.0, value=65.0, step=0.5)
    height = st.number_input("身長 (cm)", min_value=100.0, max_value=220.0, value=170.0, step=0.5)

    st.markdown("---")
    st.markdown("## ⚠️ 健康上の注意事項")
    health_notes = st.text_area(
        "既往歴・アレルギー・制限など（任意）",
        placeholder="例：高血圧気味、乳製品アレルギーなど",
        height=100,
    )

    st.markdown("---")
    st.markdown("## 🎯 目標")
    goal = st.selectbox(
        "健康目標",
        ["バランスの良い食事", "体重管理（減量）", "体重管理（増量）", "血圧管理", "血糖値管理", "コレステロール管理"],
    )

# ─── メインコンテンツ ───────────────────────────────────────────
col_left, col_right = st.columns([1, 1], gap="large")

# ── 直前1週間の食事入力 ──────────────────────────────────────
with col_left:
    st.markdown('<div class="section-card"><div class="section-title">📅 直前1週間の食事記録</div>', unsafe_allow_html=True)

    meal_records = {}
    today = datetime.today()
    day_names = ["月", "火", "水", "木", "金", "土", "日"]

    for i in range(7):
        day = today - timedelta(days=6 - i)
        day_label = f"{day.month}/{day.day}（{day_names[day.weekday()]}）"
        with st.expander(f"📆 {day_label}", expanded=(i == 6)):
            col_b, col_l, col_d = st.columns(3)
            with col_b:
                b = st.text_area(f"🌅 朝食", key=f"b_{i}", height=80,
                                  placeholder="例：ご飯、味噌汁、卵焼き")
            with col_l:
                l = st.text_area(f"☀️ 昼食", key=f"l_{i}", height=80,
                                  placeholder="例：ラーメン、チャーシュー")
            with col_d:
                d = st.text_area(f"🌙 夕食", key=f"d_{i}", height=80,
                                  placeholder="例：焼き魚、野菜炒め")
            snack = st.text_input(f"🍪 間食", key=f"s_{i}",
                                   placeholder="例：お菓子、コーヒー")
            meal_records[day_label] = {
                "朝食": b, "昼食": l, "夕食": d, "間食": snack
            }

    st.markdown('</div>', unsafe_allow_html=True)

# ── 分析 & 提案ボタン ─────────────────────────────────────────
with col_right:
    st.markdown('<div class="section-card"><div class="section-title">🤖 AI食事提案</div>', unsafe_allow_html=True)

    st.info("左側に1週間の食事を記録したら、ボタンを押して次の食事の提案を受けましょう。")

    if st.button("🥗 食事提案を生成する", use_container_width=True):
        # 食事記録をテキスト化
        meal_text = ""
        for day, meals in meal_records.items():
            any_entry = any(v.strip() for v in meals.values())
            if any_entry:
                meal_text += f"\n【{day}】\n"
                for meal_name, content in meals.items():
                    if content.strip():
                        meal_text += f"  {meal_name}：{content}\n"

        if not meal_text.strip():
            st.warning("⚠️ 少なくとも1日分の食事を入力してください。")
        else:
            # BMI計算
            bmi = weight / ((height / 100) ** 2)

            prompt = f"""あなたは管理栄養士・生活習慣病予防の専門家です。
以下のユーザー情報と1週間の食事記録を分析し、次の食事（直近の朝・昼・夕食）の具体的な提案を行ってください。

## ユーザー情報
- 年齢：{age}歳
- 性別：{gender}
- 体重：{weight}kg
- 身長：{height}cm
- BMI：{bmi:.1f}
- 健康目標：{goal}
- 健康上の注意：{health_notes if health_notes else "特になし"}

## 直前1週間の食事記録
{meal_text}

## 回答形式
以下の構成でMarkdown形式で回答してください：

### 📊 食事バランス分析
（1週間の食事から見えた栄養バランス・傾向を箇条書きで3〜5点）

### ⚠️ 改善が必要な点
（不足しがちな栄養素や気になるパターンを2〜3点）

### 🍽️ 次の食事提案

**朝食の提案**
- メニュー名：
- 食材・分量：
- 理由：

**昼食の提案**
- メニュー名：
- 食材・分量：
- 理由：

**夕食の提案**
- メニュー名：
- 食材・分量：
- 理由：

### 💡 今週の生活習慣アドバイス
（食事以外の生活習慣についても2〜3点のアドバイス）

回答は親しみやすく、実践しやすい具体的な内容にしてください。
"""

            with st.spinner("🤖 AIが分析中です…少々お待ちください"):
                try:
                    client = anthropic.Anthropic()
                    response = client.messages.create(
                        model="claude-sonnet-4-20250514",
                        max_tokens=2000,
                        messages=[{"role": "user", "content": prompt}],
                    )
                    suggestion = response.content[0].text

                    st.markdown('<div class="suggestion-card">', unsafe_allow_html=True)
                    st.markdown('<div class="suggestion-title">🌿 AIからの食事提案</div>', unsafe_allow_html=True)
                    st.markdown(suggestion)
                    st.markdown('</div>', unsafe_allow_html=True)

                except anthropic.APIConnectionError:
                    st.error("❌ Anthropic APIへの接続に失敗しました。APIキーと接続を確認してください。")
                except anthropic.AuthenticationError:
                    st.error("❌ APIキーが無効です。`ANTHROPIC_API_KEY` 環境変数を確認してください。")
                except Exception as e:
                    st.error(f"❌ エラーが発生しました：{e}")

    st.markdown('</div>', unsafe_allow_html=True)

    # ── BMI インジケーター ─────────────────────────────
    st.markdown('<div class="section-card"><div class="section-title">📏 BMI チェック</div>', unsafe_allow_html=True)

    bmi_val = weight / ((height / 100) ** 2)
    if bmi_val < 18.5:
        bmi_status = "低体重"
        bmi_color = "#1976d2"
    elif bmi_val < 25:
        bmi_status = "普通体重 ✅"
        bmi_color = "#2e7d32"
    elif bmi_val < 30:
        bmi_status = "肥満（1度）"
        bmi_color = "#f57c00"
    else:
        bmi_status = "肥満（2度以上）"
        bmi_color = "#c62828"

    st.markdown(f"""
    <div style="display:flex; align-items:center; gap:1.5rem; padding:1rem;
                background:#f9fbe7; border-radius:10px;">
        <div style="font-size:2.8rem; font-weight:700; color:{bmi_color};">{bmi_val:.1f}</div>
        <div>
            <div style="font-weight:600; color:{bmi_color}; font-size:1.1rem;">{bmi_status}</div>
            <div style="font-size:0.8rem; color:#666;">
                標準：18.5〜24.9 ／ あなたの標準体重：{((height/100)**2 * 22):.1f}kg
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

# ─── フッター ───────────────────────────────────────────────
st.markdown("""
<div style="text-align:center; padding:2rem; color:#888; font-size:0.82rem; margin-top:2rem;">
    ⚠️ このアプリの提案はあくまで参考情報です。医療的な判断は医師・管理栄養士にご相談ください。<br>
    Powered by Claude AI ✨
</div>
""", unsafe_allow_html=True)
