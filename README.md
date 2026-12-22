# JXE Music Bot for Railway

One service runs the HTML dashboard and the Python music bot. The dashboard starts with no bot accounts. Use one always-on instance with a persistent volume. No Vercel project or external database is needed.

## Existing Railway deployment

Replace the project files with the extracted contents of this ZIP and redeploy the existing service. Include the updated requirements.txt, music_search.py, main.py and static folder. Keep the same volume, DATA_KEY and ADMIN_KEY. Do not regenerate keys for an existing deployment. The dashboard runs server.py and main.py.

## Awaaz check karne ka tareeqa

1. Bot ko team mein invite karein. Team voice ka speaker on rakhein aur check karein ke bot mute na ho.
2. Team chat mein `/test` bhejein. Bot ZIP ke s1.mp3 se 8 seconds ki audio bhejta hai. Is test ko YouTube ki zaroorat nahi.
3. Agar awaaz na aaye to `/test short` bhejein. Is se bot dobara connect ho kar room ID ka chhota format try karta hai. Agar sirf yeh kaam kare to Railway mein `VOICE_ROOM_MODE=short` set karke redeploy karein. `/test raw` poori ID ke saath dobara connect karta hai. Agar ID mein prefix nahi hai to dono ka result aik jaisa ho sakta hai.
4. `/status` dekhein. `UDP=yes` ka matlab voice server ne hello ka jawab diya. `Join=yes` ka matlab teen expected replies mile. `Sent` is connection par bheje gaye music frames ki tadaad hai. Agar yeh number barh raha hai aur awaaz phir bhi nahi aa rahi to team ka speaker, bot ka mute aur room mode check karein. `/leave` ke baad bot ko dobara invite kar sakte hain.
5. Agar test ki awaaz aa rahi hai lekin gaana nahi chalta, `/search Jackpot` bhejein aur sahi gaane ka number akela bhejein, jaise `2`. Agar phir bhi masla ho to sirf `/status` ka jawab aur error share karein. Passwords, keys aur login details share na karein.

## Awaaz aur download ka farq

Pehle cookies ke baghair test karein. Team voice on karke ek teammate ko 5 seconds bolne ko kahein. Bolne se pehle aur baad mein `/status` dekhein. `TeamRX` doosre players se aane wale audio packets ka count hai. Agar yeh zero rahe to pehle team voice channel, mic aur mute settings check karein. Agar count barhe, bot ne team se audio receive ki hai. Is se yeh confirm nahi hota ke doosron ko bot ki awaaz sunai de rahi hai. `/test` se woh alag check hota hai. Agar room ID sirf digits ki hai to raw aur short modes same hain.

## Optional YouTube cookies

Leave `YT_COOKIES_FILE` unset for normal use. Cookies affect downloads only. They cannot change the voice connection or the bundled test clip. The supplied Railway log shows a truncated warning and does not establish that YouTube requested a login.

If a download you are authorized to make requires your own signed-in session, the server supports an existing, private YouTube-only cookie file in Netscape format. Do not send the file in chat, put it in Git, paste its contents into an environment variable or include it in a ZIP. Anyone who can run music commands can cause downloads under this session. Only enable it in a trusted deployment. The [yt-dlp account guidance](https://github.com/yt-dlp/yt-dlp/wiki/Extractors#exporting-youtube-cookies) warns of account suspension risk.

1. Place the private file outside the repository, for example at `/data/youtube.cookies` on the mounted volume. Limit read access to the service account (Linux mode 600). Remember that volume backups may contain the file.
2. Set the Railway variable `YT_COOKIES_FILE` to the file path only and redeploy. The file must already exist. There is no cookie upload endpoint.
3. Search stays anonymous. For each selected YouTube track, the service gives yt-dlp a private temporary copy. The original file stays unchanged. Missing files, invalid headers and non-YouTube domains produce a configuration error. Logs report a category without printing raw yt-dlp errors or cookie values.
4. To disable this feature, unset the variable and redeploy. Remove the file when no longer needed. If the session was exposed, revoke it through the account's security settings.

## Chat commands

| Command | What happens |
| --- | --- |
| `/play Low Fade Karan Aujla` | Look for a song matching the title and artist. |
| `/search Jackpot` | See up to five matches. Reply with just the result number. |
| `/play 295` | Search for the title 295 unless the playlist already has an item 295. To force title search use `/search 295`. |
| `/play 1` | Replay playlist item 1 if it exists. |
| `/play` | Show the playlist, or play the bundled track if the list is empty and the bot is in a team. |
| `/stop` | Clear the music queue and cancel pending searches and downloads. |
| `/test`, `/status` | Send a short local clip or show connection and audio counters. |
| `/leave` | Stop playback and leave the team. |

The bot connects silently on invitation. It waits for the voice handshake and the first outgoing audio frame before announcing “Now playing”. A partial handshake gives a warning. Neither a handshake nor outgoing traffic proves that another player can hear the sound. Use the test clip with a listener in the team.

Music lookup uses the YouTube Music songs catalogue first. A backup YouTube search requires music indicators and matching query words. Both filter likely gambling content and skip live streams and tracks with known durations outside 30 seconds to 15 minutes. Filtering uses metadata and can miss a song or pick the wrong artist. Use the artist name or select a result explicitly. Downloads are limited to 50 MB. A search or download failure may reflect access restrictions on the hosting network. The app logs search, download, encoding and voice failures separately.

## New deployment

1. Extract the ZIP. Run `python generate_keys.py` locally with Python 3. This uses only the standard library. It prints two new random values. Keep both in a password manager. Never commit them or paste them into chat.
2. Put the extracted files in the root of a **private** GitHub repository. Include Dockerfile and the static folder. Do not upload the ZIP, accounts.txt, devices.json, keys or .env files.
3. In Railway create a project from this repository. Railway detects Dockerfile. Leave the start command unset. The container starts `python server.py`, binds to the provided PORT, and includes FFmpeg and Node.js.
4. In service Variables, use the raw editor to paste both lines from step 1, including the final equals sign in DATA_KEY. ADMIN_KEY unlocks the dashboard. DATA_KEY encrypts the saved accounts. Keep DATA_KEY unchanged across deploys. If you lose it you cannot recover saved credentials.
5. Attach a volume at `/data` to the service. Railway supplies RAILWAY_VOLUME_MOUNT_PATH automatically. The server refuses to run on Railway without a volume. Use one replica and keep serverless sleep off. Set the health check path to `/health`.
6. Apply changes and deploy. If the first build started before the variables or volume were set, redeploy after configuring them. Under Settings → Networking → Public Networking, choose Generate Domain. Open the HTTPS link.

## Connect a bot

Enter ADMIN_KEY to unlock the dashboard. Enter your own guest bot UID and its guest password, then choose **Add & connect**. This is the same UID and password format used in the original accounts.txt. Do not enter a social login password. Each new account starts connecting immediately. The list refreshes every 10 seconds. Click Lock dashboard on shared devices.

- Connecting means the initial login is underway. Online means the game connection is open. Busy means a bot is occupied.
- Retrying indicates a connection or authentication failure. Check credentials, networking and game client compatibility. Rejected means automatic retries stopped. Remove and re-add to replace incorrect credentials.
- Remove disconnects the bot and deletes its saved login. Device metadata may remain in devices.json. Volume backups may contain older data.
- Invite an online bot to your squad. Type `/play On Top Karan Aujla` to search for that song. Use `/search <title>` to choose a result, `/play 1` to replay a playlist item, or `/stop` to stop music. Playlists are temporary.
- The web health check confirms the service is running. It does not verify login, YouTube access or voice. Live playback requires working outbound network access including UDP, and compatible third-party services.

## Operation and testing

The browser keeps the admin key in page memory. API requests use a bearer header. The server never sends saved passwords back to the dashboard. The encrypted login file is accounts.enc. Device metadata is separate. Limit Railway project and log access. Rotate ADMIN_KEY independently if needed.

Use the supplied Dockerfile for Railway. The original main.py standalone launcher and JXE_XT.py are not dashboard entry points. The alternate launcher is included for offline regression tests and is excluded from the deployed image. The dashboard does not expose the standalone /join or /status endpoints.

The test suite uses Python 3.12, FFmpeg, libopus and the packages below. The voice test uses a local TCP/UDP peer and decodes received Opus frames. It does not require game credentials or access to YouTube.

```sh
python -m pip install -r requirements.txt
python -m unittest -v
```

Railway documentation — [Dockerfile](https://docs.railway.com/builds/dockerfiles), [volumes](https://docs.railway.com/volumes), [networking](https://docs.railway.com/networking/public-networking).
