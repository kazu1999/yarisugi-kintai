import streamlit as st
import gspread
import pandas as pd
import os
from datetime import datetime

# ページ設定
st.set_page_config(
    page_title="スプレッドシートチェックボックス",
    page_icon="☑️",
    layout="wide"
)

# タイトル
st.title("☑️ スプレッドシートチェックボックスアプリ")
st.markdown("---")

# スプレッドシートのURL
SPREADSHEET_URL = "https://docs.google.com/spreadsheets/d/1py5RiQur8YAXu08KBXitlwbSe-ju1nqIzzbqIlmQTNQ/edit?gid=1610502745#gid=1610502745"

# サイドバー
st.sidebar.header("設定")
st.sidebar.info("このアプリはスプレッドシートのセルA4-A7の値に基づいてチェックボックスのデフォルト値を設定します。")

# メインコンテンツ
st.subheader("📋 チェックボックス設定")

# サービスアカウントファイルの存在確認
if os.path.exists("service_account.json"):
    try:
        # 認証
        gc = gspread.service_account(filename="service_account.json")
        
        # スプレッドシートを開く
        sh = gc.open_by_url(SPREADSHEET_URL)
        ws = sh.worksheet("請求書（統括表）")
        
        # セルB31、B32、B33、B34の値を取得
        @st.cache_data(ttl=60)  # 1分間キャッシュ
        def get_cell_values():
            try:
                # セルB31、B32、B33、B34の値を取得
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
        print(cell_values)
        print(b_cell_values)
        
        # チェックボックスのデフォルト値を決定
        # 値が存在する（空でない）場合はTrue、空の場合はFalse
        default_values = [bool(value.strip()) if value else False for value in cell_values]
        
        st.subheader("☑️ チェックボックスと入力")
        st.info("セルB31〜B34に値が入っている場合はチェックが入ります。AD列の内容を入力できます。")
        
        # カテゴリー名
        categories = ["安全協力会費", "確定申告代行費", "インボイス代行費", "振り込み手数料"]
        
        # チェックボックスと入力フィールドを作成
        checkbox_col1, checkbox_col2 = st.columns(2)
        
        checkboxes = []
        input_values = []
        
        with checkbox_col1:
            # チェックボックス1と入力1
            checkbox1 = st.checkbox(
                "安全協力会費",
                value=default_values[0],
                help=f"セルG31の値: '{cell_values[0]}'"
            )
            input1 = st.number_input(
                "AD31の内容（数字のみ）",
                value=int(b_cell_values[0]) if b_cell_values[0].isdigit() else 0,
                key="input1",
                help="セルAD31に入力する内容（整数のみ）",
                step=1,
                format="%d"
            )
            checkboxes.append(checkbox1)
            input_values.append(input1)
            
            # チェックボックス2と入力2
            checkbox2 = st.checkbox(
                "確定申告代行費",
                value=default_values[1],
                help=f"セルG32の値: '{cell_values[1]}'"
            )
            input2 = st.number_input(
                "AD32の内容（数字のみ）",
                value=int(b_cell_values[1]) if b_cell_values[1].isdigit() else 0,
                key="input2",
                help="セルAD32に入力する内容（整数のみ）",
                step=1,
                format="%d"
            )
            checkboxes.append(checkbox2)
            input_values.append(input2)
        
        with checkbox_col2:
            # チェックボックス3と入力3
            checkbox3 = st.checkbox(
                "インボイス代行費",
                value=default_values[2],
                help=f"セルG33の値: '{cell_values[2]}'"
            )
            input3 = st.number_input(
                "AD33の内容（数字のみ）",
                value=int(b_cell_values[2]) if b_cell_values[2].isdigit() else 0,
                key="input3",
                help="セルAD33に入力する内容（整数のみ）",
                step=1,
                format="%d"
            )
            checkboxes.append(checkbox3)
            input_values.append(input3)
            
            # チェックボックス4と入力4
            checkbox4 = st.checkbox(
                "振り込み手数料",
                value=default_values[3],
                help=f"セルG34の値: '{cell_values[3]}'"
            )
            input4 = st.number_input(
                "AD34の内容（数字のみ）",
                value=int(b_cell_values[3]) if b_cell_values[3].isdigit() else 0,
                key="input4",
                help="セルAD34に入力する内容（整数のみ）",
                step=1,
                format="%d"
            )
            checkboxes.append(checkbox4)
            input_values.append(input4)
        
        # データ更新ボタン
        st.subheader("🔄 データ更新")
        
        if st.button("🔄 スプレッドシートから再読み込み", type="primary"):
            # キャッシュをクリアして再読み込み
            st.cache_data.clear()
            st.rerun()
        
        # スプレッド更新ボタン
        st.subheader("💾 スプレッド更新")
        
        if st.button("💾 スプレッド更新", type="secondary"):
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
    
    except Exception as e:
        st.error(f"❌ スプレッドシートへの接続に失敗しました: {e}")
        st.info("💡 サービスアカウントキー（service_account.json）が正しく設定されているか確認してください")
else:
    st.warning("⚠️ service_account.jsonファイルが見つかりません")
    st.info("💡 Google Cloud Consoleでサービスアカウントキーを作成し、service_account.jsonとして保存してください")
    
    # デモ用のチェックボックス（サービスアカウントキーがない場合）
    st.subheader("☑️ デモ用チェックボックス")
    st.info("サービスアカウントキーがないため、デモ用のチェックボックスを表示しています。")
    
    demo_col1, demo_col2 = st.columns(2)
    
    with demo_col1:
        st.checkbox("チェックボックス1 (デモ)", value=False)
        st.text_input("B4の内容 (デモ)", key="demo_input1")
        st.checkbox("チェックボックス2 (デモ)", value=True)
        st.text_input("B5の内容 (デモ)", key="demo_input2")
    
    with demo_col2:
        st.checkbox("チェックボックス3 (デモ)", value=False)
        st.text_input("B6の内容 (デモ)", key="demo_input3")
        st.checkbox("チェックボックス4 (デモ)", value=True)
        st.text_input("B7の内容 (デモ)", key="demo_input4")

# フッター
st.markdown("---")
st.markdown("**スプレッドシートチェックボックスアプリ** - Google Sheets APIを使用したチェックボックス管理ツール")
