import time, random, datetime
from ReQAPI import pb_encode, AES_CBC128

APP_ID = "FFD58FB4F76F648C2A5E21EBCFA3AAE81B4C9B7D97"

class GPackGEN:
    def __init__(self, logindata, jsdata):
        self.iv             = bytes(jsdata["iv"])
        self.key            = bytes(jsdata["key"])
        self.account_id     = logindata.get(str(1))
        self.account_region = jsdata["LockRegion"]
        self.account_name   = logindata.get(str(4), jsdata["UserNickName"])
        self.client_version = jsdata["ClientVersion"]

        sv_map = {s["2"].upper(): s["1"] for s in logindata["19"]}
        try:
            code = sv_map.get(self.account_region.upper(), 0)
            self.region_code = "%02X" % int(code)
        except:
            self.region_code = "00"

    def _build(self, fields):
        payload = AES_CBC128(pb_encode(dict(fields[1:])), self.key, self.iv).hex()
        length  = hex(len(payload) // 2)[2:]
        pad     = "0" * max(0, 8 - len(length))
        raw     = "%02x%s%s%s%s" % (fields[0][1], self.region_code, pad, length, payload)
        return bytes.fromhex(raw)

    def _dig_tstamp(self):
        s   = datetime.datetime.utcnow()
        nxt = s + datetime.timedelta(days=(7 - s.weekday()))
        nxt = nxt.replace(hour=6, minute=0, second=0, microsecond=0)
        return int(nxt.timestamp())

    def _voice_token(self):
        """Build voice token: APP_ID + region + '_' + account_uid."""
        return f"{APP_ID}{self.account_region}_{self.account_id}"

    def leave_squad(self, uid=1):
        fields = {}
        fields[0] = 5
        fields[1] = 7
        fields[2] = {1: int(uid)}
        return self._build(list(fields.items()))

    def open_micro(self):
        # Device info nested
        device = {}
        device[1]  = 55
        device[2]  = 11
        device[3]  = 1
        device[4]  = "samsung"
        device[5]  = "15"
        device[6]  = 562135116
        device[7]  = {12: 7005479156896394610}
        device[8]  = ""
        device[9]  = "f848a016-d179-4915-a7e4-bfce0725d3f8"
        device[10] = APP_ID
        device[11] = "voice"
        device[12] = "SM-A145F"
        device[13] = 1
        device[14] = "s5e3830"

        packet_data = {}
        packet_data[0] = 5
        packet_data[1] = 88
        packet_data[2] = device
        packet_data[3] = 4529
        packet_data[4] = self._voice_token()
        packet_data[5] = "all"
        return self._build(list(packet_data.items()))

    def open_micro2(self):
        """Alternate open_micro packet variant."""
        device = {}
        device[1]  = 55
        device[2]  = 11
        device[3]  = 1
        device[4]  = "samsung"
        device[5]  = "15"
        device[6]  = 562135116
        device[7]  = {12: 7005479156896394610}
        device[8]  = ""
        device[9]  = "f848a016-d179-4915-a7e4-bfce0725d3f8"
        device[10] = APP_ID
        device[11] = "voice"
        device[12] = "SM-A145F"
        device[13] = 1
        device[14] = "s5e3830"

        packet_data = {}
        packet_data[0] = 5
        packet_data[1] = 88
        packet_data[2] = device
        packet_data[3] = 4529
        packet_data[4] = self._voice_token()
        packet_data[5] = "all"
        return self._build(list(packet_data.items()))

    def join_squad(self, tc):
        reg = str(self.account_region or "BD").upper()
        fields = {}
        fields[0] = 5
        fields[1] = 4
        fields[2] = {
            4: bytes([1, 7, 9, 10, 11, 18, 15, 25, 32, 39, 41]),
            5: str(tc), 6: 6, 8: 1,
            9: {
                1: "08FBA33B0522052002041B0222220007000C00010004000547E265AE1080779546762514110104076fa2e8770e748c3f6a68ed75000000ff08080500cacfa16d",
                2: 235,
                3: {14: 80, 11: 86},
                4: "{Y\\R",
                6: 13,
                7: {2: 4},
                8: self.client_version or "1.135.3",
                9: 2,
                10: 1,
                11: "0362625351",
            },
            11: {1: "IDC1", 2: 107, 3: reg},
            13: "en",
            16: "374f5219",
            20: {1: 21},
            23: "a_6534489873065906362",
            24: "https://dl-sg-production.freefiremobile.com/",
            27: {1: 2, 2: 4},
        }
        return self._build(list(fields.items()))

    def accept_squad(self, owner_uid, group_id):
        """Build 05{region_code} packet to accept an incoming squad invite."""
        reg = str(self.account_region or "BD").upper()
        fields = {}
        fields[0] = 5
        fields[1] = 4
        fields[2] = {
            1: int(owner_uid),
            3: int(owner_uid),
            4: bytes.fromhex("0107090a0b120f19202729"),
            8: 1,
            9: {
                1: "08FBA33B0522052002041B0222220007000C00010004000547E265AE1080779546762514110104076fa2e8770e748c3f6a68ed75000000ff08080500cacfa16d",
                2: 235,
                3: {14: 80, 11: 86},
                4: "{Y\\R",
                6: 13,
                7: {2: 4},
                8: self.client_version or "1.135.3",
                9: 2,
                10: 1,
                11: "0362625351",
            },
            10: str(group_id),
            11: {1: "IDC1", 2: 107, 3: reg},
            13: "en",
            16: "374f5219",
            20: {1: 21},
            23: "a_6534489873065906362",
            24: "https://dl-sg-production.freefiremobile.com/",
            27: {1: 2, 2: 4},
        }
        return self._build(list(fields.items()))

    def send_chat(self, chat_id, chat_type, message):
        """Build 12{region_code} packet to reply in Free Fire whisper/team/clan chat."""
        reg = str(self.account_region or "BD").upper()
        now_ts = int(time.time())
        nick = str(self.account_name or "JXE")
        fields = {
            1: int(self.account_id),
            2: int(chat_id),
            3: int(chat_type),
            4: str(message),
            5: now_ts,
            9: {
                1: nick,
                2: 902037031,
                3: 901037021,
                4: 312,
                5: 827001005,
                8: nick,
                10: 1,
                11: 554,
                13: {1: 2},
                14: {1: int(self.account_id), 2: 8, 3: b"\x01\x06\x02"},
                18: {1: int(self.account_id), 3: 6, 4: ""},
            },
            10: "en",
            13: {
                1: "https://lh3.googleusercontent.com/a/ACg8ocKUtmlPUNJL7Tk9jW7Unh4Y1UGAPQcVWEV9mxVsPibjK-9ngw=s96-c",
                2: 1,
                3: 1,
            },
            14: {1: {1: 1, 2: 4, 3: 15, 4: 1, 5: now_ts, 6: reg}},
        }
        outer = pb_encode({1: 1, 2: pb_encode(fields)})
        payload = AES_CBC128(outer, self.key, self.iv).hex()
        length = f"{len(payload) // 2:08x}"
        return bytes.fromhex(f"12{self.region_code}{length}{payload}")

    def auth_team_chat(self, owner_uid, team_chat_id):
        """Build 12{region_code} packet to subscribe to team chat."""
        fields = {
            1: 3,
            2: {
                1: int(owner_uid),
                3: "en",
                4: str(team_chat_id),
            },
        }
        payload = AES_CBC128(pb_encode(fields), self.key, self.iv).hex()
        length = f"{len(payload) // 2:08x}"
        return bytes.fromhex(f"12{self.region_code}{length}{payload}")
