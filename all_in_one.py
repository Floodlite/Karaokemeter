# python -m pip install pyaudio
import pyaudio
import wave
import matplotlib.pyplot as plt
import numpy as np
import time

FRAMES_PER_BUFFER = 3200 #standard number of frames recorded per second
FORMAT = pyaudio.paInt16 #paInt16 for mono, paInt32 for stereo
CHANNELS = 1 #1 for mono, 2 for stereo (keep as mono; not all microphones can handle stereo)
RATE = 16000 #standard wave recording frequency
wait_time = 10

pa = pyaudio.PyAudio() #alias for pyaudio object


def start_mic():
    stream = pa.open( #formats the recorder
        format=FORMAT,
        channels=CHANNELS,
        rate=RATE,
        input=True, #access microphone
        frames_per_buffer=FRAMES_PER_BUFFER
    )
    return stream

def play_file(file_name):
    stream = pa.open(
        format=FORMAT,
        channels=CHANNELS,
        rate=RATE,
        output=True,
        frames_per_buffer=FRAMES_PER_BUFFER
    )

    CHUNK = 1024 #maybe FRAMES_PER_BUFFER?
    file = wave.open(file_name, 'rb')
    while len(data := file.readframes(CHUNK)):
        stream.write(data)

    stream.stop_stream()
    stream.close()
    pa.terminate()


def line_break():
    print("====")


def graph(file_name):
    #graphing functionality below this line
    file = wave.open(file_name, 'rb') #loads in and reads the recording

    sample_freq = file.getframerate()
    frames = file.getnframes()
    signal_wave = file.readframes(-1)

    file.close()

    time = frames / sample_freq


    # if one channel use int16, if 2 use int32
    audio_array = np.frombuffer(signal_wave, dtype=np.int16) #forms an array from a continuous block of raw memory (buffer)

    times = np.linspace(0, time, num=frames) #list of points from the start time to the end time

    plt.figure(figsize=(15, 5)) #matplotlib graphing
    plt.plot(times, audio_array, color="#fe019a")
    plt.ylabel('Signal Wave')
    plt.xlabel('Time (s)')
    plt.xlim(0, time)
    #plt.title('The Thing I Just Recorded!!')
    plt.title("Target Waveform!")
    plt.show(block=False)
    plt.pause(wait_time)
    plt.close()

    return get_coords(audio_array, times)

def get_coords(wave, time):
    coords = []
    for i in range(len(wave)):
        coords.append([time[i], wave[i]]) #2D list: [(x1, y1), (x2, y2)...]
    return coords

def calculate_accuracy(canon_coords, player_coords, leniency):
    wins = 0
    for i in range(len(canon_coords)):
        if(canon_coords[i] == player_coords[i]): #TODO: Leniency for threshold
            wins+=1
    return 100 * wins / len(canon_coords)

def index_of_winner(accuracies):
    highest = -100
    highest_index = 0
    for i in range(accuracies):
        if(accuracies[i] > highest):
            highest = accuracies[i]
            highest_index = i
    return highest_index

def calculate_seconds(file_name):
    with wave.open(file_name, "r") as wav_file:
        frames = wav_file.getnframes()
        rate = wav_file.getframerate()
        return frames / rate

def player_recording(player_name):
    stream = start_mic()
    line_break()

    countdown = input(player_name + "... Enter anything to start countdown! ")
    time.sleep(0.35)
    print("3...")
    time.sleep(1)
    print("2...")
    time.sleep(1)
    print("1...")
    time.sleep(1)
    print("GO!") #recording starts after this line
    play_file(instrumental_name)
    line_break()

    seconds = calculate_seconds(instrumental_name) #length of recording TODO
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
            print(f'Time Left: {seconds - second_count} seconds', end="\r")

    line_break()
    print("And... Done!")
    stream.stop_stream() #ends the recording
    stream.close()
    pa.terminate()
    time.sleep(1)

    file_name = player_name + "_" + source_name + '.wav'
    obj = wave.open(file_name, 'wb') #saves and writes the recording (old files will be overwritten)
    obj.setnchannels(CHANNELS) #sets attributes from above
    obj.setsampwidth(pa.get_sample_size(FORMAT))
    obj.setframerate(RATE)
    obj.writeframes(b''.join(frames))
    obj.close() #saves all your work
    print("Recording saved")
    line_break()

    return graph(file_name)



#INITIAL CONFIGS
player_count = int(input("Enter number of players: "))
player_names = []
player_scores = []

source_name = input("Enter name of wav vocal track (no extension!) ") + ".wav"
instrumental_name = input("Enter name of wav instrumental track (no extension!) ") + ".wav"
canon_coords = graph(source_name) #GOAL

for i in range(player_count):
    player_name = input("Player " + str(i+1) + "... enter your name! ")
    player_names.append(player_name)
    player_scores.append(player_recording(player_name))

print("~~~~~~~~~~~~~~~~~~~~~~~~~~~")
print("FINAL RESULTS")
for i in range(len(player_names)):
    time.sleep(0.5)
    print(str(player_names[i]) + ": " + player_scores[i] + "%")
line_break()
print("**** Winner ****")
time.sleep(3)
winner = index_of_winner(player_scores)
print(player_names[winner] + "! (" + str(player_scores[winner]) + "%)")

