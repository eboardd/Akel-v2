from bit import PrivateKey
import os
import signal
import sys

CHECKPOINT_FILE = "btc_checkpoint.txt"
current_index = 0

def checkpoint_kaydet():
    with open(CHECKPOINT_FILE, "w") as cp:
        cp.write(str(current_index))

def cikis_handler(signum, frame):
    checkpoint_kaydet()
    print(f"\n[DURDURULDU] Checkpoint kaydedildi: {current_index}. anahtar")
    sys.exit(0)

signal.signal(signal.SIGTERM, cikis_handler)
signal.signal(signal.SIGINT, cikis_handler)

# Kaldığı yeri oku
start_index = 0
if os.path.exists(CHECKPOINT_FILE):
    with open(CHECKPOINT_FILE, "r") as cp:
        try:
            start_index = int(cp.read().strip())
            print(f"✅ Kaldığı yerden devam ediliyor: {start_index + 1}. anahtardan itibaren\n")
        except:
            start_index = 0

# btc_anahtarlar.txt dosyasını oku
with open("btc_anahtarlar.txt", "r") as file:
    lines = file.readlines()

print(f"Bitcoin taraması başlıyor... (Toplam: {len(lines)} anahtar)\n")

try:
    for index, line in enumerate(lines, 1):
        current_index = index

        if index <= start_index:
            continue

        hex_key = line.strip()
        if not hex_key:
            continue

        try:
            key = PrivateKey.from_hex(hex_key)
            address = key.address

            # Bakiyeyi sorgula (satoshi cinsinden)
            balance_satoshi = key.get_balance()
            balance_btc = int(balance_satoshi) / 1e8

            if balance_btc > 0:
                print(f"[{index}] 🟢 BAKİYE BULUNDU! Adres: {address} | Bakiye: {balance_btc} BTC | Key: {hex_key}")
                with open("btc_bulunanlar.txt", "a") as f_out:
                    f_out.write(f"Key: {hex_key} | Adres: {address} | Bakiye: {balance_btc} BTC\n")
            else:
                print(f"[{index}] 🔴 Boş: {address}")

        except Exception as e:
            print(f"[{index}] ❌ Hata ({hex_key[:10]}...): {e}")

        # Her 10 adımda bir checkpoint kaydet
        if index % 10 == 0:
            checkpoint_kaydet()

finally:
    checkpoint_kaydet()
    print(f"\n[Checkpoint kaydedildi: {current_index}. anahtar]")

if current_index >= len(lines):
    os.remove(CHECKPOINT_FILE)
    print("Tarama tamamlandı! Checkpoint silindi.")
