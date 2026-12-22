"""Music-only lookup, plus bounded media subprocesses shared by the chat clients."""
import asyncio
from functools import partial
import json
import os
import tempfile
from pathlib import Path
import re
import sys
import unicodedata

import requests
from ytmusicapi import YTMusic

# A song may be called Jackpot. Filter gambling context, not that word.
NON_MUSIC = re.compile(
    r"\b(?:casino\w*|gambl\w*|slots?|slotmachine\w*|poker|roulette|betting|"
    r"payouts?|spins?|bonuses?|bonus|big wins?|jackpot wins?|cash out|lottery|"
    r"gameplay|walkthrough|podcast|reaction|tutorial|vlog|shorts|trailer)\b", re.I)
MUSIC = re.compile(
    r"\b(?:audio|music|lyrics?|lyrical|song|soundtrack|official video|topic|vevo)\b", re.I)
EXTRAS = {"official", "song", "audio", "music", "video", "lyrics", "lyrical"}
YT = (sys.executable, "-m", "yt_dlp", "--ignore-config", "--js-runtimes", "node",
      "--no-playlist", "--no-progress", "--socket-timeout", "10", "--retries", "2",
      "--extractor-retries", "1")


def words(text):
    return re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", text).casefold())


def playlist_index(arg, size):
    if arg.isascii() and arg.isdecimal() and len(arg) <= 9 and 1 <= int(arg) <= size:
        return int(arg) - 1
    return None


async def communicate(proc, timeout):
    try:
        return await asyncio.wait_for(proc.communicate(), timeout=timeout)
    except (asyncio.TimeoutError, asyncio.CancelledError):
        if proc.returncode is None:
            try:
                proc.kill()
            except ProcessLookupError:
                pass
        await proc.communicate()
        raise


class CookieConfigError(OSError):
    """The operator's optional cookie file cannot be used."""


def _cookie_file(source, folder):
    # yt-dlp updates its jar on exit. Never pass the operator's file directly.
    try:
        with open(source, "rb") as stream:
            raw = stream.read(1024 * 1024 + 1)
        if len(raw) > 1024 * 1024:
            raise ValueError
        lines = raw.decode("utf-8-sig").splitlines()
        if not lines or lines[0].strip() not in ("# HTTP Cookie File", "# Netscape HTTP Cookie File"):
            raise ValueError
        rows = []
        for line in lines[1:]:
            if not line.strip() or (line.startswith("#") and not line.startswith("#HttpOnly_")):
                continue
            fields = line.split("\t")
            domain = fields[0].removeprefix("#HttpOnly_").lower().lstrip(".")
            if len(fields) != 7 or not (domain == "youtube.com" or domain.endswith(".youtube.com")):
                raise ValueError
            rows.append(line)
        if not rows:
            raise ValueError
        with tempfile.NamedTemporaryFile(dir=folder, mode="w", encoding="utf-8",
                                         suffix=".cookies", delete=False) as jar:
            jar.write("# Netscape HTTP Cookie File\n" + "\n".join(rows) + "\n")
            return jar.name
    except (OSError, ValueError):
        raise CookieConfigError("Invalid YouTube cookie file") from None


def _error_category(stderr):
    # Avoid logging raw yt-dlp output, which can include URLs or cookie values.
    lines = stderr.decode(errors="replace").splitlines()
    error = next((line for line in reversed(lines) if "ERROR" in line), "").casefold()
    for pattern, label in (
        (r"429|too many requests", "rate limited"),
        (r"confirm you.re not a bot|confirm you.re not a robot", "verification required"),
        (r"cookie", "cookie file or session error"),
        (r"sign in|log in|login required", "sign-in requested"),
        (r"403|forbidden", "access denied"),
        (r"certificate|ssl error", "TLS error"),
        (r"timed out|timeout", "network timeout"),
        (r"format is not available", "audio format unavailable"),
        (r"unavailable|private video|removed", "video unavailable"),
    ):
        if re.search(pattern, error):
            return label
    return "request failed"


async def _run_yt(*args, timeout):
    proc = await asyncio.create_subprocess_exec(
        *YT, *args, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
    out, err = await communicate(proc, timeout)
    if proc.returncode:
        reason = _error_category(err)
        print(f"[YT] {reason}")
        if "--dump-json" not in args or not out.strip():
            raise OSError(reason)
    return out


def _songs(query):
    with requests.Session() as session:
        session.request = partial(session.request, timeout=(4, 7))
        return YTMusic(requests_session=session).search(query, filter="songs", limit=10)


def _seconds(raw):
    try:
        seconds = 0
        for part in str(raw).split(":"):
            seconds = seconds * 60 + int(float(part))
        return seconds
    except (ValueError, OverflowError):
        return 0


def rank_songs(query, rows, *, catalog):
    terms = set(words(query)) - EXTRAS or set(words(query))
    ranked = {}
    for item in rows:
        if not isinstance(item, dict):
            continue
        if catalog and (item.get("resultType") != "song" or item.get("isAvailable") is False):
            continue
        vid = item.get("videoId" if catalog else "id")
        if not isinstance(vid, str) or not re.fullmatch(r"[\w-]{11}", vid, re.ASCII):
            continue
        title = str(item.get("title") or "").strip()
        artist = ", ".join(a["name"] for a in item.get("artists") or []
                           if isinstance(a, dict) and a.get("name"))
        channel = artist or item.get("channel") or item.get("uploader") or ""
        metadata = f"{title} {channel}"
        seconds = _seconds(item.get("duration_seconds") or item.get("duration") or item.get("duration_string"))
        if not title or NON_MUSIC.search(metadata) or item.get("is_live") or item.get("live_status") in ("is_live", "is_upcoming"):
            continue
        if seconds and not 30 <= seconds <= 900:
            continue
        if not catalog and (not MUSIC.search(metadata) or not seconds):
            continue
        title_terms = set(words(title))
        if not terms.intersection(title_terms) or not terms.issubset(words(metadata)):
            continue
        score = 5 * (title_terms == terms) + 2 * terms.issubset(title_terms)
        score += int(bool(re.search(r"\b(?:official audio|topic)\b", metadata, re.I)))
        if ({"cover", "remix", "slowed", "reverb", "karaoke"} - terms) & title_terms:
            score -= 6
        name = f"{title} - {artist}" if artist else title
        track = {"id": vid, "title": name, "channel": channel,
                 "url": f"https://www.youtube.com/watch?v={vid}",
                 "duration": f"{seconds//60}:{seconds%60:02}" if seconds else "?"}
        ranked.setdefault(vid, (score, track))
    return [track for _, track in sorted(ranked.values(), key=lambda pair: -pair[0])]


async def search_youtube(query, limit=5):
    query = " ".join(query.split())[:160]
    if not words(query) or limit < 1:
        return []
    try:
        rows = await asyncio.wait_for(asyncio.to_thread(_songs, query), 12)
        tracks = rank_songs(query, rows, catalog=True)
        if tracks:
            return tracks[:limit]
    except Exception as exc:
        print(f"[Music search] Catalogue unavailable ({type(exc).__name__})")
    try:
        out = await _run_yt("--dump-json", "--flat-playlist",
                            f"ytsearch12:{query} official song audio", timeout=20)
        rows = []
        for line in out.splitlines():
            try:
                rows.append(json.loads(line))
            except (ValueError, UnicodeError):
                continue
        return rank_songs(query, rows, catalog=False)[:limit]
    except (OSError, asyncio.TimeoutError) as exc:
        print(f"[Music search] Search unavailable ({type(exc).__name__})")
        raise MusicSearchError from exc


class MusicSearchError(Exception):
    pass


async def download_track(url, folder):
    # Keep native audio. FFmpeg will encode it to voice Opus just once.
    target = Path(folder) / "track.media"
    if not re.fullmatch(r"https://www\.youtube\.com/watch\?v=[a-zA-Z0-9_-]{11}", url):
        raise ValueError("Unexpected music URL")
    source = os.getenv("YT_COOKIES_FILE", "").strip()
    with tempfile.TemporaryDirectory(prefix="jxe_yt_") as private:
        options = ("--cookies", _cookie_file(source, private)) if source else ()
        await _run_yt(*options, "-f", "bestaudio/best", "--max-filesize", "50M",
                      "--match-filters", "!is_live & duration <=? 900",
                      "-o", str(target), "--", url, timeout=75)
    if not target.is_file() or not target.stat().st_size:
        raise OSError("No audio file")
    return str(target)
