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
SPREADSHEET_URL = "https://docs.google.com/spreadsheets/d/1py5RiQur8YAXu08KBXitlwbSe-ju1nqIzzbqIlmQTNQ/edit"

# スプレッドシートIDを抽出
SPREADSHEET_ID = "1py5RiQur8YAXu08KBXitlwbSe-ju1nqIzzbqIlmQTNQ"

# 対象タブ名
TARGET_SHEET_NAME = "請求書（統括表）"

# サービスアカウントファイルの存在確認
if os.path.exists("service_account.json"):
    try:
        # 認証
        gc = gspread.service_account(filename="service_account.json")
        
        # スプレッドシートを開く
        sh = gc.open_by_url(SPREADSHEET_URL)
        ws = sh.worksheet(TARGET_SHEET_NAME)
        
        # 対象タブのIDを取得（PDFプレビュー用）
        @st.cache_data(ttl=300)  # 5分間キャッシュ
        def get_sheet_gid():
            try:
                return ws.id
            except Exception as e:
                st.error(f"タブ「{TARGET_SHEET_NAME}」のID取得に失敗しました: {e}")
                return None
        
        sheet_gid = get_sheet_gid()
        
        # チェックボックス管理機能（上部）
        st.subheader("☑️ チェックボックス管理")
        
        # セルG31、G32、G33、G34の値を取得
        @st.cache_data(ttl=60)  # 1分間キャッシュ
        def get_cell_values():
            try:
                # セルG31、G32、G33、G34の値を取得
                cell_values = ws.batch_get(['G31', 'G32', 'G33', 'G34'])
                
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
        
        # セルAD31、AD32、AD33、AD34の値を取得
        @st.cache_data(ttl=60)  # 1分間キャッシュ
        def get_b_cell_values():
            try:
                # セルAD31、AD32、AD33、AD34の値を取得
                cell_values = ws.batch_get(['AD31', 'AD32', 'AD33', 'AD34'])
                
                # 値をフラット化して取得
                values = []
                for cell_list in cell_values:
                    if cell_list:
                        values.append(cell_list[0][0])
                    else:
                        values.append("")
                
                return values
            except Exception as e:
                st.error(f"セルADの値を取得できませんでした: {e}")
                return ["", "", "", ""]
        
        # セルの値を取得
        cell_values = get_cell_values()
        b_cell_values = get_b_cell_values()
        
        # チェックボックスのデフォルト値を決定
        # 値が存在する（空でない）場合はTrue、空の場合はFalse
        default_values = [bool(value.strip()) if value else False for value in cell_values]
        
        st.info("セルG31〜G34に値が入っている場合はチェックが入ります。AD列の内容を入力できます。")
        
        # カテゴリー名
        categories = ["安全協力会費", "確定申告代行費", "インボイス代行費", "振り込み手数料"]
        
        # チェックボックスと入力フィールドを作成
        checkboxes = []
        input_values = []
        
        # チェックボックス1と入力1
        checkbox1 = st.checkbox(
            "安全協力会費",
            value=default_values[0],
        )
        input1 = st.number_input(
            "",
            value=int(b_cell_values[0]) if b_cell_values[0].isdigit() else 0,
            key="input1",
            step=1,
            format="%d"
        )
        checkboxes.append(checkbox1)
        input_values.append(input1)
        
        # チェックボックス2と入力2
        checkbox2 = st.checkbox(
            "確定申告代行費",
            value=default_values[1],
        )
        input2 = st.number_input(
            "",
            value=int(b_cell_values[1]) if b_cell_values[1].isdigit() else 0,
            key="input2",
            step=1,
            format="%d"
        )
        checkboxes.append(checkbox2)
        input_values.append(input2)
        
        # チェックボックス3と入力3
        checkbox3 = st.checkbox(
            "インボイス代行費",
            value=default_values[2],
        )
        input3 = st.number_input(
            "",
            value=int(b_cell_values[2]) if b_cell_values[2].isdigit() else 0,
            key="input3",
            step=1,
            format="%d"
        )
        checkboxes.append(checkbox3)
        input_values.append(input3)
        
        # チェックボックス4と入力4
        checkbox4 = st.checkbox(
            "振り込み手数料",
            value=default_values[3],
        )
        input4 = st.number_input(
            "",
            value=int(b_cell_values[3]) if b_cell_values[3].isdigit() else 0,
            key="input4",
            step=1,
            format="%d"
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
                    # 入力値のバリデーション
                    validation_errors = []
                    for i, (checkbox, input_val) in enumerate(zip(checkboxes, input_values)):
                        if checkbox:
                            # チェックが入っている場合、入力値が有効な数字かチェック
                            if input_val is None:
                                validation_errors.append(f"チェックボックス{i+1}: 入力値が空です")
                            elif not isinstance(input_val, (int, float)):
                                validation_errors.append(f"チェックボックス{i+1}: 数字以外の値が入力されています")
                    
                    # バリデーションエラーがある場合は処理を停止
                    if validation_errors:
                        st.error("❌ 入力値にエラーがあります:")
                        for error in validation_errors:
                            st.error(f"  - {error}")
                    else:
                        # 更新用のデータを準備
                        updates = []
                        
                        for i, (checkbox, input_val, category) in enumerate(zip(checkboxes, input_values, categories)):
                            if checkbox:
                                # チェックがある場合：G列にカテゴリー名、AD列に入力内容（整数）
                                updates.append({
                                    'range': f'G{31+i}',
                                    'values': [[category]]
                                })
                                updates.append({
                                    'range': f'AD{31+i}',
                                    'values': [[int(input_val)]] if input_val is not None else [[""]]
                                })
                            else:
                                # チェックがない場合：G列とAD列を空白に
                                updates.append({
                                    'range': f'G{31+i}',
                                    'values': [['']]
                                })
                                updates.append({
                                    'range': f'AD{31+i}',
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
        
        # PDFプレビュー機能（下部）
        if sheet_gid:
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
    
    # デモ用の表示（サービスアカウントキーがない場合）
    st.subheader("☑️ デモ用チェックボックス")
    st.info("サービスアカウントキーがないため、デモ用のチェックボックスを表示しています。")
    
    st.checkbox("チェックボックス1 (デモ)", value=False)
    st.number_input("AD31の内容 (デモ)", value=0, key="demo_input1")
    st.checkbox("チェックボックス2 (デモ)", value=True)
    st.number_input("AD32の内容 (デモ)", value=0, key="demo_input2")
    st.checkbox("チェックボックス3 (デモ)", value=False)
    st.number_input("AD33の内容 (デモ)", value=0, key="demo_input3")
    st.checkbox("チェックボックス4 (デモ)", value=True)
    st.number_input("AD34の内容 (デモ)", value=0, key="demo_input4")
    
    # 区切り線
    st.markdown("---")
    
    st.subheader("📄 デモ用PDFプレビュー")
    st.info("サービスアカウントキーがないため、PDFプレビュー機能は利用できません。")

# フッター
st.markdown("---")
st.markdown("**スプレッドシート統合アプリ** - Google Sheets APIを使用したチェックボックス管理・PDFプレビューツール")
