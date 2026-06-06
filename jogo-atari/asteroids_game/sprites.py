# -*- coding: utf-8 -*-
"""
Sprites do jogo de Asteroides.
Contém as classes para a Nave do Jogador, Projéteis, Asteroides procedimentais e Partículas de explosão.
"""

import pygame
import random
import math
from config import *

# ==========================================
# CLASSE DO JOGADOR (NAVE)
# ==========================================
class Player(pygame.sprite.Sprite):
    """
    Representa a nave controlada pelo jogador.
    Pode se mover horizontalmente e disparar lasers.
    """
    def __init__(self):
        super().__init__()
        # Dimensões da nave
        self.width = JOGADOR_LARGURA
        self.height = JOGADOR_ALTURA
        
        # Cria uma superfície transparente para a nave
        # Usamos SRCALPHA para suportar canal alfa de transparência
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        
        # Posiciona a nave centralizada na parte inferior da tela
        self.rect.centerx = LARGURA_TELA // 2
        self.rect.bottom = ALTURA_TELA - 30
        
        # Define a geometria vetorial da nave (pontos locais relativos à superfície)
        # Formato de ponta de seta clássico do Atari Asteroids
        self.pontos_nave = [
            (self.width // 2, 0),                       # Nariz da nave
            (self.width, self.height - 5),              # Asa direita traseira
            (self.width // 2, self.height - 12),         # Recuo central traseiro
            (0, self.height - 5)                        # Asa esquerda traseira
        ]
        
        # Desenha a nave uma vez inicial
        self.desenhar_nave()
        
        # Cria máscara de colisão para detecção de pixel perfeito
        self.mask = pygame.mask.from_surface(self.image)
        
        # Controle de disparo
        self.ultimo_tiro = pygame.time.get_ticks()

    def desenhar_nave(self):
        """Desenha a nave com estilo vetorial neon (efeito glow duplo)."""
        self.image.fill((0, 0, 0, 0))  # Limpa com transparência
        
        # 1. Desenha o efeito glow externo (linha verde neon mais grossa e suave)
        pygame.draw.polygon(self.image, NEON_VERDE, self.pontos_nave, 4)
        
        # 2. Desenha o núcleo brilhante interno (linha branca fina)
        # Criamos um deslocamento pequeno para fazer as linhas internas
        pontos_internos = []
        for px, py in self.pontos_nave:
            # Move os pontos levemente em direção ao centro do sprite para a linha interna
            cx, cy = self.width // 2, self.height // 2
            dx = cx - px
            dy = cy - py
            # Desloca 15% em direção ao centro
            n_x = px + dx * 0.15
            n_y = py + dy * 0.15
            pontos_internos.append((n_x, n_y))
            
        pygame.draw.polygon(self.image, BRANCO, pontos_internos, 1)

    def update(self):
        """Atualiza a posição da nave com base nas teclas pressionadas."""
        teclas = pygame.key.get_pressed()
        
        # Movimentação para a esquerda
        if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
            self.rect.x -= JOGADOR_VELOCIDADE
        # Movimentação para a direita
        if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
            self.rect.x += JOGADOR_VELOCIDADE
            
        # Limita a nave dentro dos limites laterais da tela
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > LARGURA_TELA:
            self.rect.right = LARGURA_TELA

    def atirar(self, grupo_lasers):
        """Dispara um laser se o tempo de recarga foi respeitado."""
        agora = pygame.time.get_ticks()
        if agora - self.ultimo_tiro >= TEMPO_RECARGA_TIRO:
            self.ultimo_tiro = agora
            # O laser é gerado na ponta (nariz) da nave
            ponta_x = self.rect.centerx
            ponta_y = self.rect.top
            laser = Laser(ponta_x, ponta_y)
            grupo_lasers.add(laser)


# ==========================================
# CLASSE DO PROJÉTIL (LASER)
# ==========================================
class Laser(pygame.sprite.Sprite):
    """
    Representa o laser disparado pelo jogador.
    Move-se apenas verticalmente para cima.
    """
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((LASER_LARGURA, LASER_ALTURA), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        
        # Desenha o laser (neon ciano com núcleo branco)
        self.image.fill((0, 0, 0, 0))
        # Linha externa neon
        pygame.draw.rect(self.image, NEON_CIANO, [0, 0, LASER_LARGURA, LASER_ALTURA])
        # Núcleo branco no centro
        pygame.draw.line(self.image, BRANCO, (LASER_LARGURA//2, 2), (LASER_LARGURA//2, LASER_ALTURA-2), 1)
        
        # Máscara para colisão pixel-perfect
        self.mask = pygame.mask.from_surface(self.image)

    def update(self):
        """Move o laser para cima e destrói se sair da tela."""
        self.rect.y -= LASER_VELOCIDADE
        if self.rect.bottom < 0:
            self.kill()


# ==========================================
# CLASSE DO ASTEROIDE (INIMIGO)
# ==========================================
class Asteroid(pygame.sprite.Sprite):
    """
    Representa os asteroides gerados no topo.
    Possui forma geométrica rochosa procedimental, tamanho e rotação dinâmicos.
    """
    def __init__(self):
        super().__init__()
        
        # Escolhe aleatoriamente o tipo de asteroide (grande, médio ou pequeno)
        self.tipo = random.choice(['grande', 'medio', 'pequeno'])
        config_ast = TIPOS_ASTEROIDES[self.tipo]
        
        self.raio = config_ast['raio']
        self.pontos = config_ast['pontos']
        self.cor = config_ast['cor']
        
        # Tamanho da caixa delimitadora do sprite
        self.diametro = self.raio * 2 + 10  # Margem para rotação sem cortar
        self.image = pygame.Surface((self.diametro, self.diametro), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        
        # Posiciona aleatoriamente no eixo X, logo acima da tela
        self.rect.x = random.randint(0, LARGURA_TELA - self.diametro)
        self.rect.bottom = 0
        
        # Velocidade descendente constante (asteroides menores são um pouco mais rápidos)
        variacao_velocidade = random.uniform(0.5, 1.5)
        bonus_velocidade_tamanho = 1.5 if self.tipo == 'pequeno' else (1.0 if self.tipo == 'medio' else 0.7)
        self.velocidade_y = random.randint(ASTEROIDE_VEL_MIN, ASTEROIDE_VEL_MAX) * bonus_velocidade_tamanho * variacao_velocidade
        
        # Geração procedimental da forma rochosa
        # Criamos vértices com distâncias variadas do centro
        self.vertices_originais = []
        num_pontos = random.randint(8, 12)  # Quantidade de quinas do asteroide
        for i in range(num_pontos):
            angulo = i * (2 * math.pi / num_pontos)
            # Adiciona irregularidade ao raio de cada vértice
            distancia = self.raio * random.uniform(0.75, 1.2)
            vx = self.diametro // 2 + distancia * math.cos(angulo)
            vy = self.diametro // 2 + distancia * math.sin(angulo)
            self.vertices_originais.append((vx, vy))
            
        # Parâmetros de rotação (spin)
        self.angulo_atual = 0.0
        self.velocidade_rotacao = random.uniform(-3.0, 3.0)  # Graus por frame
        
        # Primeira renderização
        self.atualizar_desenho()
        
    def atualizar_desenho(self):
        """Rotaciona os vértices geometricamente e desenha a forma rochosa neon."""
        self.image.fill((0, 0, 0, 0))  # Limpa o sprite
        
        # Centro do sprite
        cx = self.diametro // 2
        cy = self.diametro // 2
        
        # Converte ângulo para radianos
        rad = math.radians(self.angulo_atual)
        cos_a = math.cos(rad)
        sin_a = math.sin(rad)
        
        # Calcula vértices rotacionados em relação ao centro
        vertices_rotacionados = []
        for vx, vy in self.vertices_originais:
            # Desloca para a origem (0, 0)
            dx = vx - cx
            dy = vy - cy
            # Aplica matriz de rotação
            rx = dx * cos_a - dy * sin_a
            ry = dx * sin_a + dy * cos_a
            # Desloca de volta ao centro do sprite
            vertices_rotacionados.append((cx + rx, cy + ry))
            
        # Desenha contorno neon do asteroide
        pygame.draw.polygon(self.image, self.cor, vertices_rotacionados, 3)
        
        # Linha interna de detalhe/brilho branco para efeito premium retro
        vertices_internos = []
        for vx, vy in vertices_rotacionados:
            dx = cx - vx
            dy = cy - vy
            # Linha interna um pouco menor
            ix = vx + dx * 0.2
            iy = vy + dy * 0.2
            vertices_internos.append((ix, iy))
        
        pygame.draw.polygon(self.image, BRANCO, vertices_internos, 1)
        
        # Recria máscara de colisão após atualizar rotação
        self.mask = pygame.mask.from_surface(self.image)

    def update(self):
        """Move o asteroide para baixo, rotaciona e destrói ao sair da tela."""
        self.rect.y += self.velocidade_y
        
        # Aplica rotação apenas se houver velocidade
        if self.velocidade_rotacao != 0:
            self.angulo_atual = (self.angulo_atual + self.velocidade_rotacao) % 360
            self.atualizar_desenho()
            
        # Destrói o asteroide se passar do fundo da tela
        if self.rect.top > ALTURA_TELA:
            self.kill()


# ==========================================
# CLASSE DE PARTÍCULA (EFEITO EXPLOSÃO)
# ==========================================
class Particle(pygame.sprite.Sprite):
    """
    Representa uma pequena partícula cintilante para criar efeitos de explosão.
    Funde-se com a física simples, reduzindo de tamanho e brilhando até sumir.
    """
    def __init__(self, x, y, cor):
        super().__init__()
        self.cor = cor
        self.raio = random.randint(2, 4)
        
        # Cria a imagem da partícula
        self.image = pygame.Surface((self.raio * 2, self.raio * 2), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        
        # Física da partícula: velocidade vetorial aleatória
        angulo = random.uniform(0, 2 * math.pi)
        velocidade = random.uniform(1.0, 5.0)
        self.vel_x = math.cos(angulo) * velocidade
        self.vel_y = math.sin(angulo) * velocidade
        
        # Posição em ponto flutuante para movimentação suave
        self.pos_x = float(x)
        self.pos_y = float(y)
        
        # Tempo de vida em frames
        self.vida_maxima = random.randint(15, 30)
        self.vida_restante = self.vida_maxima
        
        self.desenhar()

    def desenhar(self):
        """Desenha a partícula com transparência proporcional à vida restante."""
        self.image.fill((0, 0, 0, 0))
        # Calcula opacidade (alpha) diminuindo conforme morre
        alpha = int((self.vida_restante / self.vida_maxima) * 255)
        
        # Desenha a partícula (cor neon original ou branca no centro)
        cor_com_alfa = (self.cor[0], self.cor[1], self.cor[2], alpha)
        pygame.draw.circle(self.image, cor_com_alfa, (self.raio, self.raio), self.raio)

    def update(self):
        """Atualiza a física e ciclo de vida da partícula."""
        self.vida_restante -= 1
        if self.vida_restante <= 0:
            self.kill()
        else:
            # Aplica movimento
            self.pos_x += self.vel_x
            self.pos_y += self.vel_y
            self.rect.centerx = int(self.pos_x)
            self.rect.centery = int(self.pos_y)
            
            # Redesenha com nova opacidade
            self.desenhar()
