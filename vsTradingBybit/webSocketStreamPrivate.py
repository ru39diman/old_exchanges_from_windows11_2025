
#* реализация ключей доступа из переменных окружения на python
#* https://www.youtube.com/watch?v=Bi1Jp6yRCWw

#* https://bybit-exchange.github.io/docs/v5/ws/connect


# from keys import API_KEY, API_SECRET
from pybit.unified_trading import WebSocket
from time import sleep
import pprint

import os
from dotenv import load_dotenv, find_dotenv

# from time import sleep

load_dotenv(find_dotenv())

API_KEY=os.getenv('API_KEY_DERIVAT')
API_SECRET=os.getenv('API_SECRET_DERIVAT')

class WebSocketStream:
    def __init__(self):
        self.ws_privat = WebSocket(
            api_key = API_KEY,
            api_secret = API_SECRET,
            testnet= False,
            channel_type="private",
            callback_function=self.handle_message
        )      
        self.message:str = ''  

    def handle_message(self, m) -> str:
        self.message = m
        self.print_message()
        return m
    
    def ws_stream(self, wallet:bool=False, order:bool=False, position:bool=False, execution:bool=False) -> None:
        if wallet: 
            self.ws_privat.wallet_stream(callback=self.handle_message)            
        if order: 
            self.ws_privat.order_stream(callback=self.handle_message)
        if position: 
            self.ws_privat.position_stream(callback=self.handle_message)
        if execution: 
            self.ws_privat.execution_stream(callback=self.handle_message)
  
    def print_message(self):
        pprint.pprint(self.message)
    
    print('private stream has started')
 
ws = WebSocketStream()
ws.ws_stream(wallet=1,order=1,position=1,execution=1)
# ws.ws_order_stream()

while True:
    sleep(1)