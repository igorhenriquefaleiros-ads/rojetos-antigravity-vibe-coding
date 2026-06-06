# -*- coding: utf-8 -*-
"""
Ponto de entrada principal do jogo de Asteroides.
Gerencia os estados de jogo, colisões, renderização e efeitos especiais (Starfield, CRT, Screen Shake).
"""

import sys
import pygame
import random
from config import *
from sprites import Player, Asteroid, Particle

# ==========================================
# CONSTANTES DE ESTADOS DO JOGO
# ==========================================
MENU = "MENU"
JOGANDO = "JOGANDO"
GAME_OVER = "GAME_OVER"

# ==========================================
# INICIALIZAÇÃO DO PYGAME E TELA
# ==========================================
pygame.init()
# Opcional: inicializa o mixer de áudio (se quisermos efeitos sonoros no futuro)
pygame.mixer.init()

# Cria a tela de exibição
tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
pygame.display.set_caption(TITULO_JOGO)
relogio = pygame.time.Clock()

# Inicializa fontes
font_titulo = pygame.font.SysFont("Courier New", 48, bold=True)
font_subtitulo = pygame.font.SysFont("Courier New", 20)
font_ui = pygame.font.SysFont("Courier New", 24, bold=True)

# ==========================================
# ESTADOS E VARIÁVEIS DO JOGO
# ==========================================
estado_atual = MENU
pontuacao = 0
ultimo_spawn_asteroide = pygame.time.get_ticks()

# Efeito de trepidação da tela (Screen Shake)
shake_intensidade = 0
shake_duracao = 0

# ==========================================
# GRUPOS DE SPRITES
# ==========================================
grupo_jogadores = pygame.sprite.GroupSingle()
grupo_lasers = pygame.sprite.Group()
grupo_asteroides = pygame.sprite.Group()
grupo_particulas = pygame.sprite.Group()

# ==========================================
# SISTEMA DE ESTRELAS PARALLAX (Fundo)
# ==========================================
estrelas = []
for _ in range(MAX_ESTRELAS):
    estrelas.append({
        'x': random.randint(0, LARGURA_TELA),
        'y': random.randint(0, ALTURA_TELA),
        'velocidade': random.uniform(0.5, 2.5),
        'tamanho': random.randint(1, 3),
        'cor': random.choice([NEON_AMARELO, BRANCO, NEON_CIANO])
    })

def atualizar_e_desenhar_estrelas(surface):
    """Atualiza a posição das estrelas criando um efeito de profundidade (parallax)."""
    for estrela in estrelas:
        # Move a estrela para baixo com base em sua velocidade individual
        estrela['y'] += estrela['velocidade']
        
        # Se passar do fundo, reposiciona no topo
        if estrela['y'] > ALTURA_TELA:
            estrela['y'] = 0
            estrela['x'] = random.randint(0, LARGURA_TELA)
            
        # Desenha a estrela com sua cor e brilho neon suave (círculo pequeno)
        pygame.draw.circle(surface, estrela['cor'], (int(estrela['x']), int(estrela['y'])), estrela['tamanho'])

# ==========================================
# EFEITOS ESPECIAIS VISUAIS (CRT & Screen Shake)
# ==========================================
def desenhar_scanlines_crt(surface):
    """Desenha linhas horizontais pretas semitransparentes para simular uma tela CRT de tubo."""
    for y in range(0, ALTURA_TELA, 4):
        # Desenha uma linha de 1 pixel de altura cobrindo a largura da tela com opacidade leve
        linha_opaca = pygame.Surface((LARGURA_TELA, 1), pygame.SRCALPHA)
        linha_opaca.fill((0, 0, 0, 55))  # Preto com alpha ~21%
        surface.blit(linha_opaca, (0, y))

def aplicar_screen_shake():
    """Gera valores de deslocamento temporários para tremer a tela em explosões."""
    global shake_duracao, shake_intensidade
    if shake_duracao > 0:
        offset_x = random.randint(-shake_intensidade, shake_intensidade)
        offset_y = random.randint(-shake_intensidade, shake_intensidade)
        shake_duracao -= 1
        return offset_x, offset_y
    return 0, 0

def disparar_shake(intensidade, duracao):
    """Ativa o efeito de screen shake."""
    global shake_intensidade, shake_duracao
    shake_intensidade = intensidade
    shake_duracao = duracao

# ==========================================
# CRIADORES DE EXPLOSÕES
# ==========================================
def criar_explosao(x, y, cor, quantidade=15):
    """Gera um conjunto de partículas para simular uma explosão de neon."""
    for _ in range(quantidade):
        grupo_particulas.add(Particle(x, y, cor))
        # Adiciona algumas partículas brancas no núcleo para maior realismo de brilho
        if random.random() > 0.6:
            grupo_particulas.add(Particle(x, y, BRANCO))

# ==========================================
# SISTEMA DE RESET
# ==========================================
def iniciar_novo_jogo():
    """Reseta o estado das variáveis e grupos de sprites para iniciar uma nova partida."""
    global pontuacao, estado_atual, ultimo_spawn_asteroide
    pontuacao = 0
    estado_atual = JOGANDO
    ultimo_spawn_asteroide = pygame.time.get_ticks()
    
    # Limpa todos os grupos antigos
    grupo_jogadores.empty()
    grupo_lasers.empty()
    grupo_asteroides.empty()
    grupo_particulas.empty()
    
    # Cria a nave do jogador e adiciona ao grupo
    nave_jogador = Player()
    grupo_jogadores.add(nave_jogador)

# ==========================================
# RENDERIZADORES DE MENUS (UI)
# ==========================================
def desenhar_menu(surface):
    """Desenha a tela de menu inicial com visual neon arcade."""
    # Título do jogo com sombra de neon duplo
    texto_titulo_shadow = font_titulo.render("NEON ASTEROIDS", True, NEON_VERMELHO)
    texto_titulo = font_titulo.render("NEON ASTEROIDS", True, BRANCO)
    
    # Efeito oscilante neon no título (piscar sutil baseado nos milissegundos)
    agora = pygame.time.get_ticks()
    cor_pisca = NEON_VERDE if (agora // 400) % 2 == 0 else NEON_CIANO
    
    texto_subtitulo = font_subtitulo.render("PRESSIONE [ENTER] PARA INICIAR", True, cor_pisca)
    
    instrucoes_1 = font_subtitulo.render("SETAS ou A/D: Mover Nave", True, BRANCO)
    instrucoes_2 = font_subtitulo.render("ESPAÇO: Atirar Laser", True, BRANCO)
    instrucoes_3 = font_subtitulo.render("ESC: Sair do Jogo", True, NEON_AMARELO)
    
    # Posicionamento centralizado na tela
    surface.blit(texto_titulo_shadow, (LARGURA_TELA // 2 - texto_titulo.get_width() // 2 + 3, 153))
    surface.blit(texto_titulo, (LARGURA_TELA // 2 - texto_titulo.get_width() // 2, 150))
    
    surface.blit(texto_subtitulo, (LARGURA_TELA // 2 - texto_subtitulo.get_width() // 2, 280))
    
    surface.blit(instrucoes_1, (LARGURA_TELA // 2 - instrucoes_1.get_width() // 2, 380))
    surface.blit(instrucoes_2, (LARGURA_TELA // 2 - instrucoes_2.get_width() // 2, 410))
    surface.blit(instrucoes_3, (LARGURA_TELA // 2 - instrucoes_3.get_width() // 2, 440))
    
    # Rodapé retrô
    creditos = font_subtitulo.render("ATARI 2D REMAKE - 2026", True, CINZA_ESCURO)
    surface.blit(creditos, (LARGURA_TELA // 2 - creditos.get_width() // 2, 530))

def desenhar_game_over(surface):
    """Desenha a tela de Game Over mostrando a pontuação obtida."""
    # Textos da tela de Game Over
    texto_titulo = font_titulo.render("FIM DE JOGO", True, NEON_VERMELHO)
    texto_pontos = font_ui.render(f"PONTUAÇÃO FINAL: {pontuacao}", True, NEON_AMARELO)
    
    agora = pygame.time.get_ticks()
    cor_pisca = BRANCO if (agora // 300) % 2 == 0 else CINZA_ESCURO
    texto_reiniciar = font_subtitulo.render("PRESSIONE [ENTER] PARA REINICIAR", True, cor_pisca)
    texto_voltar = font_subtitulo.render("PRESSIONE [ESC] PARA O MENU", True, BRANCO)
    
    # Posicionamento centralizado
    surface.blit(texto_titulo, (LARGURA_TELA // 2 - texto_titulo.get_width() // 2, 180))
    surface.blit(texto_pontos, (LARGURA_TELA // 2 - texto_pontos.get_width() // 2, 270))
    surface.blit(texto_reiniciar, (LARGURA_TELA // 2 - texto_reiniciar.get_width() // 2, 370))
    surface.blit(texto_voltar, (LARGURA_TELA // 2 - texto_voltar.get_width() // 2, 410))

# ==========================================
# LOOP PRINCIPAL DO JOGO
# ==========================================
rodando = True

while rodando:
    # Cria uma superfície temporária para aplicar o screen shake se necessário
    superficie_jogo = pygame.Surface((LARGURA_TELA, ALTURA_TELA))
    superficie_jogo.fill(COR_FUNDO)
    
    # 1. ATUALIZAR FUNDO ESTRELADO (Em todos os estados)
    atualizar_e_desenhar_estrelas(superficie_jogo)
    
    # ==========================================
    # CAPTURA DE EVENTOS DO TECLADO E JANELA
    # ==========================================
    for evento in pygame.event.get():
        # Fechar janela
        if evento.type == pygame.QUIT:
            rodando = False
            
        elif evento.type == pygame.KEYDOWN:
            # Sair do jogo com ESC em menus
            if evento.key == pygame.K_ESCAPE:
                if estado_atual == MENU:
                    rodando = False
                elif estado_atual == GAME_OVER:
                    estado_atual = MENU
                elif estado_atual == JOGANDO:
                    estado_atual = MENU  # Retorna ao menu se pausar/abortar
                    
            # Inicializar ou reiniciar jogo com ENTER/RETURN
            elif evento.key == pygame.K_RETURN:
                if estado_atual == MENU or estado_atual == GAME_OVER:
                    iniciar_novo_jogo()
                    
            # Disparo de lasers (apenas jogando)
            elif evento.key == pygame.K_SPACE:
                if estado_atual == JOGANDO:
                    nave = grupo_jogadores.sprite
                    if nave:
                        nave.atirar(grupo_lasers)

    # ==========================================
    # ATUALIZAÇÃO DA LÓGICA DE ACORDO COM O ESTADO
    # ==========================================
    if estado_atual == JOGANDO:
        nave = grupo_jogadores.sprite
        
        # 1. ATUALIZAÇÃO DE SPRITES
        grupo_jogadores.update()
        grupo_lasers.update()
        grupo_asteroides.update()
        grupo_particulas.update()
        
        # 2. SPAWN DE ASTEROIDES (Baseado no tempo)
        agora = pygame.time.get_ticks()
        if agora - ultimo_spawn_asteroide >= FRENQUENCIA_SPAWN_ASTEROIDES:
            ultimo_spawn_asteroide = agora
            grupo_asteroides.add(Asteroid())
            
        # 3. DETECÇÃO E PROCESSAMENTO DE COLISÕES
        
        # A) Projétil vs Asteroides (Destruição dos dois)
        # Usamos collide_mask para colisão com precisão de pixels (vetores irregulares)
        colisoes_lasers = pygame.sprite.groupcollide(
            grupo_lasers, grupo_asteroides, True, True, pygame.sprite.collide_mask
        )
        
        for laser, asteroides_atingidos in colisoes_lasers.items():
            for asteroide in asteroides_atingidos:
                # Soma a pontuação do respectivo tamanho
                pontuacao += asteroide.pontos
                
                # Dispara efeito de screen shake sutil para destruição
                disparar_shake(4, 8)
                
                # Gera explosão de partículas com a cor neon do asteroide atingido
                criar_explosao(asteroide.rect.centerx, asteroide.rect.centery, asteroide.cor, 15)
                
        # B) Asteroides vs Nave do Jogador (Game Over)
        if nave:
            colisoes_nave = pygame.sprite.spritecollide(
                nave, grupo_asteroides, True, pygame.sprite.collide_mask
            )
            if colisoes_nave:
                # Efeito visual de grande explosão na nave do jogador
                criar_explosao(nave.rect.centerx, nave.rect.centery, NEON_VERDE, 35)
                # Trepidação forte na tela
                disparar_shake(12, 25)
                # Remove o jogador
                nave.kill()
                # Transiciona estado para Game Over
                estado_atual = GAME_OVER
                
        # C) Asteroides chegam ao fundo da tela (Game Over)
        for asteroide in grupo_asteroides:
            if asteroide.rect.bottom >= ALTURA_TELA:
                # Cria efeito de faísca na base da tela onde o asteroide caiu
                criar_explosao(asteroide.rect.centerx, ALTURA_TELA - 5, asteroide.cor, 10)
                disparar_shake(10, 15)
                # O jogo acaba
                estado_atual = GAME_OVER
                break

        # 4. DESENHO DOS SPRITES NA TELA DO JOGO
        grupo_lasers.draw(superficie_jogo)
        grupo_asteroides.draw(superficie_jogo)
        grupo_jogadores.draw(superficie_jogo)
        grupo_particulas.draw(superficie_jogo)
        
        # 5. EXIBE A PONTUAÇÃO (Canto Superior Esquerdo)
        texto_pontos = font_ui.render(f"SCORE: {pontuacao:05d}", True, NEON_AMARELO)
        superficie_jogo.blit(texto_pontos, (20, 20))
        
    elif estado_atual == MENU:
        # Se estiver no menu, atualiza apenas partículas se houverem, e desenha o menu
        grupo_particulas.update()
        grupo_particulas.draw(superficie_jogo)
        desenhar_menu(superficie_jogo)
        
    elif estado_atual == GAME_OVER:
        # Se for fim de jogo, desenha estado final
        grupo_particulas.update()
        grupo_particulas.draw(superficie_jogo)
        desenhar_game_over(superficie_jogo)

    # ==========================================
    # RENDERIZAÇÃO FINAL COM EFEITOS
    # ==========================================
    # Aplica efeito CRT de scanlines
    desenhar_scanlines_crt(superficie_jogo)
    
    # Aplica o Screen Shake antes de blitar na tela principal
    offset_x, offset_y = aplicar_screen_shake()
    
    # Limpa e desenha na tela real com o deslocamento da trepidação
    tela.fill((0, 0, 0))
    tela.blit(superficie_jogo, (offset_x, offset_y))
    
    # Atualiza o frame da tela física
    pygame.display.flip()
    
    # Mantém a constância do FPS planejado (60 quadros)
    relogio.tick(FPS)

# Finaliza a execução do Pygame
pygame.quit()
sys.exit()
