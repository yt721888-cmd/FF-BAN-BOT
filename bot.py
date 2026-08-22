import os
import json
import time
import random
import requests
from datetime import datetime
from flask import Flask, request
from telebot import TeleBot, types
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton

# ============================================================
# ENVIRONMENT VARIABLES
# ============================================================
BOT_TOKEN = os.environ.get("BOT_TOKEN")
OWNER_ID = int(os.environ.get("OWNER_ID", "0"))
ADMIN_IDS = [OWNER_ID]
PORT = int(os.environ.get("PORT", 10000))

if not BOT_TOKEN:
    print("❌ ERROR: BOT_TOKEN not set!")
    exit(1)

if OWNER_ID == 0:
    print("❌ ERROR: OWNER_ID not set!")
    exit(1)

print("✅ Bot token loaded!")
print(f"👑 Owner ID: {OWNER_ID}")

bot = TeleBot(BOT_TOKEN)
app = Flask(__name__)

# ============================================================
# FILES & DATA
# ============================================================
USERS_FILE = "users.json"
SETTINGS_FILE = "settings.json"

def load_users():
    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE, "r") as f:
                return json.load(f)
        except:
            pass
    users = {
        str(OWNER_ID): {"id": OWNER_ID, "username": "NEPHRON_NXT", "name": "OWNER", "joined": datetime.now().isoformat()}
    }
    save_users(users)
    return users

def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=2)

def load_settings():
    default = {
        "price": 99,
        "upi": "nephron-here@ptyes",
        "developer": "@NEPHRON_NXT",
        "welcome_image": "https://iili.io/C8DNTyQ.jpg"
    }
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r") as f:
                data = json.load(f)
                for key, val in default.items():
                    if key not in data:
                        data[key] = val
                return data
        except:
            pass
    return default

def save_settings(settings):
    with open(SETTINGS_FILE, "w") as f:
        json.dump(settings, f, indent=2)

def register_user(user_id, username=None, first_name=None):
    users = load_users()
    if str(user_id) not in users:
        users[str(user_id)] = {
            "id": user_id,
            "username": username,
            "name": first_name or "Unknown",
            "joined": datetime.now().isoformat()
        }
        save_users(users)
        try:
            bot.send_message(OWNER_ID, f"✅ New user: @{username or 'N/A'} ({user_id})")
        except:
            pass
    return users[str(user_id)]

def is_admin(user_id):
    return user_id in ADMIN_IDS

# ============================================================
# MENUS
# ============================================================
def get_user_menu():
    markup = ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    markup.row(KeyboardButton("🔥 BAN ACCOUNT"))
    markup.row(KeyboardButton("🎁 FREE TRIAL"), KeyboardButton("💎 UNLIMITED"))
    markup.row(KeyboardButton("📊 NUM TO INFO"), KeyboardButton("🔑 HOW TO GET TOKEN"))
    markup.row(KeyboardButton("🆘 SUPPORT"), KeyboardButton("❓ HELP"))
    markup.row(KeyboardButton("ℹ️ ABOUT"))
    return markup

def get_admin_menu():
    markup = ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    markup.row(KeyboardButton("📊 STATS"), KeyboardButton("👥 USERS"))
    markup.row(KeyboardButton("💰 PRICE"), KeyboardButton("🏦 UPI"))
    markup.row(KeyboardButton("➕ ADD ADMIN"), KeyboardButton("📋 COMMANDS"))
    return markup

# ============================================================
# START COMMAND
# ============================================================
@bot.message_handler(commands=['start'])
def start_cmd(message):
    try:
        user_id = message.from_user.id
        username = message.from_user.username
        first_name = message.from_user.first_name
        
        settings = load_settings()
        price = settings.get("price", 99)
        developer = settings.get("developer", "@NEPHRON_NXT")
        
        register_user(user_id, username, first_name)
        
        welcome_text = f"""
🌟 WELCOME TO FF BAN BOT 🌟

👋 User: {first_name}
🆔 ID: {user_id}
👤 @{username or 'N/A'}

📱 -----------------------

🔥 Ban any Free Fire account
💎 Unlimited access - Rs.{price}
📊 NUM TO INFO - Get player details

👨‍💻 Developer: {developer}
"""
        
        if is_admin(user_id):
            markup = get_admin_menu()
        else:
            markup = get_user_menu()
        
        bot.send_message(message.chat.id, welcome_text, reply_markup=markup)
        print(f"✅ User {user_id} started the bot")
    except Exception as e:
        print(f"❌ Start error: {e}")

# ============================================================
# BAN ACCOUNT
# ============================================================
@bot.message_handler(func=lambda m: m.text and "BAN ACCOUNT" in m.text)
def ban_account_start(message):
    try:
        bot.send_message(message.chat.id, "🔑 Send token to ban:")
        bot.register_next_step_handler(message, get_ban_token)
    except Exception as e:
        print(f"❌ Ban error: {e}")

def get_ban_token(message):
    try:
        token = message.text.strip()
        
        if len(token) < 30:
            bot.send_message(message.chat.id, "❌ Invalid token!")
            return
        
        bot.send_message(message.chat.id, "⏳ Processing ban...")
        
        try:
            url = f"https://ffidbanapi.vercel.app/ban-account?access-token={token}&key=ANIXH"
            response = requests.get(url, timeout=30)
            data = response.json()
            
            account_id = data.get('id', 'N/A')
            account_name = data.get('name', 'N/A')
            account_uid = data.get('uid', 'N/A')
            status = data.get('status', 'UNKNOWN')
            
            result_text = f"""
🎯 BAN RESULT 🎯

🆔 ID: {account_id}
👤 Name: {account_name}
🎮 UID: {account_uid}
📊 Status: {status}

👨‍💻 @NEPHRON_NXT
"""
            bot.send_message(message.chat.id, result_text)
            
            # Notify owner about ban
            try:
                bot.send_message(OWNER_ID, f"✅ Ban done by @{message.from_user.username}\nUID: {account_uid}")
            except:
                pass
                
        except Exception as e:
            bot.send_message(message.chat.id, f"❌ Error: {str(e)}")
    except Exception as e:
        print(f"❌ Get token error: {e}")

# ============================================================
# NUM TO INFO
# ============================================================
@bot.message_handler(func=lambda m: m.text and "NUM TO INFO" in m.text)
def num_to_info_start(message):
    try:
        bot.send_message(message.chat.id, "🔑 Send player UID:")
        bot.register_next_step_handler(message, process_num_to_info)
    except Exception as e:
        print(f"❌ Num error: {e}")

def process_num_to_info(message):
    try:
        uid_input = message.text.strip()
        
        if not uid_input.isdigit() or len(uid_input) < 8:
            bot.send_message(message.chat.id, "❌ Invalid UID! Send 8-10 digits.")
            return
        
        bot.send_message(message.chat.id, f"⏳ Fetching info for {uid_input}...")
        
        try:
            url = f"https://api.dictech.dev/ff/player?id={uid_input}"
            response = requests.get(url, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                player = data.get("player", {})
                
                name = player.get("name", "N/A")
                uid_display = player.get("uid", uid_input)
                level = player.get("level", "N/A")
                region = player.get("region", "N/A")
                rank = player.get("rank", {}).get("rank_name", "N/A")
                
                text = f"""
📊 PLAYER INFO 📊

👤 Name: {name}
🎮 UID: {uid_display}
📈 Level: {level}
🌍 Region: {region}
🏆 Rank: {rank}

👨‍💻 @NEPHRON_NXT
"""
                bot.send_message(message.chat.id, text)
            else:
                bot.send_message(message.chat.id, f"❌ API Error: {response.status_code}")
        except Exception as e:
            bot.send_message(message.chat.id, f"❌ Error: {str(e)}")
    except Exception as e:
        print(f"❌ Process num error: {e}")

# ============================================================
# OTHER USER COMMANDS
# ============================================================
@bot.message_handler(func=lambda m: m.text and "FREE TRIAL" in m.text)
def free_trial_cmd(message):
    bot.send_message(message.chat.id, "✅ Free trial available!\nClick 'BAN ACCOUNT' to use it.")

@bot.message_handler(func=lambda m: m.text and "UNLIMITED" in m.text)
def unlimited_cmd(message):
    settings = load_settings()
    upi = settings.get("upi", "nephron-here@ptyes")
    price = settings.get("price", 99)
    bot.send_message(message.chat.id, f"💎 Pay Rs.{price} for unlimited access.\nUPI: {upi}")

@bot.message_handler(func=lambda m: m.text and "HOW TO GET TOKEN" in m.text)
def how_to_get_token(message):
    text = """
🔑 HOW TO GET TOKEN 🔑

1️⃣ Open Free Fire
2️⃣ Go to Settings
3️⃣ Click Account
4️⃣ Find Data Access
5️⃣ Copy Token

📱 -----------------------

⚠️ Don't share your token with anyone!
"""
    bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda m: m.text and "SUPPORT" in m.text)
def support_cmd(message):
    bot.send_message(message.chat.id, "🆘 Contact: @NEPHRON_NXT")

@bot.message_handler(func=lambda m: m.text and "HELP" in m.text)
def help_cmd(message):
    text = """
❓ HELP ❓

🔥 BAN ACCOUNT - Ban Free Fire account
🎁 FREE TRIAL - Try for free
💎 UNLIMITED - Get unlimited access
📊 NUM TO INFO - Get player details

📱 -----------------------

💡 Free trial: 1 use only
💎 Unlimited: Pay & get unlimited
📊 NUM TO INFO: 3 free uses

👨‍💻 @NEPHRON_NXT
"""
    bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda m: m.text and "ABOUT" in m.text)
def about_cmd(message):
    settings = load_settings()
    developer = settings.get("developer", "@NEPHRON_NXT")
    text = f"""
ℹ️ ABOUT ℹ️

Best Free Fire Ban Bot

🔥 Ban any Free Fire account
📊 NUM TO INFO - Player details
💎 Unlimited & Paid options
🆘 24/7 Support

👨‍💻 Developer: {developer}
🔥 Thank you for choosing us! ❤️
"""
    bot.send_message(message.chat.id, text)

# ============================================================
# ADMIN COMMANDS (Buttons)
# ============================================================
@bot.message_handler(func=lambda m: m.text and "STATS" in m.text and is_admin(m.from_user.id))
def stats_cmd(message):
    users = load_users()
    settings = load_settings()
    text = f"""
📊 STATS 📊

👥 Total Users: {len(users)}
💰 Price: Rs.{settings.get('price', 99)}
🏦 UPI: {settings.get('upi', 'nephron-here@ptyes')}
👨‍💻 Developer: {settings.get('developer', '@NEPHRON_NXT')}
"""
    bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda m: m.text and "USERS" in m.text and is_admin(m.from_user.id))
def users_cmd(message):
    users = load_users()
    text = "📊 ALL USERS 📊\n\n"
    count = 0
    for uid, data in users.items():
        count += 1
        text += f"{count}. {data.get('name')} (@{data.get('username', 'N/A')})\n"
    text += f"\nTotal: {len(users)} users"
    bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda m: m.text and "PRICE" in m.text and is_admin(m.from_user.id))
def price_btn(message):
    settings = load_settings()
    bot.send_message(message.chat.id, f"💰 Current price: Rs.{settings.get('price', 99)}\nUse /price <amount> to change")

@bot.message_handler(func=lambda m: m.text and "UPI" in m.text and is_admin(m.from_user.id))
def upi_btn(message):
    settings = load_settings()
    bot.send_message(message.chat.id, f"🏦 Current UPI: {settings.get('upi', 'nephron-here@ptyes')}\nUse /upi <upi_id> to change")

@bot.message_handler(func=lambda m: m.text and "ADD ADMIN" in m.text and is_admin(m.from_user.id))
def add_admin_btn(message):
    bot.send_message(message.chat.id, "💡 /addadmin <USER_ID>\n\nGet user ID from @userinfobot")

@bot.message_handler(func=lambda m: m.text and "COMMANDS" in m.text and is_admin(m.from_user.id))
def commands_btn(message):
    text = """
📋 ADMIN COMMANDS 📋

/start - Start bot
/price <AMT> - Change price
/upi <UPI> - Change UPI
/addadmin <ID> - Add admin
/approve <ID> - Approve user
/ban <ID> - Ban user
/unban <ID> - Unban user
/users - List all users
/broadcast <MSG> - Send to all

📱 -----------------------
👨‍💻 @NEPHRON_NXT
"""
    bot.send_message(message.chat.id, text)

# ============================================================
# ADMIN COMMANDS (Slash)
# ============================================================
@bot.message_handler(commands=['price'])
def price_cmd(message):
    if not is_admin(message.from_user.id):
        return
    parts = message.text.split()
    if len(parts) < 2:
        bot.send_message(message.chat.id, f"💰 Current price: Rs.{load_settings().get('price', 99)}")
        return
    try:
        price = int(parts[1])
        settings = load_settings()
        settings["price"] = price
        save_settings(settings)
        bot.send_message(message.chat.id, f"✅ Price set to Rs.{price}")
    except:
        bot.send_message(message.chat.id, "❌ Invalid amount!")

@bot.message_handler(commands=['upi'])
def upi_cmd(message):
    if not is_admin(message.from_user.id):
        return
    parts = message.text.split()
    if len(parts) < 2:
        bot.send_message(message.chat.id, f"🏦 Current UPI: {load_settings().get('upi', 'nephron-here@ptyes')}")
        return
    upi = parts[1]
    settings = load_settings()
    settings["upi"] = upi
    save_settings(settings)
    bot.send_message(message.chat.id, f"✅ UPI set to {upi}")

@bot.message_handler(commands=['addadmin'])
def add_admin_cmd(message):
    if not is_admin(message.from_user.id):
        return
    parts = message.text.split()
    if len(parts) < 2:
        bot.send_message(message.chat.id, "❌ /addadmin <USER_ID>\nGet user ID from @userinfobot")
        return
    try:
        user_id = int(parts[1])
        if user_id not in ADMIN_IDS:
            ADMIN_IDS.append(user_id)
            bot.send_message(message.chat.id, f"✅ Admin added! ({user_id})")
        else:
            bot.send_message(message.chat.id, "⚠️ Already admin!")
    except:
        bot.send_message(message.chat.id, "❌ Invalid ID!")

@bot.message_handler(commands=['approve'])
def approve_user(message):
    if not is_admin(message.from_user.id):
        return
    parts = message.text.split()
    if len(parts) < 2:
        bot.send_message(message.chat.id, "❌ /approve <USER_ID>")
        return
    try:
        user_id = int(parts[1])
        users = load_users()
        if str(user_id) in users:
            users[str(user_id)]["approved"] = True
            save_users(users)
            bot.send_message(message.chat.id, f"✅ User {user_id} approved!")
            try:
                bot.send_message(user_id, "🎉 You have been approved for unlimited access!")
            except:
                pass
        else:
            bot.send_message(message.chat.id, "❌ User not found!")
    except:
        bot.send_message(message.chat.id, "❌ Invalid ID!")

@bot.message_handler(commands=['ban'])
def ban_user_cmd(message):
    if not is_admin(message.from_user.id):
        return
    parts = message.text.split()
    if len(parts) < 2:
        bot.send_message(message.chat.id, "❌ /ban <USER_ID>")
        return
    try:
        user_id = int(parts[1])
        users = load_users()
        if str(user_id) in users:
            users[str(user_id)]["banned"] = True
            save_users(users)
            bot.send_message(message.chat.id, f"🚫 User {user_id} banned!")
            try:
                bot.send_message(user_id, "🚫 You have been banned from using this bot!")
            except:
                pass
        else:
            bot.send_message(message.chat.id, "❌ User not found!")
    except:
        bot.send_message(message.chat.id, "❌ Invalid ID!")

@bot.message_handler(commands=['unban'])
def unban_user_cmd(message):
    if not is_admin(message.from_user.id):
        return
    parts = message.text.split()
    if len(parts) < 2:
        bot.send_message(message.chat.id, "❌ /unban <USER_ID>")
        return
    try:
        user_id = int(parts[1])
        users = load_users()
        if str(user_id) in users:
            users[str(user_id)]["banned"] = False
            save_users(users)
            bot.send_message(message.chat.id, f"✅ User {user_id} unbanned!")
            try:
                bot.send_message(user_id, "✅ You have been unbanned!")
            except:
                pass
        else:
            bot.send_message(message.chat.id, "❌ User not found!")
    except:
        bot.send_message(message.chat.id, "❌ Invalid ID!")

@bot.message_handler(commands=['users'])
def users_list_cmd(message):
    if not is_admin(message.from_user.id):
        return
    users = load_users()
    text = "📊 ALL USERS 📊\n\n"
    count = 0
    for uid, data in users.items():
        count += 1
        status = "✅"
        if data.get("banned", False):
            status = "🚫"
        if data.get("approved", False):
            status = "💎"
        text += f"{count}. {data.get('name')} (@{data.get('username', 'N/A')}) {status}\n"
    text += f"\nTotal: {len(users)} users"
    bot.send_message(message.chat.id, text)

@bot.message_handler(commands=['broadcast'])
def broadcast_cmd(message):
    if not is_admin(message.from_user.id):
        return
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        bot.send_message(message.chat.id, "❌ /broadcast <MESSAGE>")
        return
    msg = parts[1]
    users = load_users()
    sent = 0
    failed = 0
    
    bot.send_message(message.chat.id, f"📢 Broadcasting to {len(users)} users...")
    
    for user_id in users.keys():
        try:
            bot.send_message(int(user_id), f"📢 {msg}")
            sent += 1
            time.sleep(0.05)
        except:
            failed += 1
    
    bot.send_message(message.chat.id, f"✅ Broadcast complete!\n📊 Sent: {sent}\n❌ Failed: {failed}")

# ============================================================
# ERROR HANDLING
# ============================================================
@bot.message_handler(func=lambda m: True)
def echo_all(message):
    bot.reply_to(message, "❌ Unknown command!\nType /start to see available commands.")

# ============================================================
# FLASK APP FOR HEALTH CHECKS
# ============================================================
@app.route('/', methods=['GET'])
def index():
    return "✅ FF BAN BOT is running!"

@app.route('/health', methods=['GET'])
def health():
    return {"status": "ok", "users": len(load_users()), "uptime": time.time()}

# ============================================================
# MAIN - PURE POLLING
# ============================================================
if __name__ == "__main__":
    print("=" * 50)
    print("✅ FF BAN BOT Starting...")
    print(f"👑 Owner ID: {OWNER_ID}")
    print(f"🏦 UPI: nephron-here@ptyes")
    print("🔄 Using long polling...")
    print("=" * 50)
    
    # Remove webhook
    try:
        bot.remove_webhook()
        print("✅ Webhook removed")
    except Exception as e:
        print(f"⚠️ Could not remove webhook: {e}")
    
    # Start Flask in background
    import threading
    def run_flask():
        app.run(host='0.0.0.0', port=PORT, debug=False)
    
    flask_thread = threading.Thread(target=run_flask)
    flask_thread.daemon = True
    flask_thread.start()
    print(f"✅ Flask server running on port {PORT}")
    
    # Start polling
    print("🔄 Bot polling started...")
    print("=" * 50)
    
    try:
        bot.infinity_polling(timeout=60, long_polling_timeout=30)
    except Exception as e:
        print(f"❌ Polling error: {e}")
        
