import os
import re
import signal
import socket

def _send_magic_packet(mac_address: str) -> None:
  mac_hex = mac_address.replace(':', '').replace('-', '')
  packet = b'\xff' * 6 + bytes.fromhex(mac_hex) * 16

  with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender_sock:
    sender_sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    sender_sock.sendto(packet, ('255.255.255.255', 9))

class RunningStatus:
  def __init__(self):
    self.is_running = True

  def handler(self, signum, frame):
    print(f'Received signal {signum}, shutting down...', flush=True)
    self.is_running = False

if __name__ == "__main__":
  listen_host = os.getenv("LISTEN_HOST", '0.0.0.0')
  listen_port = int(os.getenv('LISTEN_PORT', '9999'))
  pattern = re.compile(r"^([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})$")
  stat = RunningStatus()
  # Set signal
  signal.signal(signal.SIGTERM, stat.handler)
  signal.signal(signal.SIGINT, stat.handler)

  with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server_sock:
    server_sock.bind((listen_host, listen_port))
    server_sock.settimeout(0.5)
    print(f'WoL UDP Relay listening on {listen_host}:{listen_port}...', flush=True)

    while stat.is_running:
      try:
        data, addr = server_sock.recvfrom(1024)
      except TimeoutError:
        continue
      except OSError:
        break
      # Get MAC address
      mac_address = data.decode('utf-8', errors='ignore').strip()

      if pattern.match(mac_address):
        _send_magic_packet(mac_address)
        print(f'Sent magic packet for {mac_address} (from {addr[0]})', flush=True)
      else:
        print(f'Ignored invalid payload from {addr[0]}: {mac_address!r}', flush=True)

  print('WoL UDP Relay stopped.', flush=True)