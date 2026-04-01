from pybit.unified_trading import HTTP
# from pybit import exceptions

import pprint
import logging
import os
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())
logging.basicConfig(format="%(asctime)s %(message)s", level=logging.DEBUG)


API_KEY=os.getenv('API_KEY')
API_SECRET=os.getenv('API_SECRET')
#?

class Trade:
    def __init__(self, api_key, api_secret):
        self.http = HTTP(
            api_key = api_key,
            api_secret = api_secret,
            recv_window=60000,  #синхронизация времени
            max_retries=5, # максимальное количество запросов 
            # retry_delay=5   # пауза между запросами
        )
        
    def http(self):
        return self.http    
    
    def __response(self, symbol, orderType, qty, side):
        return self.http.place_order(
            category="spot",  # linear, inverse, spot
            symbol=symbol,      # "BTCUSDT"
            side=side,          # "Buy", "Sell"
            orderType=orderType,  # "Market", "Limit"
            qty=qty,  # Bestellmenge 
            # price=price,
            timeInForce="GTC", #TODO 
            # orderLinkId="spot-test-postonly",   #TODO
            # isLeverage=0,   # 0= Spot-Handel, 1= Margin-Handel
            # orderFilter="Order", #Valid for spot only -> "Order", "tpslOrder", "StopOrder" 
        )
    
    def __roundDown(self, equidy, basePrecision):
        pot=0
        base=float(basePrecision)
        while base<1.0:
            base*=10
            pot+=1
        return float(int(equidy*(10**pot)))/(10**pot)
    
    def __getLotSiceFilterValues(self, symbol):
        return self.http.get_instruments_info(category='spot', symbol=symbol).get('result').get('list')[0].get('lotSizeFilter')
    
    # проверка соответствия баланса обмене койна (baseCoin) на фиат (USDT)
    # возвращает максимально подходящее количество базового койна
    def __getPossibleQuantity(self, baseCoin, quoteCoin):
        equidy = self.getCoinBalance(baseCoin) # check balance 
        '''запрос на формат конкретной пары'''
        r = self.__getLotSiceFilterValues(baseCoin+quoteCoin)
        basePrecision=float(r['basePrecision']) #! Точность в отношении десятичных мест (baseCoin)
        minOrderQty=float(r['minOrderQty'])   #! Минимум, что можно обменять   
        maxOrderQty=float(r['maxOrderQty'])                        
        return 0 if equidy < minOrderQty else self.__roundDown(equidy if equidy < maxOrderQty else maxOrderQty, basePrecision)
    
    def getCoinBalance(self, coin):
        r = self.http.get_wallet_balance(accountType='UNIFIED')
        assets = {
            asset.get('coin'):float(asset.get('availableToWithdraw', '0.0'))
            for asset in r.get('result',{}).get('list',[])[0].get('coin',[])
        }
        return assets.get(coin, 0.0)    #! Баланс кошелькa
        
    #* покупка на весь баланс фиатa (USDT)
    def buySpotForEverything(self, baseCoin, quoteCoin):
        usdts=  self.__roundDown(self.getCoinBalance(quoteCoin),2)      
        amt = float(self.__getLotSiceFilterValues(baseCoin+quoteCoin)['minOrderAmt'] )
        return self.__response(symbol=baseCoin + quoteCoin, qty= usdts, side='BUY',orderType='Market') if usdts >= amt else print(f'unzureichender Balance: {usdts}')
    #!_____________________________________________________________________________________________!#

    #* продажа всех койнов типа baseCoin
    def sellSpotForEverything(self, baseCoin, quoteCoin):   
        usdts=  self.__roundDown(self.getCoinBalance(quoteCoin),2) 
        qty=self.__getPossibleQuantity(baseCoin, quoteCoin)
        return self.__response( symbol=baseCoin + quoteCoin, qty= qty, side='SELL', orderType='Market')if usdts < qty else print(f'unzureichender Balance: {usdts}')
    

    
#* https://bybit-exchange.github.io/docs/v5/intro    
class Account:
    def __init__(self) :
        # self.api_key=API_KEY
        # self.api_secret=API_SECRET

        self.http =HTTP(
            api_key = API_KEY,
            api_secret = API_SECRET,
            recv_window=60000,  #синхронизация времени
            )

    def getAccountInfo(self):
        return self.http.get_account_info()
        
    def getWalletBalance(self):
        return self.http.get_wallet_balance(accountType='UNIFIED')    
    
    #* return coinbalance
    def getCoinBalance(self, coin):
        res = self.getWalletBalance()['result']['list'][0]
        for r in res['coin']:
            if r['coin']==coin:
                return r['availableToWithdraw'] 
        


# !     ----------------------------------------------------------
# *     https://bybit-exchange.github.io/docs/v5/market/instrument
class Market:    
    def __init__(self): #category="linear", symbol="BTCUSDT"
        self.http = HTTP()      
    
    def getInstrumentsInfo(self,category, symbol):        
        return self.http.get_instruments_info(category=category,symbol=symbol)
    
    def getTickers(self, category, symbol):
        return self.http.get_tickers( category=category, symbol=symbol)
  
  

pprint.pprint(Market().getTickers(category="spot", symbol="ETH3SUSDT")['result']['list'][0]['lastPrice'])

# pprint.pprint(Market().getInstrumentsInfo(category="linear", symbol="JASMYUSDT"))
# pprint.pprint(Market().getTickers(category="linear", symbol="JASMYUSDT"))

# print(trade.getCoinBalance('USDT'))


# 

t= Trade(API_KEY,API_SECRET)
# ai=Account(os.getenv('API_KEY'),os.getenv('API_SECRET'))
# print(ai.getAccountInfo)

# pprint.pprint(t.buySpotForEverything(baseCoin,quoteCoin))
quoteCoin = 'USDT'
# baseCoin = 'JASMY'
baseCoin = 'ETH'
symbol=baseCoin+quoteCoin
pprint.pprint(t.buySpotForEverything(baseCoin,quoteCoin))


# pprint.pprint(HTTP().get_instruments_info(category='spot', symbol=baseCoin+quoterCoin).get('result').get('list')[0].get('lotSizeFilter'))
# a = Account(t)
# print(a.getWalletBalance())


# * 
# !
# ?
# TODO
