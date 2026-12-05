import random
import socket
import sys
import threading
import pygame

screenWidth = 600
screenHeight = 600
bucketWidth = 90
bucketHeight = 30
hudHeight = 50

posx = screenWidth // 2
posy = screenHeight - 50
bucketSpeed = 10

playing = True
gameOver = False
RestartReq = False
clientConn = False
serverIP = "127.0.0.1"
port = 5000


def getHostIP():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = socket.gethostbyname(socket.gethostname())
    s.close()
    return ip


def makeObject():
    size = 30
    x = random.randint(15, screenWidth - size - 15)
    y = float(hudHeight)
    colors = [
        (255, 0, 0),
        (200, 150, 0),
        (0, 255, 0),
        (0, 0, 150),
        (0, 0, 255),
        (150, 0, 255),
    ]
    return {
        "y": y,
        "size": size,
        "color": random.choice(colors),
        "rect": pygame.Rect(x, int(y), size, size),
    }


def GameThread():
    global posx, posy, bucketSpeed, playing, gameOver, RestartReq

    pygame.init()
    background = (200, 200, 255)
    shapeColor = (0, 0, 200)
    shapeColorOver = (200, 0, 200)
    hudColor = (40, 40, 40)
    white = (255, 255, 255)
    red = (255, 0, 0)
    black = (0, 0, 0)
    fps = pygame.time.Clock()
    screen = pygame.display.set_mode((screenWidth, screenHeight))
    pygame.display.set_caption("Comp Games")
    font = pygame.font.SysFont(None, 32)
    bigFont = pygame.font.SysFont(None, 52)
    rect1 = pygame.Rect(0, 0, bucketWidth, bucketHeight)
    fallingObj = []
    score = 0
    bestScore = 0
    spawnTimer = 0
    started = False

    while playing:
        fps.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                playing = False
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                if gameOver:
                    RestartReq = True

        if (clientConn and not started) or (gameOver and RestartReq):
            posx = screenWidth // 2
            posy = screenHeight - 50
            bucketSpeed = 10
            fallingObj = [makeObject()]
            score = 0
            spawnTimer = 0
            gameOver = False
            RestartReq = False
            started = True

        FallSpeed = 2.5 + score * 0.35
        if FallSpeed > 10:
            FallSpeed = 10

        bucketSpeed = 10 + score * 1.2
        if bucketSpeed > 26:
            bucketSpeed = 26

        spawnDelay = 90 - score * 2
        if spawnDelay < 35:
            spawnDelay = 35

        halfW = bucketWidth // 2
        halfH = bucketHeight // 2
        if posx < halfW:
            posx = halfW
        if posx > screenWidth - halfW:
            posx = screenWidth - halfW
        if posy < hudHeight + halfH:
            posy = hudHeight + halfH
        if posy > screenHeight - halfH:
            posy = screenHeight - halfH
        rect1.center = (int(posx), int(posy))
        if started and not gameOver:
            spawnTimer += 1
            if spawnTimer >= spawnDelay:
                spawnTimer = 0
                fallingObj.append(makeObject())

            for obj in fallingObj[:]:
                obj["y"] += FallSpeed
                obj["rect"].y = int(obj["y"])

                if rect1.colliderect(obj["rect"]):
                    score += 1
                    if score > bestScore:
                        bestScore = score
                    fallingObj.remove(obj)
                elif obj["rect"].bottom >= screenHeight:
                    gameOver = True
                    break
        screen.fill(background)
        pygame.draw.rect(screen, hudColor, (0, 0, screenWidth, hudHeight))
        scoreTxt = font.render(f"SCORE: {score}", True, white)
        bestTxt = font.render(f"BEST: {bestScore}", True, white)
        screen.blit(scoreTxt, (15, 14))
        screen.blit(bestTxt, (screenWidth - 140, 14))

        for obj in fallingObj:
            pygame.draw.circle(screen, obj["color"], obj["rect"].center, obj["size"] // 2)

        if gameOver:
            pygame.draw.rect(screen, shapeColorOver, rect1)
        else:
            pygame.draw.rect(screen, shapeColor, rect1)

        if not started:
            waitTxt = bigFont.render("Waiting for client...", True, black)
            IPTxt = font.render(f"Server IP: {serverIP}  Port: {port}", True, black)
            screen.blit(waitTxt, (140, 240))
            screen.blit(IPTxt, (150, 300))

        elif gameOver:
            overTxt = bigFont.render("GAME OVER", True, red)
            finalTxt = font.render(f"Score: {score}   Best: {bestScore}", True, black)
            restartTxt = font.render("Press R to restart", True, black)
            screen.blit(overTxt, (190, 220))
            screen.blit(finalTxt, (195, 280))
            screen.blit(restartTxt, (205, 325))
        pygame.display.update()


def ServerThread():
    global posx, posy, playing, RestartReq, clientConn
    serverrSock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # bypass wait.
    serverrSock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    serverrSock.bind(("", port))
    print(f"On {serverIP}:{port}")
    serverrSock.listen(2)

    while playing:
        try:
            conn, address = serverrSock.accept()
        except Exception:
            break
        print("Connection from: " + str(address))
        clientConn = True

        try:
            while playing:
                data = conn.recv(1024).decode()
                if not data:
                    break
                clientQuit = False
                for key in data:
                    print("user: " + key)
                    if key == "w" and not gameOver:
                        posy -= bucketSpeed
                    elif key == "s" and not gameOver:
                        posy += bucketSpeed
                    elif key == "a" and not gameOver:
                        posx -= bucketSpeed
                    elif key == "d" and not gameOver:
                        posx += bucketSpeed
                    elif key == "r" and gameOver:
                        RestartReq = True
                    elif key == "q":
                        print("client quit")
                        clientQuit = True
                        break
                if clientQuit:
                    break
        except Exception:
            pass
        clientConn = False
        conn.close()
        print("disconnected")
    serverrSock.close()

if __name__ == "__main__":
    serverIP = getHostIP()
    print("IP is:", serverIP)
    t2 = threading.Thread(target=ServerThread, daemon=True)
    t2.start()
    GameThread()