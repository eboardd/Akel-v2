import hashlib
import os
import signal
import sys
from bit import PrivateKey

CHECKPOINT_FILE = "btc_brain_checkpoint.txt"
PASSPHRASE_FILE = "brain_passphrases.txt"
FOUND_FILE = "btc_brain_bulunanlar.txt"
current_index = 0

def checkpoint_kaydet():
    with open(CHECKPOINT_FILE, "w") as cp:
        cp.write(str(current_index))

def cikis_handler(signum, frame):
    checkpoint_kaydet()
    print(f"\n[DURDURULDU] Checkpoint kaydedildi: {current_index}. passphrase")
    sys.exit(0)

signal.signal(signal.SIGTERM, cikis_handler)
signal.signal(signal.SIGINT, cikis_handler)

# Kaldığı yeri oku
start_index = 0
if os.path.exists(CHECKPOINT_FILE):
    with open(CHECKPOINT_FILE, "r") as cp:
        try:
            start_index = int(cp.read().strip())
            print(f"✅ Kaldığı yerden devam ediliyor: {start_index + 1}. passphrase'den itibaren\n")
        except:
            start_index = 0

# Passphrase listesini oku
with open(PASSPHRASE_FILE, "r", encoding="utf-8") as f:
    passphrases = f.readlines()

print(f"🧠 Brainwallet taraması başlıyor... (Toplam: {len(passphrases)} passphrase)\n")

try:
    for index, line in enumerate(passphrases, 1):
        current_index = index

        if index <= start_index:
            continue

        phrase = line.strip()
        if not phrase:
            continue

        try:
            # SHA256 ile private key üret (brainwallet yöntemi)
            private_key_hex = hashlib.sha256(phrase.encode("utf-8")).hexdigest()

            key = PrivateKey.from_hex(private_key_hex)
            address = key.address

            # Bakiyeyi sorgula
            balance_satoshi = key.get_balance()
            balance_btc = int(balance_satoshi) / 1e8

            if balance_btc > 0:
                print(f"[{index}] 🟢 BAKİYE BULUNDU! Adres: {address} | Bakiye: {balance_btc} BTC | Phrase: {phrase}")
                with open(FOUND_FILE, "a") as f_out:
                    f_out.write(f"Phrase: {phrase} | Key: {private_key_hex} | Adres: {address} | Bakiye: {balance_btc} BTC\n")
            else:
                print(f"[{index}] 🔴 Boş: {address} | Phrase: {phrase}")

        except Exception as e:
            print(f"[{index}] ❌ Hata ({phrase[:20]}...): {e}")

        if index % 10 == 0:
            checkpoint_kaydet()

finally:
    checkpoint_kaydet()
    print(f"\n[Checkpoint kaydedildi: {current_index}. passphrase]")

if current_index >= len(passphrases):
    os.remove(CHECKPOINT_FILE)
    print("Tarama tamamlandı!")
