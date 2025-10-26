import gspread
from gspread_dataframe import get_as_dataframe, set_with_dataframe
import pandas as pd

# ❶ 認証（サービス アカウント方式）
gc = gspread.service_account(filename="service_account.json")

# ❷ スプレッドシートを開く（URLでもキーでも可）
sh = gc.open_by_url("https://docs.google.com/spreadsheets/d/1py5RiQur8YAXu08KBXitlwbSe-ju1nqIzzbqIlmQTNQ/edit?gid=1610502745#gid=1610502745")

# ❸ ワークシートを選択
ws = sh.worksheet("請求書（統括表）")  # または sh.sheet1

try:
    # ----- 読み取り -----
    # リストのリスト
    all_values = ws.get_all_values()
    print("全データ:", all_values[:5])  # 最初の5行を表示

    # DataFrame に一発変換（ヘッダーを 1 行目とする例）
    df = get_as_dataframe(ws, evaluate_formulas=True, header=0)
    print("DataFrame:")
    print(df.head())

    # ----- 書き込み -----
    # 単セル更新（正しい方法）
    ws.update_cell(13, 7, "こんにちは！")  # A2セルに更新
    
    # または、updateメソッドを使用する場合（2次元配列として渡す）
    # ws.update("A2", [["こんにちは！"]])
    
    # 行追加（数式も可）
    # ws.append_row(["追加", 123, "=NOW()"])
    
    # DataFrame 全体を書き戻し（カラムが存在する場合のみ）
    if "Price_JPY" in df.columns:
        new_df = df.assign(Price_EUR=df["Price_JPY"] / 170)
        set_with_dataframe(ws, new_df, include_index=False)
        print("DataFrameを更新しました")
    else:
        print("Price_JPYカラムが見つかりません")

except gspread.exceptions.APIError as e:
    print(f"APIエラー: {e}")
except Exception as e:
    print(f"エラーが発生しました: {e}")
