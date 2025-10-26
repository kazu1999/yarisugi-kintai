import streamlit as st
import gspread
import pandas as pd
import os
from datetime import datetime
import requests
import base64

# ページ設定
st.set_page_config(
    page_title="スプレッドシート統合アプリ",
    page_icon="📊",
    layout="wide"
)

# タイトル
st.title("📊 スプレッドシート統合アプリ")
st.markdown("---")

# スプレッドシートのURL
SPREADSHEET_URL = "https://docs.google.com/spreadsheets/d/1Zu_xEi57GP4P2tv6-ectSZcnlZH8PLkaGxjqTBoOjF8/edit"

# スプレッドシートIDを抽出
SPREADSHEET_ID = "1Zu_xEi57GP4P2tv6-ectSZcnlZH8PLkaGxjqTBoOjF8"

# サービスアカウントファイルの存在確認
if os.path.exists("service_account.json"):
    try:
        # 認証
        gc = gspread.service_account(filename="service_account.json")
        
        # スプレッドシートを開く
        sh = gc.open_by_url(SPREADSHEET_URL)
        ws = sh.worksheet("Sheet1")
        
        # チェックボックス管理機能
        st.subheader("☑️ チェックボックス管理")
        
        # セルA4、A5、A6、A7の値を取得
        @st.cache_data(ttl=60)  # 1分間キャッシュ
        def get_cell_values():
            try:
                # セルA4、A5、A6、A7の値を取得
                cell_values = ws.batch_get(['A4', 'A5', 'A6', 'A7'])
                
                # 値をフラット化して取得
                values = []
                for cell_list in cell_values:
                    if cell_list:
                        values.append(cell_list[0][0])
                    else:
                        values.append("")
                
                return values
            except Exception as e:
                st.error(f"セルの値を取得できませんでした: {e}")
                return ["", "", "", ""]
        
        # セルB4、B5、B6、B7の値を取得
        @st.cache_data(ttl=60)  # 1分間キャッシュ
        def get_b_cell_values():
            try:
                # セルB4、B5、B6、B7の値を取得
                cell_values = ws.batch_get(['B4', 'B5', 'B6', 'B7'])
                
                # 値をフラット化して取得
                values = []
                for cell_list in cell_values:
                    if cell_list:
                        values.append(cell_list[0][0])
                    else:
                        values.append("")
                
                return values
            except Exception as e:
                st.error(f"セルBの値を取得できませんでした: {e}")
                return ["", "", "", ""]
        
        # セルの値を取得
        cell_values = get_cell_values()
        b_cell_values = get_b_cell_values()
        
        # チェックボックスのデフォルト値を決定
        # 値が存在する（空でない）場合はTrue、空の場合はFalse
        default_values = [bool(value.strip()) if value else False for value in cell_values]
        
        st.info("セルに値が入っている場合はチェックが入ります。B列の内容を入力できます。")
        
        # カテゴリー名
        categories = ["カテゴリー1", "カテゴリー2", "カテゴリー3", "カテゴリー4"]
        
        # チェックボックスと入力フィールドを作成
        checkboxes = []
        input_values = []
        
        # チェックボックス1と入力1
        checkbox1 = st.checkbox(
            "チェックボックス1 (セルA4)",
            value=default_values[0],
            help=f"セルA4の値: '{cell_values[0]}'"
        )
        input1 = st.text_input(
            "B4の内容",
            value=b_cell_values[0],
            key="input1",
            help="セルB4に入力する内容"
        )
        checkboxes.append(checkbox1)
        input_values.append(input1)
        
        # チェックボックス2と入力2
        checkbox2 = st.checkbox(
            "チェックボックス2 (セルA5)",
            value=default_values[1],
            help=f"セルA5の値: '{cell_values[1]}'"
        )
        input2 = st.text_input(
            "B5の内容",
            value=b_cell_values[1],
            key="input2",
            help="セルB5に入力する内容"
        )
        checkboxes.append(checkbox2)
        input_values.append(input2)
        
        # チェックボックス3と入力3
        checkbox3 = st.checkbox(
            "チェックボックス3 (セルA6)",
            value=default_values[2],
            help=f"セルA6の値: '{cell_values[2]}'"
        )
        input3 = st.text_input(
            "B6の内容",
            value=b_cell_values[2],
            key="input3",
            help="セルB6に入力する内容"
        )
        checkboxes.append(checkbox3)
        input_values.append(input3)
        
        # チェックボックス4と入力4
        checkbox4 = st.checkbox(
            "チェックボックス4 (セルA7)",
            value=default_values[3],
            help=f"セルA7の値: '{cell_values[3]}'"
        )
        input4 = st.text_input(
            "B7の内容",
            value=b_cell_values[3],
            key="input4",
            help="セルB7に入力する内容"
        )
        checkboxes.append(checkbox4)
        input_values.append(input4)
        
        # ボタンエリア
        button_col1, button_col2 = st.columns(2)
        
        with button_col1:
            # データ更新ボタン
            if st.button("🔄 スプレッドシートから再読み込み", type="primary", use_container_width=True):
                # キャッシュをクリアして再読み込み
                st.cache_data.clear()
                st.rerun()
        
        with button_col2:
            # スプレッド更新ボタン
            if st.button("💾 スプレッド更新", type="secondary", use_container_width=True):
                try:
                    # 更新用のデータを準備
                    updates = []
                    
                    for i, (checkbox, input_val, category) in enumerate(zip(checkboxes, input_values, categories)):
                        if checkbox:
                            # チェックがある場合：A列にカテゴリー名、B列に入力内容
                            updates.append({
                                'range': f'A{4+i}',
                                'values': [[category]]
                            })
                            updates.append({
                                'range': f'B{4+i}',
                                'values': [[input_val]]
                            })
                        else:
                            # チェックがない場合：A列とB列を空白に
                            updates.append({
                                'range': f'A{4+i}',
                                'values': [['']]
                            })
                            updates.append({
                                'range': f'B{4+i}',
                                'values': [['']]
                            })
                    
                    # 一括更新
                    ws.batch_update(updates)
                    
                    st.success("✅ スプレッドシートが更新されました！")
                    st.info("チェックがある項目は更新、チェックがない項目は空白になりました。")
                    
                    # キャッシュをクリアして再読み込み
                    st.cache_data.clear()
                    st.rerun()
                    
                except Exception as e:
                    st.error(f"❌ 更新中にエラーが発生しました: {e}")
        
        # 区切り線
        st.markdown("---")
        
        # PDFプレビュー機能
        st.subheader("📄 PDFプレビュー")
        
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
                            height="800px" 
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

    except Exception as e:
        st.error(f"❌ スプレッドシートへの接続に失敗しました: {e}")
        st.info("💡 サービスアカウントキー（service_account.json）が正しく設定されているか確認してください")
else:
    st.warning("⚠️ service_account.jsonファイルが見つかりません")
    st.info("💡 Google Cloud Consoleでサービスアカウントキーを作成し、service_account.jsonとして保存してください")
    
    # デモ用の表示（サービスアカウントキーがない場合）
    st.subheader("☑️ デモ用チェックボックス")
    st.info("サービスアカウントキーがないため、デモ用のチェックボックスを表示しています。")
    
    st.checkbox("チェックボックス1 (デモ)", value=False)
    st.text_input("B4の内容 (デモ)", key="demo_input1")
    st.checkbox("チェックボックス2 (デモ)", value=True)
    st.text_input("B5の内容 (デモ)", key="demo_input2")
    st.checkbox("チェックボックス3 (デモ)", value=False)
    st.text_input("B6の内容 (デモ)", key="demo_input3")
    st.checkbox("チェックボックス4 (デモ)", value=True)
    st.text_input("B7の内容 (デモ)", key="demo_input4")
    
    # 区切り線
    st.markdown("---")
    
    st.subheader("📄 デモ用PDFプレビュー")
    st.info("サービスアカウントキーがないため、PDFプレビュー機能は利用できません。")

# フッター
st.markdown("---")
st.markdown("**スプレッドシート統合アプリ** - Google Sheets APIを使用したチェックボックス管理・PDFプレビューツール")
