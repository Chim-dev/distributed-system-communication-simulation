import threading
import time

# Variabel global untuk menyimpan data
data = []
is_done = False

# Thread 1: Membaca file
def baca_file():
    global data, is_done
    try:
        with open("data.txt", "r") as file:
            for line in file:
                time.sleep(1)  # simulasi proses lambat
                data.append(line.strip())
        is_done = True
    except FileNotFoundError:
        print("File tidak ditemukan!")

# Thread 2: Menampilkan ke layar
def tampilkan_data():
    global data, is_done
    index = 0

    while not is_done or index < len(data):
        if index < len(data):
            print("", data[index])
            index += 1
        time.sleep(0.5)

# Membuat thread
thread1 = threading.Thread(target=baca_file)
thread2 = threading.Thread(target=tampilkan_data)

# Menjalankan thread
thread1.start()
thread2.start()

# Menunggu thread selesai
thread1.join()
thread2.join()

print("Selesai.")