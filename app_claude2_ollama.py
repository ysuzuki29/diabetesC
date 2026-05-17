"""
生活習慣病予防 食事サポートアプリ
Ollama（ローカルオープンLLM）を使用
"""

import streamlit as st
import requests
import json
from datetime import datetime, timedelta

# ──────────────────────────────────────────────
# ページ設定
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="生活習慣病予防 食事サポート",
    page_icon="🥗",
    layout="wide",
)

# ──────────────────────────────────────────────
# カスタム CSS
# ──────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@300;400;500;700&display=swap');

html, body, [class*="css"] { font-family: 'Noto Sans JP', sans-serif; }

.stApp { background: #f4f8f5; }

/* ── ヒーローバナー ── */
.hero {
    background: linear-gradient(135deg, #14532d 0%, #166534 50%, #15803d 100%);
    color: white; padding: 2.2rem 2rem; border-radius: 16px;
    margin-bottom: 1.8rem;
    box-shadow: 0 8px 32px rgba(20,83,45,0.25);
}
.hero h1 { font-size: 1.75rem; font-weight: 700; margin: 0 0 0.4rem; color: white; }
.hero p  { font-size: 0.95rem; margin: 0; color: rgba(255,255,255,0.82); }

/* ── ステッパー ── */
.stepper {
    display: flex; align-items: center; background: white;
    border-radius: 12px; padding: 0.9rem 1.5rem; margin-bottom: 1.8rem;
    border: 1px solid #d1e8d9;
    box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}
.step-item { display: flex; align-items: center; gap: 8px; flex: 1; }
.step-circle {
    width: 28px; height: 28px; border-radius: 50%;
    display: inline-flex; align-items: center; justify-content: center;
    font-size: 0.8rem; font-weight: 700; flex-shrink: 0;
}
.circle-done   { background: #15803d; color: white; }
.circle-active { background: #14532d; color: white; box-shadow: 0 0 0 4px #bbf7d0; }
.circle-todo   { background: #e0f0e5; color: #6b9e84; }
.step-label    { font-size: 0.85rem; font-weight: 500; color: #374151; }
.step-line     { flex: 1; height: 1px; background: #d1e8d9; margin: 0 0.5rem; }

/* ── カード ── */
.card {
    background: white; border: 1px solid #d1e8d9; border-radius: 14px;
    padding: 1.4rem 1.5rem; margin-bottom: 1.2rem;
    box-shadow: 0 2px 10px rgba(0,0,0,0.04);
}
.section-label {
    font-size: 0.7rem; font-weight: 700; letter-spacing: 1.2px;
    text-transform: uppercase; color: #15803d;
    border-left: 3px solid #15803d; padding-left: 9px;
    margin-bottom: 1.1rem;
}

/* ── BMI バッジ ── */
.bmi-badge {
    background: #f0fdf4; border: 1px solid #bbf7d0;
    border-radius: 10px; padding: 10px 16px;
    display: flex; align-items: baseline; gap: 10px;
}
.bmi-num { font-size: 1.7rem; font-weight: 700; }
.bmi-cat { font-size: 0.85rem; font-weight: 500; }

/* ── メトリクス ── */
.metric-row {
    display: grid; grid-template-columns: repeat(4, 1fr);
    gap: 10px; margin-bottom: 1.4rem;
}
.metric-box {
    background: #f0fdf4; border: 1px solid #bbf7d0;
    border-radius: 10px; padding: 0.9rem; text-align: center;
}
.metric-val { font-size: 1.4rem; font-weight: 700; color: #14532d; }
.metric-lbl { font-size: 0.72rem; color: #6b9e84; margin-top: 2px; }

/* ── 曜日カード ── */
.day-card {
    background: #f8fdf9; border: 1px solid #d1e8d9;
    border-radius: 10px; overflow: hidden; margin-bottom: 8px;
}
.day-header {
    background: #e8f5ec; padding: 9px 14px;
    border-bottom: 1px solid #d1e8d9;
    display: flex; justify-content: space-between; align-items: center;
    cursor: pointer;
}
.day-header strong { font-size: 0.88rem; color: #14532d; }
.day-date { font-size: 0.75rem; color: #6b9e84; }

/* ── ボタン ── */
.stButton > button {
    background: linear-gradient(135deg, #14532d, #15803d) !important;
    color: white !important; border: none !important;
    border-radius: 10px !important; font-weight: 500 !important;
    box-shadow: 0 4px 14px rgba(21,128,61,0.3) !important;
    transition: all 0.2s !important;
}
.stButton > button:hover {
    box-shadow: 0 6px 20px rgba(21,128,61,0.42) !important;
    transform: translateY(-1px) !important;
}

/* ── 推薦結果ボックス ── */
.result-box {
    background: white; border: 1px solid #d1e8d9;
    border-radius: 16px; padding: 2rem;
    line-height: 1.85; font-size: 0.95rem;
    box-shadow: 0 4px 20px rgba(0,0,0,0.06);
}
.result-box h2 {
    font-size: 1.05rem; color: #14532d; font-weight: 600;
    margin: 1.4rem 0 0.5rem; border-bottom: 1px solid #d1e8d9;
    padding-bottom: 4px;
}
.result-box h3 { font-size: 0.95rem; color: #15803d; margin: 0.9rem 0 0.3rem; }
.result-box ul { padding-left: 1.3rem; }
.result-box li { margin-bottom: 0.25rem; }

/* ── テキストエリア・インプット ── */
.stTextArea textarea, .stTextInput input, .stSelectbox select {
    border: 1px solid #c8e0ce !important;
    border-radius: 8px !important; background: #fafffe !important;
}
.stTextArea textarea:focus, .stTextInput input:focus {
    border-color: #15803d !important;
    box-shadow: 0 0 0 3px rgba(21,128,61,0.12) !important;
}

/* ── Ollama設定パネル ── */
.ollama-panel {
    background: #fffbeb; border: 1px solid #fcd34d;
    border-radius: 12px; padding: 1rem 1.3rem; margin-bottom: 1.2rem;
}
</style>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────
# 定数
# ──────────────────────────────────────────────
DAYS = ["月曜日", "火曜日", "水曜日", "木曜日", "金曜日", "土曜日", "日曜日"]
MEAL_TYPES = ["朝食", "昼食", "夕食", "間食"]
CONDITIONS = [
    "高血圧", "糖尿病", "脂質異常症", "肥満",
    "メタボリックシンドローム", "痛風", "慢性腎臓病",
]

DEFAULT_OLLAMA_URL   = "http://localhost:11434"
DEFAULT_MODEL        = "llama3.2"

# ──────────────────────────────────────────────
# セッション初期化
# ──────────────────────────────────────────────
for key, default in [
    ("step", 1),
    ("profile", {}),
    ("meals", {}),
    ("ollama_url", DEFAULT_OLLAMA_URL),
    ("model_name", DEFAULT_MODEL),
]:
    if key not in st.session_state:
        st.session_state[key] = default

# ──────────────────────────────────────────────
# ヘッダー
# ──────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <h1>🥗 生活習慣病予防 食事サポート</h1>
  <p>個人情報と過去1週間の食事記録をもとに、オープンLLM（Ollama）が最適な食事を推薦します</p>
</div>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────
# Ollama 接続確認 & モデル一覧取得
# ──────────────────────────────────────────────
def get_ollama_models(base_url: str) -> list[str]:
    try:
        r = requests.get(f"{base_url}/api/tags", timeout=4)
        if r.status_code == 200:
            return [m["name"] for m in r.json().get("models", [])]
    except Exception:
        pass
    return []

def check_ollama(base_url: str) -> bool:
    try:
        r = requests.get(f"{base_url}/api/tags", timeout=3)
        return r.status_code == 200
    except Exception:
        return False

# サイドバー: Ollama設定
with st.sidebar:
    st.markdown("### ⚙️ Ollama 設定")
    ollama_url = st.text_input(
        "Ollama サーバー URL",
        value=st.session_state.ollama_url,
        placeholder="http://localhost:11434",
    )
    st.session_state.ollama_url = ollama_url

    connected = check_ollama(ollama_url)
    if connected:
        st.success("✅ Ollama に接続済み")
        models = get_ollama_models(ollama_url)
        if models:
            chosen = st.selectbox(
                "使用モデル",
                models,
                index=models.index(st.session_state.model_name)
                      if st.session_state.model_name in models else 0,
            )
            st.session_state.model_name = chosen
        else:
            st.warning("モデルが見つかりません。`ollama pull llama3.2` を実行してください。")
            st.session_state.model_name = st.text_input(
                "モデル名を手入力", value=st.session_state.model_name
            )
    else:
        st.error("❌ Ollama に接続できません")
        st.caption("Ollama を起動してください:")
        st.code("ollama serve", language="bash")
        st.session_state.model_name = st.text_input(
            "モデル名（接続後に使用）", value=st.session_state.model_name
        )

    st.markdown("---")
    st.markdown("**推奨モデル**")
    st.code("ollama pull llama3.2\nollama pull gemma3:4b\nollama pull qwen2.5:7b", language="bash")
    st.markdown("**日本語精度を上げたい場合**")
    st.code("ollama pull hf.co/elyza/Llama-3-ELYZA-JP-8B-GGUF", language="bash")

# ──────────────────────────────────────────────
# ステッパー表示
# ──────────────────────────────────────────────
step = st.session_state.step

def circle(n):
    cls = "circle-done" if n < step else ("circle-active" if n == step else "circle-todo")
    label = "✓" if n < step else str(n)
    return f'<span class="step-circle {cls}">{label}</span>'

def slabel(n, txt):
    col = "#14532d" if n <= step else "#9ca3af"
    fw  = "600" if n == step else "400"
    return f'<span class="step-label" style="color:{col};font-weight:{fw};">{txt}</span>'

st.markdown(f"""
<div class="stepper">
  <div class="step-item">{circle(1)}{slabel(1,"① 個人情報")}</div>
  <div class="step-line"></div>
  <div class="step-item">{circle(2)}{slabel(2,"② 食事記録")}</div>
  <div class="step-line"></div>
  <div class="step-item">{circle(3)}{slabel(3,"③ AI 推薦")}</div>
</div>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════
# STEP 1 ── 個人情報
# ══════════════════════════════════════════════
if step == 1:
    col_l, col_r = st.columns(2)

    with col_l:
        st.markdown('<div class="card"><div class="section-label">基本情報</div>', unsafe_allow_html=True)
        gender = st.selectbox("性別", ["男性", "女性", "その他"])
        c1, c2 = st.columns(2)
        age    = c1.number_input("年齢（歳）", 10, 100, 45, 1)
        height = c2.number_input("身長（cm）", 100.0, 220.0, 165.0, 0.1, format="%.1f")
        c3, c4 = st.columns(2)
        weight = c3.number_input("体重（kg）", 30.0, 200.0, 65.0, 0.1, format="%.1f")

        bmi = weight / (height / 100) ** 2
        if bmi < 18.5:   bmi_cat, bmi_color = "低体重",         "#3b82f6"
        elif bmi < 25:   bmi_cat, bmi_color = "普通体重 ✓",     "#15803d"
        elif bmi < 30:   bmi_cat, bmi_color = "肥満（1度）",    "#f59e0b"
        else:            bmi_cat, bmi_color = "肥満（2度以上）", "#ef4444"

        c4.markdown("&nbsp;", unsafe_allow_html=True)
        c4.markdown(f"""
        <div class="bmi-badge">
          <span class="bmi-num" style="color:{bmi_color}">{bmi:.1f}</span>
          <span class="bmi-cat" style="color:{bmi_color}">{bmi_cat}</span>
        </div>""", unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col_r:
        st.markdown('<div class="card"><div class="section-label">生活習慣・健康状態</div>', unsafe_allow_html=True)
        activity = st.selectbox("活動レベル", [
            "低い（デスクワーク中心・ほぼ運動なし）",
            "普通（軽い運動・週1〜2回）",
            "高い（定期的な運動・週3〜5回）",
            "非常に高い（毎日激しい運動）",
        ], index=1)

        st.markdown("**既往歴・気になる症状**（複数選択可）")
        selected_conditions = []
        c_cols = st.columns(2)
        for i, cond in enumerate(CONDITIONS):
            if c_cols[i % 2].checkbox(cond, key=f"cond_{cond}"):
                selected_conditions.append(cond)

        allergy = st.text_input("アレルギー・食事制限", placeholder="例：卵アレルギー、乳製品不可")
        goal    = st.text_area("健康目標（任意）", placeholder="例：体重を5kg減らしたい", height=68)
        st.markdown('</div>', unsafe_allow_html=True)

    if st.button("食事記録へ進む →", use_container_width=True):
        st.session_state.profile = dict(
            gender=gender, age=age, height=height, weight=weight,
            bmi=bmi, bmi_cat=bmi_cat, activity=activity,
            conditions=selected_conditions, allergy=allergy, goal=goal,
        )
        st.session_state.step = 2
        st.rerun()


# ══════════════════════════════════════════════
# STEP 2 ── 食事記録
# ══════════════════════════════════════════════
elif step == 2:
    st.markdown('<div class="card"><div class="section-label">過去1週間の食事記録</div>', unsafe_allow_html=True)
    st.caption("各食事の内容を簡単に記入してください（空欄でも構いません）")

    today = datetime.today()
    meals_data: dict[str, dict[str, str]] = {}

    for i, day in enumerate(DAYS):
        d = today - timedelta(days=6 - i)
        date_str = f"{d.month}/{d.day}（{day}）"

        with st.expander(f"📅 {date_str}", expanded=(i >= 5)):
            row = st.columns([1, 2, 2, 2, 2])
            row[0].markdown(f"**{day}**")
            m0 = row[1].text_area("🌅 朝食", key=f"m{i}0",
                placeholder="例：トースト、卵", height=90)
            m1 = row[2].text_area("☀️ 昼食", key=f"m{i}1",
                placeholder="例：ラーメン大盛", height=90)
            m2 = row[3].text_area("🌙 夕食", key=f"m{i}2",
                placeholder="例：白米、焼き魚、味噌汁", height=90)
            m3 = row[4].text_area("🍪 間食", key=f"m{i}3",
                placeholder="なければ空欄", height=90)
            meals_data[day] = {"朝食": m0, "昼食": m1, "夕食": m2, "間食": m3}

    st.markdown('</div>', unsafe_allow_html=True)

    cb, cn = st.columns([1, 3])
    with cb:
        if st.button("← 戻る"):
            st.session_state.step = 1
            st.rerun()
    with cn:
        if st.button("🤖 AI に食事を推薦してもらう →", use_container_width=True):
            st.session_state.meals = meals_data
            st.session_state.step = 3
            st.rerun()


# ══════════════════════════════════════════════
# STEP 3 ── AI 推薦（Ollama）
# ══════════════════════════════════════════════
elif step == 3:
    p     = st.session_state.profile
    meals = st.session_state.meals

    # ── プロフィールサマリー ──
    cond_str = "、".join(p["conditions"]) if p["conditions"] else "なし"
    st.markdown(f"""
    <div class="metric-row">
      <div class="metric-box"><div class="metric-val">{p['age']}</div><div class="metric-lbl">年齢（歳）</div></div>
      <div class="metric-box"><div class="metric-val">{p['bmi']:.1f}</div><div class="metric-lbl">BMI</div></div>
      <div class="metric-box"><div class="metric-val">{p['weight']:.1f}</div><div class="metric-lbl">体重（kg）</div></div>
      <div class="metric-box"><div class="metric-val" style="font-size:0.9rem">{cond_str}</div><div class="metric-lbl">既往歴</div></div>
    </div>
    """, unsafe_allow_html=True)

    # ── 食事テキスト整形 ──
    meals_text = ""
    for day, meal_dict in meals.items():
        meals_text += f"\n【{day}】\n"
        for mt, content in meal_dict.items():
            meals_text += f"  {mt}：{content.strip() or 'なし'}\n"

    # ── プロンプト ──
    prompt = f"""あなたは生活習慣病予防の専門栄養士です。
以下のユーザー情報と過去1週間の食事記録を分析し、日本語で具体的な食事推薦を行ってください。

【ユーザー情報】
- 性別：{p['gender']}
- 年齢：{p['age']}歳
- 身長：{p['height']}cm / 体重：{p['weight']}kg / BMI：{p['bmi']:.1f}（{p['bmi_cat']}）
- 活動レベル：{p['activity']}
- 既往歴・気になる症状：{cond_str}
- アレルギー・食事制限：{p['allergy'] or 'なし'}
- 健康目標：{p['goal'] or '特になし'}

【過去1週間の食事記録】
{meals_text}

以下の4つのセクションで回答してください：

## 📊 食事習慣の分析
過去1週間の傾向・栄養バランスの過不足・生活習慣病リスクを3〜5点で指摘してください。

## 🍽️ 明日の推薦メニュー
### 朝食
### 昼食
### 夕食
各食事について、具体的なメニュー名・食材・量を記載してください。

## 💪 1週間の改善プラン
優先度順に3〜5点、具体的な改善策を提示してください。

## ⚠️ 特に注意すべき点
今すぐ気をつけるべき事項を2点。

親しみやすく丁寧な言葉でお願いします。"""

    # ── AI 推薦実行 ──
    ollama_url = st.session_state.ollama_url
    model_name = st.session_state.model_name

    if not check_ollama(ollama_url):
        st.error(f"❌ Ollama に接続できません（{ollama_url}）。サイドバーを確認してください。")
    else:
        st.markdown(f"**使用モデル：** `{model_name}` &nbsp;|&nbsp; **サーバー：** `{ollama_url}`")

        with st.spinner(f"🌿 {model_name} が分析・推薦中...（モデルにより数十秒かかります）"):
            try:
                result_placeholder = st.empty()
                full_text = ""

                # Ollama streaming API
                with requests.post(
                    f"{ollama_url}/api/generate",
                    json={"model": model_name, "prompt": prompt, "stream": True},
                    stream=True,
                    timeout=300,
                ) as resp:
                    resp.raise_for_status()
                    for line in resp.iter_lines():
                        if not line:
                            continue
                        try:
                            chunk = json.loads(line)
                            full_text += chunk.get("response", "")
                            result_placeholder.markdown(
                                f'<div class="result-box">{full_text}</div>',
                                unsafe_allow_html=True,
                            )
                            if chunk.get("done"):
                                break
                        except json.JSONDecodeError:
                            continue

            except requests.exceptions.ConnectionError:
                st.error(f"接続エラー：Ollama が `{ollama_url}` で起動しているか確認してください。")
            except requests.exceptions.Timeout:
                st.error("タイムアウト：モデルの応答に時間がかかりすぎました。より小さいモデルを試してください。")
            except Exception as e:
                st.error(f"エラーが発生しました：{e}")

    st.markdown("<br>", unsafe_allow_html=True)
    cb2, cr2 = st.columns(2)
    with cb2:
        if st.button("← 食事記録を修正する"):
            st.session_state.step = 2
            st.rerun()
    with cr2:
        if st.button("🔄 再度推薦する（同じ設定で）"):
            st.rerun()

    if st.button("🏠 最初からやり直す", use_container_width=True):
        for k in list(st.session_state.keys()):
            del st.session_state[k]
        st.rerun()
        
