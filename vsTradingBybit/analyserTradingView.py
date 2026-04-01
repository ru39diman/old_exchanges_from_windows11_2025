from tradingview_ta import TA_Handler, Interval

from time import sleep
import datetime

# from trade import Market
from pybit.unified_trading import HTTP

import pprint

import os

API_KEY = os.getenv('API_KEY')
API_SECRET = os.getenv('API_SECRET')

# import logging
# INTERVAL = Interval.INTERVAL_1_DAY
INTERVAL = Interval.INTERVAL_15_MINUTES

def obj_analysis(symbol, interval):
    return TA_Handler(   
        symbol=symbol,
        screener='crypto',
        exchange='bybit',
        interval=interval
    )

def get_analysis(symbol, interval,osz):
    analysis = obj_analysis(symbol,interval)
    res=[]
    for r in osz:
        res.append(analysis.get_analysis().oscillators['COMPUTE'][r])
    return  res

def get_analysis_summary(symbol, interval):
    analysis = obj_analysis(symbol,interval)

    activiti = analysis.get_analysis().summary
    return(activiti['RECOMMENDATION'])

def get_analysis_oscillators(symbol, interval):
    analysis = obj_analysis(symbol,interval)
    activiti = analysis.get_analysis().oscillators     
    return activiti['RECOMMENDATION']

#!------------------------------------------------------------------
#*______________________________TESTING_____________________________ 
#!------------------------------------------------------------------

quoteCoin = 'USDT'
baseCoin = 'JASMY'
symbol=baseCoin+quoteCoin
osz: list[str]=['MACD','Stoch.RSI']

# lostState: dict[str,list[int, int]]={'MACD_RSI_1':[0,0],'MACD_RSI_2':[0,0]}
lostState = dict.fromkeys(osz)

# def totalWalletBalance():
#     return HTTP(api_key=API_KEY,api_secret=API_SECRET).get_wallet_balance(accountType='UNIFIED')['result']['list'][0]['totalEquity']

def getPrice():
    return HTTP().get_tickers(category="spot", symbol="JASMYUSDT")['result']['list'][0]['lastPrice']

def distribute_message(osz1,osz2, string):
    # totalValue = totalWalletBalance()
    jasmyPrice = getPrice()

    txt = open('MACD_StochRSI_some.txt', 'a', -1, 'utf-8')       
    txt.write(f'{jasmyPrice}usd {datetime.datetime.now().strftime("%H:%M")}\n')
    txt.close() 


def handling():
    #TODO logok... 
    pass


i=0
while True:
    # print(i)
    try:
        res_osz=get_analysis(symbol=symbol,interval=INTERVAL, osz=osz)
        res_sum = get_analysis_summary(symbol, INTERVAL)
        print(res_osz)
        print(res_sum)
        for _ in lostState:
            if _[0]!=res_osz[0] or _[1]!=_[1]:
                #TODO ... 
                string=handling()
                distribute_message(res_osz[0],res_osz[1], string)
        
        print()
    except Exception as e:
        print(e)
    sleep(1)
    i+=1