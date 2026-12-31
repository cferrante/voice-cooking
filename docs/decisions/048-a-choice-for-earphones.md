# 048. The cook says when they use earphones

Date: 2026-12-31

## Status

Accepted

## Context

The page had always asked the browser for [echo cancellation](../glossary.md#echo-cancellation), so that the assistant didn't hear itself.
[Decision 047](047-speech-counts-after-two-readings.md) made short words count as speech, but the first live check with earphones still failed: at
best 5 of 10 commands were carried out the first time, against 10 of 10 through speakers. A second round with earphones, of
two-word commands, gave 10 of 10, so the loss comes and goes.
Step 010's first spec left echo cancellation alone because of speakers, and assumed that earphones needed it too.

## Decision

The page has a box, "I'm using earphones", unticked at first. Ticked, the page asks for the microphone with echo
cancellation off. The browser keeps the choice. If the box is ticked and the assistant hears itself, the page says so
and asks for it to be unticked.

## Why

Two things seen in use on 2026-12-30 pointed to the start of a session: in four sessions the first command said over a
reply was misheard or missed, and interrupting got easier as a session went on. So the test was of the first command.

Measured 2026-12-31 with one person and one browser. Each run had ten sessions, five with echo cancellation on and five
with it off, in a mixed order that wasn't shown. "Next" was said over a long reply, 1.5 seconds after it began, and
again every 5 seconds until it was understood, five times at most. A television was used to simulate background noise.

| Sound | Television | First "next" right, echo cancellation on | First "next" right, echo cancellation off |
|---|---|---|---|
| Wired earphones | Quiet | 0 of 5: two or three tries needed | **5 of 5** |
| Laptop's speakers and microphone | None | **5 of 5** | 0 of 5: never understood |
| Laptop's speakers and microphone | Quiet, two runs | **10 of 10** | 0 of 10: never understood |

The test showed the same pattern: with earphones and echo cancellation on, "next" was missed at first in every session,
then understood at the second or third try, 5 to 10 seconds later. Why it recovers wasn't measured.

Echo cancellation removes or damages the words. Of the 8 tries missed with earphones, 5 reached the assistant at about
-50 dB or quieter, and the other 3 were loud enough but misheard or not accepted as speech. The words it understood were
at -18 to -9 dB.

The input volume doesn't explain it. In the earphones run it went from 75 to 81, and the later sessions with echo
cancellation on still missed the first word. In the first run through speakers it stayed at 75.

This is one person, one pair of wired earphones, one laptop and one browser: enough to show that the setting matters,
not how often other cooks will meet it.

| Driver | What it means for this decision |
|---|---|
| No setting suits both | Someone has to say which is in use, and the cook knows |
| The mistakes aren't equal | Earphones with the box unticked lose the first words. Speakers with it ticked lose every command said over a reply. So unticked is the default |
| The worse mistake can be noticed | In the 1.5 seconds before the first "next", 61 to 85% of the sound was taken for speech in each of the 15 sessions with speakers and echo cancellation off. In the other 25 it was 0% |

## Cost

| Item | Cost |
|---|---|
| Money, packages | None |
| The cook | One box to know about. With earphones and the box unticked, the first words are still lost, and nothing can tell the cook: they never reach the assistant |
| The warning | It counts any speech, not only the assistant's. With earphones, a cook who speaks in about the first half second of a session can bring it up by mistake: "How much salt do I need?" once took 66% of the 1.5 seconds. Following it brings back the default, and the lost first words. [Using the assistant](../using.md#if-you-arent-heard) says to leave the box ticked then. A television may bring it up too. It didn't in [five sessions with one on](../results.md#commands-over-a-reply), where at most 26% was taken for speech |

## Options rejected

| Option | Why it lost |
|---|---|
| Echo cancellation off for everyone | Through speakers no command said over a reply was understood |
| Choosing by the microphone's name | Names differ between systems, and an earphones' microphone can be used with the laptop's speakers, which is the worse mistake |
| Starting with it off, and turning it on if the assistant hears itself | No box to know about, but the microphone is opened again during a reply, and background noise, such as a television, could lead to the wrong choice. Each setting was measured for whole sessions; switching during one wasn't tried |
| The browser's automatic volume and noise suppression off | "Next" was still missed with them off, in a trial stopped after three sessions |
| Command words in the [speech model's hint](039-ingredient-names-as-speech-hint.md) | The hint lists the recipe's ingredients, so that the speech model expects them. With the commands added, it understood 15 of 18 pieces of speech from a live session, against 14 of the same 18 without them. A hint only helps with sound that reaches the model, and echo cancellation can remove a word before that |
| Listening for 4 seconds before the warning, in place of 1.5 | An early command would no longer bring it up: five in a synthetic voice took 13 to 45% of the 4 seconds, and the 15 sessions with speakers 63 to 78%. But a first reply shorter than 4 seconds would never be checked, and the warning would come later. Speaking that early is rare, since a cook is listening for the first step |
| Turning the reply down when someone starts to speak | 7 of 8 commands right the first time, no more than without it, and background noise, such as a television, turns the reply down too |

## Revisit when

- The warning proves reliable with loud background noise: then the assistant could choose by itself.
- Another browser, or wireless earphones, gives a different result.
- Cooks with earphones leave the box unticked.
- A cook who is wearing earphones is told "I can hear myself".
