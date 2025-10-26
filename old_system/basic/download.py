import streamlit as st
import gspread
import pandas as pd
import io
import os
from datetime import datetime
import zipfile
import requests

# ページ設定
st.set_page_config(
    page_title="スプレッドシートPDFダウンロード",
    page_icon="📥",
    layout="wide"
)

# タイトル
st.title("📥 スプレッドシートPDFダウンロードツール")
st.markdown("---")

# スプレッドシートのURL
SPREADSHEET_URL = "https://docs.google.com/spreadsheets/d/1Zu_xEi57GP4P2tv6-ectSZcnlZH8PLkaGxjqTBoOjF8/edit"

# スプレッドシートIDを抽出
SPREADSHEET_ID = "1Zu_xEi57GP4P2tv6-ectSZcnlZH8PLkaGxjqTBoOjF8"

# サイドバー
st.sidebar.header("設定")
st.sidebar.info("このアプリはGoogleスプレッドシートをPDF形式でダウンロードできます。")

# メインコンテンツ
st.subheader("📋 ダウンロード対象スプレッドシート")
st.write(f"**URL:** {SPREADSHEET_URL}")

# ファイル名の設定
st.subheader("📝 ファイル名設定")
default_filename = f"spreadsheet_pdf_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
custom_filename = st.text_input(
    "ファイル名（拡張子は自動で追加されます）",
    value=default_filename,
    help="ファイル名を入力してください。拡張子は自動で追加されます。"
)

# PDF設定
st.subheader("📄 PDF設定")
pdf_orientation = st.selectbox(
    "ページ方向",
    ["縦 (portrait)", "横 (landscape)"],
    help="PDFのページ方向を選択してください"
)

pdf_scale = st.selectbox(
    "スケール",
    ["1", "2", "3", "4", "5"],
    index=3,  # デフォルトで4
    help="PDFのスケールを選択してください（大きいほど高解像度）"
)

include_gridlines = st.checkbox(
    "グリッド線を含める",
    value=False,
    help="PDFにグリッド線を含めます"
)

include_title = st.checkbox(
    "タイトルを含める",
    value=False,
    help="PDFにスプレッドシートのタイトルを含めます"
)

# サービスアカウントファイルの存在確認
if os.path.exists("service_account.json"):
    try:
        # 認証
        gc = gspread.service_account(filename="service_account.json")
        
        # スプレッドシートを開く
        sh = gc.open_by_url(SPREADSHEET_URL)
        
        # ワークシート一覧を取得
        worksheets = sh.worksheets()
        worksheet_names = [ws.title for ws in worksheets]
        
        st.subheader("📊 ワークシート選択")
        selected_worksheets = st.multiselect(
            "ダウンロードするワークシートを選択",
            worksheet_names,
            default=worksheet_names,
            help="複数のワークシートを選択できます"
        )
        
        if selected_worksheets:
            st.success(f"✅ {len(selected_worksheets)}個のワークシートが選択されました")
            
            # ダウンロードボタン
            st.subheader("🚀 ダウンロード実行")
            
            if st.button("📥 PDFダウンロード開始", type="primary", use_container_width=True):
                with st.spinner("PDFを生成しています..."):
                    try:
                        # 複数ワークシートの場合はZIPファイルでダウンロード
                        if len(selected_worksheets) > 1:
                            # ZIPファイルを作成
                            zip_buffer = io.BytesIO()
                            
                            with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                                for ws_name in selected_worksheets:
                                    ws = sh.worksheet(ws_name)
                                    gid = ws.id
                                    
                                    # PDFエクスポートURLの構築
                                    pdf_url = f"https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/export"
                                    params = {
                                        'format': 'pdf',
                                        'gid': gid,
                                        'portrait': 'true' if pdf_orientation == "縦 (portrait)" else 'false',
                                        'scale': pdf_scale,
                                        'gridlines': 'true' if include_gridlines else 'false',
                                        'printtitle': 'true' if include_title else 'false'
                                    }
                                    
                                    try:
                                        response = requests.get(pdf_url, params=params)
                                        if response.status_code == 200:
                                            zip_file.writestr(f"{ws_name}.pdf", response.content)
                                        else:
                                            st.warning(f"PDFのダウンロードに失敗しました: {ws_name}")
                                    except Exception as e:
                                        st.warning(f"PDFのダウンロード中にエラーが発生しました: {ws_name} - {e}")
                            
                            st.download_button(
                                label="📦 ZIPファイルをダウンロード",
                                data=zip_buffer.getvalue(),
                                file_name=f"{custom_filename}_pdfs.zip",
                                mime="application/zip"
                            )
                            
                        else:
                            # 単一ワークシートの場合は直接PDFダウンロード
                            ws_name = selected_worksheets[0]
                            ws = sh.worksheet(ws_name)
                            gid = ws.id
                            
                            # PDFエクスポートURLの構築
                            pdf_url = f"https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/export"
                            params = {
                                'format': 'pdf',
                                'gid': gid,
                                'portrait': 'true' if pdf_orientation == "縦 (portrait)" else 'false',
                                'scale': pdf_scale,
                                'gridlines': 'true' if include_gridlines else 'false',
                                'printtitle': 'true' if include_title else 'false'
                            }
                            
                            try:
                                response = requests.get(pdf_url, params=params)
                                if response.status_code == 200:
                                    st.download_button(
                                        label=f"📥 {ws_name}.pdf をダウンロード",
                                        data=response.content,
                                        file_name=f"{custom_filename}_{ws_name}.pdf",
                                        mime="application/pdf"
                                    )
                                else:
                                    st.error(f"PDFのダウンロードに失敗しました: {ws_name} (ステータスコード: {response.status_code})")
                            except Exception as e:
                                st.error(f"PDFのダウンロード中にエラーが発生しました: {ws_name} - {e}")
                        
                        st.success("✅ PDFダウンロード準備が完了しました！")
                        
                    except Exception as e:
                        st.error(f"❌ ダウンロード中にエラーが発生しました: {e}")
        else:
            st.warning("⚠️ ダウンロードするワークシートを選択してください")
    
    except Exception as e:
        st.error(f"❌ スプレッドシートへの接続に失敗しました: {e}")
        st.info("💡 サービスアカウントキー（service_account.json）が正しく設定されているか確認してください")
else:
    st.warning("⚠️ service_account.jsonファイルが見つかりません")
    st.info("💡 Google Cloud Consoleでサービスアカウントキーを作成し、service_account.jsonとして保存してください")

# フッター
st.markdown("---")
st.markdown("**スプレッドシートPDFダウンロードツール** - Google Sheets APIを使用したPDFダウンロードツール")
