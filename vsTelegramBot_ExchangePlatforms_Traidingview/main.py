 #"https://python-tradingview-ta.readthedocs.io/en/latest/usage.html#instantiating-ta-handler"
   
# from sqlite3 import connect
from time import sleep
# import datetime
import requests

from tradingview_ta import TA_Handler, Interval
from bybit import Connect
# from pybit.unified_trading import HTTP

from trade import Trade, Account, Connect
from keys import API_KEY,API_SECRET,TELEGRAM_TOKEN,CHAT_ID


# import logging
# INTERVAL = Interval.INTERVAL_1_DAY

# session = HTTP(testnet=True)


# def get_analysis(symbol, interval):
    # analysis = TA_Handler(   
    #     symbol=symbol,
    #     screener='crypto',
    #     exchange='bybit',
    #     interval=interval
    # )
#? an der Funktion muss gewschraubt werden
    # activiti = analysis.indicators["RSI", "Mom"]

    # # activiti = analysis.get_analysis().summary
    # return(activiti['RECOMMENDATION'])

def get_analysis_summary(symbol, interval):
    analysis = TA_Handler(   
        symbol=symbol,
        screener='crypto',
        exchange='bybit',
        interval=interval
    )

    activiti = analysis.get_analysis().summary
    return(activiti['RECOMMENDATION'])

def get_analysis_oscillators(symbol, interval):
    analysis = TA_Handler(   
        symbol=symbol,
        screener='crypto',
        exchange='bybit',
        interval=interval
    )
    activiti = analysis.get_analysis().oscillators     
    return activiti['RECOMMENDATION']

# def get_price(symbol):
    ticker = session.get_tickers(
        category='linear', symbol=symbol)
    preis = ''
    for t in ticker['result']['list']:
        # preis = 'lastPrice: '+ t['lastPrice']+'\t'+'indexPrice: ' + t['indexPrice']+'\t'+'markPrice: '+t['markPrice']
        return t['markPrice']     
    # return preis
# print(datetime.datetime.__dict__)
# logging.basicConfig(format="%(asctime)s %(message)s", level=logging.DEBUG)
    
def send_message(text):
    requests.get(
        'https://api.telegram.org/bot{}/sendMessage'.format(TELEGRAM_TOKEN), params=dict(chat_id=CHAT_ID, text=text)
    )
connect=Connect(api_key=API_KEY,api_secret=API_SECRET)
trade = Trade(connect)
account=Account(connect)
quoteCoin ='USDT'
baseCoin =  'JASMY'
val=float(account.getCoinBalance(quoteCoin))
print(val)
crypto=False if val > 1 else True
send_message(f'trading with {baseCoin}{quoteCoin}')
usd=account.getCoinInfoAsJson(baseCoin)['usdValue']

text=f'BUY {baseCoin}, walletbalance: {usd} usd'
send_message(text)

while True:
    # preis = get_price('ETHUSDT')
    # summary_4h = get_analysis_summary('ETHUSDT', Interval.INTERVAL_4_HOURS)
    # summary_1D = get_analysis_summary('ETHUSDT', Interval.INTERVAL_1_DAY)
    # oscillators_4h = get_analysis_oscillators('ETHUSDT', Interval.INTERVAL_4_HOURS)
    try:
        # analysis.indicators["MACD.macd"]
        
        oscillators_15m = get_analysis_oscillators(baseCoin+quoteCoin, Interval.INTERVAL_15_MINUTES)
    except Exception as e:
        print(e)
    print(f'{str(oscillators_15m)} is crypto?: {crypto}')
    text=''
    if not crypto and oscillators_15m=='BUY' :
        try:
            #TODO Проверьте, на самом деле произошел ответ, в противном случае ... 
            trade.buySpotForEverything(baseCoin=baseCoin,quoterCoin=quoteCoin)  
            crypto=True      
            # while baseCoin:   #TODO überprüfe, ob die menge wirklich
            #     account.getCoinBalance(baseCoin)
            # sleep(1)
            usd=account.getCoinInfoAsJson(baseCoin)['usdValue']

            text=f'BUY {baseCoin}, walletbalance: {usd} usd'
            print(text)
        except Exception as e:
            print(e)

        send_message(text)
   #TODO ............................. komplekt alles........     
    elif crypto and (oscillators_15m=='SELL' or oscillators_15m=='NEUTRAL'):
        try:
            trade.sellSpotForEverything(baseCoin=baseCoin,quoterCoin=quoteCoin)
            crypto=False
            # sleep(1)
            usd=account.getCoinInfoAsJson(quoteCoin)['usdValue']
            text=f'SELL {baseCoin}, walletbalance: {usd} usd'
            print(text)
        except Exception as e:
            print(e)
        send_message(text)
    # print(f'{datetime.datetime.now().strftime("%H:%M:%S")}\t Marktpreis: {preis}, Summaryanalyse: 4 Hours- {summary_4h}, 1 Day- {summary_1D}; Oscillatorsanalyse: 4 Hours- {oscillators_4h}, 1 Day- {oscillators_1D}')

    sleep(1)

# print(get_price('ETHUSDT'))