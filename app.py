import streamlit as st
import pandas as pd

# 設定網頁標題
st.set_page_config(page_title="CSV Sorter", page_icon="📊")
st.title("📊 CSV 資料整理神器")
st.write("上傳你的 CSV 檔案，使用 Pandas 強大的分組與聚合功能來整理資料！")

# 1. 檔案上傳區塊
uploaded_file = st.file_uploader("請上傳 CSV 檔案", type=["csv"])

if uploaded_file is not None:
    # 讀取 CSV 檔案
    df = pd.read_csv(uploaded_file)
    
    st.divider() # 分隔線
    st.subheader("👀 1. 原始資料預覽")
    st.dataframe(df.head(10)) # 只顯示前10筆避免畫面太滿

    st.subheader("⚙️ 2. 設定資料整理條件")
    
    # 取得所有欄位名稱
    all_columns = df.columns.tolist()
    
    # 選擇要 Groupby 的欄位 (對應 : groupby(['country', 'variety']))
    groupby_cols = st.multiselect("請選擇要「分組」的欄位 (可選多個):", all_columns)
    
    if groupby_cols:
        # 選擇計算方式
        agg_func = st.selectbox("請選擇「計算方式」:", 
                                ["size (計算筆數)", "mean (平均值)", "max (最大值)", "min (最小值)", "sum (總和)"])
        
        # 如果不是算筆數 (size)，就需要指定要計算哪一個欄位 (例如 points, price)
        agg_col = None
        if "size" not in agg_func:
            agg_col = st.selectbox("請選擇要「計算」的數值欄位:", all_columns)

        # 排序選項 (對應 : sort_values(ascending=False))
        sort_order = st.radio("請選擇排序方式：", ["由大到小 (降冪)", "由小到大 (升冪)"])
        
        # 執行按鈕
        if st.button("🚀 開始整理資料"):
            try:
                # ====== 核心 Pandas 邏輯 ======
                if "size" in agg_func:
                    # 對應寫法：df.groupby(...).size()
                    result = df.groupby(groupby_cols).size()
                    result.name = "Count" # 給算出來的筆數一個欄位名稱
                else:
                    # 擷取英文計算名稱 (如 mean, max)
                    func_name = agg_func.split(" ")[0] 
                    # 對應寫法：df.groupby(...)[col].agg('mean')
                    result = df.groupby(groupby_cols)[agg_col].agg(func_name)

                # 排序邏輯
                if sort_order == "由大到小 (降冪)":
                    result = result.sort_values(ascending=False)
                else:
                    result = result.sort_values(ascending=True)
                    
                # ===============================

                st.success("資料整理完成！")
                
                # 為了讓網頁表格好看且方便下載，我們把 MultiIndex 攤平變成一般 DataFrame
                result_df = result.reset_index()
                st.dataframe(result_df)
                
                # ... (上面是原有的 st.dataframe(result_df) 程式碼) ...

                st.subheader("📈 4. 視覺化：前 10 名排行榜")
                
                # 取出前 10 筆資料來畫圖，避免資料太多圖表擠在一起
                top10_df = result_df.head(10).copy()
                
                # 判斷要畫在 Y 軸的數值欄位名稱是什麼 (Count 或是使用者選擇的計算欄位)
                value_col = "Count" if "size" in agg_func else agg_col

                # 為了讓 X 軸的標籤好看，我們把分組的欄位 (例如 country 和 variety) 用 '-' 連接起來
                top10_df['分類標籤'] = top10_df[groupby_cols].astype(str).agg(' - '.join, axis=1)
                
                # 將「分類標籤」設定為索引 (X軸)，並只保留要計算的數值 (Y軸)
                chart_data = top10_df.set_index('分類標籤')[[value_col]]
                
                # 呼叫 Streamlit 內建的長條圖！
                st.bar_chart(chart_data)

                # ... (下面接著原有的 # 3. 提供下載功能) ...

                # 3. 提供下載功能
                csv = result_df.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="📥 下載整理好的 CSV",
                    data=csv,
                    file_name='processed_data.csv',
                    mime='text/csv',
                )
                
            except Exception as e:
                # 預防錯誤 (例如選到文字欄位卻要求算平均)
                st.error(f"發生錯誤：{e} (小提示：請確認你選擇計算的欄位是否為數字！)")