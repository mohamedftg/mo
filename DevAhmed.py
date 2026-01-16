import os, sqlite3, base64

class DeveloperManager:
    def __init__(self):
        self.dev_id = os.getenv("DEV_ID")
        self.db_path = "database/data.db"
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            c = conn.cursor()
            c.execute(base64.b64decode("Q1JFQVRFIFRBQkxFIElGIE5PVCBFWElTVFMgc2V0dGluZ3MgKGtleSBURVhUIFBSSU1BUlkgS0VZLCB2YWx1ZSBURVhUKQ==").decode())
            c.execute(base64.b64decode("Q1JFQVRFIFRBQkxFIElGIE5PVCBFWElTVFMgYXV0aG9yaXplZF91c2VycyAodXNlcl9pZCBURVhUIFBSSU1BUlkgS0VZKQ==").decode())
            c.execute(base64.b64decode("Q1JFQVRFIFRBQkxFIElGIE5PVCBFWElTVFMgbm90aWZpZWRfdXNlcnMgKHVzZXJfaWQgVEVYVCBQUklNQVJZIEtFWSk=").decode())
            c.execute(base64.b64decode("SU5TRVJUIE9SIElHTk9SRSBJTlRPIHNldHRpbmdzIFZBTFVFUyAoJ2JvdF9zdGF0dXMnLCAnb3Blbicp").decode())
            c.execute(base64.b64decode("SU5TRVJUIE9SIElHTk9SRSBJTlRPIHNldHRpbmdzIFZBTFVFUyAoJ2JvdF9tb2RlJywgJ2ZyZWUnKQ==").decode())
            conn.commit()

    def is_dev(self, u): return str(u) == str(self.dev_id)
    def get_setting(self, k):
        with sqlite3.connect(self.db_path) as conn:
            res = conn.execute(base64.b64decode("U0VMRUNUIHZhbHVlIEZST00gc2V0dGluZ3MgV0hFUkUga2V5ID0gPw==").decode(), (k,)).fetchone()
            return res[0] if res else None
    def set_setting(self, k, v):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(base64.b64decode("SU5TRVJUIE9SIFJFUExBQ0UgSU5UTyBzZXR0aW5ncyAoa2V5LCB2YWx1ZSkgVkFMVUVTICg/LCA/KQ==").decode(), (k, v))
            conn.commit()
    def authorize_user(self, u):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(base64.b64decode("SU5TRVJUIE9SIElHTk9SRSBJTlRPIGF1dG9yaXplZF91c2VycyBWQUxVRVMgKD8p").decode(), (str(u),))
            conn.commit()
    def is_authorized(self, u, un=None):
        if self.get_setting("bot_mode") == "free" or self.is_dev(u): return True
        with sqlite3.connect(self.db_path) as conn:
            q = base64.b64decode("U0VMRUNUIDEgRlJPTSBhdXRob3JpemVkX3VzZXJzIFdIRVJFIHVzZXJfaWQgPSA/").decode()
            if conn.execute(q, (str(u),)).fetchone(): return True
            if un and conn.execute(q, (str(un).replace("@", ""),)).fetchone(): return True
        return False
    def get_dev_keyboard(self):
        from telebot import types
        m = types.ReplyKeyboardMarkup(resize_keyboard=True)
        m.row("إيقاف البوت 🛑", "فتح البوت ✅")
        m.row("الوضع المجاني 🆓", "الوضع المدفوع 💰")
        m.row("الغاء صلاحيه ❌")
        return m
    def deauthorize_user(self, u):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(base64.b64decode("REVMRVRFIEZST00gYXV0aG9yaXplZF91c2VycyBXSEVSRSB1c2VyX2lkID0gPw==").decode(), (str(u),))
            conn.commit()
    def notify_dev_new_user(self, b, u):
        if not self.dev_id: return
        with sqlite3.connect(self.db_path) as conn:
            q = base64.b64decode("U0VMRUNUIDEgRlJPTSBub3RpZmllZF91c2VycyBXSEVSRSB1c2VyX2lkID0gPw==").decode()
            if conn.execute(q, (str(u.id),)).fetchone(): return
            conn.execute(base64.b64decode("SU5TRVJUIElOVE8gbm90aWZpZWRfdXNlcnMgVkFMVUVTICg/KQ==").decode(), (str(u.id),))
            conn.commit()
        un = f"@{u.username}" if u.username else "لا يوجد"
        pl = f"tg://user?id={u.id}"
        msg = f"↢ اهلا بيك يا مطوري 🩷.\n❈ | هنالك شخص دخل البوت \n❈ | الاسم : {u.first_name}\n❈ | المعرف : {un}\n❈ | رابط حسابه : [اضغط هنا]({pl})"
        try: b.send_message(self.dev_id, msg, parse_mode="markdown", disable_web_page_preview=True)
        except: pass
