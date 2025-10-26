import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# ページ設定
st.set_page_config(
    page_title="Streamlit Demo App",
    page_icon="📊",
    layout="wide"
)

# タイトル
st.title("📊 Streamlit Demo Application")
st.markdown("---")

# サイドバー
st.sidebar.header("設定")
chart_type = st.sidebar.selectbox(
    "グラフの種類を選択",
    ["折れ線グラフ", "棒グラフ", "散布図", "ヒストグラム"]
)

# データ生成
@st.cache_data
def generate_data():
    dates = pd.date_range('2023-01-01', periods=100, freq='D')
    data = pd.DataFrame({
        '日付': dates,
        '売上': np.random.normal(1000, 200, 100).cumsum(),
        '訪問者数': np.random.poisson(500, 100),
        'コンバージョン率': np.random.beta(2, 8, 100) * 10
    })
    return data

data = generate_data()

# メインコンテンツ
col1, col2 = st.columns(2)

with col1:
    st.subheader("📈 データ概要")
    st.dataframe(data.head())
    
    st.subheader("📊 統計情報")
    st.write(data.describe())

with col2:
    st.subheader("🎯 リアルタイム指標")
    
    # 最新の値を表示
    latest = data.iloc[-1]
    col2_1, col2_2, col2_3 = st.columns(3)
    
    with col2_1:
        st.metric("総売上", f"¥{latest['売上']:,.0f}")
    
    with col2_2:
        st.metric("訪問者数", f"{latest['訪問者数']:,}")
    
    with col2_3:
        st.metric("コンバージョン率", f"{latest['コンバージョン率']:.1f}%")

# グラフ表示
st.subheader("📊 データ可視化")

fig, ax = plt.subplots(figsize=(12, 6))

if chart_type == "折れ線グラフ":
    ax.plot(data['日付'], data['売上'], linewidth=2)
    ax.set_title('売上の推移')
    ax.set_ylabel('売上 (円)')
    
elif chart_type == "棒グラフ":
    # 月別データに集約
    monthly_data = data.set_index('日付').resample('M').sum()
    ax.bar(range(len(monthly_data)), monthly_data['売上'])
    ax.set_title('月別売上')
    ax.set_ylabel('売上 (円)')
    ax.set_xticks(range(len(monthly_data)))
    ax.set_xticklabels([d.strftime('%Y-%m') for d in monthly_data.index], rotation=45)
    
elif chart_type == "散布図":
    ax.scatter(data['訪問者数'], data['売上'], alpha=0.6)
    ax.set_xlabel('訪問者数')
    ax.set_ylabel('売上 (円)')
    ax.set_title('訪問者数 vs 売上')
    
elif chart_type == "ヒストグラム":
    ax.hist(data['コンバージョン率'], bins=20, alpha=0.7, edgecolor='black')
    ax.set_xlabel('コンバージョン率 (%)')
    ax.set_ylabel('頻度')
    ax.set_title('コンバージョン率の分布')

plt.tight_layout()
st.pyplot(fig)

# インタラクティブな要素
st.subheader("🎮 インタラクティブ機能")

# 日付範囲選択
date_range = st.date_input(
    "日付範囲を選択",
    value=(data['日付'].min(), data['日付'].max()),
    min_value=data['日付'].min(),
    max_value=data['日付'].max()
)

if len(date_range) == 2:
    filtered_data = data[
        (data['日付'].dt.date >= date_range[0]) &
        (data['日付'].dt.date <= date_range[1])
    ]
    
    st.write(f"選択された期間: {date_range[0]} から {date_range[1]}")
    st.write(f"データ件数: {len(filtered_data)} 件")
    
    # フィルタリングされたデータの表示
    if st.checkbox("フィルタリングされたデータを表示"):
        st.dataframe(filtered_data)

# ファイルアップロード機能
st.subheader("📁 ファイルアップロード")
uploaded_file = st.file_uploader("CSVファイルをアップロード", type=['csv'])

if uploaded_file is not None:
    try:
        uploaded_data = pd.read_csv(uploaded_file)
        st.success("ファイルが正常にアップロードされました！")
        st.write("アップロードされたデータ:")
        st.dataframe(uploaded_data.head())
    except Exception as e:
        st.error(f"ファイルの読み込みに失敗しました: {e}")

# フッター
st.markdown("---")
st.markdown("**Streamlit Demo App** - データ可視化とインタラクティブな分析")
