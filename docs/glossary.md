# Glossary

Terms the specs and decision records use, in plain words. Each has its own heading, so a document
can link straight to it.

## Agent, and assistant

The **assistant** is the whole program that a cook uses, by voice or by typing. The **agent**, or voice agent, is one part
of it: the process that `./cook` starts in the background, which listens, speaks, and sends the page what it shows. Text
mode is the assistant without the agent.

## Decibel (dB)

A unit for comparing how strong two sounds are. Sound made 20 dB quieter has a tenth of its original
amplitude; 40 dB quieter, a hundredth.

## Echo cancellation

The browser's removal of the assistant's own voice from the microphone's sound, so the assistant doesn't
hear itself. It was tested before the voice loop was built on it
([step 002's plan](steps/002-voice-loop/plan.md), row 002.4). While a reply plays it can also quiet other
sound. With earphones, it can lose the first words that a cook says in a session, so the page has a box that turns it off
([decision 048](decisions/048-a-choice-for-earphones.md)).

## Heard

Speech that [voice detection](#voice-detection) accepts: it is recognised as speech, and stays at or above
the [volume limit](#volume-limit) for 0.064 seconds. It is then turned into text. Its opposite is speech that is
[too quiet](#too-quiet). Loud sound that isn't speech, such as a running tap, shouldn't be heard either.

## Level

How loud the microphone's sound is, on voice detection's scale from 0 to 1. The scale is converted
from [LUFS](#lufs):

| LUFS | Level | Meaning |
|---|---|---|
| -10 or louder | 1.0 | The top of the scale |
| -50 | 0.6 | The [volume limit](#volume-limit) in use |
| -70 | 0.4 | The quietest sound that can be measured |
| Quieter than about -70 | 0 | Too faint to measure, though not always complete silence |

## Loopback address

An address that a computer uses to reach itself: `127.0.0.1`, also written `localhost`. What is sent to it never
goes onto a network, and no other computer can use it to connect. So a page or a link that starts with
`http://localhost` opens only on the computer that serves it.

## LUFS

Loudness units relative to full scale: a standard measure (ITU-R BS.1770) of how loud sound seems to a
listener. 0 is about the loudest a digital signal can be, so real sound is negative, and a lower number is
quieter. One unit is the size of one [decibel](#decibel-db).

## Median and 95th percentile

Two ways to sum up many measurements, such as how long replies take. Half of them are at or below the median, so it
shows the usual case. 95 of every 100 are at or below the 95th percentile, so it shows nearly the worst case. An
average can hide a few very slow replies; these two together don't.

## Smoothing

Steadying a reading that jumps about by blending each new value with the ones before it. The
[level](#level) voice detection uses is one fifth the new reading and four fifths the last result, so it
climbs and fades over a few tenths of a second instead of jumping. After a sound it fades towards zero but
never quite reaches it.

## Too quiet

Speech that [voice detection](#voice-detection) recognises but doesn't accept, because it doesn't stay at or
above the [volume limit](#volume-limit) for 0.064 seconds. It may touch the limit briefly. It is never turned into
text, so the assistant doesn't answer it. The page says so only when the speech lasted at least 0.2 seconds, so that a
clatter doesn't bring up the message. Its opposite is speech that is [heard](#heard).

## Voice detection

The part of the voice agent that marks when speech starts and stops, using the Silero model,
which comes with Pipecat ([decision 016](decisions/016-pipecat-over-websocket.md)), and the
[volume limit](#volume-limit). Only the sound it marks as speech is turned into text.

## Volume limit

The [level](#level) speech must stay at or above, for 0.064 seconds, for voice detection to accept it. Speech that
doesn't is [too quiet](#too-quiet).
