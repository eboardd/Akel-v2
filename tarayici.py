from eth_account import Account
from web3 import Web3
import os
import signal
import sys

# Ücretsiz bir Infura, Alchemy veya kamuya açık RPC linki bağla
RPC_URL = "https://ethereum.publicnode.com"
w3 = Web3(Web3.HTTPProvider(RPC_URL))

if not w3.is_connected():
    print("Ethereum ağına bağlanılamadı!")
    exit()

CHECKPOINT_FILE = "checkpoint.txt"
current_index = 0

def checkpoint_kaydet():
    with open(CHECKPOINT_FILE, "w") as cp:
        cp.write(str(current_index))

def cikis_handler(signum, frame):
    checkpoint_kaydet()
    print(f"\n[DURDURULDU] Checkpoint kaydedildi: {current_index}. anahtar")
    sys.exit(0)

# SIGTERM ve SIGINT (Ctrl+C) sinyallerini yakala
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

# anahtarlar.txt dosyasını oku
with open("anahtarlar.txt", "r") as file:
    lines = file.readlines()

print(f"Sorgulama başlıyor... (Toplam: {len(lines)} anahtar)\n")

try:
    for index, line in enumerate(lines, 1):
        current_index = index

        if index <= start_index:
            continue

        hex_key = line.strip()
        if not hex_key:
            continue

        try:
            account = Account.from_key(hex_key)
            address = account.address

            balance_wei = w3.eth.get_balance(address)
            balance_eth = w3.from_wei(balance_wei, 'ether')

            if balance_eth > 0:
                print(f"[{index}] 🟢 BAKİYE BULUNDU! Adres: {address} | Bakiye: {balance_eth} ETH | Key: {hex_key}")
                with open("bulunanlar.txt", "a") as f_out:
                    f_out.write(f"Key: {hex_key} | Adres: {address} | Bakiye: {balance_eth} ETH\n")
            else:
                print(f"[{index}] 🔴 Boş: {address}")

        except Exception as e:
            print(f"[{index}] ❌ Hata ({hex_key[:10]}...): {e}")

        # Her 10 adımda bir checkpoint kaydet
        if index % 10 == 0:
            checkpoint_kaydet()

finally:
    # Ne olursa olsun checkpoint kaydet
    checkpoint_kaydet()
    print(f"\n[Checkpoint kaydedildi: {current_index}. anahtar]")

# Tamamlandıysa checkpoint'i sil
if current_index >= len(lines):
    os.remove(CHECKPOINT_FILE)
    print("Tarama tamamlandı! Checkpoint silindi.")
