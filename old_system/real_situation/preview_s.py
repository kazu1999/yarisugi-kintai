import streamlit as st
import requests
import base64
from datetime import datetime
import gspread
import os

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
SPREADSHEET_URL = "https://docs.google.com/spreadsheets/d/1py5RiQur8YAXu08KBXitlwbSe-ju1nqIzzbqIlmQTNQ/edit"

# スプレッドシートIDを抽出
SPREADSHEET_ID = "1py5RiQur8YAXu08KBXitlwbSe-ju1nqIzzbqIlmQTNQ"

# 対象タブ名
TARGET_SHEET_NAME = "請求書（統括表）"

# サイドバー
st.sidebar.header("設定")
st.sidebar.info("このアプリはGoogleスプレッドシートの「請求書（統括表）」タブをPDFでプレビューできます。")

# サービスアカウントファイルの存在確認
if os.path.exists("service_account.json"):
    try:
        # 認証
        gc = gspread.service_account(filename="service_account.json")
        
        # スプレッドシートを開く
        sh = gc.open_by_url(SPREADSHEET_URL)
        
        # 対象タブのIDを取得
        @st.cache_data(ttl=300)  # 5分間キャッシュ
        def get_sheet_gid():
            try:
                # ワークシートを取得
                ws = sh.worksheet(TARGET_SHEET_NAME)
                # ワークシートのIDを取得
                return ws.id
            except Exception as e:
                st.error(f"タブ「{TARGET_SHEET_NAME}」が見つかりません: {e}")
                return None
        
        sheet_gid = get_sheet_gid()
        
        if sheet_gid:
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
                            'gid': str(sheet_gid),  # 特定のタブのID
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
                                    height="800px" 
                                    style="border: 1px solid #ddd; border-radius: 8px;"
                                >
                                </iframe>
                                """, unsafe_allow_html=True)
                                
                                # ダウンロードボタン
                                st.download_button(
                                    label="📥 PDFをダウンロード",
                                    data=response.content,
                                    file_name=f"請求書統括表_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                                    mime="application/pdf"
                                )
                                
                                st.success("✅ PDFプレビューが生成されました！")
                            else:
                                st.error(f"❌ PDFの生成に失敗しました (ステータスコード: {response.status_code})")
                                
                    except Exception as e:
                        st.error(f"❌ PDFプレビューの生成中にエラーが発生しました: {e}")
        else:
            st.error(f"❌ タブ「{TARGET_SHEET_NAME}」の情報を取得できませんでした")
    
    except Exception as e:
        st.error(f"❌ スプレッドシートへの接続に失敗しました: {e}")
        st.info("💡 サービスアカウントキー（service_account.json）が正しく設定されているか確認してください")
else:
    st.warning("⚠️ service_account.jsonファイルが見つかりません")
    st.info("💡 Google Cloud Consoleでサービスアカウントキーを作成し、service_account.jsonとして保存してください")

# フッター
st.markdown("---")
st.markdown("**スプレッドシートPDFプレビューアプリ** - Google Sheets APIを使用したPDFプレビューツール")
