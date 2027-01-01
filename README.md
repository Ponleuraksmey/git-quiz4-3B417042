Python 教學目錄查詢器
這次要用 Tkinter 做一個小程式，從 Python 3.12 官方文件的繁體中文「Python 教學」 讀取章節目錄。

輸入想讀取的章節數量，再按「讀取章節」。中間會依網頁順序列出主章節的編號、名稱和連結，下方會顯示實際讀到幾筆。下圖是使用預設值 5 的結果。

題目要求
主視窗的標題是「Python 教學目錄查詢器」。用 grid() 把主視窗排成上、中、下三個區域。

位置	必須放的元件
上方操作區	「章節數量」標籤、一個 Entry 輸入框，以及三顆 Button。
中間結果區	一個 ScrolledText，用來顯示章節資料，右側可以垂直捲動。
下方狀態區	一個 Label，用來顯示目前的狀態。
三顆按鈕從左到右排列。

按鈕	按下後要做什麼
開啟網頁	用預設瀏覽器開啟上面的 Python 教學頁面。查詢器裡的輸入、結果和狀態都要保留。
讀取章節	先檢查章節數量。預設和留白都讀取 5 筆，其他輸入須為大於 0 的整數。輸入有效才清空舊結果並讀取網頁。輸入錯誤時顯示提示，保留舊結果。
重設	把章節數量改回 5、清空結果區，並顯示「尚未讀取。」不會重新讀取網頁。
用 Requests 下載網頁，再交給一個自訂函式處理。用 Beautiful Soup 4（BS4）取得連結，用正規表示式（RE）拆出章節編號和名稱。依網頁順序列出指定筆數的主章節，若資料不足，就顯示實際筆數。

視窗可以調整大小。拉寬時三區跟著變寬，按鈕維持等寬。拉高或縮小時，三區依設定的比例分配高度，中間的結果區占最大。

程式寫法也是本題要求。 程式碼須符合 PEP 8。每個自訂函式都要有型別提示（type hints）和說明字串（docstring）。請處理輸入與網頁讀取的例外，並在重要步驟加上簡短註解。

本題限用講義教過的寫法，以及第三節直接提供的 webbrowser.open()。請用一般的函式、判斷式和迴圈完成。

建議分三段做。先確認程式能下載網頁，再試著取出一筆章節，最後把讀取功能接到 Tkinter 的按鈕上。

一、用程式讀取網頁
本題須使用虛擬環境 env。 在專案資料夾的終端機，依講義建立並啟用 env。看到提示符號前出現 (env)，再安裝套件。 虛擬環境講義第 1 節

python -m venv env
env\Scripts\activate
pip install requests beautifulsoup4 lxml
完成程式後，在已啟用 env 的終端機執行 python app.py。確認程式正常、關閉視窗後，執行下列指令，將使用的套件及版本記錄到 requirements.txt，並將該檔案一併繳交。

pip freeze > requirements.txt
換電腦或下載已有 requirements.txt 的專案時，先建立並啟用 env，再用下列指令安裝清單中的套件版本。

pip install -r requirements.txt
把教學頁面的網址存成常數，例如 URL。用 requests.get() 取得網頁的 HTML，並設定逾時，例如 timeout=5。
用 response.raise_for_status() 檢查 HTTP 回應。讀取成功時，先指定 response.encoding = "utf-8"，再用 response.text 取得文字。
用 try...except requests.exceptions.RequestException 處理連線失敗、逾時或 HTTP 錯誤。接上視窗後，遇到這些情況要讓結果區留空，顯示「無法讀取網頁，請確認網路和網址。」使用者可以再按一次「讀取章節」。
二、從 HTML 取出章節資料
打開上面的教學頁面，找到目錄裡的「2. 使用 Python 直譯器」。這個項目的連結在 HTML 裡寫成 interpreter.html。視窗要顯示這樣的一行。

第 2 章　使用 Python 直譯器｜interpreter.html

要顯示的內容	從哪裡取出	本題指定工具
章節連結 interpreter.html	連結標籤 a 的 href 屬性	Beautiful Soup 4（BS4）
章節編號 2、章節名稱「使用 Python 直譯器」	同一個連結的標題文字「2. 使用 Python 直譯器」	正規表示式（RE）
結果只顯示目錄最外層的主章節。例如要列出第 2 章，略過它下面的「2.1. 啟動直譯器」。連結保留網頁提供的原始值，以純文字顯示。

用 BS4 找到連結與標題

先用 BeautifulSoup(html, "lxml") 解析上一步取得的 HTML。接著依序找目錄區塊和章節。

用 find("section", id="the-python-tutorial") 找到目錄所在的區塊。
在這個區塊內，用 find_all("li", class_="toctree-l1") 找出第一層項目。
對每個項目，用 find("a") 找第一個連結。用 get("href") 取得連結，再用 get_text(strip=True) 取得標題文字。
若某個項目沒有連結標籤，或 href 缺少或只有空白，跳過這筆。

用 RE 拆出編號與名稱

用正規表示式把「2. 使用 Python 直譯器」拆成兩組，第一組是 2，第二組是「使用 Python 直譯器」。可以先用這段文字測試，再把 BS4 取到的標題交給同一個做法處理。

提示。用 re.search() 比對開頭的數字。句點用 \.，句點後的空白用 \s+。可用 group(1) 和 group(2) 取得兩組內容。標題格式不符時，跳過這筆。

以網頁的順序加入有效章節。取得使用者指定的筆數就可以停止。若指定 20 筆，但網頁只有 16 筆有效資料，就顯示 16 筆。若找不到目錄區塊，或一筆有效資料都沒有，結果區留空，顯示「找不到章節資料。」

三、做出開頭的 Tkinter 視窗

1. 用 grid 排出三個區域
   可以用一欄三列。把操作區放在第 0 列，結果區放在第 1 列，狀態區放在第 2 列。三列都可以用 column=0。

主視窗的直接子元件一律用 grid()。例如用 grid() 把上方的 Frame 放在主視窗的第 0 列，再在 Frame 內排輸入框和按鈕。Frame 或 LabelFrame 裡的元件可用 grid()、pack() 或 place()。同一個容器內，排列直接子元件時勿混用 grid() 和 pack()。f
結果區可用 from tkinter.scrolledtext import ScrolledText 匯入。每筆結果以一個換行字元結尾。編號前後各留一個半形空白，「章」後留一個全形空白，名稱與連結用全形 ｜ 隔開，符號兩側直接接文字。視窗縮窄時，長文字可以自動折行。 Tkinter 講義第 7.3 節

2. 接上三顆按鈕
   程式剛開啟時，輸入框顯示 5，結果區留空，狀態顯示「尚未讀取。」按鈕可以用 Button(command=...) 連接自己的函式。

第一顆按鈕「開啟網頁」會用電腦的預設瀏覽器開啟教學頁面。這裡可以直接使用 Python 內建的 webbrowser 模組。
把第一行放在程式開頭，第二行放在「開啟網頁」按鈕呼叫的函式裡。URL 就是「讀取章節」使用的同一個教學網址。

import webbrowser
webbrowser.open(URL)
「重設」時，先用 entry.delete(0, "end") 清掉輸入，再用 entry.insert(0, "5") 填回預設值。這裡的 entry 是輸入框的變數名稱。最後清空結果區並更新狀態。

按下 讀取章節 時，請照這個順序處理。

先檢查輸入。 留白或只有空白時用 5，其他情況須為大於 0 的整數。若輸入 abc、2.5、0 或 -2，顯示「請輸入大於 0 的整數。」保留舊結果，也不送出網頁請求。
檢查通過才讀取。 先清空結果，再送出請求。
更新結果和狀態。 只顯示這次取得的章節，並顯示實際筆數，例如「已讀取 5 筆章節。」讀取失敗或找不到章節時，結果區留空並顯示對應的提示。
提示。用 Entry.get() 讀值，再用 strip() 去掉頭尾空白。delete("1.0", "end") 可清空結果，insert("end", ...) 可逐筆加入結果。

3. 讓視窗可以縮放
   章節數量的輸入框可以固定寬度。下面的設定可讓其他元件跟著視窗調整大小。

例如用 rowconfigure() 將三列放進同一個 uniform 群組，權重設為 1：4：1。用 columnconfigure() 分配寬度，再用 sticky="nsew" 讓元件填滿格子。按鈕的三欄可用相同的權重和另一個 uniform 群組。若容器內使用 pack()，可以用 fill="both" 與 expand=True 讓元件跟著變大。可用 minsize() 避免視窗縮得太小。 Tkinter 講義第 4.5 節

開頭的視窗內容區為 540 × 360 像素，三顆按鈕的背景色依序是「開啟網頁」淺藍 #E0F2FE、「讀取章節」深藍 #1D4ED8、「重設」淺橘 #FFEDD5。尺寸與配色供參考，可以使用講義的預設按鈕樣式。

四、整理程式與繳交檔案
自訂函式可以放在同一個 app.py。可以把讀取網頁與更新畫面另寫成一個函式。
每個自訂函式都要在開頭用說明字串寫出用途，並標註參數與回傳值的型別。沒有要回傳資料時，標成 -> None。
程式碼須符合 PEP 8。每層用 4 個空白縮排，檔案最外層的函式定義之間留兩個空白行，函式和變數以小寫英文字母和底線命名。註解請說明關鍵判斷，例如為什麼要先檢查章節數量再清空結果。
數量轉不成整數時，用 ValueError 處理。0 或負整數用判斷式檢查。網頁讀取失敗時的例外處理見第一節。
專案包含 app.py、README.md、requirements.txt、.gitignore 和 LICENSE。在 .gitignore 加入 env/，虛擬環境只留在自己電腦。README 請寫出程式功能、如何建立與啟用虛擬環境、如何用 requirements.txt 安裝套件、執行方式及資料來源。GitHub 的 About 請簡述專案用途，繳交方式依開頭的注意事項。
五、操作範例
下面是視窗的文字示意。方括號用來標示輸入框和按鈕，最下方一行是狀態文字。章節資料以執行時讀到的網頁為準。以下六個範例請依序操作。

範例 1　啟動與讀取預設的 5 筆
在已啟用 env 的終端機執行 python app.py。輸入框是 5，結果區是空的。

Python 教學目錄查詢器
章節數量 [5]  [開啟網頁] [讀取章節] [重設]

尚未讀取。

按「讀取章節」。完成後顯示以下 5 筆。再按一次「讀取章節」，畫面仍是同樣 5 筆，結果不會重複累加。

Python 教學目錄查詢器
章節數量 [5]  [開啟網頁] [讀取章節] [重設]

第 1 章　淺嘗滋味｜appetite.html
第 2 章　使用 Python 直譯器｜interpreter.html
第 3 章　一個非正式的 Python 簡介｜introduction.html
第 4 章　深入了解流程控制｜controlflow.html
第 5 章　資料結構｜datastructures.html

已讀取 5 筆章節。

範例 2　開啟網頁
保留範例 1 的結果，按「開啟網頁」。預設瀏覽器會開啟 Python 教學，頁面主標題是「Python 教學」。切回查詢器時，輸入值、5 筆資料及狀態都保留。

Python 教學目錄查詢器
章節數量 [5]  [開啟網頁] [讀取章節] [重設]

第 1 章　淺嘗滋味｜appetite.html
第 2 章　使用 Python 直譯器｜interpreter.html
第 3 章　一個非正式的 Python 簡介｜introduction.html
第 4 章　深入了解流程控制｜controlflow.html
第 5 章　資料結構｜datastructures.html

已讀取 5 筆章節。

範例 3　輸入錯誤與留白
把章節數量由 5 改成 abc，按「讀取章節」。保留原有的 5 筆，並顯示輸入提示。輸入 2.5、0 或 -2 時，結果區與狀態也相同。

Python 教學目錄查詢器
章節數量 [abc]  [開啟網頁] [讀取章節] [重設]

第 1 章　淺嘗滋味｜appetite.html
第 2 章　使用 Python 直譯器｜interpreter.html
第 3 章　一個非正式的 Python 簡介｜introduction.html
第 4 章　深入了解流程控制｜controlflow.html
第 5 章　資料結構｜datastructures.html

請輸入大於 0 的整數。

清空輸入框，再按「讀取章節」。程式以 5 筆處理。參考答案的輸入框保持空白。

Python 教學目錄查詢器
章節數量 []  [開啟網頁] [讀取章節] [重設]

第 1 章　淺嘗滋味｜appetite.html
第 2 章　使用 Python 直譯器｜interpreter.html
第 3 章　一個非正式的 Python 簡介｜introduction.html
第 4 章　深入了解流程控制｜controlflow.html
第 5 章　資料結構｜datastructures.html

已讀取 5 筆章節。

範例 4　改成 20 筆
把章節數量改為 20，按「讀取章節」。目前指定網頁只有 16 筆有效主章節，因此顯示下列完整的 16 筆。

Python 教學目錄查詢器
章節數量 [20]  [開啟網頁] [讀取章節] [重設]

第 1 章　淺嘗滋味｜appetite.html
第 2 章　使用 Python 直譯器｜interpreter.html
第 3 章　一個非正式的 Python 簡介｜introduction.html
第 4 章　深入了解流程控制｜controlflow.html
第 5 章　資料結構｜datastructures.html
第 6 章　模組 (Module)｜modules.html
第 7 章　輸入和輸出｜inputoutput.html
第 8 章　錯誤和例外｜errors.html
第 9 章　Class（類別）｜classes.html
第 10 章　Python 標準函式庫概覽｜stdlib.html
第 11 章　Python 標準函式庫概覽——第二部份｜stdlib2.html
第 12 章　虛擬環境與套件｜venv.html
第 13 章　現在可以來學習些什麼？｜whatnow.html
第 14 章　互動式輸入編輯和歷史記錄替換｜interactive.html
第 15 章　浮點數運算：問題與限制｜floatingpoint.html
第 16 章　附錄｜appendix.html

已讀取 16 筆章節。

範例 5　縮放視窗與捲動
保留範例 4 的結果。先拉寬，再拉高視窗，確認三區跟著變寬、三顆按鈕維持等寬，各區的高度也照設定比例調整。把視窗縮到無法同時顯示全部章節時，用垂直捲動條捲到第 16 章。操作後，章節數量仍是 20，完整結果和狀態仍與範例 4 相同。

範例 6　重設
從前一個範例的 20 按下「重設」。輸入框回到 5，結果區清空，狀態顯示「尚未讀取。」

Python 教學目錄查詢器
章節數量 [5]  [開啟網頁] [讀取章節] [重設]

尚未讀取。
