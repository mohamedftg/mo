from config import Config
from db import database
import random, threading, asyncio
from telethon import TelegramClient
from telethon.errors import FloodWaitError, UserNotParticipantError
from telethon.sessions import StringSession

DB = database()
api_id = Config.APP_ID
api_hash = Config.API_HASH

class app:
    @staticmethod
    def parse_group_id(url):
        """استخراج معرف المجموعة من الرابط"""
        try:
            if url.isdigit():
                return int(url)
            if 't.me/' in url:
                group_id = url.split('/')[-1]
                if group_id.lstrip('-').isdigit():
                    return int(group_id)
                return group_id
            return url
        except Exception as e:
            print(f"Error parsing group ID: {e}")
            return url

    async def join_group(self, client, group_url):
        """الانضمام للمجموعة سواء كانت عامة أو خاصة"""
        try:
            from telethon.tl.functions.messages import ImportChatInviteRequest
            from telethon.tl.functions.channels import JoinChannelRequest
            
            if 't.me/joinchat/' in group_url or 't.me/+' in group_url:
                hash = group_url.split('/')[-1].replace('+', '')
                try:
                    await client(ImportChatInviteRequest(hash))
                    print(f"✅ Joined private group using hash: {hash}")
                except Exception as e:
                    if "USER_ALREADY_PARTICIPANT" in str(e):
                        print("✅ Already a participant in private group")
                    else:
                        raise e
            else:
                group_entity = await client.get_entity(group_url)
                await client(JoinChannelRequest(group_entity))
                print(f"✅ Joined public group: {group_url}")
            return True
        except Exception as e:
            print(f"❌ Error joining group {group_url}: {str(e)}")
            return False

    async def ADDuser(self, usernames, inGRob, id, bot):
        """إضافة الأعضاء إلى المجموعة"""
        # جلب الحسابات الخاصة بالمستخدم فقط
        list_sessions = DB.accounts(user_id=id)
        if not list_sessions:
            print(f"❌ No sessions available for user {id}")
            bot.send_message(id, "⚠️ ليس لديك أي حسابات مسجلة للنقل بها. يرجى إضافة جلسة أولاً.")
            return
        
        random.shuffle(list_sessions)
        
        print(f"Starting to add {len(usernames)} users to group {inGRob}")
        added_count = 0
        
        for session_string in list_sessions:
            if not usernames:
                break
                
            _client = None
            try:
                _client = TelegramClient(StringSession(session_string), api_id, api_hash)
                await _client.connect()
                print(f"✅ Connected with session")
                
                # محاولة الانضمام للمجموعة أولاً
                await self.join_group(_client, inGRob)
                
                # الحصول على كيان المجموعة
                try:
                    parsed_inGRob = self.parse_group_id(inGRob)
                    group = await _client.get_entity(parsed_inGRob)
                    print(f"Found group: {group.title if hasattr(group, 'title') else inGRob}")
                except Exception as e:
                    print(f"❌ Cannot access group {inGRob}: {str(e)}")
                    await _client.disconnect()
                    continue
                
                # إضافة الأعضاء
                users_to_add = usernames[:40]  # إضافة 40 مستخدم في كل مرة
                
                for username in users_to_add:
                    try:
                        username = username.strip().lstrip('@')
                        print(f"Adding user: {username}")
                        
                        # إضافة المستخدم للمجموعة
                        try:
                            from telethon.tl.functions.channels import InviteToChannelRequest
                            user = await _client.get_entity(username)
                            # إضافة المستخدم للمجموعة باستخدام InviteToChannelRequest بدلاً من edit_permissions
                            try:
                                await _client(InviteToChannelRequest(inGRob, [user]))
                                print(f"✅ Added {username}")
                            except Exception as e:
                                if "FLOOD_WAIT" in str(e) or "Too many requests" in str(e):
                                    print(f"⏱️ Flood wait/Too many requests for this session - switching")
                                    break
                                raise e
                            added_count += 1
                            usernames.remove(username)
                        except UserNotParticipantError:
                            print(f"⚠️ User not found: {username}")
                            usernames.remove(username)
                        except Exception as e:
                            print(f"❌ Error adding {username}: {str(e)}")
                            usernames.remove(username)
                        
                        await asyncio.sleep(5)
                    except Exception as e:
                        print(f"❌ Inner error: {str(e)}")
                
                await _client.disconnect()
                
            except Exception as e:
                print(f"❌ Session error: {str(e)}")
                if _client:
                    try:
                        await _client.disconnect()
                    except:
                        pass
        
        print(f"✅ Completed! Added {added_count} users")

    async def GETuser(self, GrobUser, Ingrob, user_id):
        """جلب أسماء المستخدمين من المجموعة"""
        list_sessions = DB.accounts(user_id=user_id)
        
        if not list_sessions:
            print(f"❌ No sessions available for user {user_id}")
            return []
        
        random.shuffle(list_sessions)
        
        print(f"Fetching users from {GrobUser}")
        
        usernames = []
        
        for session_string in list_sessions:
            _client = None
            try:
                if not isinstance(session_string, str) or len(session_string) < 50:
                    print(f"⚠️ Skipping invalid session")
                    continue
                
                _client = TelegramClient(StringSession(session_string), api_id, api_hash)
                await _client.connect()
                print("✅ Connected successfully")
                
                # محاولة الانضمام للمجموعة التي سنجلب منها الأعضاء
                await self.join_group(_client, GrobUser)
                
                try:
                    # الحصول على كيان المجموعة
                    parsed_GrobUser = self.parse_group_id(GrobUser)
                    group_entity = await _client.get_entity(parsed_GrobUser)
                    print(f"✅ Found group: {group_entity.title if hasattr(group_entity, 'title') else GrobUser}")
                    
                    # جلب الأعضاء
                    print(f"Fetching participants...")
                    async for participant in _client.iter_participants(group_entity):
                        try:
                            if hasattr(participant, 'username') and participant.username:
                                usernames.append(participant.username)
                        except Exception as e:
                            print(f"⚠️ Error getting username: {str(e)}")
                    
                    print(f"✅ Found {len(usernames)} users with usernames")
                    
                    if usernames:
                        break
                        
                finally:
                    try:
                        await _client.disconnect()
                    except:
                        pass
            
            except Exception as e:
                print(f"❌ Error with this session: {str(e)}")
                if _client:
                    try:
                        await _client.disconnect()
                    except:
                        pass
                continue
        
        print(f"📊 Returning {len(usernames)} users")
        return usernames
