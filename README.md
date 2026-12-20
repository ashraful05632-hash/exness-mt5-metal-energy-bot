# Exness MT5 Metal & Energy Scalping Bot (DEMO ONLY)

Multi-agent scalping বট। পেয়ার: XAUUSD, XAGUSD, USOIL, UKOIL।
শুধু **ডেমো একাউন্টে** চলার জন্য বানানো। রিয়েল একাউন্ট হলে বট নিজেই চালু হতে অস্বীকার করবে।

## Agents

| Agent | ফাইল | কাজ |
|---|---|---|
| Scanner | `bot/scanner.py` | spread, ATR, trend দেখে সেরা পেয়ার বাছে |
| Signal | `bot/signal.py` | M5 trend + M1 breakout/RSI entry |
| Risk | `bot/risk.py` | lot size, SL/TP, দৈনিক লস সীমা, খোলা ট্রেডের সীমা |
| Execution | `bot/execution.py` | অর্ডার, retry, সময়ভিত্তিক বন্ধ |
| Review | `bot/review.py` | `logs/trades.csv` ও `reports/` রিপোর্ট |

## চালানোর ধাপ (Windows)

1. Python 3.10–3.12 (64-bit) ইনস্টল করো।
2. Exness MT5 টার্মিনাল খুলে ডেমো একাউন্টে লগইন করো।
3. MT5-এ `Tools > Options > Expert Advisors > Allow algorithmic trading` টিক দাও, আর ওপরের **Algo Trading** বাটন সবুজ করো।
4. Market Watch-এ চারটা symbol আছে কিনা দেখো। না থাকলে Show All করো।
5. Repo ক্লোন করে:
   ```
   pip install -r requirements.txt
   copy .env.example .env
   python main.py
   ```
   `.env` ফাঁকা রাখলে টার্মিনালে যে একাউন্টে লগইন আছে সেটাই ব্যবহার হবে।
6. `config.yaml`-এ symbol-এর নাম আর `suffix` Exness-এর নামের সাথে মেলাও।

## সতর্কতা

- কোনো লাভের নিশ্চয়তা নেই। scalping-এ spread ও slippage বড় ভূমিকা রাখে।
- অন্তত ২-৪ সপ্তাহ ডেমোতে চালিয়ে `logs/trades.csv` ও `reports/` দেখো।
- `.env` কখনো GitHub-এ push করবে না (`.gitignore`-এ আছে)।
- বট চলাকালীন পিসি চালু ও ইন্টারনেট থাকতে হবে। প্রতিটা ট্রেডে SL বসে, তবু নজর রাখো।
- বন্ধ করতে টার্মিনালে `Ctrl+C`।

## পরের ধাপ (ঐচ্ছিক)

- ব্যাকটেস্ট স্ক্রিপ্ট যোগ করা।
- ঘণ্টায় একবার Claude API দিয়ে মার্কেট অবস্থা বিচার (ধীর কাজ, অর্ডারের পথে নয়)।
- ২৪/৭ চালাতে VPS।
