import tkinter as tk
import math
import time
import os
import random

# ============================================================
# CONFIGURAÇÕES
# ============================================================

LARGURA = 1000
ALTURA = 700

FOV = math.pi / 3
NUM_RAIOS = 300
PROF_MAX = 50
PASSO_RAY = 0.025

ESCALA = LARGURA / NUM_RAIOS

VELOCIDADE_NORMAL = 0.16
VELOCIDADE_CORRENDO = 0.28
ROTACAO = 0.075

# ============================================================
# MAPA
# ============================================================

MAPA = [
    "############################################################",
    "#..........................................................#",
    "#.######.###########.###########.########################.#",
    "#.#....#.#.........#.#.........#.#......................#.#",
    "#.#.##.#.#.#######.#.#.#######.#.#.##################.#.#",
    "#.#.#..#.#.#.....#.#.#.#.....#.#.#....................#.#",
    "#.#.#.##.#.#.###.#.#.#.#.###.#.#.####################.#.#",
    "#.#.#....#.#...#.#.#.#.#...#.#.#......................#.#",
    "#.#.######.###.#.#.#.#.###.#.#.######################.#.#",
    "#.#...........#.#.#.#.....#.#......................#.#.#",
    "#.#############.#.#.#######.######################.#.#",
    "#...............#.#.........#......................#.#.#",
    "###############.#.###########.####################.#.#",
    "#...............#...........#......................#.#",
    "#.#########################.########################.#",
    "#.#.......................#.#......................#.#",
    "#.#.#####################.#.#.####################.#.#",
    "#.#.#...................#.#.#.#..................#.#",
    "#.#.#.#################.#.#.#.#.#################.#.#",
    "#.#.#.#...............#.#.#.#.#.#.................#.#",
    "#.#.#.#.#############.#.#.#.#.#.#.###############.#.#",
    "#.#.#.#.#...........#.#.#.#.#.#.#.#.............#.#",
    "#.#.#.#.#.#########.#.#.#.#.#.#.#.#.###########.#.#",
    "#.#.#.#.#.#.......#.#.#.#.#.#.#.#.#.#.........#.#",
    "#.#.#.#.#.#.#####.#.#.#.#.#.#.#.#.#.#.#######.#.#",
    "#.#.#.#.#.#.#...#.#.#.#.#.#.#.#.#.#.#.#.....#.#.#",
    "#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.###.#.#.#",
    "#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#",
    "#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#",
    "#.........................................................#",
    "#.........................................................#",
    "#.........................................................#",
    "#.........................................................#",
    "#.........................................................#",
    "#.........................................................#",
    "############################################################"
]

# ============================================================
# JOGADOR
# ============================================================

class Jogador:

    def __init__(self):
        self.x = 1.5
        self.y = 1.5
        self.angulo = 0


player = Jogador()

# ============================================================
# JANELA
# ============================================================

janela = tk.Tk()

janela.title("Corra do JãoJão")
janela.resizable(False, False)

canvas = tk.Canvas(
    janela,
    width=LARGURA,
    height=ALTURA,
    bg="black",
    highlightthickness=0
)

canvas.pack()

# ============================================================
# SPRITE
# ============================================================

CAMINHO_SPRITE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "vilão_texture",
    "beta.png"
)

sprite_original = None
sprite_pequeno = None

try:

    sprite_original = tk.PhotoImage(
        file=CAMINHO_SPRITE
    )

    print()
    print("======================================")
    print("BETA.PNG CARREGADO")
    print("======================================")
    print("Caminho:", CAMINHO_SPRITE)
    print(
        "Tamanho:",
        sprite_original.width(),
        "x",
        sprite_original.height()
    )
    print("======================================")
    print()

    sprite_pequeno = sprite_original.subsample(4, 4)

except Exception as erro:

    print()
    print("ERRO AO CARREGAR BETA.PNG")
    print(erro)
    print()

# ============================================================
# TECLAS
# ============================================================

teclas = set()


def pressionar(event):

    tecla = event.keysym.lower()

    teclas.add(tecla)

    if tecla == "r" and game_over:
        reiniciar()


def soltar(event):

    tecla = event.keysym.lower()

    teclas.discard(tecla)


janela.bind("<KeyPress>", pressionar)
janela.bind("<KeyRelease>", soltar)

# ============================================================
# COLISÃO
# ============================================================

def parede(x, y):

    if x < 0 or y < 0:
        return True

    linha = int(y)
    coluna = int(x)

    if linha >= len(MAPA):
        return True

    if coluna >= len(MAPA[linha]):
        return True

    return MAPA[linha][coluna] == "#"


def posicao_livre(x, y, margem=0.20):

    pontos = [
        (x, y),
        (x + margem, y),
        (x - margem, y),
        (x, y + margem),
        (x, y - margem),
        (x + margem, y + margem),
        (x - margem, y - margem),
        (x + margem, y - margem),
        (x - margem, y + margem)
    ]

    for px, py in pontos:

        if parede(px, py):
            return False

    return True

# ============================================================
# ENCONTRAR POSIÇÃO LIVRE
# ============================================================

def encontrar_posicao_livre(distancia_minima=0):

    posicoes = []

    for y in range(1, len(MAPA) - 1):

        for x in range(1, len(MAPA[y]) - 1):

            if MAPA[y][x] != ".":
                continue

            px = x + 0.5
            py = y + 0.5

            if not posicao_livre(
                px,
                py,
                0.20
            ):
                continue

            distancia = math.sqrt(
                (px - player.x) ** 2 +
                (py - player.y) ** 2
            )

            if distancia >= distancia_minima:

                posicoes.append(
                    (px, py)
                )

    if not posicoes:
        return None

    return random.choice(posicoes)

# ============================================================
# JOGADOR
# ============================================================

def posicionar_jogador():

    posicao = encontrar_posicao_livre()

    if posicao is not None:

        player.x = posicao[0]
        player.y = posicao[1]

# ============================================================
# JÃO
# ============================================================

class Jao:

    def __init__(self):

        self.x = 1.5
        self.y = 1.5

        self.ativo = False

        self.velocidade = 0.07


jao = Jao()

# ============================================================
# POSICIONAR JÃO
# ============================================================

def posicionar_jao():

    tentativas = [
        3,
        4,
        5,
        6,
        7
    ]

    for distancia in tentativas:

        x = (
            player.x -
            math.cos(player.angulo) *
            distancia
        )

        y = (
            player.y -
            math.sin(player.angulo) *
            distancia
        )

        if posicao_livre(
            x,
            y,
            0.25
        ):

            jao.x = x
            jao.y = y

            return

    posicao = encontrar_posicao_livre(
        distancia_minima=5
    )

    if posicao is not None:

        jao.x = posicao[0]
        jao.y = posicao[1]

# ============================================================
# VIDAS
# ============================================================

MAX_VIDAS = 3

vidas = MAX_VIDAS

# ============================================================
# ESTAMINA
# ============================================================

ESTAMINA_MAX = 3.0

estamina = ESTAMINA_MAX

DRENAGEM = 1.0
RECUPERACAO = 0.7

# ============================================================
# TEMPO
# ============================================================

TEMPO_ESPERA = 5.0

tempo_espera = TEMPO_ESPERA

game_over = False

# ============================================================
# MOVIMENTO DO JOGADOR
# ============================================================

def mover_jogador(delta):

    global estamina

    correndo = (
        "shift" in teclas
        and
        estamina > 0
    )

    if correndo:

        velocidade = VELOCIDADE_CORRENDO

        estamina -= DRENAGEM * delta

    else:

        velocidade = VELOCIDADE_NORMAL

        estamina += RECUPERACAO * delta

    estamina = max(
        0,
        min(
            ESTAMINA_MAX,
            estamina
        )
    )

    # Câmera

    if "left" in teclas:

        player.angulo -= ROTACAO

    if "right" in teclas:

        player.angulo += ROTACAO

    dx = 0
    dy = 0

    if "w" in teclas:

        dx += math.cos(
            player.angulo
        )

        dy += math.sin(
            player.angulo
        )

    if "s" in teclas:

        dx -= math.cos(
            player.angulo
        )

        dy -= math.sin(
            player.angulo
        )

    if "a" in teclas:

        dx += math.cos(
            player.angulo -
            math.pi / 2
        )

        dy += math.sin(
            player.angulo -
            math.pi / 2
        )

    if "d" in teclas:

        dx += math.cos(
            player.angulo +
            math.pi / 2
        )

        dy += math.sin(
            player.angulo +
            math.pi / 2
        )

    tamanho = math.sqrt(
        dx * dx +
        dy * dy
    )

    if tamanho > 0:

        dx /= tamanho
        dy /= tamanho

    novo_x = (
        player.x +
        dx * velocidade
    )

    novo_y = (
        player.y +
        dy * velocidade
    )

    if posicao_livre(
        novo_x,
        player.y,
        0.20
    ):

        player.x = novo_x

    if posicao_livre(
        player.x,
        novo_y,
        0.20
    ):

        player.y = novo_y

# ============================================================
# MOVIMENTO DO JÃO
# ============================================================

def mover_jao(delta):

    global tempo_espera
    global vidas
    global game_over

    if tempo_espera > 0:

        tempo_espera -= delta

        return

    jao.ativo = True

    dx = player.x - jao.x
    dy = player.y - jao.y

    distancia = math.sqrt(
        dx * dx +
        dy * dy
    )

    if distancia <= 0.01:
        return

    dx /= distancia
    dy /= distancia

    velocidade = jao.velocidade

    novo_x = (
        jao.x +
        dx * velocidade
    )

    novo_y = (
        jao.y +
        dy * velocidade
    )

    if posicao_livre(
        novo_x,
        jao.y,
        0.25
    ):

        jao.x = novo_x

    if posicao_livre(
        jao.x,
        novo_y,
        0.25
    ):

        jao.y = novo_y

    distancia = math.sqrt(
        (player.x - jao.x) ** 2 +
        (player.y - jao.y) ** 2
    )

    if distancia < 0.65:

        vidas -= 1

        if vidas <= 0:

            game_over = True

            return

        posicionar_jogador()

        tempo_espera = 2.0

        jao.ativo = False

        posicionar_jao()

# ============================================================
# RAYCAST
# ============================================================

distancias_paredes = []


def raycast():

    global distancias_paredes

    distancias_paredes = []

    canvas.create_rectangle(
        0,
        0,
        LARGURA,
        ALTURA // 2,
        fill="#171b25",
        outline=""
    )

    canvas.create_rectangle(
        0,
        ALTURA // 2,
        LARGURA,
        ALTURA,
        fill="#303030",
        outline=""
    )

    for raio in range(NUM_RAIOS):

        angulo = (
            player.angulo -
            FOV / 2 +
            FOV *
            raio /
            NUM_RAIOS
        )

        distancia = 0

        while distancia < PROF_MAX:

            rx = (
                player.x +
                math.cos(angulo) *
                distancia
            )

            ry = (
                player.y +
                math.sin(angulo) *
                distancia
            )

            if parede(rx, ry):
                break

            distancia += PASSO_RAY

        distancia_corrigida = (
            distancia *
            math.cos(
                angulo -
                player.angulo
            )
        )

        distancias_paredes.append(
            distancia_corrigida
        )

        altura_parede = (
            700 /
            (
                distancia_corrigida +
                0.001
            )
        )

        brilho = int(
            220 /
            (
                1 +
                distancia_corrigida *
                0.18
            )
        )

        brilho = max(
            25,
            min(
                220,
                brilho
            )
        )

        cor = (
            f"#{brilho:02x}"
            f"{brilho:02x}"
            f"{brilho:02x}"
        )

        x = raio * ESCALA

        y1 = (
            ALTURA / 2 -
            altura_parede / 2
        )

        y2 = (
            ALTURA / 2 +
            altura_parede / 2
        )

        canvas.create_rectangle(
            x,
            y1,
            x + ESCALA + 1,
            y2,
            fill=cor,
            outline=cor
        )

# ============================================================
# DESENHAR JÃO
# ============================================================

def desenhar_jao():

    if not jao.ativo:
        return

    if sprite_pequeno is None:
        return

    dx = jao.x - player.x
    dy = jao.y - player.y

    distancia = math.sqrt(
        dx * dx +
        dy * dy
    )

    if distancia < 0.1:
        return

    angulo = math.atan2(
        dy,
        dx
    )

    diferenca = (
        angulo -
        player.angulo
    )

    while diferenca > math.pi:

        diferenca -= math.pi * 2

    while diferenca < -math.pi:

        diferenca += math.pi * 2

    if abs(diferenca) > FOV / 2:
        return

    tela_x = (
        (
            diferenca +
            FOV / 2
        )
        /
        FOV
        *
        LARGURA
    )

    raio = int(
        tela_x / ESCALA
    )

    raio = max(
        0,
        min(
            NUM_RAIOS - 1,
            raio
        )
    )

    if len(distancias_paredes) > raio:

        distancia_parede = (
            distancias_paredes[raio]
        )

        if distancia > distancia_parede:
            return

    altura_sprite_original = (
        sprite_pequeno.height()
    )

    largura_sprite_original = (
        sprite_pequeno.width()
    )

    proporcao = (
        largura_sprite_original /
        altura_sprite_original
    )

    altura_final = (
        650 /
        (distancia + 0.15)
    )

    altura_final = max(
        80,
        min(
            700,
            altura_final
        )
    )

    largura_final = (
        altura_final *
        proporcao
    )

    y = (
        ALTURA / 2 -
        altura_final / 2
    )

    canvas.create_image(
        tela_x,
        y,
        image=sprite_pequeno,
        anchor="n"
    )

# ============================================================
# MINIMAPA
# ============================================================

def desenhar_minimapa():

    tamanho = 4
    margem = 10

    for y, linha in enumerate(MAPA):

        for x, bloco in enumerate(linha):

            cor = (
                "#555555"
                if bloco == "#"
                else
                "#aaaaaa"
            )

            canvas.create_rectangle(
                margem +
                x * tamanho,

                margem +
                y * tamanho,

                margem +
                x * tamanho +
                tamanho,

                margem +
                y * tamanho +
                tamanho,

                fill=cor,
                outline=""
            )

    # Jogador

    px = (
        margem +
        player.x *
        tamanho
    )

    py = (
        margem +
        player.y *
        tamanho
    )

    canvas.create_oval(
        px - 3,
        py - 3,
        px + 3,
        py + 3,
        fill="blue",
        outline=""
    )

    # Jão

    if jao.ativo:

        jx = (
            margem +
            jao.x *
            tamanho
        )

        jy = (
            margem +
            jao.y *
            tamanho
        )

        canvas.create_oval(
            jx - 3,
            jy - 3,
            jx + 3,
            jy + 3,
            fill="red",
            outline=""
        )

# ============================================================
# HUD
# ============================================================

def desenhar_hud():

    texto = "VIDAS: "

    for i in range(vidas):

        texto += "♥ "

    canvas.create_text(
        20,
        ALTURA - 80,
        text=texto,
        fill="red",
        anchor="w",
        font=(
            "Arial",
            22,
            "bold"
        )
    )

    # Estamina

    x = 20
    y = ALTURA - 45

    largura = 250
    altura = 18

    canvas.create_rectangle(
        x,
        y,
        x + largura,
        y + altura,
        fill="#111111",
        outline="white"
    )

    porcentagem = (
        estamina /
        ESTAMINA_MAX
    )

    canvas.create_rectangle(
        x,
        y,
        x +
        largura *
        porcentagem,
        y + altura,
        fill="#00ff44",
        outline=""
    )

    canvas.create_text(
        x +
        largura / 2,
        y + 9,
        text="ESTAMINA",
        fill="white",
        font=(
            "Arial",
            9,
            "bold"
        )
    )

    if tempo_espera > 0:

        canvas.create_text(
            LARGURA // 2,
            35,
            text=(
                "O JÃOJÃO COMEÇA EM "
                +
                str(
                    math.ceil(
                        tempo_espera
                    )
                )
            ),
            fill="yellow",
            font=(
                "Arial",
                22,
                "bold"
            )
        )

# ============================================================
# GAME OVER
# ============================================================

def desenhar_game_over():

    canvas.create_rectangle(
        0,
        0,
        LARGURA,
        ALTURA,
        fill="black",
        outline=""
    )

    canvas.create_text(
        LARGURA // 2,
        ALTURA // 2 - 70,
        text="GAME OVER",
        fill="red",
        font=(
            "Arial",
            65,
            "bold"
        )
    )

    canvas.create_text(
        LARGURA // 2,
        ALTURA // 2 + 10,
        text="O JÃOJÃO TE PEGOU",
        fill="white",
        font=(
            "Arial",
            20
        )
    )

    canvas.create_text(
        LARGURA // 2,
        ALTURA // 2 + 70,
        text="PRESSIONE R PARA REINICIAR",
        fill="white",
        font=(
            "Arial",
            16,
            "bold"
        )
    )

# ============================================================
# REINICIAR
# ============================================================

def reiniciar():

    global vidas
    global estamina
    global tempo_espera
    global game_over

    vidas = MAX_VIDAS

    estamina = ESTAMINA_MAX

    tempo_espera = TEMPO_ESPERA

    game_over = False

    teclas.clear()

    posicionar_jogador()

    player.angulo = 0

    jao.ativo = False

    posicionar_jao()

    janela.focus_force()

# ============================================================
# LOOP
# ============================================================

ultimo_tempo = time.time()


def atualizar():

    global ultimo_tempo

    agora = time.time()

    delta = (
        agora -
        ultimo_tempo
    )

    ultimo_tempo = agora

    if delta > 0.05:
        delta = 0.05

    canvas.delete("all")

    if not game_over:

        mover_jogador(delta)

        mover_jao(delta)

        raycast()

        desenhar_jao()

        desenhar_minimapa()

        desenhar_hud()

    else:

        desenhar_game_over()

    janela.after(
        16,
        atualizar
    )

# ============================================================
# INICIAR
# ============================================================

posicionar_jogador()

posicionar_jao()

janela.focus_force()

atualizar()

janela.mainloop()