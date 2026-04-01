
'''
https://bybit-exchange.github.io/docs/v5/websocket/public/ticker

ask1Price:          цена по спросу
ask1Size:           объем спроса
bid1Price:          цена по предложению
bid1Size:           объем предложения
fundingRate:        ставка финансирования
highPrice24h:       самая высокая цена за последние 24 часа
indexPrice:         индексная цена
lastPrice:          последняя цена
lowPrice24h:        самая низкая цена за последние 24 часа
markPrice:          маркетинговая цена
nextFundingTime:    время следующего финансирования
openInterest:       открытый интерес
openInterestValue:  стоимость открытого интереса
prevPrice1h:        цена за предыдущий час
prevPrice24h:       цена за предыдущие 24 часа
price24hPcnt:       процент изменения цены за 24 часа
symbol:             символ валютной пары
tickDirection:      направление тика
turnover24h:        объем оборота за последние 24 часа
volume24h:          объем торгов за последние 24 часа
'''

# реализация ключей доступа из переменных окружения на python
# https://www.youtube.com/watch?v=Bi1Jp6yRCWw
# https://bybit-exchange.github.io/docs/v5/ws/connect


from pybit.unified_trading import WebSocket
from datetime import datetime
import pprint

# from collections import deque

TIMEFRAME = 30

class WebSocketStream:
    def __init__(self, channel_type):
        self.ws = WebSocket(
            testnet=False,
            channel_type=channel_type
        )

        self.ts=0       
        self.oiv=0          # open interest value
        self.lp=0           # Lastpreis
        self.initialized=False
        
    def handle_message(self, m):        
        ts=int(m['ts']/1000)
        lp=m['data']['lastPrice']       
        oiv=m['data']['openInterestValue']  

        def send_message():
            dt=datetime.now().strftime("%d.%m.%Y, %H:%M:%S")
            print('\n{:_>40}'.format(f'|> {dt}'))       # косметика
            m_lp = str('steigt' if lp>self.lp else 'sinkt\t' if lp<self.lp else 'bleibt')+':\t\t'
            m_oiv =str('steigt' if oiv>self.oiv else 'sinkt' if oiv<self.oiv else 'bleibt')+':\t'            
            print(f'Preis {m_lp} {self.lp} -> {lp}\nInvestition {m_oiv} {self.oiv} -> {oiv}')
            # ws.settime==True

        def init():
            self.ts=ts           
            self.oiv=oiv
            self.lp=lp
          

        if not self.initialized:
            string=f'Ticker stream linear at bybit with a time frame of {TIMEFRAME} seconds'
            print(string)
            print('{:_>50}'.format(''))
            init()
            self.initialized=True
            pprint.pprint(m)
        else:
            if ts-self.ts >= TIMEFRAME:            
                send_message()
                init()
    
    def start_ticker_stream(self, symbol):
        self.ws.ticker_stream(symbol=symbol, callback=self.handle_message)
    
    print('public stream has started')
   