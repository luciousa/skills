---
name: faceless-subtitles
description: Create, clean, translate and QA synchronized subtitles and readable on-screen captions from original or authorized media.
---

Read [operating rules](references/operating-rules.md) before proceeding. Use them even when called directly, outside the Studio director. When platform policy, licensing or connected tools apply, consult [verification sources](references/verification-sources.md) or [optional tool adapters](references/tool-adapters.md).

# Captions and Accessibility

## Inputs
Audio/transcript with timing if available, language, platform, target caption format, glossary, translation and accessibility constraints.

## Procedure
1. Transcribe only authorized accessible media or use supplied transcript; label auto or draft text and preserve spoken meaning.
2. Correct names, technical terms, numbers and punctuation using script and sources; flag uncertain audio instead of guessing.
3. Segment captions by meaningful phrases and readable lines, accommodate platform safe areas and avoid covering key graphics.
4. Use SRT/VTT timing only if actual media or timed transcript permits; verify gaps/overlaps, monotonic timestamps and final duration. If unavailable, give untimed text for later sync.
5. Translate naturally while retaining units, terminology and disclaimers; review target-language pronunciation/meaning and cultural context.
6. Deliver subtitle files when validated and an accessibility checklist including meaningful sounds where relevant.

## Deliverables
Clean transcript; caption segments; verified SRT/VTT where timing exists; translation notes; QA flags.

## Stop condition
Do not invent exact timestamps, hallucinate inaudible words, or present unreviewed automated translation as verified.

## Example request
Generate clean English and Brazilian Portuguese captions for this original video.
