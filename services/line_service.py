from config import LINE_CHANNEL_SECRET, LINE_CHANNEL_ACCESS_TOKEN
from linebot import LineBotApi, WebhookHandler
from linebot.exceptions import InvalidSignatureError
from linebot.models import (
    MessageEvent, TextMessage, TextSendMessage,
    FollowEvent, PostbackEvent, QuickReply,
    QuickReplyButton,TemplateSendMessage,ButtonsTemplate,
    MessageAction
)
from database import SessionLocal
from models import Customer


# 1. ประกาศตัวแปรหลัก
line_bot_api = LineBotApi(LINE_CHANNEL_ACCESS_TOKEN)
handler = WebhookHandler(LINE_CHANNEL_SECRET)

# 2. ฟังก์ชันรับข้อมูลจาก Router (line_webhook.py)
def handle_event(body: str, signature: str):
    """
    ฟังก์ชันนี้จะรับ String Body และ Signature จาก FastAPI 
    แล้วส่งให้ WebhookHandler ทำการตรวจสอบและกระจายงาน
    """
    try:
        # สั่งให้ handler ทำงาน ข้อมูลจะวิ่งไปที่ @handler.add ด้านล่างเองอัตโนมัติ
        handler.handle(body, signature)
    except InvalidSignatureError:
        print("❌ Signature verification failed. Check your Channel Secret!")
        raise
    except Exception as e:
        print(f"❌ Error in handle_event: {e}")
        raise


# 3. ส่วนของ Event Handlers (ใช้ @handler.add)
# ดักจับข้อความตัวอักษร
@handler.add(MessageEvent, message=TextMessage)
def handle_message(event):
    text = event.message.text
    user_id = event.source.user_id

    text = event.message.text
    # เก็บ reply_token ไว้ในตัวแปรเพื่อความชัวร์
    reply_token = event.reply_token
    
    print(f"📩 Message from {user_id}: {text}")

    if text == "แจ้งซ่อม":
        line_bot_api.reply_message(
            reply_token,
            TextSendMessage(text="🛠️ ระบบรับเรื่องเรียบร้อย! กรุณาแจ้งรายละเอียดหรือส่งรูปภาพจุดที่เสียหายครับ")
        )
    elif text == "สอบถามอาการเบื้องต้น":
        line_bot_api.reply_message(
            reply_token,
            TextSendMessage(
            text="🛠️ คุณต้องการสอบถามเรื่องอะไร?",
            quick_reply=QuickReply(
                items=[
                    QuickReplyButton(
                        action=MessageAction(label="💻 โน้ตบุ๊ค", text="ซ่อมโน้ตบุ๊ค")
                    ),
                    QuickReplyButton(
                        action=MessageAction(label="🖥️ คอมพิวเตอร์", text="ซ่อมคอมพิวเตอร์")
                    ),
                    QuickReplyButton(
                        action=MessageAction(label="🖨️ ปริ้นเตอร์", text="ซ่อมปริ้นเตอร์")
                    ),
                    QuickReplyButton(
                        action=MessageAction(label="📦 อื่นๆ", text="ซ่อมอื่นๆ")
                    )
                ]
                ))
            )
    
    elif text == "ซ่อมคอมพิวเตอร์":
        line_bot_api.reply_message(
            reply_token,
            TemplateSendMessage(
                alt_text="เลือกประเภทการซ่อม👇",
                template=ButtonsTemplate(
                    title="สอบถามปัญหาอุปกรณ์คอมพิวเตอร์",
                    text="เลือกปญหาทีพบได้เลยครับ",
                    actions=[
                        MessageAction(label="เปิดเครื่องไม่ติด", text="เปิดเครื่องไม่ติด"),
                        MessageAction(label="หน้าจอดำ", text="หน้าจอดำ"),
                        MessageAction(label="เครื่องช้ามาก", text="เครื่องช้ามาก"),
                        MessageAction(label="Wi-Fiต่อไม่ได้", text="Wi-Fiต่อไม่ได้")
                    ]
                )
            )
        )

    elif text == "ซ่อมโน้ตบุ๊ค":
        line_bot_api.reply_message(
            reply_token,
            TemplateSendMessage(
                alt_text="เลือกประเภทการซ่อม",
                template=ButtonsTemplate(
                    title="สอบถามปัญหาอุปกรณ์โน้ตบุ๊ค",
                    text="เลือกปญหาทีพบได้เลยครับ",
                    actions=[
                        MessageAction(label="เครื่องแฮงค์", text="เครื่องแฮงค์"),
                        MessageAction(label="พัดลมดังมาก", text="พัดลมดังมาก"),
                        MessageAction(label="จอฟ้าฟ้า", text="จอฟ้าฟ้า"),
                        MessageAction(label="คีย์บอร์ดพิมพ์ไม่ได้", text="คีย์บอร์ดพิมพ์ไม่ได้")
                    ]
                )
            )
        )

    elif text == "เครื่องแฮงค์":
          line_bot_api.reply_message(
            event.reply_token,
            [
                TextSendMessage(text="""ลองทำ ตามนี้ก่อนนะครับ/ค่ะ 👇
1) กด Ctrl + Alt + Delete แล้วเลือก TaskManager ปิดโปรแกรมที่ค้าง
2) รีสตาร์ทเครื่อง
3) ถ้าค้างบ่อย → อาจเป็น “ความร้อนสูง / RAM ไม่พอ / ดิสก์มีปัญหา””"""),
                TextSendMessage(text="""ถ้าลองแล้วไม่หาย กด “แจ้งซ่อม” ได้เลยครับเรามีบริการรับ-ส่งถึงบ้าน และแจ้งราคาให้ก่อนซ่อมทุกครั้ง """)])

    elif text == "พัดลมดังมาก":
          line_bot_api.reply_message(
            event.reply_token,
            [
                TextSendMessage(text="""ลองทำ ตามนี้ก่อนนะครับ/ค่ะ 👇
1) วางเครื่องบนพื้นเรียบ อย่าปิดรูระบายอากาศ
2) ปิดโปรแกรมหนักๆ เช่น เกม/ตัดต่อ
3) ลองเปิด Task Manager ดูว่ามีโปรแกรมกินเครื่องผิดปกติไหม
4) ถ้าไม่เคยล้างฝุ่นนาน → มีโอกาสฝุ่นสะสม”"""),
                TextSendMessage(text="""ถ้าลองแล้วไม่หาย กด “แจ้งซ่อม” ได้เลยครับเรามีบริการรับ-ส่งถึงบ้าน และแจ้งราคาให้ก่อนซ่อมทุกครั้ง """)])

    elif text == "จอฟ้าฟ้า":
          line_bot_api.reply_message(
            event.reply_token,
            [
                TextSendMessage(text="""ลองทำ ตามนี้ก่อนนะครับ/ค่ะ 👇
1) รีสตาร์ทเครื่อง 1 รอบ
2) ถอดอุปกรณ์เสริมออกก่อน (แฟลชไดร์ฟ/เมาส์แปลกๆ)
3) ถ้าเพิ่งลงโปรแกรมหรืออัปเดต → ลองถอนออก
4) อาจเกิดจาก “Windows/ไดรเวอร์/SSD เริ่มมีปัญหา”"""),
                TextSendMessage(text="""ถ้าลองแล้วไม่หาย กด “แจ้งซ่อม” ได้เลยครับเรามีบริการรับ-ส่งถึงบ้าน และแจ้งราคาให้ก่อนซ่อมทุกครั้ง """)])

    elif text == "คีย์บอร์ดพิมพ์ไม่ได้":
          line_bot_api.reply_message(
            event.reply_token,
            [
                TextSendMessage(text="""ลองทำ ตามนี้ก่อนนะครับ/ค่ะ 👇
1) รีสตาร์ทเครื่อง
2) ถ้าเป็นโน้ตบุ๊กลองใช้คีย์บอร์ด USB ชั่วคราว
3) ถ้าหกน้ำ → หยุดใช้ทันทีและปิดเครื่อง
”"""),
                TextSendMessage(text="""ถ้าลองแล้วไม่หาย กด “แจ้งซ่อม” ได้เลยครับเรามีบริการรับ-ส่งถึงบ้าน และแจ้งราคาให้ก่อนซ่อมทุกครั้ง """)])


    elif text == "เปิดเครื่องไม่ติด":
          line_bot_api.reply_message(
            event.reply_token,
            [
                TextSendMessage(text="""ลองทำ ตามนี้ก่อนนะครับ/ค่ะ 👇
1) เช็กสายชาร์จ/ปลั๊กไฟ (ลองเปลี่ยนปลั๊กหรือเต้ารับ)
2) ถอดสายชาร์จออก แล้วกดปุ่ม Power ค้าง 10 วิ จากนั้นเสียบชาร์จใหม่
3) ถ้าเป็นโน้ตบุ๊ก ให้ลองเสียบชาร์จค้างไว้ 15–30 นาที แล้วลองเปิดใหม่
4) ถ้ามีไฟที่เครื่องไม่ขึ้นเลย → มีโอกาสเป็นที่“แบต/ที่ชาร์จ/วงจรไฟ”"""),
                TextSendMessage(text="""ถ้าลองแล้วไม่หาย กด “แจ้งซ่อม” ได้เลยครับเรามีบริการรับ-ส่งถึงบ้าน และแจ้งราคาให้ก่อนซ่อมทุกครั้ง """)])

    elif text == "หน้าจอดำ":
          line_bot_api.reply_message(
            event.reply_token,
            [
                TextSendMessage(text="""ลองทำ ตามนี้ก่อนนะครับ/ค่ะ 👇
1) ลองเพิ่ม/ลดความสว่าง (ปุ่ม Fn + รูปดวงอาทิตย์)
2) ลองต่อจอนอก/ทีวีด้วย HDMI (ถ้าภาพขึ้นแปลว่าหน้าจออาจมีปัญหา)
3) กดปุ่ม Power ค้าง 10 วิ ปิดเครื่อง แล้วเปิดใหม่
4) ถ้ามีเสียงพัดลม แต่ภาพไม่ขึ้น → อาจเกี่ยวกับ “จอ / สายแพ / การ์ดจอ”"""),
                TextSendMessage(text="""ถ้าลองแล้วไม่หาย กด “แจ้งซ่อม” ได้เลยครับเรามีบริการรับ-ส่งถึงบ้าน และแจ้งราคาให้ก่อนซ่อมทุกครั้ง """)])

    elif text == "เครื่องช้ามาก":
          line_bot_api.reply_message(
            event.reply_token,
            [
                TextSendMessage(text="""ลองทำ ตามนี้ก่อนนะครับ/ค่ะ 👇
1) รีสตาร์ทเครื่อง 1 รอบ
2) ถ้าเปิดมานานให้ปิดปิ โปรแกรมที่ไม่ใช้
3) เช็กพื้นที่ไดรฟ์ C ควรเหลืออย่างน้อย 15–20GB
4) ลองลบไฟล์ถังขยะ / ถอนโปรแกรมที่ไม่ใช้
5) ถ้าใช้ HDD (จานหมุน) → แนะนำ อัปเกรด SSDจะเร็วขึ้นมาก”"""),
                TextSendMessage(text="""ถ้าลองแล้วไม่หาย กด “แจ้งซ่อม” ได้เลยครับเรามีบริการรับ-ส่งถึงบ้าน และแจ้งราคาให้ก่อนซ่อมทุกครั้ง """)])

    elif text == "Wi-Fiต่อไม่ได้":
          line_bot_api.reply_message(
            event.reply_token,
            [
                TextSendMessage(text="""ลองทำ ตามนี้ก่อนนะครับ/ค่ะ 👇
1) ปิด–เปิด Wi-Fi ใหม่
2) รีสตาร์ทเราเตอร์ (ปิด 10 วิ แล้วเปิดใหม่)
3) ลองเชื่อมกับ Wi-Fi อื่น (ดูว่าเป็นที่เครื่องหรือเน็ต)
4) ลืมเครือข่าย (Forget) แล้วใส่รหัสใหม่
5) ถ้ายังไม่ได้ อาจเป็น “ไดรเวอร์ Wi-Fi มีปัญหา””"""),
                TextSendMessage(text="""ถ้าลองแล้วไม่หาย กด “แจ้งซ่อม” ได้เลยครับเรามีบริการรับ-ส่งถึงบ้าน และแจ้งราคาให้ก่อนซ่อมทุกครั้ง """)])


    else:
        line_bot_api.reply_message(
            reply_token,
            TextSendMessage(text="🛠️ ยังไม่มีข้อมูล....")
        )
      
    # เพิ่มเงื่อนไขอื่นๆ ได้ตามต้องการ



# ดักจับการกดติดตาม (Follow)
@handler.add(FollowEvent)
def handle_follow(event):
    reply_token = event.reply_token
    user_id = event.source.user_id
    print(f"✨ New Follower: {user_id}")
    print(event)

    handle_follow_event(event)

    line_bot_api.reply_message(
        reply_token,
        TextSendMessage(text="👋 สวัสดีครับ! ยินดีต้อนรับสู่ LINE Repair System คุณสามารถเริ่มแจ้งซ่อมได้โดยพิมพ์คำว่า 'แจ้งซ่อม'")
    )



# ดักจับการกดปุ่มจาก Rich Menu หรือ Flex Message (Postback)
@handler.add(PostbackEvent)
def handle_postback(event):
    data = event.postback.data # ข้อมูลที่ซ่อนไว้ในปุ่ม
    print(f"🔘 Postback received: {data}")
    
    line_bot_api.reply_message(
        event.reply_token,
        TextSendMessage(text=f"ระบบได้รับคำสั่ง '{data}' แล้วครับ")
    )
    line_bot_api.reply_message(
        event.reply_token,
        TemplateSendMessage(
            alt_text="เลือกประเภทการซ่อม",
            template=ButtonsTemplate(
                title="แจ้งซ่อม",
                text="กรุณาเลือกอุปกรณ์ที่ต้องการซ่อม",
                actions=[
                    MessageAction(label="💻 โน้ตบุ๊ค", text="ซ่อมโน้ตบุ๊ค"),
                    MessageAction(label="🖥️ คอมพิวเตอร์", text="ซ่อมคอมพิวเตอร์"),
                    MessageAction(label="🖨️ ปริ้นเตอร์", text="ซ่อมปริ้นเตอร์"),
                ]
            )
        )
    )
    


# ฟังก์ชันจัดการ Event
def handle_follow_event(event):
    # 1. ดึง lineUserId จาก Event
    user_id = event.source.user_id
    
    # 2. ใช้ LineBotApi เพื่อดึง Profile (ชื่อ, รูป)
    try:
        profile = line_bot_api.get_profile(user_id)
        display_name = profile.display_name
    except Exception as e:
        print(f"Error fetching profile: {e}")
        display_name = "Unknown User"

    # 3. บันทึกลง Database
    db = SessionLocal()
    try:
        # เช็คก่อนว่าคนนี้เคยมีในระบบหรือยัง (ป้องกันซ้ำ)
        existing_user = db.query(Customer).filter(Customer.lineUserId == user_id).first()
        
        if not existing_user:
            new_user = Customer(
                lineUserId=user_id,
                displayName=display_name
            )
            db.add(new_user)
            db.commit()
            print(f"บันทึกผู้ใช้ใหม่: {display_name}")
        else:
            # ถ้ามีแล้ว แต่อาจจะเปลี่ยนชื่อแอคเคาท์ ก็อัปเดตชื่อให้เป็นปัจจุบัน
            existing_user.displayName = display_name
            db.commit()
            print(f"อัปเดตชื่อผู้ใช้เดิม: {display_name}")
            
    except Exception as e:
        db.rollback()
        print(f"DB Error: {e}")
    finally:
        db.close()


# แอดมินอัปเดตสถานะใน Backend แล้วต้องการให้ LINE เด้งเตือน
def push_update_notification(lineUserId,queueId, status):
    message = TextSendMessage(text=f"อัปเดตสถานะคิวงาน {queueId} ขณะนี”{status}”ครับรบกวนคุณลูกค้ายืนยันเพือให้ร้านดําเนินการต่อ")
    line_bot_api.push_message(lineUserId, message)



# แอดมินอัปเดตสถานะใน Backend แล้วต้องการให้ LINE เด้งเตือน
def push_message(line_user_id, message):
    message = TextSendMessage(text=message)
    line_bot_api.push_message(line_user_id, message)



# อัปเดตสถานะคิวงาน A330 
# ขณะนี”ทางร้านส่งใบเสนอราคาเรียบร้อย
# แล้ว”ครับ
# รบกวนคุณลูกค้ายืนยันเพือให้ร้านดําเนินการต่อ

def send_quotation_to_line(line_user_id, message):
    pass