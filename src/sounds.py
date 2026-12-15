"""Render original stereo PCM effects using only the standard library."""
from array import array
from math import exp, pi, sin, tanh
from pathlib import Path
from random import Random
import wave

RATE = 48000


def render(folder):
    folder.mkdir(exist_ok=True)
    rng = Random(31)
    blast, flight = array('h'), array('h')
    low = phase = 0.0
    for i in range(round(RATE * 0.77)):
        t = i / RATE
        noise = rng.uniform(-1, 1)
        low += (noise - low) * 0.065
        phase += 2*pi*(45 + 110*exp(-26*t))/RATE
        sample = (sin(phase)*0.7*exp(-9*t) + noise*exp(-19*t) +
                  5*low*exp(-5*t)) * min(1, (0.77-t)*30)
        blast.extend([int(24500*tanh(sample))]*2)
    phase = low = 0.0
    for i in range(int(RATE * 7.5)):
        t = i / RATE
        u = t / 7.5
        phase += 2*pi*(63 + 38*u + 3*sin(3*t))/RATE
        low += (rng.uniform(-1, 1) - low)*0.13
        motor = 0.35*sin(phase) + 0.18*sin(phase*3) + 0.09*sin(phase*7)
        level = min(1, t*4)*(0.18 + u*u*0.68)
        sample = (low*0.7 + motor)*(0.82 + 0.18*sin(phase/4))
        flight.extend([int(24000*level*sample)]*2)
    flight.extend(blast)
    for name, samples in [('blast', blast), ('flight', flight)]:
        with wave.open(str(folder / (name+'.wav')), 'wb') as out:
            out.setparams((2, 2, RATE, 0, 'NONE', 'NONE'))
            out.writeframes(samples.tobytes())


if __name__ == '__main__':
    render(Path(__file__).with_name('audio'))
