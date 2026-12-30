---
name: game-audio
description: Builds game sound - mixing, variation, spatial audio, adaptive music, footsteps and impacts, Web Audio, loudness. Use when adding or fixing sound effects, music or a mix that is muddy or repetitive.
---

# Game audio

Sound is the cheapest way to make a game feel better, and is usually done last and worst. A plain action with a good sound beats a pretty one that is silent.

## Structure first

Buses: master, music, effects, speech, ambience, UI. Each has its own volume setting for the player. Every sound goes through a bus, never straight to the output. Put a limiter on the master.

One function plays everything: `play(event, position, strength)`. Events are named by what happened (`footstep`, `impact`), and a table maps event plus surface to samples. Game code never names a file.

## Variation (the fix for "repetitive")

- 3 to 5 samples per frequent event; never the same one twice in a row.
- Random pitch within about 2 semitones up and down, volume within about 2 dB.
- Layers: body, transient and tail chosen separately give many results from few files.
- Tie parameters to the game: speed to pitch, force to volume and brightness, surface to sample set.
- Limit how many of the same event play at once (2 to 4), and how often (not within 30 to 50 ms).

## Mix

- Decide what matters most at each moment and duck the rest: speech lowers music and ambience by 6 to 10 dB with about 200 ms fades.
- Loudness of the whole game around -24 LUFS for TV and console, around -18 for handheld and mobile, peaks at most -1 dBTP. Measure a few minutes of typical play, not single files.
- Leave room: cut lows (below 100 to 150 Hz) from everything that is not bass, kick or explosion.
- Important game information (enemy near, low health) gets a frequency range and character of its own.
- Voice limit: 24 to 64 at once. When full, drop the quietest or least important, not the oldest.

## Space

- Attenuation: full volume inside a minimum radius, then falling to a floor at the maximum; inverse distance for realism, linear for control.
- Small or important sounds stay 2D or mostly so (UI, own weapon, music).
- Behind walls: lower the highs (low-pass 500 to 2,000 Hz) and the volume, driven by a ray test now and then, not every frame.
- Reverb per room type through a send, changed with a cross-fade at doors.
- HRTF panning costs CPU per source: use it for the few sounds whose direction matters.

## Timing

Sound starts in the same frame as its cause; 50 ms late is noticed on impacts. Schedule rhythmic things on the audio clock, not on frame time. Loops need a cut at zero crossings or a short cross-fade.

## Music that follows the game

Vertical: stems (calm, tension, fight) that fade in and out over one piece. Horizontal: sections with marked exit points, changed at the next bar. Change intensity with a delay of some seconds, so that it does not flicker with the game state.

## Web Audio

- One `AudioContext` for the page. It starts suspended: `resume()` on the first click or key press.
- Decode files once with `decodeAudioData`; a new `AudioBufferSourceNode` per play is correct and cheap.
- Change parameters with `setTargetAtTime` or ramps, never by setting `.value` in steps (clicks).
- Schedule with `context.currentTime`. Disconnect nodes that have ended.
- Short effects can be synthesised (oscillator plus noise through a filter and an envelope): no downloads, endless variation.

## Formats

Music and long ambience: Ogg Vorbis or Opus, streamed. Short effects: uncompressed or ADPCM in memory, mono when positional. 44.1 or 48 kHz, the same everywhere.

## Check

Play with eyes closed: can you tell what is happening and where? Then play ten minutes: which sound annoys first? That one needs variation or less volume.
