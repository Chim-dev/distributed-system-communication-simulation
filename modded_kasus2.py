import threading
import time

data = []
lock = threading.Lock()
is_done = False

# Fungsi untuk membaca sebagian data
def baca_sebagian(lines, thread_id):
    global data
    for line in lines:
        time.sleep(0.5)  # simulasi proses
        with lock:
            data.append(f"[Thread {thread_id}] {line.strip()}")

# Thread untuk menampilkan data
def tampilkan_data():
    global data, is_done
    index = 0

    while not is_done or index < len(data):
        if index < len(data):
            print(data[index])
            index += 1
        time.sleep(0.3)

# ===== MAIN =====
try:
    with open("data.txt", "r") as file:
        semua_baris = file.readlines()

    # Bagi jadi 3 bagian (3 thread)
    jumlah_thread = 3
    chunk_size = len(semua_baris) // jumlah_thread

    threads = []

    for i in range(jumlah_thread):
        start = i * chunk_size
        end = None if i == jumlah_thread - 1 else (i + 1) * chunk_size
        t = threading.Thread(target=baca_sebagian, args=(semua_baris[start:end], i+1))
        threads.append(t)

    # Thread tampil
    t_tampil = threading.Thread(target=tampilkan_data)

    # Start semua thread baca
    for t in threads:
        t.start()

    # Start thread tampil
    t_tampil.start()

    # Tunggu semua thread baca selesai
    for t in threads:
        t.join()

    is_done = True
    t_tampil.join()

    print("Selesai.")

except FileNotFoundError:
    print("File tidak ditemukan!")