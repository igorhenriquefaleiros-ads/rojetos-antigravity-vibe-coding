# -*- coding: utf-8 -*-
"""
Configurações globais para o jogo de Asteroides.
Contém constantes para tela, física, taxas de spawn e paleta de cores retro/neon.
"""

# ==========================================
# CONFIGURAÇÕES DA TELA E FPS
# ==========================================
LARGURA_TELA = 800
ALTURA_TELA = 600
FPS = 60

# Título do jogo na barra da janela
TITULO_JOGO = "Neon Asteroids - Atari Style 2D"

# ==========================================
# PALETA DE CORES NEON (Retro Arcade)
# ==========================================
# Fundo escuro com um leve tom azulado para parecer uma tela CRT antiga ligada
COR_FUNDO = (10, 10, 18)

# Cores neon brilhantes para desenhar as linhas vetoriais (estilo osciloscópio)
NEON_VERDE = (57, 255, 20)      # Jogador / Nave
NEON_CIANO = (0, 243, 255)      # Lasers / Projéteis
NEON_VERMELHO = (255, 7, 58)    # Asteroides grandes / Alertas
NEON_ROSA = (255, 0, 127)       # Asteroides médios
NEON_LARANJA = (255, 110, 0)    # Asteroides pequenos
NEON_AMARELO = (255, 223, 0)    # Pontuação / Estrelas cadentes
BRANCO = (255, 255, 255)        # Textos e núcleo de explosões
CINZA_ESCURO = (40, 40, 50)     # Linhas secundárias ou elementos inativos

# ==========================================
# PARÂMETROS DO JOGADOR (NAVE)
# ==========================================
JOGADOR_VELOCIDADE = 6
JOGADOR_LARGURA = 36
JOGADOR_ALTURA = 42
TEMPO_RECARGA_TIRO = 200  # Tempo de recarga mínimo em milissegundos entre tiros

# ==========================================
# PARÂMETROS DO PROJÉTIL (LASER)
# ==========================================
LASER_VELOCIDADE = 10
LASER_LARGURA = 4
LASER_ALTURA = 15

# ==========================================
# PARÂMETROS DOS ASTEROIDES
# ==========================================
# Frequência de geração de novos asteroides (em milissegundos)
FRENQUENCIA_SPAWN_ASTEROIDES = 1000

# Velocidades dos asteroides
ASTEROIDE_VEL_MIN = 2
ASTEROIDE_VEL_MAX = 5

# Definições de tamanho dos asteroides (Grande, Médio, Pequeno)
# Usando dicionário para facilitar o comportamento e escala de pontuação
TIPOS_ASTEROIDES = {
    'grande': {
        'raio': 40,
        'pontos': 10,
        'cor': NEON_VERMELHO
    },
    'medio': {
        'raio': 25,
        'pontos': 20,
        'cor': NEON_ROSA
    },
    'pequeno': {
        'raio': 15,
        'pontos': 50,
        'cor': NEON_LARANJA
    }
}

# ==========================================
# CONFIGURAÇÕES VISUAIS EXTRAS (Aesthetic)
# ==========================================
MAX_PARTICULAS = 150   # Limite para evitar lentidão
MAX_ESTRELAS = 60      # Quantidade de estrelas no fundo estrelado parallax
