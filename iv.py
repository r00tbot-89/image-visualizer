import pygame
import sys

pygame.init()

LARGURA_TELA, ALTURA_TELA = 800, 600
tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
pygame.display.set_caption("Visualizador")
relogio = pygame.time.Clock()
fonte = pygame.font.SysFont(None, 24)

foto = pygame.image.load("image.jpg").convert_alpha()
largura_img, altura_img = foto.get_size()

LARGURA_MAX_SURF = 4096
ALTURA_MAX_SURF = 4096
ZOOM_MIN = 0.1
ZOOM_MAX = min(
    10.0,
    LARGURA_MAX_SURF / max(1, largura_img),
    ALTURA_MAX_SURF / max(1, altura_img),
)

arrastando = False
ultimo_mouse_x = 0
ultimo_mouse_y = 0

zoom = 1.0
nova_largura_inicial = max(1, int(largura_img * zoom))
nova_altura_inicial = max(1, int(altura_img * zoom))
posicao = [
    (LARGURA_TELA - nova_largura_inicial) / 2.0,
    (ALTURA_TELA - nova_altura_inicial) / 2.0,
]


def limitar_posicao(pos, tam_img, tam_tela):
    if tam_img <= tam_tela:
        # Mantém centralizada quando menor que a tela
        return (tam_tela - tam_img) / 2.0
    # Quando maior que a tela, impede que as bordas vazem
    minimo = float(tam_tela - tam_img)
    maximo = 0.0
    return max(minimo, min(pos, maximo))


def aplicar_limites(pos, zoom_atual):
    nova_largura = max(1, int(largura_img * zoom_atual))
    nova_altura = max(1, int(altura_img * zoom_atual))
    pos[0] = limitar_posicao(pos[0], nova_largura, LARGURA_TELA)
    pos[1] = limitar_posicao(pos[1], nova_altura, ALTURA_TELA)
    return nova_largura, nova_altura


aplicar_limites(posicao, zoom)

while True:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        # Zoom com o scroll do mouse focado no cursor
        if evento.type == pygame.MOUSEWHEEL:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            zoom_anterior = zoom
            zoom += evento.y * 0.1
            zoom = max(ZOOM_MIN, min(ZOOM_MAX, zoom))

            if zoom != zoom_anterior:
                fator = zoom / zoom_anterior
                posicao[0] = mouse_x - (mouse_x - posicao[0]) * fator
                posicao[1] = mouse_y - (mouse_y - posicao[1]) * fator
                aplicar_limites(posicao, zoom)

        # Resetar zoom e posição centralizada (R)
        if evento.type == pygame.KEYDOWN and evento.key == pygame.K_r:
            zoom = 1.0
            aplicar_limites(posicao, zoom)

        # Mover a imagem com o botao esquerdo (button == 1)
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            arrastando = True
            ultimo_mouse_x, ultimo_mouse_y = evento.pos

        if evento.type == pygame.MOUSEBUTTONUP and evento.button == 1:
            arrastando = False

        if evento.type == pygame.MOUSEMOTION and arrastando:
            mouse_x, mouse_y = evento.pos
            dx = mouse_x - ultimo_mouse_x
            dy = mouse_y - ultimo_mouse_y

            posicao[0] += dx
            posicao[1] += dy
            aplicar_limites(posicao, zoom)

            ultimo_mouse_x = mouse_x
            ultimo_mouse_y = mouse_y

    nova_largura, nova_altura = aplicar_limites(posicao, zoom)
    foto_escalada = pygame.transform.scale(foto, (nova_largura, nova_altura))

    tela.fill((25, 25, 28))
    tela.blit(foto_escalada, (int(posicao[0]), int(posicao[1])))

    texto = fonte.render(
        f"Zoom: {zoom * 100:.0f}% | Scroll: zoom | Botao esquerdo: arrastar | R: resetar",
        True,
        (230, 230, 230),
    )
    tela.blit(texto, (10, 20))

    pygame.display.flip()
    relogio.tick(60)
