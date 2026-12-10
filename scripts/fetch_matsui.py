#!/usr/bin/env python3
"""松井証券「信用残速報（松井証券内）」から、お客さんの信用評価損益率を取り出す。

https://www.matsui.co.jp/market/ を curl で直接読む（ログイン不要）。
WebFetch の古い写しを通さないので、PCの内蔵ブラウザがなくてもその日の値が取れる。

使い方:
  python3 scripts/fetch_matsui.py
出力（そのまま update_board.py matsui に渡せる）:
  {"date": "2026-12-10", "buy_pl": -14.264, "sell_pl": -14.268}
"""
import datetime as dt
import html
import json
import re
import subprocess
import sys

PAGE = 'https://www.matsui.co.jp/market/'


def main():
    raw = subprocess.run(['curl', '-sfL', '-m', '30', PAGE], capture_output=True, check=True).stdout.decode('utf-8', 'ignore')
    raw = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', raw, flags=re.S)
    text = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', raw)))
    i = text.find('信用残速報（松井証券内）')
    if i < 0:
        sys.exit('エラー: 「信用残速報（松井証券内）」が見つかりません（ページの作りが変わったかも）')
    s = text[i:i + 400]
    m = re.search(r'(\d{1,2})/(\d{1,2})\(.\)\s*売り残.*?評価損益率\s*(-?[\d.]+)\s*％\s*買い残.*?評価損益率\s*(-?[\d.]+)\s*％', s)
    if not m:
        sys.exit('エラー: 日付や評価損益率が読めません: ' + s[:200])
    mon, day = int(m.group(1)), int(m.group(2))
    today = dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).date()
    year = today.year - 1 if mon > today.month else today.year  # 1月に12月の値が出ている場合
    out = {'date': dt.date(year, mon, day).isoformat(),
           'buy_pl': float(m.group(4)), 'sell_pl': float(m.group(3))}
    print(json.dumps(out, ensure_ascii=False))


if __name__ == '__main__':
    main()
