# python -m pip install pyaudio
import pyaudio
import wave
import matplotlib.pyplot as plt
import numpy as np

FRAMES_PER_BUFFER = 3200 #standard number of frames recorded per second
FORMAT = pyaudio.paInt16 #paInt16 for mono, paInt32 for stereo
CHANNELS = 1 #1 for mono, 2 for stereo (keep as mono; not all microphones can handle stereo)
RATE = 16000 #standard wave recording frequency

pa = pyaudio.PyAudio() #alias for pyaudio object

stream = pa.open( #opens the file
    format=FORMAT,
    channels=CHANNELS,
    rate=RATE,
    input=True, #access microphone
    frames_per_buffer=FRAMES_PER_BUFFER
)

print('start recording') #recording starts after this line

seconds = 8 #length of recording
frames = []
second_tracking = 0 #time remaining for recording
second_count = 0 #seconds elapsed
for i in range(0, int(RATE/FRAMES_PER_BUFFER*seconds)):
    data = stream.read(FRAMES_PER_BUFFER)
    frames.append(data)
    second_tracking += 1
    if second_tracking == RATE/FRAMES_PER_BUFFER:
        second_count += 1
        second_tracking = 0
        print(f'Time Left: {seconds - second_count} seconds')


stream.stop_stream() #ends the recording
stream.close()
pa.terminate()

obj = wave.open('lemaster_tech.wav', 'wb') #saves and writes the recording
obj.setnchannels(CHANNELS) #sets attributes from above
obj.setsampwidth(pa.get_sample_size(FORMAT))
obj.setframerate(RATE)
obj.writeframes(b''.join(frames))
obj.close() #saves all your work


#graphing functionality below this line
file = wave.open('lemaster_tech.wav', 'rb') #loads in and reads the recording

sample_freq = file.getframerate()
frames = file.getnframes()
signal_wave = file.readframes(-1)

file.close()

time = frames / sample_freq


# if one channel use int16, if 2 use int32
audio_array = np.frombuffer(signal_wave, dtype=np.int16) #forms an array from a continuous block of raw memory (buffer)

times = np.linspace(0, time, num=frames) #list of points from the start time to the end time

plt.figure(figsize=(15, 5)) #matplotlib graphing
plt.plot(times, audio_array)
plt.ylabel('Signal Wave')
plt.xlabel('Time (s)')
plt.xlim(0, time)
plt.title('The Thing I Just Recorded!!')
plt.show()