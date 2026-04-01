from socket import J1939_MAX_UNICAST_ADDR
from keys import API_KEY,API_SECRET
from pybit.unified_trading import HTTP
from pybit import exceptions

from time import sleep

import pprint
import logging

#! переводчик: Alt SCHIFT T
#! UID: 100533754

logging.basicConfig(format="%(asctime)s %(message)s", level=logging.DEBUG)

'''
Market      публичные данные - аворизация не обязательна
'''
class Market():
    
    def __init__(self,category="linear", symbol="BTCUSDT" ):
        self.http = HTTP()      
        self.category = category
        self.symbol=symbol    

        # print('\nVerbindung'+' hergestellt\n' if self.http.get_orderbook(category="linear", symbol="BTCUSDT").get('retMsg')=='OK' else 'fehlgeschlagen\n')
    '''
    https://bybit-exchange.github.io/docs/v5/market/instrument

    '''
    def getInstrumentsInfo(self,category, symbol):        
        return self.http.get_instruments_info(category=category,symbol=symbol)
    
    def getTickers(self, symbol, category):
        return self.http().get_tickers(symbol=symbol, category=category)
    
############?

'''
https://bybit-exchange.github.io/docs/v5/intro
'''

class Connect:
    def __init__(self, api_key, api_secret):
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = HTTP(
            api_key = api_key,
            api_secret = api_secret,
            recv_window=60000,  #синхронизация времени
            max_retries=5, # максимальное количество запросов 
            # retry_delay=5   # пауза между запросами
        )
            
    def http(self):
        return self.session
    
    def response(self, symbol, orderType, qty, side):
        return self.http().place_order(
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
       
       
''' 
класс ориентируется на ограничения по лимитам, политику входных параметров и прочие настройки для избежания неудачных ответов
'''
class Restrictionshandling():
    def __init__(self, api_key, api_secret):
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = HTTP(
            api_key = api_key,
            api_secret = api_secret,
            recv_window=60000,  #синхронизация времени
            return_response_headers=True, #!True: с заголовка считываются лимиты и в некоторых методах закрывает атрибуты 'get'
            max_retries=5, # максимальное количество запросов 
            # retry_delay=5   # пауза между запросами
        )
    '''
    return: остаток 'GET' запросов
    '''
    def getRequestsQuantity(self):
        for _ in range(0,1):
            h=self.session.get_executions(category="linear", limit='10')

        return h[2].get('X-Bapi-Limit-Status')

'''
#! Типы ордеров на Bybit: https://www.bybit.com/ru-RU/help-center/article/Types-of-Orders-Available-on-Bybit
        Required args:
            category (string): Product type Unified account: spot, linear, optionNormal account: linear, inverse. Please note that category is not involved with business logic
            symbol (string): Symbol name
            side (string): Buy, Sell
            orderType (string): Market, Limit
            qty (string): Order quantity
        ---
        #! Margin args: 
            isLeverage integer: 0 (по умолчанию): False, затем Spot Trading, 1: True Then Margin Trading
      #?    orderIv 
        ---
        Returns:
            Request results as dictionary.
'''
class Trade(Connect):
    def __init__(self, api_key, api_secret):
        super().__init__(api_key, api_secret)
    """ 
    param category
        https://bybit-exchange.github.io/docs/v5/order/create-order 
        https://github.com/bybit-exchange/pybit/blob/master/examples/direct_session.py
    """ 

    def _roundDown(self, equidy, basePrecision):
        pot=0
        base=float(basePrecision)
        while base<1.0:
            base*=10
            pot+=1
        return float(int(equidy*(10**pot)))/(10**pot)

    '''return: остаток на аккаунте по конкретной монете'''
    def _getPossibleQuantity(self, baseCoin, quoterCoin):
        r = self.http().get_wallet_balance(accountType='UNIFIED')
        assets = {
            asset.get('coin'):float(asset.get('availableToWithdraw', '0.0'))
            for asset in r.get('result',{}).get('list',[])[0].get('coin',[])
        }
        equidy = assets.get(baseCoin, 0.0)    # Balance in Wallet
        '''запрос на формат конкретной пары'''
        r = HTTP().get_instruments_info(category='spot', symbol=baseCoin+quoterCoin).get('result').get('list')[0].get('lotSizeFilter')
        basePrecision=float(r['basePrecision']) # Genauigkeit bezüglich der Nachkommastellen
        minOrderQty=float(r['minOrderQty'])   # das Minimum, was gehandelt werden kann              
                
        return self._roundDown(equidy, basePrecision), minOrderQty
    
    '''
    params:    qty     количество
    return:     
    '''
    def _checkPossibility(self, baseCoin, quoterCoin, qty=None):
        equidy, minOrderQty = self._getPossibleQuantity(baseCoin, quoterCoin)        
        return 0 if equidy < minOrderQty else self._roundDown(equidy if qty==None  or qty < equidy else qty, minOrderQty)
    
    # TODO _checkPossibility muss integriert werden sowie für Preis, als auch Menge !!!
    '''покупка'''
    # trade.buySpot(baseCoin=baseCoin,quoterCoin=quoteCoin,category='spot',side='SELL',orderType='Market',qty=3)
    def buySpotMarket(self, baseCoin, quoterCoin, qty):           
        return self.response(symbol=baseCoin + quoterCoin, qty= qty, side='BUY',orderType='Market') # category="spot", 
           
    # def buySpotLimit(self, baseCoin, quoterCoin, qty, price):   
        return self.response(symbol=baseCoin + quoterCoin, qty= qty, side='BUY',price=price, orderType='Limit')
    
    def buySpotForEverything(self, baseCoin, quoterCoin):
        qty = Account(API_KEY,API_SECRET).getCoinBalance(quoterCoin)
        print(qty)
        # self._checkPossibility(self, baseCoin, quoterCoin, qty=None)
        
        return self.response(symbol=baseCoin + quoterCoin, qty= qty, side='BUY',orderType='Market')

    '''продажа'''
    def sellSpot(self, baseCoin, quoterCoin, qty):      
        qty=self._checkPossibility(baseCoin, quoterCoin, qty)
        return self.response( symbol=baseCoin+quoterCoin, side='SELL', orderType='Market', qty=qty) if qty!=0 else print(f'nicht genügend {baseCoin}')
    
    def sellAllSpot(self, baseCoin, quoterCoin):           
        qty=self._checkPossibility(baseCoin, quoterCoin)
        return self.response( symbol=baseCoin+quoterCoin, side='SELL', orderType='Market', qty=qty) if qty!=0 else print(f'nicht genügend {baseCoin}')
    
    # TODO ... 
    def sellSpotForEverything(self, baseCoin, quoterCoin):   
        qty=self._checkPossibility(baseCoin, quoterCoin)
        return self.response( symbol=baseCoin+quoterCoin, side='SELL', orderType='Market', qty=qty) 
    
    ####################################!

class Account(Connect):
    def __init__(self, api_key, api_secret):
        super().__init__(api_key, api_secret)

    def getAccountInfo(self):
        print(self.http().get_account_info())  

    def getWalletBalance(self):
        return self.http().get_wallet_balance(accountType='UNIFIED')
        
#!----------------
    
    def getCoinInfoAsJson(self, coin=None):
        res=self.getWalletBalance()['result']['list'][0]['coin']
        if coin == None:
            return res
        else:
            for r in res:
                if r['coin']==coin: return r
#!----------------

    
    def getCoinBalance(self, coin):
        res = self.getWalletBalance()['result']['list'][0]
        for r in res['coin']:
            if r['coin']==coin:
                return r['availableToWithdraw'] 
                
    def getCoinsBalanceAsList(self):
        res=self.http().get_wallet_balance(accountType='UNIFIED')['result']['list'][0]
        coins={} #=dict()
       
        for r in res['coin']:
            coin = r['coin']            
            coins[coin]=[r['availableToWithdraw'],r['usdValue']]
        return coins
    
    def _sortValues(self, values, arg):
        significantly=dict()
        pettyList=[]
        pettySum=0
        
        for k,v in values.items():
            if float(v[1])>=arg:
                significantly[k]=v
            else:
                pettyList.append(k)
                pettySum+=float(v[1])

        # Innenfunktion zum generieren eines Strings 
        def printSortValues():
            string = '\nList of significatly coins:\n'
            for k,v in significantly.items():
                string+=f'{k}: {v[0]} worth around {round(float(v[1]),2)} USD\n'
            string+=f'List of remaining coins: \n{", ".join(pettyList)}'+ f' for a total of alround {round(float(pettySum),2)} USD'
            return string

        return significantly, pettyList, pettySum, printSortValues()
       

''' 
#! неинтересно, потому что это запрашивает баланс EUR
'''
class Asset(Connect):
    def __init__(self, api_key, api_secret):
        super().__init__(api_key, api_secret)

    def getCoinsBalance(self):
        print(self.http().get_coins_balance(
            accountType="FUND"        
        )) 
    
trade=Trade(API_KEY,API_SECRET)
# asset = Asset(api_key,api_secret)
# asset.getCoinsBalance()
acc = Account(API_KEY,API_SECRET)
quoteCoin ='USDT'
baseCoin =  'JASMY'
# quoteCoin ='USDT'
# baseCoin =  'ETH'
# trade=Trade(api_key=api_key,api_secret=api_secret)
try:
    
    # print(f'{Account(api_key,api_secret).getCoinBalance(baseCoin)} {baseCoin}')
    # print(acc.getWalletBalance(),'\n')
    # pprint.pprint(acc.getCoinInfoAsJson('USDT')['walletBalance'])
    
    print(trade.buySpotForEverything(baseCoin=baseCoin,quoterCoin=quoteCoin)) 
    # print(trade.sellAllSpot(baseCoin=baseCoin,quoterCoin=quoteCoin))
    # sleep(1)
    # account=Account(api_key,api_secret)
    # values=account.getCoinsBalanceAsList()
    # # print(values)
    # sign,pettyList,pettySum, printTxt=account._sortValues(values,1)
    # print(printTxt+'\n'+"-"*50)
    # account._printSortValues(sign,pettyList,pettySum)
    
    # print(Asset(api_key,api_secret).getCoinsBalance()) 
    # print(trade.sellSpot(baseCoin=baseCoin,quoterCoin=quoteCoin,qty=5.74)) 
    # print(trade.sellAllSpot(baseCoin=baseCoin,quoterCoin=quoteCoin)) 
    # print(Trade(api_key,api_secret)._getPossibleQuantity('XRP'))
except exceptions.InvalidRequestError as e:
    print("Bybit Request Error", e.status_code, e.message, sep=" | ")    
except exceptions.FailedRequestError as e:
    print("Bybit Request Failed", e.status_code, e.message, sep=" | ")
except Exception as e:
    print(e)
# finally:
#     Account(api_key,api_secret).getCoinsBalanceAsList()
# TODO ! https://bybit-exchange.github.io/docs/v5/order/cancel-order
#? https://bybit-exchange.github.io/docs/v5/websocket/private/wallet 
#! https://www.youtube.com/watch?v=e7Np2ICYBzg

#todo while=true and respone to telegram_bot+logik