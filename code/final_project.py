import gc
import time

from adafruit_circuitplayground import cp

# defining the times of each period
real_time = False # set real time to true if using the timer for studying purposes. But for this test, we set it to False for shorter times.
if real_time:
    scale = 60
else:
    scale = 1 # for test run, each period is only seconds. For the real timer, they're multiplied by 60 to get minutes.
work_s = 25 * scale # 25 minute work periods (we used "s" in the variable to mean seconds, although it's really minutes)
short_rest_s = 5 * scale # 5 min short breaks
long_rest_s = 25 * scale # a 25 min long break

#defining light color settings to avoid typing them out repeatedly
white = (150, 75, 30) # we thought off-white was softer, better for studying
off = (0, 0, 0)
rainbow = ((255, 0, 0), (255, 50, 0), (255, 100, 0), (200, 200, 0), (75, 255, 0), (0, 255, 50), (0, 200, 200), (20, 50, 230), (100, 0, 255), (200, 0, 200),)
idle_pixels = (0, 2, 4, 5, 7, 9) # the pixels we want lit up when the timer is idle

# timer follows this list in order
# even: work, odd: rest
durations = (work_s, short_rest_s, work_s, short_rest_s, work_s, short_rest_s, work_s, long_rest_s,)

cp.pixels.auto_write = False # This line was a suggestion from AI. It means that instead of the lights flickering because they update seperately, they all update at once and look better.
cp.pixels.brightness = 0.05 # initial (and minimum) brightness

# initial settings
phase = -1  # -1 is idle, and all other phases are in index in durations ^
remaining = 0  # seconds left in current phase
paused = False  # True will pause the countdown
warned = False  # tracks if the "warning beep" has happened yet
sound_on = True  # sound starts on, but you can change thsi with button B
show_countdown = None

# Each button remembers when it first went down and whether it was held
# None means no press
a_pressed_at = None
a_held = False
b_pressed_at = None
b_held = False
last_time = time.monotonic() # Save an initial time so we can measure time between loop runs.

# funbction for moledy so you can play a list of notes insteads of writing out individual beeps)
def melody(notes):
    for note in notes:
        gc.collect()
        cp.play_tone(note, 0.12)
        time.sleep(0.04)

# while true loop is contantly checking buttons and switch for input
while True:
    now = time.monotonic()
    
    
        # AI helped figure out how to code buttons being clicked vs held:
    if phase >= 0 and not paused:
        remaining = max(0, remaining - (now - last_time))
    last_time = now

    if cp.button_a:
        if a_pressed_at is None:
            a_pressed_at = now
        elif not a_held and now - a_pressed_at >= 1:
            phase = -1
            paused = False
            a_held = True
    elif a_pressed_at is not None:
        if not a_held:
            if phase == -1:
                phase = 0
                remaining = work_s
                warned = False
            else:
                paused = not paused

        a_pressed_at = None
        a_held = False

    # clicking / holding B (AI helped with these button functions as well)
    if cp.button_b:
        if b_pressed_at is None:
            b_pressed_at = now
        elif not b_held and now - b_pressed_at >= 1:
            b_held = True
            sound_on = not sound_on
            if sound_on:
                cp.play_tone(523, 0.2)
    elif b_pressed_at is not None:
        if not b_held:
            cp.pixels.brightness += 0.05

        b_pressed_at = None
        b_held = False

    # left keeps keeps ring full (hides countdown), right shows countdown
    switch_setting = not cp.switch
    if switch_setting != show_countdown:
        show_countdown = switch_setting
        print("Countdown visible" if show_countdown else "Countdown hidden")

    # warning beep near the end of each phase (mins for long phase and 1 min for short phase), then advance to the next one.
    if phase >= 0 and not paused:
        if remaining == 0:
            if sound_on:
                melody((262, 392, 523))  # C4, G4, C5
                if phase == 6:
                    # C4, E4, G4, C5, G4, E4, C4 before the long rest
                    melody((262, 330, 392, 523, 392, 330, 262))
            #moving to next phase
            phase = (phase + 1) % len(durations)
            remaining = durations[phase]
            warned = False
            last_time = time.monotonic()

        elif not warned and remaining <= durations[phase] / 5:
            warned = True
            if sound_on:
                melody((523, 523))

    for i in range(10):
        if phase == -1: # idle
            color = white if i in idle_pixels else off #alternating lights based on list we made earlier)
        elif show_countdown and i * durations[phase] >= 10 * remaining:
            color = off
        elif phase % 2 == 0: #work
            color = white
        else:
            color = rainbow[i] # free time

        cp.pixels[i] = color

    cp.pixels.show()
    time.sleep(0.02)