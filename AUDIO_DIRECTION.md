# Semantic Chess — sound direction, RC6

## Experience thesis

A beautiful tabletop artifact, with quiet tactile feedback rather than arcade noise. Music supports deliberation, while short cues make committed interactions tangible. Capture can feel decisive from one side and like loss from the other. Neither the effects nor the soundtrack equate game characters with real casualties. Real conflict briefings remain respectful and unscored by sound.

## Implemented audition layer

Six original procedural cues: selection (small tap), move (short resonant landing), capture (weightier impact), loss (lower softer resonance), castling (two taps), promotion (short rising resonance after landing). Initial synthesized timbres are prototypes, not recordings of real materials. The shared tabletop perspective hears neutral capture; White/Black hears loss for captures against that side. Effects start muted each page load; explicit Enable, separate volume and Mute, audition selector. Effects suppressed during microphone listening. Committed effects follow server-accepted move presentation; review/reload/failed moves do not replay a landing. Selection taps remain nonauthoritative. Audio failures never gate moves. No real-world violence sounds, no autoplay.

Original soundtrack: select a local rights-cleared audio file, then press Play; loop optional, native audio controls, file never uploaded. Browser-local Suno catalog stores a titled share link per country or general/reflection slot; click to open Suno separately. Previous YouTube references remain in the separate reference section. No fabricated owner recordings, automatic external playback, undocumented stream extraction, ads manipulation or analytics. No bundled music yet.

## Composer's first brief (suggested)

- The Board Awakens — instrumental, warm felt piano, cello, quiet wood textures; spacious 60–70 BPM, restrained dynamics and a loop-friendly ending. General deliberation.
- Across the Borders — gentle travel motif, strings and subtle plucked instruments, patient pacing, no lyrics or dramatic percussion.
- A Moment of Remembrance — solitary piano and restrained strings, spacious pauses, dignity rather than spectacle; no imitation of existing works, war effects or triumphant climax.
- The Long Game — meditative ambient-classical texture, subtle variation over several minutes, leaves cognitive space for concentration.
- Regional suites — commissioned or composed with researched musical influences, credited rationale and human review; avoid caricature or claiming one song represents an entire nation.

Produce source masters (WAV when available), listening copies, loop/cue boundaries, title, creator, generation/download date, rights evidence, approved usage and association notes. Audition at quiet listening levels alongside the effects. Only distribute audio you have rights to use, including any underlying material. Suno paid-plan eligible downloads may be used in games; see https://help.suno.com/en/articles/9601665-what-rights-do-i-have-with-a-paid-subscription. Suno links are supported without relying on a streaming API.

## Next

Physical listening on speakers/headphones, tune attack/decay/volume, explore actual wood/ceramic/metal samples or Suno Sounds, author regional catalog and loopable assets, then design a music mixer with separate music/ambience/effect gains and measured crossfades. Region switching must not startle, interrupt deliberation or force listening. Keep player-controlled mute and choice. No musical quality, copyright registration or demand claim.

## RC7 adaptive mixer
The first music director uses two local media decks and linear three-second crossfades, with transitions serialized and the latest desired destination queued. General is fallback; absent fallback means silence. No scene follows selection, historical review or a rejected move. Follow mode observes the current live position (including explicit resets/imports/undo); manual mode uses the selected assignment. Tracks loop; local files are limited to 100 MiB each, 12 tracks / 300 MiB total, and retained only for the current tab. Stop releases both media URLs, not the catalog; removing assignments and stopping/reload release resources. Playback starts only by explicit action, and failed candidate playback retains the previous track. Separate volume, microphone ducking, and stop remain user-controlled. Browser media volume and loop behavior need physical verification. Procedural cues now cancel overlapping previous cues and pending promotion on mute/new cue/mic entry. No network audio or real recordings bundled. Next: authored soundtrack assets, measured transition curves, actual material foley and independent ambience channel.

## RC8 material acoustics
Original procedural timbre profiles scale the RC7 reference's pitch, damping, amplitude and oscillator bend/waveform. Heritage is warmer/lower, Art Deco brighter with longer decay, Porcelain higher and less pitch bend. These are design hypotheses, not measurements of actual material acoustics. Audition each event/profile independently; neutral mode remains selectable. Selection and committed moves resolve pack by persistent identity; capture leads with actor for shared/winning perspective or victim for loss, with secondary material supplying contact resonance. Castling uses two material profiles; promotion follows the actor after the primary resonance ends. Profiles are bounded source-controlled data, not user code; all cues remain opt-in and nonauthoritative. No audio assets or permissions added. Next physical listening and tune against actual samples; no claim of perceptual distinctness until tested.

## RC9 position-responsive score
See POSITION_SCORE.md for mood routing, explicit analysis assistance, bounded Stockfish worker and composition brief. Geography-only remains default. The initial bands and thresholds are experiments; actual listening and player agreement remain required.

## RC10 community listening
Approved local recordings may be played as ordered/shuffled or favorites-only playlists after explicit owner review. This does not yet feed adaptive score assignment automatically. See COMMUNITY_STUDIO.md. The local mixer remains separate; both cannot play at once.
