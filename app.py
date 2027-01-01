# Import re to split chapter number and title
import re

# Use tkinter to make a GUI window
import tkinter as tk

# Use webbrowser to open the web page
import webbrowser

# Use ScrolledText for the result box
from tkinter.scrolledtext import ScrolledText

# Import requests to download the web page
import requests

# Use BeautifulSoup to find chapters in the HTML
from bs4 import BeautifulSoup

# Python tutorial URL
URL = "https://docs.python.org/zh-tw/3.12/tutorial/index.html"


def download_html() -> str:
    """Download the tutorial page and return its HTML text."""
    try:
        # send a GET request and wait 5 seconds at most
        response = requests.get(URL, timeout=5)

        # raise an exception if the HTTP status is an error
        response.raise_for_status()
    except requests.exceptions.RequestException:
        # return empty text if download fails
        return ""

    # Set text encoding to UTF-8 for Chinese text
    response.encoding = "utf-8"

    return response.text


def read_chapters(html_content: str, count: int) -> list[str]:
    """Read main chapter lines from the tutorial HTML."""
    chapters = []

    # parse the HTML text with the lxml parser
    soup = BeautifulSoup(html_content, "lxml")

    # Find the tutorial table of contents section
    section = soup.find("section", id="the-python-tutorial")

    if section is None:
        return chapters

    # find only the first-level chapter items
    items = section.find_all("li", class_="toctree-l1")

    # pattern to split title into chapter number and name
    pattern = r"^([0-9]+)\.\s+(.+)$"
    for item in items:
        # stop if we have enough chapters
        if len(chapters) >= count:
            break

        # take the first link in the chapter item
        link = item.find("a")

        if link is None:
            continue

        href = link.get("href")
        # skip if href is empty or only whitespace
        if not href or not href.strip():
            continue

        title = link.get_text(strip=True)
        match = re.search(pattern, title)

        if not match:
            continue

        line = f"第 {match.group(1)} 章　{match.group(2)}｜{href}"
        chapters.append(line)

    return chapters


def main() -> None:
    """Make the window and start the program."""
    # Make the main window
    form = tk.Tk()
    form.title("Python 教學目錄查詢器")
    form.geometry("540x360")
    form.minsize(420, 300)

    # Set row height ratio 1:4:1
    form.rowconfigure(0, weight=1, uniform="row")
    form.rowconfigure(1, weight=4, uniform="row")
    form.rowconfigure(2, weight=1, uniform="row")
    form.columnconfigure(0, weight=1)

    # Make the top part
    top_frame = tk.Frame(form)
    top_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
    top_frame.columnconfigure(2, weight=1, uniform="button")
    top_frame.columnconfigure(3, weight=1, uniform="button")
    top_frame.columnconfigure(4, weight=1, uniform="button")

    # Make the chapter count label and entry
    count_label = tk.Label(top_frame, text="章節數量")
    count_label.grid(row=0, column=0, padx=5, pady=5)
    count_entry = tk.Entry(top_frame, width=8)
    count_entry.insert(0, "5")
    count_entry.grid(row=0, column=1, padx=5, pady=5)

    # Make the middle result box
    result_text = ScrolledText(form, wrap=tk.WORD)
    result_text.grid(row=1, column=0, sticky="nsew", padx=10)

    # Make the bottom status label
    status_label = tk.Label(form, text="尚未讀取。", anchor="w")
    status_label.grid(row=2, column=0, sticky="nsew", padx=10, pady=10)

    def open_page() -> None:
        """Open the tutorial page in the browser."""
        # Open the same URL in the default browser
        webbrowser.open(URL)

    def load_chapters() -> None:
        """Read chapters and show them in the result box."""
        # Get the count text and remove spaces
        count_text = count_entry.get().strip()

        # Blank input means 5
        if count_text == "":
            count = 5
        else:
            try:
                # Change text to a whole number
                count = int(count_text)
            except ValueError:
                # Keep old result if input is wrong
                status_label.config(text="請輸入大於 0 的整數。")
                return

        # Count must be bigger than 0
        if count <= 0:
            status_label.config(text="請輸入大於 0 的整數。")
            return

        # Input is good, now clear old result
        result_text.delete("1.0", "end")

        # Download the page
        html_content = download_html()
        if html_content == "":
            status_label.config(
                text="無法讀取網頁，請確認網路和網址。"
            )
            return

        # Read chapter lines from the HTML
        chapters = read_chapters(html_content, count)
        if len(chapters) == 0:
            status_label.config(text="找不到章節資料。")
            return

        # Show one chapter on each line
        for chapter in chapters:
            result_text.insert("end", f"{chapter}\n")

        # Show how many chapters were read
        status_label.config(text=f"已讀取 {len(chapters)} 筆章節。")

    def reset_page() -> None:
        """Reset count, result, and status."""
        # Set count back to 5
        count_entry.delete(0, "end")
        count_entry.insert(0, "5")

        # Clear result and status
        result_text.delete("1.0", "end")
        status_label.config(text="尚未讀取。")

    # Make the three buttons
    open_button = tk.Button(
        top_frame, text="開啟網頁", bg="#E0F2FE", command=open_page
    )
    open_button.grid(row=0, column=2, sticky="ew", padx=5, pady=5)

    read_button = tk.Button(
        top_frame,
        text="讀取章節",
        bg="#1D4ED8",
        fg="white",
        command=load_chapters,
    )
    read_button.grid(row=0, column=3, sticky="ew", padx=5, pady=5)

    reset_button = tk.Button(
        top_frame, text="重設", bg="#FFEDD5", command=reset_page
    )
    reset_button.grid(row=0, column=4, sticky="ew", padx=5, pady=5)

    # Keep the window open
    form.mainloop()


# Start the program
if __name__ == "__main__":
    main()
