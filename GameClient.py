import socket
import time
import keyboard

def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except OSError:
        ip = socket.gethostbyname(socket.gethostname())
    finally:
        s.close()
    return ip


def client_program():
    host = input("Enter IP address: ").strip()
    if not host:
        host = get_local_ip()
    port = 5000 

    print(f"Server on {host}:{port}")
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    #TCP for Nagel Algor.
    client_socket.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    client_socket.connect((host, port))

    print("Connected.")
    print("Controls: WASD or Arrow keys to move | R to restart | Q to quit")

    playing = True
    try:
        while playing:
            if keyboard.is_pressed("a") or keyboard.is_pressed("left"):
                client_socket.send("a".encode())
            if keyboard.is_pressed("d") or keyboard.is_pressed("right"):
                client_socket.send("d".encode())
            if keyboard.is_pressed("s") or keyboard.is_pressed("down"):
                client_socket.send("s".encode())
            if keyboard.is_pressed("w") or keyboard.is_pressed("up"):
                client_socket.send("w".encode())
            if keyboard.is_pressed("r"):
                client_socket.send("r".encode())
                time.sleep(0.2)   
            if keyboard.is_pressed("q"):
                playing = False
                client_socket.send("q".encode())

            time.sleep(0.03)
    except OSError:
        print("Lost connection to server.")
    finally:
        client_socket.close()

if __name__ == "__main__":
    client_program()