from config import Config
import os, certifi
from telethon import TelegramClient
from telethon.sessions import StringSession
import telebot
import threading
from telebot import types
import asyncio
from backend import app
from db import database
from DevAhmed import DeveloperManager
import nest_asyncio

# السماح بحلقات asyncio متداخلة
nest_asyncio.apply()

DB = database()
App = app()
DevAhmed = DeveloperManager()
os.environ['SSL_CERT_FILE'] = certifi.where()
api_id = Config.APP_ID
api_hash = Config.API_HASH
TELEGRAM_TOKEN = Config.TG_BOT_TOKEN
bot = telebot.TeleBot(TELEGRAM_TOKEN, threaded=False, num_threads=55, skip_pending=True)

def run_async_in_thread(coro):
    """Helper function to run async code in a thread"""
    def wrapper():
        try:
            asyncio.run(coro)
        except Exception as e:
            print(f"Error: {e}")
    thread = threading.Thread(target=wrapper)
    thread.start()
    return thread

def send_error_msg(chat_id, error):
    """Helper to send error messages"""
    bot.send_message(chat_id, f"❌ خطأ: {str(error)}")

def check_subscription(user_id):
    """التحقق من اشتراك المستخدم في القنوات الإجبارية"""
    required_channels = ["@Tepthon", "@TepthonHelp"]
    for channel in required_channels:
        try:
            status = bot.get_chat_member(channel, user_id).status
            if status in ['left', 'kicked']:
                return False
        except Exception:
            # في حال لم يتمكن البوت من التحقق (غالباً بسبب عدم وجوده كأدمن)، نتجاوز التحقق
            pass
    return True

@bot.message_handler(commands=['start'])
def Admin(message):
    # إشعار المطور بدخول مستخدم جديد
    if not DevAhmed.is_dev(message.from_user.id):
        DevAhmed.notify_dev_new_user(bot, message.from_user)

    # التحقق من حالة البوت (مفتوح/مغلق)
    if DevAhmed.get_setting("bot_status") == "closed" and not DevAhmed.is_dev(message.from_user.id):
        bot.send_message(message.chat.id, "↢ البوت مغلق حالياً من قبل المطور 💢.")
        return

    # التحقق من الصلاحية (مجاني/مدفوع)
    if not DevAhmed.is_authorized(message.from_user.id, message.from_user.username):
        bot.send_message(message.chat.id, "⚠️ هذا البوت في الوضع المدفوع، يرجى التواصل مع المطور للتفعيل.")
        return

    if not check_subscription(message.from_user.id):
        msg = f"""أهلا عزيزي : {message.from_user.first_name} ↢

لاستخدام البوت يجب عليك الاشتراك أولا 🪪
❈ @Tepthon 
❈ @TepthonHelp"""
        # إضافة أزرار انلاين للقنوات
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("سورس تيبثون 🖤", url="https://t.me/Tepthon"))
        markup.add(types.InlineKeyboardButton("دعم تيبثون - الديني الإسلامي 🤍.", url="https://t.me/TepthonHelp"))
        
        bot.send_message(message.chat.id, msg, reply_markup=markup)
        return

    AddAccount = types.InlineKeyboardButton("اضافه جلسة 🦊", callback_data="AddAccount")
    DeleteAccount = types.InlineKeyboardButton("حذف جلسة ❌", callback_data="DeleteAccount")
    Accounts = types.InlineKeyboardButton("معلومات حساباتك 🪪", callback_data="Accounts")
    a1 = types.InlineKeyboardButton("نقل أعضاء 👥", callback_data="a1")
    inline = types.InlineKeyboardMarkup(keyboard=[[a1], [AddAccount, DeleteAccount], [Accounts]])
    
    welcome_msg = f"""❈╎مرحبا {message.from_user.first_name} 🙋‍♀️

❈╎اختار ما تريد من الازار اسفل 
❈╎يمكنك نقل اعضاء لجروبك 🪪
❈╎التـابـع لسـورس ✦ 𝗧𝗘𝗣𝗧𝗛𝗢𝗡 ✦

المطور : @Dev_Mido"""
    
    video_url = "https://h.uguu.se/KBifGOpz.mp4"
    try:
        bot.send_video(message.chat.id, video_url, caption=welcome_msg, reply_markup=inline)
    except Exception:
        bot.send_message(message.chat.id, welcome_msg, reply_markup=inline)

@bot.message_handler(commands=['TEP'])
def dev_panel(message):
    if DevAhmed.is_dev(message.from_user.id):
        bot.send_message(message.chat.id, "↢ أهلاً بك في لوحة تحكم المطور 🛠️", reply_markup=DevAhmed.get_dev_keyboard())
    else:
        bot.send_message(message.chat.id, "⚠️ هذا الأمر مخصص للمطور فقط.")

@bot.message_handler(func=lambda message: DevAhmed.is_dev(message.from_user.id) and message.text in ["إيقاف البوت 🛑", "فتح البوت ✅", "الوضع المجاني 🆓", "الوضع المدفوع 💰", "الغاء صلاحيه ❌"])
def dev_actions(message):
    if message.text == "إيقاف البوت 🛑":
        DevAhmed.set_setting("bot_status", "closed")
        bot.send_message(message.chat.id, "↢ تم إغلاق البوت نهائياً 💢.")
    elif message.text == "فتح البوت ✅":
        DevAhmed.set_setting("bot_status", "open")
        bot.send_message(message.chat.id, "↢ تم فتح البوت للعمل ✅.")
    elif message.text == "الوضع المجاني 🆓":
        DevAhmed.set_setting("bot_mode", "free")
        bot.send_message(message.chat.id, "↢ تم تفعيل الوضع المجاني \n-متاح للجميع ✅")
    elif message.text == "الوضع المدفوع 💰":
        DevAhmed.set_setting("bot_mode", "paid")
        bot.send_message(message.chat.id, "↢ تم تفعيل الوضع المجاني ✅\n- للمشتركين فقط")
    elif message.text == "الغاء صلاحيه ❌":
        bot.send_message(message.chat.id, "↢ يرجي إرسال /TepDelete + المعرف أو الايدي للحذف الشخص من الوضع المدفوع")

@bot.message_handler(func=lambda message: DevAhmed.is_dev(message.from_user.id) and message.text.startswith("/TepDelete "))
def deauthorize_user_command(message):
    try:
        user_to_del = message.text.split(" ")[1].replace("@", "")
        DevAhmed.deauthorize_user(user_to_del)
        bot.send_message(message.chat.id, "↢ حسنا لقد تم ازاله هذا الشخص من الوضع المدفوع")
    except Exception as e:
        bot.send_message(message.chat.id, "⚠️ الصيغة خاطئة، استخدم: /TepDelete + المعرف")

@bot.message_handler(func=lambda message: DevAhmed.is_dev(message.from_user.id) and message.text.startswith("/Tep "))
def authorize_user_command(message):
    try:
        user_to_auth = message.text.split(" ")[1].replace("@", "")
        # تخزين المعرف كما هو ليتم التحقق منه لاحقاً
        DevAhmed.authorize_user(user_to_auth)
        bot.send_message(message.chat.id, f"↢ تم إعطاء صلاحية الاستخدام لـ : {user_to_auth}")
    except Exception as e:
        bot.send_message(message.chat.id, "⚠️ الصيغة خاطئة، استخدم: /Tep + المعرف")

@bot.callback_query_handler(lambda call: True)
def call_handler(call):
    # التحقق من حالة البوت (مفتوح/مغلق)
    if DevAhmed.get_setting("bot_status") == "closed" and not DevAhmed.is_dev(call.from_user.id):
        bot.answer_callback_query(call.id, "⚠️ البوت مغلق حالياً.", show_alert=True)
        return

    # التحقق من الصلاحية (مجاني/مدفوع)
    if not DevAhmed.is_authorized(call.from_user.id, call.from_user.username):
        bot.answer_callback_query(call.id, "⚠️ البوت في الوضع المدفوع، تواصل مع المطور.", show_alert=True)
        return

    if not check_subscription(call.from_user.id):
        msg = f"""أهلا عزيزي : {call.from_user.first_name} ↢

لاستخدام البوت يجب عليك الاشتراك أولا 🪪
❈ @Tepthon 
❈ @TepthonHelp"""
        bot.answer_callback_query(call.id, "يجب الاشتراك في القنوات أولاً", show_alert=True)
        
        # إضافة أزرار انلاين للقنوات
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("سورس تيبثون 🖤", url="https://t.me/Tepthon"))
        markup.add(types.InlineKeyboardButton("دعم تيبثون - الديني الإسلامي 🤍.", url="https://t.me/TepthonHelp"))
        
        bot.send_message(call.message.chat.id, msg, reply_markup=markup)
        return

    if call.data == "Accounts":
        # جلب قائمة الحسابات من قاعدة البيانات الخاصة بالمستخدم فقط
        list_sessions = []
        import sqlite3
        try:
            with sqlite3.connect("database/data.db") as connection:
                cursor = connection.cursor()
                cursor.execute("SELECT * FROM accounts WHERE id = ?", (str(call.from_user.id),))
                entry = cursor.fetchall()
                for i in entry:
                    # i[1] هو رقم الهاتف المخزن في قاعدة البيانات
                    list_sessions.append(i[1])
        except Exception as e:
            print(f"Error fetching accounts for list: {e}")

        num = len(list_sessions)
        account_text = f"حساباتك المسجلة بلكامل حتى الآن ({num}):\n"
        for i, phone in enumerate(list_sessions, 1):
            account_text += f"{i}- {phone}\n"
            
        if not list_sessions:
            account_text = "ليس لديك حسابات مسجلة حالياً."

        if call.message.text:
            bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id,
                                 text=account_text, parse_mode="markdown")
        else:
            bot.send_message(chat_id=call.message.chat.id, text=account_text, parse_mode="markdown")
            
    elif call.data == "AddAccount":
        if call.message.text:
            bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id,
                                 text="""↢ قم بالتأكد من استخراج الجلسة 
من : @FJDBot
للعمل البوت بنجاح ✅.""", parse_mode="markdown")
        else:
            bot.send_message(chat_id=call.message.chat.id, text="""↢ قم بالتأكد من استخراج الجلسة 
من : @FJDBot
للعمل البوت بنجاح ✅.""", parse_mode="markdown")
            
        msg = bot.send_message(call.message.chat.id, """↢ أرسل جلسة التيلثون :

❈ الجلسه تبدأ هكذا  :
BAFpKZEARIAHpARuygF ...""")
        bot.register_next_step_handler(msg, AddSessionAccount)
        
    elif call.data == "DeleteAccount":
        import sqlite3
        list_sessions = []
        try:
            with sqlite3.connect("database/data.db") as connection:
                cursor = connection.cursor()
                cursor.execute("SELECT number, name FROM accounts WHERE id = ?", (str(call.from_user.id),))
                entry = cursor.fetchall()
                for i in entry:
                    list_sessions.append({"phone": i[0], "name": i[1] if i[1] else i[0]})
        except Exception as e:
            print(f"Error: {e}")

        if not list_sessions:
            bot.answer_callback_query(call.id, "ليس لديك حسابات لحذفها.", show_alert=True)
            return

        markup = types.InlineKeyboardMarkup()
        for acc in list_sessions:
            # عرض اسم الحساب في الزر
            markup.add(types.InlineKeyboardButton(f"حذف: {acc['name']}", callback_data=f"del_{acc['phone']}"))
        markup.add(types.InlineKeyboardButton("رجوع 🔙", callback_data="back_to_main"))
        
        # Check if the message has a video/photo (no text) to avoid edit_message_text error
        if call.message.text:
            bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id,
                                 text="إختر الحساب الذي تريد حذفه بالضغط عليه:", reply_markup=markup)
        else:
            bot.send_message(chat_id=call.message.chat.id, text="إختر الحساب الذي تريد حذفه بالضغط عليه:", reply_markup=markup)

    elif call.data.startswith("del_"):
        phone = call.data.replace("del_", "")
        DB.del_account(phone)
        bot.answer_callback_query(call.id, f"تم حذف الحساب {phone} بنجاح ✅", show_alert=True)
        # العودة للقائمة الرئيسية أو تحديث قائمة الحذف
        Admin(call.message)

    elif call.data == "back_to_main":
        Admin(call.message)

    elif call.data == "a1":
        if call.message.text:
            bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id,
                                 text="↢ قم بإرسال رابط الجروب المراد النقل منه 🙋‍♀️", parse_mode="markdown")
        else:
            bot.send_message(chat_id=call.message.chat.id, text="↢ قم بإرسال رابط الجروب المراد النقل منه 🙋‍♀️", parse_mode="markdown")
            
        msg = bot.send_message(call.message.chat.id, "قم الان بأرسال رابط الجروب 🦊:")
        bot.register_next_step_handler(msg, statement)

def statement(message):
    Fromgrob = message.text
    msg = bot.send_message(chat_id=message.chat.id, text="↢ قم بإرسال رابط الجروب المراد النقل له 👥.", parse_mode="markdown")
    bot.register_next_step_handler(msg, statement2, Fromgrob)

def statement2(message, Fromgrob):
    Ingrob = message.text
    bot.send_message(chat_id=message.chat.id, text="↢ جاري جلب الأعضاء 🩶...")
    
    async def get_and_add_users():
        try:
            users = await App.GETuser(Fromgrob, Ingrob, message.chat.id)
            numUser = len(users)
            
            # استخراج المعرف فقط من الرابط
            from_name = Fromgrob.split('/')[-1].replace('@', '').replace('+', 'Private')
            to_name = Ingrob.split('/')[-1].replace('@', '').replace('+', 'Private')
            
            bot.send_message(message.chat.id, f"""تم جلب الأعضاء بنجاح ✅

↢ معلومات العملية 📊 :
• الأعضاء : {numUser} 🙋‍♀️
• من : @{from_name}
• إلى : @{to_name}
• الحالة: يتم الفحص ثم النقل 🤍 ...""", parse_mode="markdown")
            
            await App.ADDuser(users, Ingrob, message.chat.id, bot)
        except Exception as e:
            send_error_msg(message.chat.id, e)
    
    run_async_in_thread(get_and_add_users())

def AddSessionAccount(message):
    """إضافة حساب باستخدام جلسة مباشرة"""
    session_string = message.text.strip()
    
    # التحقق من صحة الجلسة
    if len(session_string) < 50:
        bot.send_message(message.chat.id, "❌ الجلسة قصيرة جداً. تأكد من نسخها كاملة")
        return
    
    bot.send_message(message.chat.id, "❈ جاري التحقق من الجلسة 🐻‍❄️...")
    run_async_in_thread(VerifyAndAddSession(session_string, message.chat.id))

async def VerifyAndAddSession(session_string, chat_id):
    """التحقق من صحة الجلسة وإضافتها"""
    _client = None
    try:
        # إنشاء عميل مؤقت للتحقق من الجلسة
        _client = TelegramClient(StringSession(session_string), api_id, api_hash)
        await _client.connect()
        
        # الحصول على معلومات المستخدم
        me = await _client.get_me()
        phone = me.phone if hasattr(me, 'phone') else "غير معروف"
        name = f"{me.first_name} {me.last_name if me.last_name else ''}".strip()
        
        # حفظ الجلسة مع الاسم
        success = DB.AddAcount(session_string, phone, chat_id, name)
        
        if success:
            bot.send_message(chat_id, f"""✅ تم إضافة الحساب بنجاح!
            
❈ الرقم : {phone}
❈ الاسم : {name}
❈ المعرف : {me.id}""")
        else:
            bot.send_message(chat_id, "↢ لا يمكنني اضافه نفس الحساب مرتين 🕵️")
        
        await _client.disconnect()
        
    except Exception as e:
        print(f"Error: {e}")
        send_error_msg(chat_id, f"جلسة غير صحيحة أو منتهية الصلاحية")
        if _client:
            try:
                await _client.disconnect()
            except:
                pass

bot.infinity_polling(none_stop=True, timeout=15, long_polling_timeout=15)
