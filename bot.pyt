import time
import urllib.request
import json
import os
import threading
from datetime import datetime
from flask import Flask

app = Flask(__name__)
@app.route('/')
def home():
    return "Bot is Alive - 1000 EGP Plan"

def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

threading.Thread(target=run_flask, daemon=True).start()

capital = 1000
balance = 1000
wallet = 0
trades = 0
wins = 0
losses = 0
loss_streak = 0

def log(msg):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{now}] {msg}"
    print(line, flush=True)
    try:
        with open("results.txt", "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except:
        pass

def get_price(symbol):
    url = f'https://testnet.binance.vision/api/v3/ticker/price?symbol={symbol}'
    try:
        with urllib.request.urlopen(url, timeout=10) as r:
            data = json.loads(r.read().decode())
            return float(data['price'])
    except Exception as e:
        log(f'Error price {symbol}: {e}')
        return None

log('Bot Started - Free Server - 1000 EGP')
log(f'Capital: {capital}')

symbols = ['BTCUSDT', 'ETHUSDT']
old_prices = {}
for s in symbols:
    p = get_price(s)
    old_prices[s] = p
    log(f'First price {s}: {p}')

while True:
    try:
        for s in symbols:
            old = old_prices[s]
            new = get_price(s)
            if new is None or old is None:
                continue
            old_prices[s] = new
            change = (new - old) / old * 100
            log(f'{s} Change: {change:.2f}% Price: {new}')

            if change <= -5:
                log('CRASH! Stop')
                break

            if loss_streak >= 3:
                log('3 losses, break 1 min')
                loss_streak = 0
                time.sleep(60)
                continue

            if change <= -1:
                balance = balance + 50
                trades = trades + 1
                wins = wins + 1
                loss_streak = 0
                log('WIN +50')
            elif change >= 1.5:
                balance = balance - 25
                trades = trades + 1
                losses = losses + 1
                loss_streak = loss_streak + 1
                log('LOSS -25')

            if balance - capital >= 100:
                wallet = wallet + 50
                balance = balance - 50
                log(f'MOVE 50 - Wallet: {wallet}')

            log(f'Balance: {balance} Wallet: {wallet} Total: {balance + wallet} Trades: {trades} Wins: {wins} Losses: {losses}')

        log('Waiting 1 min...')
        time.sleep(60)
    except Exception as e:
        log(f'Bot Error, restart in 10 sec: {e}')
        time.sleep(10)
