import os
import telebot
from bs4 import BeautifulSoup
import html

# ضع هنا التوكن الذي حصلت عليه من BotFather
BOT_TOKEN = "8717001081:AAGgB-i6M9YJPSNeajyRpgio7trs6wipLOU"

bot = telebot.TeleBot(BOT_TOKEN)

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "أهلاً بيك يا حجي! ارسلي ملف المحادثة بصيغة HTML وسأقوم بقراءته وترتيبه لك فوراً وبدون أخطاء.")

@bot.message_handler(content_types=['document'])
def handle_docs(message):
    file_name = message.document.file_name
    
    # التأكد من أن الملف المرسل هو ملف HTML
    if not file_name.endswith('.html'):
        bot.reply_to(message, "عذراً، يرجى إرسال ملف ينتهي بصيغة .html فقط.")
        return

    try:
        bot.reply_to(message, "جاري معالجة الملف وقراءة المحادثات... انتظر لحظة.")
        
        # تحميل الملف من سيرفرات تليجرام
        file_info = bot.get_file(message.document.file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        
        # قراءة محتوى الملف وتحليله باستخدام BeautifulSoup
        soup = BeautifulSoup(downloaded_file, 'html.parser')
        
        output_text = "<b>✨ تنسيق المحادثة:</b>\n\n"
        messages_count = 0
        
        current_sender = "غير معروف"
        
        # قراءة الرسائل بناءً على كلاسات إنستغرام
        for div in soup.find_all('div', class_='_a6-p'):
            meta_div = div.find_previous('div', class_='_a6-o')
            if meta_div:
                # تنظيف النص لمنع تداخل كود الـ HTML في تليجرام
                current_sender = html.escape(meta_div.get_text(strip=True))
            
            # استخراج نص الرسالة وتنظيفه
            message_text = html.escape(div.get_text(strip=True))
            
            if message_text:
                output_text += f"👤 <b>المرسل:</b> {current_sender}\n"
                output_text += f"💬 <b>الرسالة:</b> {message_text}\n"
                output_text += f"-------------------------\n"
                messages_count += 1
                
                # إرسال الرسالة إذا اقتربت من الحد الأقصى لتليجرام
                if len(output_text) > 3500:
                    bot.send_message(message.chat.id, output_text, parse_mode='HTML')
                    output_text = ""

        # خطة بديلة في حال كانت هيكلية الملف مختلفة
        if messages_count == 0:
            for p in soup.find_all('p'):
                p_text = html.escape(p.get_text(strip=True))
                if p_text:
                    output_text += f"✉️ {p_text}\n\n"
                    if len(output_text) > 3500:
                        bot.send_message(message.chat.id, output_text, parse_mode='HTML')
                        output_text = ""
            messages_count = 1 

        if output_text.strip() and output_text != "<b>✨ تنسيق المحادثة:</b>\n\n":
            bot.send_message(message.chat.id, output_text, parse_mode='HTML')
        elif messages_count == 0:
            bot.reply_to(message, "تمت قراءة الملف لكن لم يتم العثور على رسائل متوافقة. تأكد أنه ملف محادثة صحيح.")

    except Exception as e:
        bot.reply_to(message, f"حدث خطأ أثناء معالجة الملف: {str(e)}")

# تشغيل البوت بشكل مستمر
print("البوت المحدث يعمل الآن بنجاح وبأمان...")
bot.infinity_polling()
