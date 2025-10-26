import streamlit as st
import requests
import base64
from datetime import datetime

# ページ設定
st.set_page_config(
    page_title="スプレッドシートPDFプレビュー",
    page_icon="📊",
    layout="wide"
)

# タイトル
st.title("📊 スプレッドシートPDFプレビューアプリ")
st.markdown("---")

# スプレッドシートのURL
SPREADSHEET_URL = "https://docs.google.com/spreadsheets/d/1Zu_xEi57GP4P2tv6-ectSZcnlZH8PLkaGxjqTBoOjF8/edit"

# スプレッドシートIDを抽出
SPREADSHEET_ID = "1Zu_xEi57GP4P2tv6-ectSZcnlZH8PLkaGxjqTBoOjF8"

# サイドバー
st.sidebar.header("設定")
st.sidebar.info("このアプリはGoogleスプレッドシートをPDFでプレビューできます。")

# PDFプレビュー機能
st.subheader("📄 PDFプレビュー")
pdf_col1, pdf_col2 = st.columns(2)

with pdf_col1:
    # PDF設定
    pdf_orientation = st.selectbox(
        "ページ方向",
        ["縦 (portrait)", "横 (landscape)"],
        key="pdf_orientation"
    )
    
    pdf_scale = st.selectbox(
        "スケール",
        ["1", "2", "3", "4", "5"],
        index=3,  # デフォルトで4
        key="pdf_scale",
        help="PDFのスケールを選択してください（大きいほど高解像度）"
    )
    
    include_gridlines = st.checkbox(
        "グリッド線を含める",
        value=False,
        key="pdf_gridlines"
    )
    
    include_title = st.checkbox(
        "タイトルを含める",
        value=False,
        key="pdf_title"
    )

with pdf_col2:
    if st.button("📄 PDFプレビュー生成", type="secondary", use_container_width=True):
        try:
            # PDFエクスポートURLの構築
            pdf_url = f"https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/export"
            params = {
                'format': 'pdf',
                'gid': '0',  # 最初のワークシート
                'portrait': 'true' if pdf_orientation == "縦 (portrait)" else 'false',
                'scale': pdf_scale,
                'gridlines': 'true' if include_gridlines else 'false',
                'printtitle': 'true' if include_title else 'false'
            }
            
            with st.spinner("PDFを生成しています..."):
                response = requests.get(pdf_url, params=params)
                
                if response.status_code == 200:
                    # PDFをbase64エンコードして埋め込み表示
                    pdf_base64 = base64.b64encode(response.content).decode()
                    
                    # PDFプレビューを表示
                    st.markdown(f"""
                    <iframe 
                        src="data:application/pdf;base64,{pdf_base64}" 
                        width="100%" 
                        height="600px" 
                        style="border: 1px solid #ddd; border-radius: 8px;"
                    >
                    </iframe>
                    """, unsafe_allow_html=True)
                    
                    # ダウンロードボタン
                    st.download_button(
                        label="📥 PDFをダウンロード",
                        data=response.content,
                        file_name=f"spreadsheet_preview_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                        mime="application/pdf"
                    )
                    
                    st.success("✅ PDFプレビューが生成されました！")
                else:
                    st.error(f"❌ PDFの生成に失敗しました (ステータスコード: {response.status_code})")
                    
        except Exception as e:
            st.error(f"❌ PDFプレビューの生成中にエラーが発生しました: {e}")

# フッター
st.markdown("---")
st.markdown("**スプレッドシートPDFプレビューアプリ** - Google Sheets APIを使用したPDFプレビューツール")
