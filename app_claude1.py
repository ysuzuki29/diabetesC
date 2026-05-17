import streamlit as st
import anthropic
from datetime import datetime, timedelta

# ─── ページ設定 ───────────────────────────────────────────────
st.set_page_config(
    page_title="生活習慣病予防 食事サポート",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─── カスタムCSS ──────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@300;400;500;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Noto Sans JP', sans-serif;
}

.main { background-color: #f7f9f6; }

.stApp {
    background: linear-gradient(135deg, #f0f7f4 0%, #e8f4f0 50%, #f5f9f7 100%);
}

h1 { color: #1a5c3e; font-weight: 700; }
h2 { color: #1a5c3e; font-weight: 500; }
h3 { color: #2d7a52; font-weight: 500; }

.hero-card {
    background: linear-gradient(135deg, #1a5c3e 0%, #2d7a52 100%);
    color: white;
    padding: 2.5rem 2rem;
    border-radius: 16px;
    margin-bottom: 2rem;
    box-shadow: 0 8px 32px rgba(26, 92, 62, 0.2);
}

.metric-card {
    background: white;
    border: 1px solid #d4e8dc;
    border-radius: 12px;
    padding: 1.2rem;
    text-align: center;
    box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}

.step-header {
    background: white;
    border-left: 4px solid #2d7a52;
    padding: 0.8rem 1.2rem;
    border-radius: 0 8px 8px 0;
    margin-bottom: 1.5rem;
    box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}

.meal-section {
    background: white;
    border: 1px solid #d4e8dc;
    border-radius: 12px;
    padding: 1.2rem;
    margin-bottom: 1rem;
    box-shadow: 0 2px 6px rgba(0,0,0,0.03);
}

.recommendation-box {
    background: white;
    border: 1px solid #d4e8dc;
    border-radius: 16px;
    padding: 1.5rem 2rem;
    box-shadow: 0 4px 16px rgba(0,0,0,0.06);
    line-height: 1.8;
}

.tag {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 0.8rem;
    margin: 2px;
    font-weight: 500;
}
.tag-green { background: #e1f5ea; color: #1a5c3e; }
.tag-amber { background: #fff3e0; color: #b45309; }
.tag-red { background: #fce8e8; color: #991b1b; }

.stButton button {
    background: linear-gradient(135deg, #1a5c3e, #2d7a52) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.6rem 2rem !important;
    font-weight: 500 !important;
    box-shadow: 0 4px 12px rgba(26,92,62,0.25) !important;
    transition: all 0.2s !important;
}
.stButton button:hover {
    box-shadow: 0 6px 18px rgba(26,92,62,0.35) !important;
    transform: translateY(-1px) !important;
}

.stTextArea textarea, .stTextInput input, .stSelectbox select {
    border: 1px solid #c8e0d2 !important;
    border-radius: 8px !important;
    background: #fcfffe !important;
}

.progress-step {
    display: inline-block;
    width: 32px; height: 32px;
    border-radius: 50%;
    text-align: center;
    line-height: 32px;
    font-weight: 700;
    font-size: 0.9rem;
}
.step-done { background: #2d7a52; color: white; }
.step-active { background: #1a5c3e; color: white; box-shadow: 0 0 0 4px #c8e0d2; }
.step-todo { background: #e8f4f0; color: #6b9e84; }
</style>
""", unsafe_allow_html=True)

# ─── セッション状態の初期化 ───────────────────────────────────
if "step" not in st.session_state:
    st.session_state.step = 1
if "profile" not in st.session_state:
    st.session_state.profile = {}
if "meals" not in st.session_state:
    st.session_state.meals = {}

DAYS = ["月曜日", "火曜日", "水曜日", "木曜日", "金曜日", "土曜日", "日曜日"]
MEAL_TYPES = ["朝食", "昼食", "夕食", "間食"]
CONDITIONS = ["高血圧", "糖尿病", "脂質異常症", "肥満", "メタボリックシンドローム", "通風", "慢性腎臓病"]

# ─── ヘッダー ──────────────────────────────────────────────────
st.markdown("""
<div class="hero-card">
    <h1 style="color:white; margin:0; font-size:1.8rem;">🥗 生活習慣病予防 食事サポート</h1>
    <p style="color:rgba(255,255,255,0.85); margin:0.5rem 0 0; font-size:1rem;">
        個人情報と過去1週間の食事記録をもとに、AIが最適な食事を推薦します
    </p>
</div>
""", unsafe_allow_html=True)

# ─── ステッパー ────────────────────────────────────────────────
step = st.session_state.step

def step_class(n):
    if n < step: return "step-done"
    if n == step: return "step-active"
    return "step-todo"

st.markdown(f"""
<div style="display:flex; align-items:center; gap:12px; margin-bottom:2rem; padding:1rem 1.5rem;
            background:white; border-radius:12px; border:1px solid #d4e8dc; box-shadow:0 2px 8px rgba(0,0,0,0.04);">
    <span class="progress-step {step_class(1)}">1</span>
    <span style="font-size:0.9rem; color:{'#1a5c3e' if step==1 else '#6b9e84'}; font-weight:{'600' if step==1 else '400'};">個人情報</span>
    <span style="color:#c8e0d2; flex:1; text-align:center;">──────────</span>
    <span class="progress-step {step_class(2)}">2</span>
    <span style="font-size:0.9rem; color:{'#1a5c3e' if step==2 else '#6b9e84'}; font-weight:{'600' if step==2 else '400'};">食事記録</span>
    <span style="color:#c8e0d2; flex:1; text-align:center;">──────────</span>
    <span class="progress-step {step_class(3)}">3</span>
    <span style="font-size:0.9rem; color:{'#1a5c3e' if step==3 else '#6b9e84'}; font-weight:{'600' if step==3 else '400'};">AI 推薦</span>
</div>
""", unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════
# STEP 1 — 個人情報
# ════════════════════════════════════════════════════════════════
if step == 1:
    st.markdown('<div class="step-header"><h3 style="margin:0;">👤 基本情報・生活習慣</h3></div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**基本情報**")
        gender = st.selectbox("性別", ["男性", "女性", "その他"])
        age = st.number_input("年齢（歳）", min_value=10, max_value=100, value=40, step=1)
        height = st.number_input("身長（cm）", min_value=100.0, max_value=220.0, value=165.0, step=0.1, format="%.1f")
        weight = st.number_input("体重（kg）", min_value=30.0, max_value=200.0, value=65.0, step=0.1, format="%.1f")

        # BMI 表示
        bmi = weight / ((height / 100) ** 2)
        if bmi < 18.5:
            bmi_cat, bmi_color = "低体重", "#3b82f6"
        elif bmi < 25:
            bmi_cat, bmi_color = "普通体重 ✓", "#2d7a52"
        elif bmi < 30:
            bmi_cat, bmi_color = "肥満（1度）", "#f59e0b"
        else:
            bmi_cat, bmi_color = "肥満（2度以上）", "#ef4444"

        st.markdown(f"""
        <div class="metric-card" style="text-align:left; margin-top:0.5rem;">
            <span style="font-size:0.8rem; color:#6b9e84;">BMI</span><br>
            <span style="font-size:1.8rem; font-weight:700; color:{bmi_color};">{bmi:.1f}</span>
            <span style="font-size:0.9rem; color:{bmi_color}; margin-left:8px;">{bmi_cat}</span>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("**生活習慣**")
        activity = st.selectbox("活動レベル", [
            "低い（デスクワーク中心・ほぼ運動なし）",
            "普通（軽い運動・週1〜2回）",
            "高い（定期的な運動・週3〜5回）",
            "非常に高い（毎日激しい運動）",
        ], index=1)

        st.markdown("**既往歴・気になる症状**（複数選択可）")
        selected_conditions = []
        cols = st.columns(2)
        for i, cond in enumerate(CONDITIONS):
            with cols[i % 2]:
                if st.checkbox(cond, key=f"cond_{cond}"):
                    selected_conditions.append(cond)

        allergy = st.text_input(
            "アレルギー・食事制限",
            placeholder="例：卵アレルギー、乳製品不可、ベジタリアン",
        )
        goal = st.text_area(
            "健康目標（任意）",
            placeholder="例：体重を5kg減らしたい、血糖値を下げたい",
            height=80,
        )

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("食事記録へ進む →", use_container_width=True):
        st.session_state.profile = {
            "gender": gender, "age": age, "height": height,
            "weight": weight, "bmi": bmi, "bmi_cat": bmi_cat,
            "activity": activity, "conditions": selected_conditions,
            "allergy": allergy, "goal": goal,
        }
        st.session_state.step = 2
        st.rerun()


# ════════════════════════════════════════════════════════════════
# STEP 2 — 食事記録
# ════════════════════════════════════════════════════════════════
elif step == 2:
    st.markdown('<div class="step-header"><h3 style="margin:0;">📋 過去1週間の食事記録</h3></div>', unsafe_allow_html=True)
    st.caption("各食事の内容を簡単に記入してください。空欄でも問題ありません。")

    today = datetime.today()
    meals_data = {}

    for i, day in enumerate(DAYS):
        date = today - timedelta(days=6 - i)
        date_str = f"{date.month}/{date.day}（{day}）"

        with st.expander(f"📅 {date_str}", expanded=(i >= 5)):
            cols = st.columns([1, 2, 2, 2, 2])
            cols[0].markdown(f"**{day}**")
            m0 = cols[1].text_area("🌅 朝食", key=f"meal_{i}_0",
                placeholder="例：トースト、目玉焼き、コーヒー", height=80)
            m1 = cols[2].text_area("☀️ 昼食", key=f"meal_{i}_1",
                placeholder="例：ラーメン、餃子3個", height=80)
            m2 = cols[3].text_area("🌙 夕食", key=f"meal_{i}_2",
                placeholder="例：白米1膳、豚の生姜焼き、サラダ", height=80)
            m3 = cols[4].text_area("🍪 間食", key=f"meal_{i}_3",
                placeholder="例：チョコ2個、お茶", height=80)
            meals_data[day] = {"朝食": m0, "昼食": m1, "夕食": m2, "間食": m3}

    col_back, col_next = st.columns([1, 3])
    with col_back:
        if st.button("← 戻る"):
            st.session_state.step = 1
            st.rerun()
    with col_next:
        if st.button("AI に食事を推薦してもらう 🤖", use_container_width=True):
            st.session_state.meals = meals_data
            st.session_state.step = 3
            st.rerun()


# ════════════════════════════════════════════════════════════════
# STEP 3 — AI 推薦
# ════════════════════════════════════════════════════════════════
elif step == 3:
    p = st.session_state.profile
    meals = st.session_state.meals

    # プロフィールサマリー
    st.markdown('<div class="step-header"><h3 style="margin:0;">👤 プロフィール確認</h3></div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f'<div class="metric-card"><div style="font-size:0.75rem;color:#6b9e84;">年齢</div><div style="font-size:1.5rem;font-weight:700;color:#1a5c3e;">{p["age"]}</div><div style="font-size:0.75rem;color:#6b9e84;">歳</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="metric-card"><div style="font-size:0.75rem;color:#6b9e84;">BMI</div><div style="font-size:1.5rem;font-weight:700;color:#1a5c3e;">{p["bmi"]:.1f}</div><div style="font-size:0.75rem;color:#6b9e84;">{p["bmi_cat"]}</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="metric-card"><div style="font-size:0.75rem;color:#6b9e84;">体重</div><div style="font-size:1.5rem;font-weight:700;color:#1a5c3e;">{p["weight"]:.1f}</div><div style="font-size:0.75rem;color:#6b9e84;">kg</div></div>', unsafe_allow_html=True)
    with c4:
        cond_str = "、".join(p["conditions"]) if p["conditions"] else "なし"
        st.markdown(f'<div class="metric-card"><div style="font-size:0.75rem;color:#6b9e84;">既往歴</div><div style="font-size:0.85rem;font-weight:500;color:#1a5c3e;margin-top:0.3rem;">{cond_str}</div></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="step-header"><h3 style="margin:0;">🤖 AI 食事推薦</h3></div>', unsafe_allow_html=True)

    # 食事テキスト整形
    meals_text = ""
    for day, meal_dict in meals.items():
        meals_text += f"\n【{day}】\n"
        for meal_type, content in meal_dict.items():
            meals_text += f"  {meal_type}：{content if content.strip() else 'なし'}\n"

    prompt = f"""あなたは生活習慣病予防の専門栄養士です。以下のユーザー情報と過去1週間の食事記録を丁寧に分析し、日本語で具体的な食事推薦を行ってください。

【ユーザー情報】
- 性別：{p['gender']}
- 年齢：{p['age']}歳
- 身長：{p['height']}cm / 体重：{p['weight']}kg / BMI：{p['bmi']:.1f}（{p['bmi_cat']}）
- 活動レベル：{p['activity']}
- 既往歴・気になる症状：{', '.join(p['conditions']) if p['conditions'] else 'なし'}
- アレルギー・食事制限：{p['allergy'] if p['allergy'] else 'なし'}
- 健康目標：{p['goal'] if p['goal'] else '特になし'}

【過去1週間の食事記録】
{meals_text}

以下の構成で回答してください：

## 📊 食事習慣の分析
過去1週間の食事傾向を分析し、栄養バランスの過不足・生活習慣病リスクの観点から3〜5点で具体的に指摘してください。

## 🍽️ 明日の推薦食事メニュー

### 朝食
具体的なメニュー名と食材・量を記載してください。

### 昼食
具体的なメニュー名と食材・量を記載してください。

### 夕食
具体的なメニュー名と食材・量を記載してください。

## 💪 1週間の改善プラン
生活習慣病予防のため、食習慣・生活習慣の改善点を3〜5点、優先度順に具体的に提示してください。

## ⚠️ 特に注意すべき点
現在の食習慣・健康状態で今すぐ気をつけるべき重要事項を2点。

親しみやすく丁寧な言葉で、専門用語にはわかりやすい説明を添えてください。"""

    # Anthropic API 呼び出し（ストリーミング）
    with st.spinner("AIが分析・推薦中です...🌿"):
        try:
            client = anthropic.Anthropic()
            result_placeholder = st.empty()
            full_text = ""

            with client.messages.stream(
                model="claude-opus-4-5",
                max_tokens=2000,
                messages=[{"role": "user", "content": prompt}],
            ) as stream:
                for text in stream.text_stream:
                    full_text += text
                    result_placeholder.markdown(
                        f'<div class="recommendation-box">{full_text}</div>',
                        unsafe_allow_html=True,
                    )

        except anthropic.AuthenticationError:
            st.error("⚠️ Anthropic API キーが設定されていません。環境変数 `ANTHROPIC_API_KEY` を設定してください。")
            st.code("export ANTHROPIC_API_KEY='your-api-key-here'", language="bash")
        except Exception as e:
            st.error(f"エラーが発生しました: {e}")

    st.markdown("<br>", unsafe_allow_html=True)
    col_back, col_restart = st.columns(2)
    with col_back:
        if st.button("← 食事記録を修正する"):
            st.session_state.step = 2
            st.rerun()
    with col_restart:
        if st.button("🔄 最初からやり直す"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()
            
