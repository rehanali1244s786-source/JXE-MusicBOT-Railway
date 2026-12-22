import requests, json, base64, time, struct, datetime, re, logging, uuid, os, random, threading
from urllib.parse import urlparse
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from protobuf_decoder.protobuf_decoder import Parser
from typing import Dict, Any, Optional, Tuple, Union, TypedDict, List
from dataclasses import dataclass
from enum import IntEnum
import hashlib

try:
 import httpx
except ImportError:
 httpx = None

log = logging.getLogger("ReQAPI")

OB_VERSION = "OB56"
CLIENT_VERSION = "1.135.3"
CLIENT_VERSION_CODE = "2019121489"
UNITY_VERSION = "2018.4.12f1"
UNITY_USER_AGENT = f"UnityPlayer/{UNITY_VERSION} (UnityWebRequest/1.0, libcurl/8.5.0-DEV)"
OB56_KEY = b"4>!?DMF*4U+:T$.4"
OB56_IV = b"tru1*eN!tIC.b}j~"
DEFAULT_LOGIN_URL = "https://loginbp.ppmainecoonghj.com/"
DEFAULT_CDN_URL = "https://dl-bs.ggpolarbear.com/live/ABHotUpdates/"
DEFAULT_AB_CDN_URL = "https://core-bs.ggpolarbear.com/live/ABHotUpdates/"
DEFAULT_VERCFG_SIGN = "1.d730388340c30660"

_OB56_102 = bytes.fromhex(
    "4a521717585a5f0848530e170e58110d173a5d0508545c730914076a1507525b436b5a0162"
)
_OB56_108 = bytes.fromhex(
    "474752450101010074020000a1c032da9739fca9d42675b36ae2d8bb1eb62363db9e9aacf5e31b69bba429f196af2a8d"
    "07fc613241718f7b614109fa3ad737f74ed07d8102719606abe4a08b9535b4edebc820f32a71b5ec6c13691b95ff26dc"
    "3fc04c7b56961743ba398580cc82fe653005f417a05814f4d9a724a4b0c88954c141c765de7ee4833cf72db56cb65b04"
    "1440fbc85cb901eb6a8c391989645e18233d40eb488411d71cda9af027b9746d05a8d4eafa737db9dd4a876eee8ccb5a"
    "7d76ae9ac3c786a2e601bc0ebd50696a34b3b0e0e6ba74b4608cd73b3a513acda9eddc05d23dad74b4840d99e1c7abb7"
    "d880c1519806124ba63aeda42a5658e45b7311d5a7d0e1d1e17c95bb83c9f23c6d5ffa32ef2aa1314084727fff95704f"
    "5194e2f79cd02c5dd5407a31fade65f53246d7f1f2672ebad8ecbd5cef2f55358f20307b80642f2b694bb34bb51a3eeb"
    "f615f9e0dc8157f15adea4fb1187daeaf11141c5f4299bdfebf5da802ffcaa2d2c1dcda0ecba2af2fb95a03a93a60189"
    "508f1d55a3e8759fc12f1589a40be776f941250127a3a4c50cfb3c5272201181c615a479ff73b269f4d0ad427ec9579fe"
    "c714ce46821db1285f3aa6c4ac08c18d209dd1db665c497f24926fb63ffc299236bc12b8b0a8eec7b02fa1bd2a0d163b"
    "52520706a96aeda5b715144ad6f43760ac1b8e64d5513c4eb0a7beb8f1fc45acc92a8f7cee77fee3e3411a94fb81921a"
    "b347a61284d2031899677a0efe11a4fa40a46e53ff3d9e1e333de215eeaab16d8f16885c45f1a11cf28d4fe3d08f58d3"
    "4a0a326bb9bc4374fc5ebf3f8df781630b04d106791397c26a37f891aeb1722b72c3c21789f0753d63d508b2705d62a4b"
    "5671aefae8e902c041dea04bdbf71523a85bbbb3798e162133017d4751665cd1f6f3959dd5d48d7873541b8c0ade5731"
    "e94b8177f6b089"
)
_OB56_LOGINDATA_108 = _OB56_108
_PUBLIC_IP_CACHE = None
_DEVICES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "devices.json")
_DEVICES_LOCK = threading.Lock()
_BD_AREAS = [("Dhaka", "A"), ("Chittagong", "B"), ("Rajshahi", "C"), ("Sylhet", "E"), ("Khulna", "D")]
_BD_IPS = ["103.145.210.140", "103.191.178.178", "103.191.179.228", "103.205.180.12", "103.108.144.50"]

def _get_public_ip():
 global _PUBLIC_IP_CACHE
 if _PUBLIC_IP_CACHE:
  return _PUBLIC_IP_CACHE
 try:
  r = requests.get("https://api.ipify.org", timeout=3)
  if r.status_code == 200 and r.text.strip():
   _PUBLIC_IP_CACHE = r.text.strip()
   return _PUBLIC_IP_CACHE
 except Exception:
  pass
 return random.choice(_BD_IPS)

def _get_persistent_device(uid_key: str) -> Dict[str, str]:
 """Return or persist a per-account Android device ID and IP matching DOCK_GLORY_V5."""
 key = str(uid_key)
 with _DEVICES_LOCK:
  devs = {}
  if os.path.exists(_DEVICES_FILE):
   try:
    with open(_DEVICES_FILE, "r", encoding="utf-8") as f:
     loaded = json.load(f)
     if isinstance(loaded, dict):
      devs = loaded
   except Exception:
    devs = {}
  if isinstance(devs.get(key), dict) and devs[key].get("unique_device_id"):
   return devs[key]
  entry = {
   "unique_device_id": f"Google|{uuid.uuid4()}",
   "client_ip": _get_public_ip(),
   "brand": "samsung",
   "model": "samsung SM-E135F",
  }
  devs[key] = entry
  try:
   tmp = _DEVICES_FILE + ".tmp"
   with open(tmp, "w", encoding="utf-8") as f:
    json.dump(devs, f, indent=2)
   os.replace(tmp, _DEVICES_FILE)
  except Exception:
   pass
  return entry

class ProtoBuf:
 def __init__(self, data):
  self.data = data

 def varint(self, buffer: bytes, pos: int = 0) -> Tuple[int, int]:
  result, shift = 0, 0
  while shift < 64 and pos < len(buffer):
   byte = buffer[pos]
   pos += 1
   result |= (byte & 0x7F) << shift
   if not (byte & 0x80):
    return result, pos
   shift += 7
  return result, pos

 def repeated(self, data: bytes) -> List[int]:
  pos, out = 0, []
  while pos < len(data):
   val, pos = self.varint(data, pos)
   out.append(val)
  return out

 def string(self, buffer: bytes, pos: int) -> Tuple[str, int]:
  length, pos = self.varint(buffer, pos)
  newpos = min(pos + length, len(buffer))
  value = buffer[pos:newpos]
  try: value = value.decode("utf-8")
  except: pass
  return value, newpos

 def fixed32(self, buffer: bytes, pos: int) -> Tuple[int, int]:
  return (struct.unpack("<I", buffer[pos:pos + 4])[0], pos + 4) if pos + 4 <= len(buffer) else (0, pos)

 def fixed64(self, buffer: bytes, pos: int) -> Tuple[int, int]:
  return (struct.unpack("<Q", buffer[pos:pos + 8])[0], pos + 8) if pos + 8 <= len(buffer) else (0, pos)

 def parse_field(self, buffer: bytes, pos: int) -> Tuple[int, Any, int]:
  if pos >= len(buffer): return 0, None, pos
  key, pos = self.varint(buffer, pos)
  field_number, wire_type = key >> 3, key & 0x7
  try:
   if wire_type == 0: value, pos = self.varint(buffer, pos)
   elif wire_type == 1: value, pos = self.fixed64(buffer, pos)
   elif wire_type == 2: value, pos = self.string(buffer, pos)
   elif wire_type == 5: value, pos = self.fixed32(buffer, pos)
   else: return field_number, None, pos
  except (struct.error, IndexError):
   return field_number, None, pos
  return field_number, value, pos

 def protobuf(self, buffer: Optional[bytes] = None, offset: int = 0) -> Dict[str, Any]:
  if buffer is None:
   buffer = self.data
  result = {}
  while offset < len(buffer):
   field_number, value, offset = self.parse_field(buffer, offset)
   if isinstance(value, bytes) and value:
    try:
     nested = self.protobuf(value)
     if nested: value = nested
    except: pass
   key = str(field_number)
   result.setdefault(key, []).append(value)
  return {k: v[0] if len(v) == 1 else v for k, v in result.items()}

 def fieldsRaw(self, buf: bytes, pos: int) -> Tuple[int, int, bytes, int, int]:
  start = pos
  key, pos = self.varint(buf, pos)
  num, wt = key >> 3, key & 0x7
  if wt == 0: _, end = self.varint(buf, pos)
  elif wt == 1: end = pos + 8
  elif wt == 2:
   length, lp = self.varint(buf, pos)
   end = lp + length
  elif wt == 5: end = pos + 4
  else: return num, wt, b'', pos, pos
  return num, wt, buf[start:end], pos, end

 def EXTRACT_FIELDS(self, fields: List[int], mode: str = "repeated") -> List:
  cur = self.data
  for depth, target in enumerate(fields):
   pos = 0; found = False
   if depth == len(fields) - 1:
    results = []
    while pos < len(cur):
     num, wt, raw, val_start, val_end = self.fieldsRaw(cur, pos)
     if num == target:
      if mode == "repeated":
       if wt == 0:
        val, _ = self.varint(cur, val_start)
        results.append(val)
       elif wt == 2:
        _, lp = self.varint(cur, val_start)
        packed = cur[lp:val_end]
        results += self.repeated(packed)
      elif mode == "bytes":
       if wt == 2:
        _, lp = self.varint(cur, val_start)
        results.append(cur[lp:val_end])
       else:
        results.append(cur[val_start:val_end])
     pos = val_end
    if len(results) == 0: return []
    if len(results) == 1: return results[0]
    return results
   else:
    while pos < len(cur):
     num, wt, raw, val_start, val_end = self.fieldsRaw(cur, pos)
     if num == target and wt == 2:
      _, lp = self.varint(cur, val_start)
      cur = cur[lp:val_end]
      found = True; break
     pos = val_end
    if not found: return []
  return []


def Encrypt(value):
 value = int(value)
 result = []
 while value > 0x7F:
  result.append((value & 0x7F) | 0x80)
  value >>= 7
 result.append(value)
 return bytes(result)

def Decrypt(value):
 result, shift = 0, 0
 for byte in bytes.fromhex(value):
  result |= (byte & 0x7F) << shift
  if not (byte & 0x80):
   break
  shift += 7
 return result

def parse_results(parsed_results):
 result_dict = {}
 for result in parsed_results:
  if result.field not in result_dict:
   result_dict[result.field] = []
  field_data = {}
  if result.wire_type in ["varint", "string", "bytes"]:
   field_data = result.data
  elif result.wire_type == "length_delimited":
   field_data = parse_results(result.data.results)
  result_dict[result.field].append(field_data)
 return {
  key: value[0] if len(value) == 1
  else value for key, value in result_dict.items()
  }

protobuf_dec = lambda data: json.dumps(parse_results(
 Parser().parse(data)
 ), ensure_ascii=False)

def AES_CBC128(data, key, iv):
 cipher = AES.new(key, AES.MODE_CBC, iv)
 return cipher.encrypt(pad(data, 0x10))

def create_varint_field(field_number, value):
 field_header = (field_number << 3) | 0
 return Encrypt(field_header) + Encrypt(value)

def create_length_delimited_field(field_number, value):
 field_header = (field_number << 3) | 2
 encoded_value = value.encode() if isinstance(value, str) else value
 return Encrypt(field_header) + Encrypt(len(encoded_value)) + encoded_value

def pb_encode(fields):
 packet = bytearray()
 for field in sorted((int(k) for k in fields.keys())):
  value = fields[field] if field in fields else fields.get(str(field))
  if value is None:
   continue
  if isinstance(value, list):
   for item in value:
    if isinstance(item, dict):
     packet.extend(create_length_delimited_field(field, pb_encode(item)))
  elif isinstance(value, dict):
   nested_packet = pb_encode(value)
   packet.extend(create_length_delimited_field(field, nested_packet))
  elif isinstance(value, int):
   packet.extend(create_varint_field(field, value))
  elif isinstance(value, str) or isinstance(value, bytes):
   packet.extend(create_length_delimited_field(field, value))
 return bytes(packet)




class gayerr(Exception): pass
@dataclass
class account_data:
 access_token = ""
 open_id = ""
 platform = 0x4
 login_platform = 0x4
 main_active_platform = 0x4
 chat_ip = chat_port = online_ip = online_port  = ""
 create_time = None
 expiry_time = None
 guild_id = None
 guild_code = None
 login_token  = None
 account_id = None
 base_url = None
 login_time = None
 key = None
 iv = None


class gringay:
 @staticmethod
 def tokendecode(token):
  try:
   parts = token.split(".")
   if len(parts) != 3: raise gayerr("Invalid token format")
   payload = parts[1]
   payload += "=" * (0x4 - len(payload) % 0x4)
   return json.loads(base64.urlsafe_b64decode(payload).decode('utf-8'))
  except (ValueError, json.JSONDecodeError) as e: pass
 
 @staticmethod
 def format_timestamp(timestamp):
  if timestamp is None: return ""
  return time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime(timestamp))

def storeApps(package):
 try:
  I = requests.get(f"https://play.google.com/store/apps/%s" % package, timeout=8)
  I = re.search(r'\[\[\["(\d+\.\d+\.\d+)"\]\]', I.text)
  if I: return I.group(1)
 except Exception as e:
  log.warning("storeApps timeout/error: %s", e)
 return None

def bdversion(ver: str = None):

 fallback = {
  "server_url": DEFAULT_LOGIN_URL,
  "remote_version": CLIENT_VERSION,
  "latest_release_version": OB_VERSION,
  "cdn_url": DEFAULT_CDN_URL,
  "abhotupdate_cdn_url": DEFAULT_AB_CDN_URL,
  "vercfg_sign": DEFAULT_VERCFG_SIGN,
 }
 try:
  log.info("[bdversion] Fetching OB56 login config (ggwhitehawk) ...")
  url = (
   "https://version.ggwhitehawk.com/live/ver.php"
   "?version=1.135.1&lang=en&device=android&channel=android"
   "&appstore=googleplay&region=BD&whitelist_version=1.3.0&whitelist_sp_version=1.0.0"
  )
  res = requests.get(url, timeout=10)
  if res.status_code == 200:
   data = res.json()
   # Keep client_version=1.135.3 & vercfg_sign=1.d730388340c30660 paired with _OB56_102/_OB56_108 (matches DOCK_GLORY_V5)
   data["remote_version"] = CLIENT_VERSION
   data["vercfg_sign"] = DEFAULT_VERCFG_SIGN
   data["cdn_url"] = DEFAULT_CDN_URL
   data["abhotupdate_cdn_url"] = DEFAULT_AB_CDN_URL
   log.info("[bdversion] OK — server_url=%s release=%s client=%s",
            data.get("server_url", "?"), data.get("latest_release_version", OB_VERSION), CLIENT_VERSION)
   return data
  log.error("[bdversion] HTTP %d — using OB56 fallback", res.status_code)
  return fallback
 except Exception as e:
  log.error("[bdversion] Error: %s — using OB56 fallback", e)
  return fallback

class APIClient:
 def __init__(self):
  self._data = account_data()
  detail_vers = bdversion() or {}
  self.is_emulator = False
  self.language = "en"
  self.base_url = detail_vers.get("server_url") or DEFAULT_LOGIN_URL
  self.client_version = CLIENT_VERSION
  self.release_version = detail_vers.get("latest_release_version") or OB_VERSION
  self.cdn_url = DEFAULT_CDN_URL
  self.abhotupdate_cdn_url = DEFAULT_AB_CDN_URL
  self.vercfg_sign = DEFAULT_VERCFG_SIGN
  self.key = OB56_KEY
  self.iv = OB56_IV
  self.session = requests.Session()
  self.session.headers.update({
  "User-Agent": UNITY_USER_AGENT,
  "X-GA": "v1 1",
  "Content-Type": "application/x-www-form-urlencoded",
  "Accept-Encoding": "deflate, gzip",
  "Accept": "*/*",
  "X-Unity-Version": UNITY_VERSION,
  "ReleaseVersion": self.release_version,
  })

 def auth_guest_token(self, uid, password):
  log.info("[1/4] Garena Guest Token: uid=%s ...", uid)
  payload = {
   "uid": str(uid), "password": str(password),
   "response_type": "token", "client_type": "2", "client_id": "100067", 
   "client_secret": bytes([50, 101, 101, 52, 52, 56, 49, 57, 101, 57, 98, 52, 53, 57, 56, 56, 52, 53, 49, 52, 49, 48, 54, 55, 98, 50, 56, 49, 54, 50, 49, 56, 55, 52, 100, 48, 100, 53, 100, 55, 97, 102, 57, 100, 56, 102, 55, 101, 48, 48, 99, 49, 101, 53, 52, 55, 49,53, 98, 55, 100, 49, 101, 51]).decode()
   }
  _ban_codes = {1013, 1014, 1015, 10013, 10014, 10015, 4026531857}
  _ban_words = ("ban", "suspend", "frozen", "freeze", "terminated", "blocked", "disabled", "restricted")
  data = None
  for grant_url in (
   "https://100067.connect.garena.com/oauth/guest/token/grant",
   "https://auth.garena.com/oauth/guest/token/grant",
  ):
   hdrs = {
    "Host": urlparse(grant_url).netloc,
    "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 12; SM-G998B Build/SP1A.210812.016)",
    "Content-Type": "application/x-www-form-urlencoded",
    "Accept-Encoding": "gzip, deflate",
    "Connection": "close",
   }
   try:
    if httpx is not None:
     with httpx.Client(timeout=10.0) as hx:
      resp = hx.post(grant_url, headers=hdrs, data=payload)
    else:
     resp = requests.post(grant_url, headers=hdrs, data=payload, timeout=10)
    if resp.status_code == 403:
     self._data.banned_reason = "Garena OAuth HTTP 403 (banned)"
     return "banned"
    data = resp.json()
    if "access_token" in data:
     break
    ec = data.get("error_code") or data.get("code") or data.get("errno")
    em = str(data.get("error_message") or data.get("msg") or "").lower()
    if (ec in _ban_codes) or any(w in em for w in _ban_words):
     self._data.banned_reason = f"Garena OAuth banned (code={ec})"
     return "banned"
   except Exception as e:
    log.warning("[1/4] %s error: %s", grant_url, e)
  try:
   if not data or "access_token" not in data:
    log.error("[1/4] Failed — no access_token returned.")
    return "account not found"
   self._data.access_token = data["access_token"]
   self._data.open_id = data["open_id"]
   self._data.platform = data.get("platform", 0x4)
   self._data.login_platform = data.get("login_platform", 0x4)
   self._data.main_active_platform = data.get("main_active_platform")
   self._data.create_time = data.get("create_time")
   self._data.expiry_time = data.get("expiry_time")
   self._data.auth_uid = str(uid)
   log.info("[1/4] OK — open_id=%s", self._data.open_id)
  except Exception as e:
   log.error("[1/4] Failed — %s: %s", type(e).__name__, e)
   return "account not found"

 def auth_token_inspect(self, access_token):
  log.info("[1/4] Garena Token Inspect")
  data = None
  for inspect_url in (
   "https://100067.connect.garena.com/oauth/token/inspect",
   "https://auth.garena.com/oauth/token/inspect",
  ):
   try:
    data = requests.get(
     inspect_url,
     params={"token": access_token},
     timeout=10,
    ).json()
    if "open_id" in data:
     break
   except Exception as e:
    log.warning("[1/4] %s error: %s", inspect_url, e)
  try:
   if not data or "open_id" not in data:
    log.error("[1/4] Failed — invalid token.")
    raise gayerr("Invalid access token")
   self._data.access_token = access_token
   self._data.open_id = data["open_id"]
   self._data.platform = data.get("platform", 0x4)
   self._data.login_platform = data.get("login_platform", 0x4)
   self._data.main_active_platform = data.get("main_active_platform")
   self._data.create_time = data.get("create_time")
   self._data.expiry_time = data.get("expiry_time")
   log.info("[1/4] OK — open_id=%s", self._data.open_id)
  except gayerr: raise
  except Exception as e:
   log.error("[1/4] Failed — %s: %s", type(e).__name__, e)

 def _unity_headers(self, host_hdr: str, auth_token: str = "") -> Dict[str, str]:
  hdrs = {
   "Host": host_hdr,
   "Accept": "*/*",
   "Accept-Encoding": "deflate, gzip",
   "Content-Type": "application/x-www-form-urlencoded",
   "ReleaseVersion": self.release_version,
   "User-Agent": UNITY_USER_AGENT,
   "X-GA": "v1 1",
   "X-GA-SV": str(int(time.time())),
   "X-Unity-Version": UNITY_VERSION,
  }
  if auth_token:
   hdrs["Authorization"] = f"Bearer {auth_token}"
  return hdrs

 def _build_common_login_fields(self):
  uid_key = getattr(self._data, "auth_uid", None) or self._data.open_id
  dev = _get_persistent_device(uid_key)
  dev_id = dev.get("unique_device_id") or f"Google|{uuid.uuid4()}"
  ip = dev.get("client_ip") or _get_public_ip()
  city_name, state_code = _BD_AREAS[abs(hash(dev_id)) % len(_BD_AREAS)]
  field_106 = f"{self.cdn_url}|{self.abhotupdate_cdn_url}|6a424c8e961f5b2ca2bb70259b5a2685"
  return {
   3: datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
   4: "free fire",
   5: 1,
   7: CLIENT_VERSION,
   8: "Android OS 14 / API-34 (UP1A.231005.007/E135FXXSEEZE2)",
   9: "Handheld",
   10: "airtel",
   11: "CarrierDataNetwork",
   12: 1672,
   13: 750,
   14: "338",
   15: "ARMv7 VFPv3 NEON | 2002 | 8",
   16: 3702,
   17: "Mali-G52",
   18: "OpenGL ES 3.2 v1.r38p1-01bet0-mbs2v41_0.6d20ec041e51b2f2d25dfc265586ebe8",
   19: dev_id,
   20: ip,
   21: "en",
   22: str(self._data.open_id),
   23: "4",
   24: "Handheld",
   25: "samsung SM-E135F",
   26: "BD",
   29: str(self._data.access_token),
   30: 1,
   41: "airtel",
   42: "Cellular",
   57: "7428b253defc164018c604a1ebbfebdf",
   60: 52037,
   61: 5355,
   62: 3723,
   63: 3,
   64: 5483,
   65: 52037,
   66: 5483,
   67: 52037,
   73: 1,
   74: "/data/app/com.dts.freefireth-luEmAzOfnaLrcevaINXDzw==/lib/arm64",
   76: 1,
   77: "2005116b63d621a3d42d55a46afff998|/data/app/com.dts.freefireth-luEmAzOfnaLrcevaINXDzw==/base.apk",
   78: 3,
   79: 2,
   81: "64",
   83: CLIENT_VERSION_CODE,
   85: 3,
   86: "OpenGLES2",
   87: 8191,
   88: 4,
   90: city_name,
   91: state_code,
   92: random.randint(8000, 18000),
   93: "android",
   94: "KqsHT3Yeqo3RLRl8efNiL3aL/1SHwlSrtK0DwNAqdkNBQz70TeVy+icaIwuR3UK4b65Uf3IG5xBFEv0uu+jQZI+rOYCmNCsXjJT4QcZaYgoaaUGG",
   95: 111107,
   96: '{"cur_rate":null,"support_etc2":false}',
   97: 1,
   98: 1,
   99: "4",
   100: "4",
   102: _OB56_102,
   104: 53792,
   105: 1,
   106: field_106,
   107: DEFAULT_VERCFG_SIGN,
   108: _OB56_108,
  }

 def MajorLogin(self):
  login_url = self.base_url.rstrip("/")
  log.info("[2/4] MajorLogin: open_id=%s -> %s/MajorLogin ...", self._data.open_id, login_url)
  try:
   fields = self._build_common_login_fields()
   payload = AES_CBC128(pb_encode(fields), self.key, self.iv)
   host_hdr = urlparse(login_url).netloc or "loginbp.ppmainecoonghj.com"
   hdrs = self._unity_headers(host_hdr)
   if httpx is not None:
    with httpx.Client(follow_redirects=True, timeout=10.0) as hx:
     response = hx.post(f"{login_url}/MajorLogin", headers=hdrs, content=payload)
   else:
    response = self.session.post(f"{login_url}/MajorLogin", headers=hdrs, data=payload, timeout=10)
   raw_bytes = response.content
   low_raw = raw_bytes.decode("latin1", errors="ignore").lower()
   for bw in ("protection bypass", "account banned", "suspended", "frozen", "modifiers", "abnormal data", "abnormal_game_client"):
    if bw in low_raw:
     self._data.banned_reason = bw
     log.error("[2/4] Failed — %s. HTTP %d", bw, response.status_code)
     return
   res, pb = {}, None
   best_score = -1
   for off in (0, 64, 48, 32, 80, 16, 128, 8, 96, 60, 56, 40, 24, 20, 12, 4):
    if off >= len(raw_bytes):
     continue
    try:
     cand_pb = ProtoBuf(raw_bytes[off:])
     cand_res = cand_pb.protobuf()
    except Exception:
     continue
    if not isinstance(cand_res, dict) or not cand_res:
     continue
    tok = cand_res.get("8")
    has_jwt = bool(cand_res.get("1") and isinstance(tok, str) and "." in tok)
    has_url = bool(cand_res.get("10"))
    score = len(cand_res) + (100 if has_jwt else 0) + (50 if has_url else 0)
    if score > best_score:
     best_score, pb, res = score, cand_pb, cand_res
    if has_jwt and has_url:
     break
   self._data.account_id = res.get("1")
   self._data.server = res.get("3") or res.get("2")
   self._data.login_token = res.get("8")
   srv_url = res.get("10") or ""
   if srv_url and not srv_url.startswith(("http://", "https://")):
    srv_url = "https://" + srv_url
   self._data.base_url = srv_url.rstrip("/")
   self._data.login_time = res.get("21")
   k_ext = pb.EXTRACT_FIELDS([22], mode="bytes") if pb else None
   iv_ext = pb.EXTRACT_FIELDS([23], mode="bytes") if pb else None
   self._data.key = k_ext if isinstance(k_ext, (bytes, bytearray)) and len(k_ext) == 16 else self.key
   self._data.iv = iv_ext if isinstance(iv_ext, (bytes, bytearray)) and len(iv_ext) == 16 else self.iv
   if not self._data.login_token:
    err_detail = ""
    if len(raw_bytes) > 64:
     try:
      err_pb = ProtoBuf(raw_bytes[64:]).protobuf()
      f13 = err_pb.get("13")
      if isinstance(f13, dict) and f13.get("4"):
       err_detail = f" ({f13.get('4')})"
       self._data.banned_reason = str(f13.get("4"))
     except Exception:
      pass
    log.error("[2/4] Failed — no login_token%s. HTTP %d", err_detail, response.status_code)
   else:
    log.info("[2/4] OK — account_id=%s server=%s", self._data.account_id, self._data.server)
  except Exception as e:
   log.error("[2/4] Failed — %s: %s", type(e).__name__, e)

 def GetLoginData(self):
  if not self._data.login_token or not self._data.base_url:
   log.error("[3/4] Skipped GetLoginData — MajorLogin did not return token/base_url")
   return
  log.info("[3/4] GetLoginData: %s/GetLoginData ...", self._data.base_url)
  try:
   fields = self._build_common_login_fields()
   fields[99] = "0"
   fields[103] = 1
   payload = AES_CBC128(pb_encode(fields), self.key, self.iv)
   host_hdr = urlparse(self._data.base_url).netloc or "clientbp.ppmainecoonghj.com"
   hdrs = self._unity_headers(host_hdr, self._data.login_token)
   if httpx is not None:
    with httpx.Client(follow_redirects=True, timeout=10.0) as hx:
     response = hx.post(f"{self._data.base_url}/GetLoginData", headers=hdrs, content=payload)
   else:
    response = self.session.post(f"{self._data.base_url}/GetLoginData", headers=hdrs, data=payload, timeout=10)
   raw_bytes = response.content
   data = {}
   for off in (0, 64, 48, 32, 80, 16, 128, 8, 96):
    if off >= len(raw_bytes):
     continue
    try:
     cand = json.loads(protobuf_dec(raw_bytes[off:].hex()))
     if isinstance(cand, dict) and len(cand) >= 3:
      data = cand
      break
    except Exception:
     continue
   self.logindata = data
   self._data.guild_id = data.get("20")
   self._data.guild_code = data.get("55")
   sv, chat = str(data.get("14") or ""), str(data.get("32") or "")
   if ":" in chat:
    self._data.chat_ip, self._data.chat_port = chat.rsplit(":", 1)
   if ":" in sv:
    self._data.online_ip, self._data.online_port = sv.rsplit(":", 1)
   log.info("[3/4] OK — chat=%s:%s | online=%s:%s | guild=%s",
    self._data.chat_ip, self._data.chat_port,
    self._data.online_ip, self._data.online_port,
    self._data.guild_id or "none")
  except Exception as e:
   log.error("[3/4] Failed — %s: %s", type(e).__name__, e)

 def TAO_PACKET_XT(self) -> bytes:
  log.info("[4/4] Build UserAuthPacket ...")
  try:
   if not self._data.login_token or not self._data.key or not self._data.iv:
    return b""
   esid = lambda rec: (
    lambda s: s.get(str(rec).upper(), 25))(
     {x["2"].upper(): x["1"] for x in self.logindata.get("19", [])}
    )
   reg_code = int(esid(self._data.server))
   self._data.esid = reg_code
   ct_bytes = AES_CBC128(self._data.login_token.encode(), self._data.key, self._data.iv)
   uid_hex = f"{int(self._data.account_id):016x}"
   ts_hex = f"{int(self._data.login_time):08x}"
   enc_len = f"{len(ct_bytes):08x}"
   result = bytes.fromhex(f"73{reg_code:02X}{uid_hex}{ts_hex}00000000{ts_hex}{enc_len}{ct_bytes.hex()}")
   log.info("[4/4] OK — AuthPacket %d bytes | Login complete", len(result))
   return result
  except Exception as e:
   log.error("[4/4] Failed — %s: %s", type(e).__name__, e)
   return b""

 def TAO_CHAT_PACKET_XT(self) -> bytes:
  try:
   if not self._data.login_token or not self._data.key or not self._data.iv:
    return b""
   reg_code = int(getattr(self._data, "esid", 25) or 25)
   ct_bytes = AES_CBC128(self._data.login_token.encode(), self._data.key, self._data.iv)
   uid_hex = f"{int(self._data.account_id):016x}"
   ts_hex = f"{int(self._data.login_time):08x}"
   enc_len = f"{len(ct_bytes):08x}"
   return bytes.fromhex(f"92{reg_code:02X}{uid_hex}{ts_hex}{enc_len}{ct_bytes.hex()}")
  except Exception as e:
   log.error("[4/4] ChatAuthPacket Failed — %s: %s", type(e).__name__, e)
   return b""

 def auth(self, access_token, is_emulator = False):
  try:
   self.is_emulator = is_emulator
   if ":" in access_token:
    uid, password = access_token.split(":", 1)
    res_auth = self.auth_guest_token(int(uid), password)
    if res_auth == "banned":
     return {"error": getattr(self._data, "banned_reason", "") or "banned"}
    if res_auth == "account not found":
     return "account not found"
   else:
    self.auth_token_inspect(access_token)
   self.MajorLogin()
   if not self._data.login_token:
    return {"error": getattr(self._data, "banned_reason", "") or "account not found"} if getattr(self._data, "banned_reason", None) else "account not found"
   self.GetLoginData()
   auth_pkt = self.TAO_PACKET_XT()
   if not auth_pkt:
    return "account not found"
   return self._build_api_response(auth_pkt)
  except Exception as e:
   log.error("[AUTH] Unexpected error — %s: %s", type(e).__name__, e)
 
 def _build_api_response(self, authpacket):
  if not self._data.login_token: return "account not found"
  data = gringay.tokendecode(self._data.login_token)
  if self._data.guild_id:
   guild = {}
   guild["id"] = self._data.guild_id
   guild["secret_code"] = self._data.guild_code
  else: guild = False

  saddress = {}
  saddress["chatip"] = self._data.chat_ip
  saddress["chatport"] = self._data.chat_port
  saddress["onlineip"] = self._data.online_ip
  saddress["onlineport"] = self._data.online_port  
  response = {}
  response["CreateTime"] = gringay.format_timestamp(self._data.create_time)
  response["ExpiryTime"] = gringay.format_timestamp(self._data.expiry_time)
  response["UserAuthPacket"] = list(authpacket)
  response["UserChatAuthPacket"] = list(self.TAO_CHAT_PACKET_XT())
  response["UserAuthToken"] = self._data.login_token
  response["UserNickName"] = data.get("nickname")
  response["UserAccountUID"] = data.get("account_id")
  response["LockRegion"] = data.get("lock_region")
  response["RegionCode"] = getattr(self._data, "esid", 25)
  response["ClientVersion"] = data.get("client_version")
  response["IsEmulator"] = data.get("is_emulator")
  response["GuildData"] = guild
  response["BaseUrl"] = self._data.base_url or ""
  response["key"] = list(self._data.key)
  response["iv"] = list(self._data.iv)
  response["logindata"] = self.logindata
  response["GameServerAddress"] = saddress
  return response

class FreeFireAPI: 
 def __init__(self):
  self.client = APIClient()
 def get(self, target: str, is_emulator: bool = False):
  return self.client.auth(target, is_emulator)