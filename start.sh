#!/bin/bash

# Remove webhook
python3 -c "import telebot; bot=telebot.TeleBot('8888883490:AAH5D99iqkJwUtuNSXBHr5WWRmFk-fwj2ow'); bot.remove_webhook()" 2>/dev/null

# Start bot
python3 bot.py
