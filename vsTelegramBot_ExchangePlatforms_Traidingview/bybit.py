from keys import api_key, api_secret
from pybit.unified_trading import HTTP
from pybit import exceptions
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
# try:
#     print(Market().getInstrumentsInfo(category="linear", symbol="ETHUSDT").get('result').get('list')[0].get('leverageFilter'))
# except Exception as e:
#     print(e)  
    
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
# for i in range(0,5):
# print(Restrictionshandling(api_key, api_secret).getRequestsQuantity())

# cl = Connect(api_key,api_secret).http()
# print(cl,'\n')
# for _ in range(0,1):
#     r,_,h=cl.get_executions(category="linear", limit='10')
#     # r,_,h=cl.get_coin_info()
#     print(h.get('X-Bapi-Limit-Status'), h.get('X-Bapi-Limit'), sep='/')
#     # print(h)

# try:
    
#     print(Restrictionshandling(Market().getInstrumentsInfo(category="linear", symbol="ETHUSDT").get('result').get('list')[0].get('leverageFilter')).get())
# except Exception as e:
#     print(e) 
'''  
'''
#! Типы ордеров на Bybit: https://www.bybit.com/ru-RU/help-center/article/Types-of-Orders-Available-on-Bybit
'''
class Trade(Connect):
    def __init__(self, api_key, api_secret):
        super().__init__(api_key, api_secret)
    """ 
        https://bybit-exchange.github.io/docs/v5/order/create-order 
        https://github.com/bybit-exchange/pybit/blob/master/examples/direct_session.py
    """ 

    def _roundDown(self, equidy, basePrecision):
        pot=0
        base=float(basePrecision)
        while base<0.0:
            base*=10
            pot+=1

        return float(int(equidy*(10**pot)))/(10**pot)

    def _getPossibleQuantity(self, baseCoin, quoterCoin):
        r = self.http().get_wallet_balance(accountType='UNIFIED')
        assets = {
            asset.get('coin'):float(asset.get('availableToWithdraw', '0.0'))
            for asset in r.get('result',{}).get('list',[])[0].get('coin',[])
        }
        equidy = assets.get(baseCoin, 0.0)    # Balance in Wallet
        '''запрос на формат конкретной пары'''
        r = HTTP().get_instruments_info(category='spot', symbol=baseCoin+quoterCoin).get('result').get('list')[0].get('lotSizeFilter')
        basePrecision=str(r['basePrecision']) # Genauigkeit bezüglich der Nachkommastellen
        minOrderQty=float(r['minOrderQty'])   # das Minimum, was gehandelt werden kann              
                
        return self._roundDown(equidy, basePrecision), minOrderQty

    '''return: остаток на аккаунте по конкретной монете'''
    def placeOrder(self, baseCoin, quoterCoin, category, side, orderType, qty, price=None):   
        symbol =  baseCoin + quoterCoin
        if side == 'SELL':
            equidy, minOrderQty = self._getPossibleQuantity(baseCoin, quoterCoin)

            if equidy < minOrderQty:
                print(f'Walletbalance von {baseCoin}={equidy} ist unter der geforderten Minimum von {baseCoin}={minOrderQty}')
                return -1
            else:
                qty = qty if qty <= equidy else equidy

            print(f'to sold {qty} {baseCoin}')

        response = self.http().place_order(
            category=category,  # linear, inverse, spot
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
        return response

class Account(Connect):
    def __init__(self, api_key, api_secret):
        super().__init__(api_key, api_secret)

    def getAccountInfo(self):
        print(self.http().get_account_info())  

    def getWalletBalance(self):
        return self.http().get_wallet_balance(accountType='UNIFIED')

    # def getCoinBalance(self, coin):
       
    #     price = self.http().get_tickers(category="spot", symbol=coin).get('result').get('list')[0].get('lasetPrice')
    #     print(price)
    #     res = price.get(coin, 0.0)
    #     print(res)  

    def getCoinBalance(self, coin):
        res = self.getWalletBalance()['result']['list'][0]
        for r in res['coin']:
            if r['coin']==coin:
                r=r['availableToWithdraw']
                # print(f'{r} {coin}')
                return r
            
class Asset(Connect):
    def __init__(self, api_key, api_secret):
        super().__init__(api_key, api_secret)

    def getCoinsBalance(self):
        print(self.http().get_coins_balance(
            accountType="FUND"        
        )) 
    





# market = Market(api_key,api_secret)
# print(market.getInstrumentsInfo("spot",'BTCUSDT'))

# account = Account(api_key,api_secret)
# account.getAccountInfo()
# account.getCoinBalance('EUR')

# asset = Asset(api_key,api_secret)
# asset.getCoinsBalance()
quoteCoin = 'USDT'
baseCoin = 'JASMY'
trade=Trade(api_key=api_key,api_secret=api_secret)
try:
    print(Account(api_key,api_secret).getCoinBalance(baseCoin))
    # out = Account(api_key,api_secret).getCoinBalance('EUR')['result']['list']['totalEquity']
    # print(trade.placeOrder(baseCoin=baseCoin,quoterCoin=quoteCoin,category='spot',side='SELL',orderType='Market',qty=3)) 
    # print(Trade(api_key,api_secret)._getPossibleQuantity('XRP'))
except exceptions.InvalidRequestError as e:
    print("Bybit Request Error", e.status_code, e.message, sep=" | ")
except exceptions.FailedRequestError as e:
    print("Bybit Request Failed", e.status_code, e.message, sep=" | ")
except Exception as e:
    print(e)

# TODO ! https://bybit-exchange.github.io/docs/v5/order/cancel-order
#? https://bybit-exchange.github.io/docs/v5/websocket/private/wallet 
#! https://www.youtube.com/watch?v=e7Np2ICYBzg
# 7:00