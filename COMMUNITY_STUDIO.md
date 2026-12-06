# Community Studio — RC10 local pilot

Create includes an in-game Suno prompt builder with twelve universal/regional choices, all 64 board locations, intensity, musical texture and personal inspiration. Four initial creative briefs are nonmonetary bounties. Contributors may propose new briefs or submit a recording proposal with credit, place, mood, significance, optional Suno link and rights declaration. All user submissions start pending; they are not public. The server runs on loopback only. No accounts, public hosting, monetary rewards, or external upload facility.

## Owner approval boundary

SQLite database beside the session save, named session.json.community.sqlite3 by default. Use the same SEMANTIC_SAVE_PATH or pass --db to the command when running a custom playtest. Owner terminal access is the moderation authority. No moderation HTTP endpoint. Do not expose this local server publicly. CLI:

    python3 -m community pending
    python3 -m community approve REQUEST_ID --note "Reviewed brief"
    python3 -m community approve TRACK_ID --file /path/to/reviewed.wav --confirm-listened --confirm-rights --note "Reviewed exact recording and distribution rights"
    python3 -m community reject ID --note "Reason"
    python3 -m community withdraw ID --note "Reason"

The owner must independently listen and verify the exact file and rights, including commercial/public distribution as appropriate. Flags are an explicit owner attestation, not automated proof. A submission link does not grant distribution rights. Track approval requires local file (supported extension, max 24 MiB), copies exact bytes into SQLite, hashes them, and admits them to the approved library. No remote URL extraction or automatic approval. Pending metadata is accessible only through the CLI. Withdrawal removes the recording from future catalog and media access, not already downloaded copies. Capacity 500 submissions and 300 MiB approved audio. The prototype trusts local file extension and does not establish codec validity; browser playback can fail. Production requires real authentication, role separation, private submission access, moderation audit history, file inspection/transcoding, resource/rate limits, license provenance and takedown workflow. No remote community launch authorized.

## Listening

Approved library supports browser-local favorites, shuffle or ordered playback and favorites-only, manual next/stop, native audio controls and independent playlist volume. The queue is a snapshot of approved metadata; each file is checked at retrieval. A playlist and position-responsive mixer are mutually exclusive; choosing either explicitly stops the other. No playback until explicit start. Playlist files are fetched from the local server only and decoded by the browser. Automatic adaptive use of approved recordings is a later milestone; current local adaptive assignment remains unchanged. Review doesn't trigger playback. Microphone listening mutes music. 

## Study and interface

Quick Sound, Story and Create entry points are above the board. The Story view reads the latest three actual displayed moves, capture/promotion/castling and current board outcome; manual voice reading, stop, no invented motives. Not a strategic evaluation. Next slices: compact persistent audio transport with granular cue toggles and integrated approved adaptive playlists; deterministic historical storytelling with optional event narration; sourced dated news/context ticker (not a speculative or alarmist feed), optional training cues clearly separated from unassisted play; opening curriculum with legal replay, recall, transpositions and progress; curated middlegame and endgame positions with authored goals, feedback, and routes to conversion rather than only attrition. Do not alter timed game or result rules without explicit admission. 

Moderation and admission capacity checks use immediate SQLite write transactions so concurrent owner commands cannot overwrite a prior decision or race submission quotas. Validation uses an isolated synthetic WAV to verify owner admission, byte retrieval, favorite-only playback, and withdrawal; no real track is approved by testing.
