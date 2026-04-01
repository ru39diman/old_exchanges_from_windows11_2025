import requests

import os
from dotenv import load_dotenv, find_dotenv
load_dotenv(find_dotenv())

def send_message(text):
    requests.get(
        'https://api.telegram.org/bot{}/sendMessage'.format(os.getenv('TELEGRAM_TOKEN')), params=dict(chat_id=os.getenv('CHAT_ID'), text=text)
    )

