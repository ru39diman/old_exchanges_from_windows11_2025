# import analyserTradingView

# from trade import Trade
from pybit import exceptions
import inspect
# from tradingview_ta import Interval
from webSocketStreamPrivate import WebSocketStream as ws_private
from webSocketStreamPublic import WebSocketStream as ws_public
# import pprint
import os
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())

API_KEY = os.getenv('API_KEY')
API_SECRET = os.getenv('API_SECRET')

# trade = Trade(API_KEY,API_SECRET)
# quoteCoin = 'USDT'
# baseCoin = 'JASMY'
quoteCoin = 'ETH'
baseCoin = 'USDT'

# INTERVAL = Interval.INTERVAL_1_DAY
try:
    wspub_linear= ws_public("linear")
    wspub_linear.start_ticker_stream(quoteCoin+baseCoin)

    wspriv=ws_private()
    wspriv.ws_stream(order=True,wallet=1,position=0,execution=True)    #,position=True,execution=True
except exceptions.InvalidRequestError as e:
    print('Bybit API Request Error', e.status_code, e.message, sep=' | ')
except exceptions.FailedRequestError as e:
    print('HTTP Request Failed', e.status_code, e.message, sep=' | ')
except Exception as e:
    print(e)
    
while True:
    pass
    