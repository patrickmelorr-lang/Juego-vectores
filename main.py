
"""
===================================================================================================
                  DETECCIÓN DE ENEMIGOS CON VECTORES Y ÁLGEBRA LINEAL v4.5
===================================================================================================
  Un simulador lúdico-pedagógico avanzado diseñado para conectar la matemática abstracta
  con las mecánicas reales del desarrollo de videojuegos.

  SISTEMA PEDAGÓGICO E INMERSIÓN MATEMÁTICA EN TIEMPO REAL:
  ---------------------------------------------------------
  1. Vectores de Posición Relativa: V_relativa = P_enemigo - P_jugador.
  2. Módulo e Inclinación en Pantalla: Muestra dinámica de ||V|| y Ángulo Theta sobre el mapa.
  3. Descomposición Rectangular: Visualización de componentes i_hat y j_hat en el HUD lateral.
  4. Producto Punto (Dot Product): V_dir • V_rel para FOV (Campo de visión).
  5. Telemetría de la IA: El bot revela sus cálculos vectoriales en vivo sobre el área de juego.

  CONTROLES INDEPENDIENTES:
  -------------------------
  - JUGADOR 1: Flechas Dirección | Disparo: ENTER o CLICK MOUSE | Armas: [7, 8, 9, 0, -, =]
  - JUGADOR 2: Teclas W, A, S, D | Disparo: Tecla K             | Armas: [1, 2, 3, 4, 5, 6]
===================================================================================================
"""

import pygame
import numpy as np
import math
import sys
import random
import json
import os

# =============================================================================
# CONFIGURACIÓN GENERAL Y ENTORNO GLOBAL
# =============================================================================
SCREEN_W = 1350  
SCREEN_H = 720
GAME_W   = 1000  
UI_W     = 350   

C = {
    "bg_dark":      (10, 10, 24),
    "bg_ui":        (14, 14, 32),
    "ui_border":    (40, 42, 74),
    "white":        (245, 247, 250),
    "black":        (5, 5, 12),
    "red":          (248, 113, 113),
    "green":        (74, 222, 128),
    "blue":         (96, 165, 250),
    "yellow":       (250, 204, 21),
    "cyan":         (34, 211, 238),
    "magenta":      (232, 121, 249),
    "orange":       (251, 146, 60),
    "purple":       (129, 140, 248),
    "muted":        (148, 163, 184),
    "grid":         (22, 25, 48),
    "ice":          (186, 230, 253),
    "lava":         (239, 68, 68)
}

BIOMES = {
    1: {"name": "PRADERA VECTORIAL FRACTAL",  "bg": (10, 22, 15), "accent": C["green"], "theme": "nature"},
    2: {"name": "DESIERTO CARDINAL ASIMÉTRICO", "bg": (26, 18, 12), "accent": C["orange"], "theme": "sand"},
    3: {"name": "PÁRAMO DE CERO KELVIN",        "bg": (8, 18, 28),  "accent": C["cyan"], "theme": "ice"},
    4: {"name": "FOSA VOLCÁNICA POLIGONAL",     "bg": (22, 8, 8),   "accent": C["red"], "theme": "fire"},
    5: {"name": "BOSQUE DE MATRICES PROFUNDAS", "bg": (6, 16, 12),  "accent": C["purple"], "theme": "forest"},
    6: {"name": "EL VACÍO ABSOLUTO",           "bg": (4, 4, 8),    "accent": C["magenta"], "theme": "void"}
}

WEAPONS = {
    1: {"name": "Espada Sónica",   "damage": 35, "range": 125, "arc": 1.10, "cd": 0.35, "color": C["green"],   "pierce": True,  "desc": "Corte en abanico angular."},
    2: {"name": "Arco de Hielo",   "damage": 20, "range": 360, "arc": 0.15, "cd": 0.50, "color": C["cyan"],    "pierce": False, "desc": "Congela e inercia reducida."},
    3: {"name": "Onda Mágica",     "damage": 15, "range": 165, "arc": 3.15, "cd": 0.80, "color": C["magenta"], "pierce": True,  "desc": "Expansión radial total 360°."},
    4: {"name": "Lanza de Plasma",  "damage": 50, "range": 230, "arc": 0.08, "cd": 0.60, "color": C["orange"],  "pierce": True,  "desc": "Perforación lineal concentrada."},
    5: {"name": "Rayo Encadenado", "damage": 25, "range": 290, "arc": 0.40, "cd": 0.75, "color": C["yellow"],  "pierce": True,  "desc": "Salto al vecino más próximo."},
    6: {"name": "Bomba Vectorial",  "damage": 60, "range": 210, "arc": 3.15, "cd": 1.20, "color": C["red"],     "pierce": True,  "desc": "Explosión por dispersión radial."}
}

# MAPEO DE CONTROLES SEGUROS DE TECLADO PARA PYGAME
J1_WEAPON_KEYS = [pygame.K_7, pygame.K_8, pygame.K_9, pygame.K_0, pygame.K_MINUS, pygame.K_EQUALS]
J2_WEAPON_KEYS = [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5, pygame.K_6]

# =============================================================================
# GESTOR DE AUDIO PROCEDURAL (SÍNTESIS POR NUMPY)
# =============================================================================
class SoundManager:
    def __init__(self):
        self.enabled = True
        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
        except Exception:
            self.enabled = False

    def make_sound(self, freq=440, duration=0.1, wave_type="sine", volume=0.5):
        if not self.enabled: return None
        sample_rate = 22050
        n_samples = int(sample_rate * duration)
        t = np.linspace(0, duration, n_samples, endpoint=False)
        
        if wave_type == "sine":
            data = np.sin(2 * np.pi * freq * t)
        elif wave_type == "square":
            data = np.sign(np.sin(2 * np.pi * freq * t))
        elif wave_type == "noise":
            data = np.random.uniform(-1, 1, n_samples)
        else:
            data = np.sin(2 * np.pi * freq * t)

        fade = np.exp(-3.5 * t / duration)
        data = data * fade * volume * 32767
        try:
            return pygame.sndarray.make_sound(data.astype(np.int16))
        except Exception:
            return None

    def play_sweep(self, f_start, f_end, duration=0.15, wave_type="sine", volume=0.4):
        if not self.enabled: return
        sample_rate = 22050
        n_samples = int(sample_rate * duration)
        t = np.linspace(0, duration, n_samples, endpoint=False)
        freqs = np.linspace(f_start, f_end, n_samples)
        data = np.sin(2 * np.pi * freqs * t)
        if wave_type == "square": data = np.sign(data)
        fade = np.exp(-2.5 * t / duration)
        data = data * fade * volume * 32767
        try:
            snd = pygame.sndarray.make_sound(data.astype(np.int16))
            snd.play()
        except Exception:
            pass

    def play(self, freq=440, duration=0.1, wave_type="sine", volume=0.5):
        snd = self.make_sound(freq, duration, wave_type, volume)
        if snd: snd.play()

snd_mgr = SoundManager()

# =============================================================================
# ARQUITECTURA GRÁFICA PROCEDURAL AVANZADA (ADORNOS, ÁRBOLES Y PARALLAX)
# =============================================================================
class BackgroundParallax:
    """Genera capas poligonales montañosas distantes que reaccionan con un factor de escala inverso."""
    def __init__(self):
        self.layers = []
        # Capa lejana (Montañas majestuosas lentas)
        layer_1 = []
        cx = 0
        while cx < GAME_W + 100:
            w = random.randint(120, 240)
            h = random.randint(80, 180)
            layer_1.append((cx, h, w))
            cx += w - 20
        # Capa cercana (Cumbres medianas un poco más rápidas)
        layer_2 = []
        cx = 0
        while cx < GAME_W + 100:
            w = random.randint(80, 160)
            h = random.randint(40, 95)
            layer_2.append((cx, h, w))
            cx += w - 15
        self.layers = [layer_1, layer_2]

    def draw(self, surface, p_pos, theme_color):
        # El desplazamiento es inducido por la posición del personaje (Efecto Cámara de Profundidad)
        px = p_pos[0] if p_pos is not None else GAME_W // 2
        
        # Dibujar Capa 1 (Más lejana)
        c1 = (max(5, theme_color[0]//3), max(5, theme_color[1]//3), max(5, theme_color[2]//3))
        dx1 = -(px * 0.05) % GAME_W
        for cx, h, w in self.layers[0]:
            pts = [
                (cx + dx1, SCREEN_H),
                (cx + w//2 + dx1, SCREEN_H - h),
                (cx + w + dx1, SCREEN_H),
                # Envoltura en espejo para evitar huecos en el scroll infinito
                (cx + dx1 - GAME_W, SCREEN_H),
                (cx + w//2 + dx1 - GAME_W, SCREEN_H - h),
                (cx + w + dx1 - GAME_W, SCREEN_H)
            ]
            pygame.draw.polygon(surface, c1, pts[:3])
            pygame.draw.polygon(surface, c1, pts[3:])

        # Dibujar Capa 2 (Mediana)
        c2 = (max(8, theme_color[0]//2), max(8, theme_color[1]//2), max(8, theme_color[2]//2))
        dx2 = -(px * 0.12) % GAME_W
        for cx, h, w in self.layers[1]:
            pts = [
                (cx + dx2, SCREEN_H),
                (cx + w//2 + dx2, SCREEN_H - h),
                (cx + w + dx2, SCREEN_H),
                (cx + dx2 - GAME_W, SCREEN_H),
                (cx + w//2 + dx2 - GAME_W, SCREEN_H - h),
                (cx + w + dx2 - GAME_W, SCREEN_H)
            ]
            pygame.draw.polygon(surface, c2, pts[:3])
            pygame.draw.polygon(surface, c2, pts[3:])

class AdvancedBiomeDecor:
    """Renderizador procedural de props botánicos estructurados complejos mediante geometría matemática."""
    def __init__(self, theme):
        self.theme = theme
        self.props = []
        for _ in range(16):
            x = random.randint(40, GAME_W - 40)
            y = random.randint(120, SCREEN_H - 40)
            scale = random.uniform(0.7, 1.4)
            seed = random.randint(0, 100)
            self.props.append((x, y, scale, seed))

    def draw(self, surface, time_tick):
        if self.theme == "nature" or self.theme == "forest":
            for x, y, sc, sd in self.props:
                # TRONCO CON ESTRUCTURA VECTORIAL DE RAMIFICACIÓN
                th = int(24 * sc)
                tw = int(5 * sc)
                pygame.draw.rect(surface, (72, 44, 25), (x - tw//2, y - th, tw, th))
                
                # COPAS FRACTALES MULTICAPA CON TRANSPARENCIA ASIMÉTRICA
                g_base = 120 if self.theme == "nature" else 70
                c_green = (25, g_base + (sd % 40), 45)
                
                r1 = int(14 * sc)
                r2 = int(11 * sc)
                # Capa inferior de hojas
                pygame.draw.circle(surface, c_green, (x, y - th), r1)
                # Ramificaciones laterales geométricas simuladas
                pygame.draw.circle(surface, (c_green[0]-5, c_green[1]-15, c_green[2]-5), (x - int(8*sc), y - th + int(4*sc)), r2)
                pygame.draw.circle(surface, (c_green[0]+5, c_green[1]+10, c_green[2]+5), (x + int(8*sc), y - th + int(4*sc)), r2)
                # Cúspide fractal superior
                pygame.draw.circle(surface, (c_green[0]+15, c_green[1]+20, c_green[2]+15), (x, y - th - int(8*sc)), int(9*sc))

        elif self.theme == "sand":
            for x, y, sc, sd in self.props:
                # CACTUS ASIMÉTRICO ESTRUCTURADO CON BRAZOS VECTORIALES
                cw = int(7 * sc)
                ch = int(32 * sc)
                c_col = (45, 125 + (sd % 30), 50)
                # Tallo central principal
                pygame.draw.rect(surface, c_col, (x - cw//2, y - ch, cw, ch), border_radius=3)
                
                # Brazo Izquierdo (L-Shape vectorizada)
                b1_h = int(12 * sc)
                pygame.draw.rect(surface, c_col, (x - cw//2 - b1_h, y - int(ch*0.6), b1_h, int(5*sc)), border_radius=2)
                pygame.draw.rect(surface, c_col, (x - cw//2 - b1_h, y - int(ch*0.6) - b1_h, int(5*sc), b1_h), border_radius=2)
                
                # Brazo Derecho alterno asimétrico
                b2_h = int(10 * sc)
                pygame.draw.rect(surface, c_col, (x + cw//2, y - int(ch*0.8), b2_h, int(5*sc)), border_radius=2)
                pygame.draw.rect(surface, c_col, (x + cw//2 + b2_h - int(5*sc), y - int(ch*0.8) - b2_h, int(5*sc), b2_h), border_radius=2)

        elif self.theme == "ice":
            for x, y, sc, sd in self.props:
                # GEOMETRÍA DE CRISTAL DE HIELO DE SHAPE DIAMANTE
                w = int(12 * sc)
                h = int(28 * sc)
                pulse = 2 * math.sin(time_tick * 0.05 + sd)
                pts = [
                    (x, y - h - pulse),
                    (x + w, y - h//2),
                    (x, y + pulse),
                    (x - w, y - h//2)
                ]
                pygame.draw.polygon(surface, (140, 210, 255), pts, 1)
                pygame.draw.line(surface, C["white"], (x, y - h - pulse), (x, y + pulse), 1)

        elif self.theme == "fire":
            for x, y, sc, sd in self.props:
                # ESTRUCTURAS GEOMÉTRICAS DE CRÁTERES Y GEISERS
                w = int(22 * sc)
                h = int(10 * sc)
                pygame.draw.polygon(surface, (45, 20, 20), [(x - w//2, y), (x - w//4, y - h), (x + w//4, y - h), (x + w//2, y)])
                # Núcleo incandescente oscilante por radianes
                f_pulse = abs(int(6 * math.sin(time_tick * 0.1 + sd)))
                pygame.draw.circle(surface, (255, 60 + f_pulse * 10, 20), (x, y - h), max(2, int(4 * sc)))

def draw_rounded_rect(surface, rect, color, radius=8, width=0):
    pygame.draw.rect(surface, color, rect, width, border_radius=radius)

def draw_dashed_circle(surface, color, center, radius, dash_length=6):
    cx, cy = center
    circumference = 2 * math.pi * radius
    if circumference <= 0: return
    n_dashes = int(circumference / (dash_length * 2))
    for i in range(max(4, n_dashes)):
        angle_start = (2 * math.pi / n_dashes) * i
        angle_end = angle_start + (math.pi / n_dashes)
        p1 = (cx + radius * math.cos(angle_start), cy + radius * math.sin(angle_start))
        p2 = (cx + radius * math.cos(angle_end), cy + radius * math.sin(angle_end))
        pygame.draw.line(surface, color, p1, p2, 1)

def draw_arrow(surface, start, end, color, size=8, width=2):
    start = np.array(start, dtype=float)
    end = np.array(end, dtype=float)
    pygame.draw.line(surface, color, start, end, width)
    vec = end - start
    mag = np.linalg.norm(vec)
    if mag < 0.01: return
    u = vec / mag
    r_u = np.array([-u[1], u[0]])
    arrow_back = end - u * size
    wing1 = arrow_back + r_u * (size * 0.6)
    wing2 = arrow_back - r_u * (size * 0.6)
    pygame.draw.polygon(surface, color, [end, wing1, wing2])

# =============================================================================
# ENTIDADES DEL SIMULADOR: PROYECTIL
# =============================================================================
class Projectile:
    def __init__(self, pos, vel, p_type="ice", damage=20, owner=1):
        self.pos = np.array(pos, dtype=float)
        self.vel = np.array(vel, dtype=float)
        self.p_type = p_type
        self.damage = damage
        self.owner = owner 
        self.alive = True
        self.radius = 5 if p_type == "ice" else 8
        self.color = C["cyan"] if p_type == "ice" else C["red"]
        
    def update(self):
        self.pos += self.vel
        if self.pos[0] < 0 or self.pos[0] > GAME_W or self.pos[1] < 0 or self.pos[1] > SCREEN_H:
            self.alive = False

    def draw(self, surface):
        if self.p_type == "ice":
            pygame.draw.circle(surface, self.color, (int(self.pos[0]), int(self.pos[1])), self.radius)
            pygame.draw.circle(surface, C["white"], (int(self.pos[0]), int(self.pos[1])), self.radius - 2)
        elif self.p_type == "bomb":
            pygame.draw.circle(surface, self.color, (int(self.pos[0]), int(self.pos[1])), self.radius, 2)
            pygame.draw.rect(surface, C["yellow"], (int(self.pos[0])-3, int(self.pos[1])-3, 6, 6))
        elif self.p_type == "boss_bullet":
            pygame.draw.circle(surface, C["magenta"], (int(self.pos[0]), int(self.pos[1])), self.radius)

# =============================================================================
# ENTIDADES DEL SIMULADOR: ENEMIGO
# =============================================================================
class Enemy:
    def __init__(self, x, y, e_type="normal", wave=1):
        self.pos = np.array([x, y], dtype=float)
        self.e_type = e_type
        self.alive = True
        self.slow_timer = 0
        
        if e_type == "normal":
            self.hp = 30 + (wave * 5)
            self.max_hp = self.hp
            self.speed = 1.3 + random.uniform(0.1, 0.4) + (wave * 0.04)
            self.color = C["red"]
            self.radius = 14
            self.score_value = 100
        elif e_type == "fast":
            self.hp = 20 + (wave * 3)
            self.max_hp = self.hp
            self.speed = 2.2 + random.uniform(0.1, 0.3) + (wave * 0.05)
            self.color = C["orange"]
            self.radius = 11
            self.score_value = 150
        elif e_type == "tank":
            self.hp = 85 + (wave * 15)
            self.max_hp = self.hp
            self.speed = 0.7 + (wave * 0.02)
            self.color = C["purple"]
            self.radius = 20
            self.score_value = 250
        elif e_type == "boss":
            self.hp = 650 + (wave * 150)
            self.max_hp = self.hp
            self.speed = 1.0
            self.color = C["magenta"]
            self.radius = 35
            self.score_value = 2000

    def update(self, target_positions):
        if len(target_positions) == 0: return
        
        best_target = target_positions[0]
        min_dist = np.linalg.norm(self.pos - best_target)
        for tgt in target_positions[1:]:
            d = np.linalg.norm(self.pos - tgt)
            if d < min_dist:
                min_dist = d
                best_target = tgt
                
        v_rel = best_target - self.pos
        dist = np.linalg.norm(v_rel)
        current_speed = self.speed
        if self.slow_timer > 0:
            current_speed *= 0.4
            self.slow_timer -= 1
            
        if dist > 1:
            self.pos += (v_rel / dist) * current_speed

    def draw(self, surface):
        px, py = int(self.pos[0]), int(self.pos[1])
        pygame.draw.circle(surface, (10, 10, 20, 90), (px + 3, py + 3), self.radius)
        pygame.draw.circle(surface, self.color, (px, py), self.radius)
        inner_c = C["ice"] if self.slow_timer > 0 else C["white"]
        pygame.draw.circle(surface, inner_c, (px, py), self.radius // 2)
        
        if self.hp < self.max_hp:
            bw, bh = self.radius * 2, 4
            bx, by = px - self.radius, py - self.radius - 8
            pygame.draw.rect(surface, (50, 10, 10), (bx, by, bw, bh))
            ratio = max(0.0, min(1.0, self.hp / self.max_hp))
            pygame.draw.rect(surface, C["green"], (bx, by, int(bw * ratio), bh))

# =============================================================================
# CLASE DEL JUGADOR CON FÍSICA INERCIAL VECTORIAL Y MANDOS ASIGNADOS
# =============================================================================
class Player:
    def __init__(self, x, y, name="Jugador", p_id=1, is_bot=False):
        self.pos = np.array([x, y], dtype=float)
        self.vel = np.array([0.0, 0.0], dtype=float)
        self.acc = np.array([0.0, 0.0], dtype=float)
        self.dir = np.array([1.0, 0.0], dtype=float) 
        
        self.name = name
        self.p_id = p_id       
        self.is_bot = is_bot   
        
        self.hp = 100
        self.max_hp = 100
        self.score = 0
        self.kills = 0
        self.alive = True
        
        self.max_speed = 4.2
        self.acc_strength = 0.55
        self.friction = 0.88 
        self.radius = 15
        
        self.active_weapon = 1 if p_id != 1 else 1 # Inicialización del slot activo
        self.cd_timer = 0
        self.attack_ring_r = 0
        self.attack_ring_color = C["cyan"]
        self.color = C["blue"] if p_id == 1 else C["green"]
        if is_bot: self.color = C["yellow"]

    def process_input(self, keys, mouse_pos):
        if self.is_bot or not self.alive: return
        self.acc[:] = 0.0
        
        if self.p_id == 1:
            # JUGADOR 1: CONTROL POR FLECHAS DE DIRECCIÓN
            if keys[pygame.K_LEFT]:  self.acc[0] = -self.acc_strength
            if keys[pygame.K_RIGHT]: self.acc[0] =  self.acc_strength
            if keys[pygame.K_UP]:    self.acc[1] = -self.acc_strength
            if keys[pygame.K_DOWN]:  self.acc[1] =  self.acc_strength
            
            # Orientación del J1 apunta hacia el cursor del ratón de forma predeterminada
            m_rel = np.array([mouse_pos[0] - self.pos[0], mouse_pos[1] - self.pos[1]], dtype=float)
            m_norm = np.linalg.norm(m_rel)
            if m_norm > 0.1:
                self.dir = m_rel / m_norm
                
        elif self.p_id == 2:
            # JUGADOR 2: CONTROL POR ESQUEMA WASD
            if keys[pygame.K_a]: self.acc[0] = -self.acc_strength
            if keys[pygame.K_d]: self.acc[0] =  self.acc_strength
            if keys[pygame.K_w]: self.acc[1] = -self.acc_strength
            if keys[pygame.K_s]: self.acc[1] =  self.acc_strength
            
            # Orientación automática de su vector director basándose en su vector velocidad instanciado
            v_norm = np.linalg.norm(self.vel)
            if v_norm > 0.1:
                self.dir = self.vel / v_norm

    def update_physics(self):
        if not self.alive: return
        self.vel += self.acc
        self.vel *= self.friction
        
        speed = np.linalg.norm(self.vel)
        if speed > self.max_speed:
            self.vel = (self.vel / speed) * self.max_speed
            
        self.pos += self.vel
        self.pos[0] = max(self.radius, min(GAME_W - self.radius, self.pos[0]))
        self.pos[1] = max(self.radius, min(SCREEN_H - self.radius, self.pos[1]))
        
        if self.cd_timer > 0: self.cd_timer -= 1
        if self.attack_ring_r > 0:
            self.attack_ring_r += 8
            if self.attack_ring_r > WEAPONS[self.active_weapon]["range"]:
                self.attack_ring_r = 0

    def draw(self, surface):
        if not self.alive: return
        px, py = int(self.pos[0]), int(self.pos[1])
        
        if self.attack_ring_r > 0:
            pygame.draw.circle(surface, self.attack_ring_color, (px, py), self.attack_ring_r, 2)
            
        w_range = WEAPONS[self.active_weapon]["range"]
        draw_dashed_circle(surface, (self.color[0], self.color[1], self.color[2], 80), (px, py), w_range, dash_length=5)
        
        pygame.draw.circle(surface, self.color, (px, py), self.radius)
        pygame.draw.circle(surface, C["white"], (px, py), self.radius - 4, 1)
        
        end_pt = self.pos + self.dir * 32
        draw_arrow(surface, (px, py), (int(end_pt[0]), int(end_pt[1])), C["cyan"] if self.p_id==1 else C["green"], size=7, width=3)
        
        font = pygame.font.SysFont("Consolas", 12, bold=True)
        lbl = font.render(self.name, True, C["white"])
        surface.blit(lbl, (px - lbl.get_width()//2, py - self.radius - 15))

# =============================================================================
# COGNICIÓN E INTELIGENCIA ARTIFICIAL VECTORIAL (MODO BOT INTEGRAL)
# =============================================================================
class VectorialBotController:
    def __init__(self):
        # Almacenamiento interno de telemetría para su desglose en vivo sobre la pantalla
        self.current_f_att = np.array([0.0, 0.0])
        self.current_f_rep = np.array([0.0, 0.0])
        self.reasoning_text = "Calculando entorno..."

    def compute_action(self, bot_player, enemies, projectiles):
        if not bot_player.alive: return None
        bot_player.acc[:] = 0.0
        
        if len(enemies) == 0:
            self.reasoning_text = "Matriz limpia. Esperando horda."
            return None
            
        # 1. Magnitud Euclidiana hacia el blanco más cercano
        distances = [np.linalg.norm(e.pos - bot_player.pos) for e in enemies]
        closest_idx = np.argmin(distances)
        closest_enemy = enemies[closest_idx]
        d_min = distances[closest_idx]
        
        v_attraction = closest_enemy.pos - bot_player.pos
        u_attraction = v_attraction / (d_min if d_min > 0 else 1.0)
        self.current_f_att = u_attraction * 0.4
        
        # 2. Vector Sumatorio de Repulsión Perimetral Inversa (Fuerzas de escape)
        v_repulsion_total = np.array([0.0, 0.0], dtype=float)
        repelled_count = 0
        for e in enemies:
            v_e = bot_player.pos - e.pos
            d_e = np.linalg.norm(v_e)
            if d_e < 140 and d_e > 0:
                v_repulsion_total += (v_e / d_e) * (4500.0 / (d_e ** 2))
                repelled_count += 1
                
        self.current_f_rep = v_repulsion_total * 0.85
        
        # 3. Superposición Lineal Quántica de Fuerzas
        f_total = self.current_f_att + self.current_f_rep
        f_mag = np.linalg.norm(f_total)
        if f_mag > 0.01:
            bot_player.acc = (f_total / f_mag) * bot_player.acc_strength
            
        bot_player.dir = u_attraction
        
        # 4. Evaluación de Densidad por Producto Escalar para Cambio Estratégico de Armas
        frontal_count = 0
        for e in enemies:
            v_enemy_rel = e.pos - bot_player.pos
            d_enemy = np.linalg.norm(v_enemy_rel)
            if d_enemy <= 160 and d_enemy > 0:
                u_enemy = v_enemy_rel / d_enemy
                dot_p = np.dot(bot_player.dir, u_enemy)
                if dot_p > 0.5: frontal_count += 1
                    
        # Conmutación algorítmica de armamento según criterios numéricos
        if d_min > 220:
            bot_player.active_weapon = 2 
            self.reasoning_text = f"IA: Enemigo lejos ({d_min:.0f}px). Usando Arco de Hielo."
        elif repelled_count >= 3 or frontal_count >= 3:
            bot_player.active_weapon = 3 
            self.reasoning_text = f"IA: Envolvimiento detectado ({repelled_count}en). Onda Radial 360°!"
        elif frontal_count == 2:
            bot_player.active_weapon = 6 
            self.reasoning_text = "IA: Línea densa frontal. Desplegando Bomba Vectorial."
        else:
            bot_player.active_weapon = 1 
            self.reasoning_text = f"IA: Combate directo cerrado. Corte con Espada Sónica."
            
        w_range = WEAPONS[bot_player.active_weapon]["range"]
        if d_min <= w_range + 20:
            return "ATTACK"
            
        return None

    def draw_brain_overlay(self, surface, bot_player):
        """Proyecta un cuadro flotante con la telemetría del cerebro analítico de la IA."""
        if not bot_player.alive: return
        bx, by = int(bot_player.pos[0]) - 120, int(bot_player.pos[1]) + 25
        
        # Panel translúcido de telemetría de decisiones
        overlay_box = pygame.Rect(bx, by, 240, 68)
        pygame.draw.rect(surface, (12, 12, 28, 220), overlay_box, border_radius=6)
        pygame.draw.rect(surface, C["yellow"], overlay_box, 1, border_radius=6)
        
        f_xs = pygame.font.SysFont("Consolas", 10)
        
        # Desglose de componentes lógicas analíticas
        att_mag = np.linalg.norm(self.current_f_att)
        rep_mag = np.linalg.norm(self.current_f_rep)
        
        t1 = f_xs.render(f"F_Atracción ||F_att||: {att_mag:.2f}", True, C["cyan"])
        t2 = f_xs.render(f"F_Repulsión ||F_rep||: {rep_mag:.2f}", True, C["red"])
        t3 = f_xs.render(self.reasoning_text, True, C["white"])
        
        surface.blit(t1, (bx + 10, by + 8))
        surface.blit(t2, (bx + 10, by + 24))
        surface.blit(t3, (bx + 10, by + 44))
        
        # Esbozo explícito de vectores de fuerza sobre el cuerpo del BOT
        px, py = int(bot_player.pos[0]), int(bot_player.pos[1])
        if att_mag > 0:
            draw_arrow(surface, (px, py), (px + int(self.current_f_att[0]*120), py + int(self.current_f_att[1]*120)), C["cyan"], size=5, width=2)
        if rep_mag > 0:
            draw_arrow(surface, (px, py), (px + int(self.current_f_rep[0]*15), py + int(self.current_f_rep[1]*15)), C["red"], size=5, width=2)

# =============================================================================
# NOTIFICACIONES FLOTANTES EN PANTALLA
# =============================================================================
class FloatingText:
    def __init__(self, text, x, y, color=C["white"], size=16, duration=45):
        self.text = text
        self.x = x
        self.y = y
        self.color = color
        self.size = size
        self.duration = duration
        self.age = 0
        self.alive = True
        
    def update(self):
        self.y -= 0.8
        self.age += 1
        if self.age >= self.duration: self.alive = False
            
    def draw(self, surface):
        font = pygame.font.SysFont("Consolas", self.size, bold=True)
        alpha = max(0, min(255, int(255 * (1.0 - self.age / self.duration))))
        lbl = font.render(self.text, True, self.color)
        lbl_surface = lbl.copy()
        lbl_surface.set_alpha(alpha)
        surface.blit(lbl_surface, (int(self.x - lbl.get_width()//2), int(self.y)))

# =============================================================================
# MOTOR NÚCLEO INTEGRADOR (GAME ENGINE)
# =============================================================================
class GameEngine:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Simulador Demostrativo Vectorial v4.5")
        self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        self.clock = pygame.time.Clock()
        
        self.f_xs = pygame.font.SysFont("Consolas", 12)
        self.f_sm = pygame.font.SysFont("Consolas", 15)
        self.f_md = pygame.font.SysFont("Consolas", 19, bold=True)
        self.f_lg = pygame.font.SysFont("Consolas", 36, bold=True)
        self.f_xl = pygame.font.SysFont("Consolas", 52, bold=True)
        
        self.state = "MENU" 
        self.game_mode = "1PLAYER" 
        
        self.p1_name = "Newton"
        self.p2_name = "Euler"
        self.active_input_box = 1 
        
        self.players = []
        self.enemies = []
        self.projectiles = []
        self.float_texts = []
        
        self.wave = 1
        self.wave_timer = 0
        self.wave_notif_timer = 0
        self.screen_shake = 0
        self.tick_count = 0
        self.highscore = self.load_highscore()
        
        self.bot_brain = VectorialBotController()
        self.advanced_decor = None
        self.parallax_bg = BackgroundParallax()
        
    def load_highscore(self):
        path = os.path.join(os.path.dirname(__file__), "save_data.json")
        if os.path.exists(path):
            try:
                with open(path, "r") as f: return json.load(f).get("highscore", 0)
            except Exception: return 0
        return 0

    def save_highscore(self):
        path = os.path.join(os.path.dirname(__file__), "save_data.json")
        try:
            with open(path, "w") as f: json.dump({"highscore": self.highscore}, f)
        except Exception: pass

    def start_game(self):
        self.players.clear()
        self.enemies.clear()
        self.projectiles.clear()
        self.float_texts.clear()
        self.wave = 1
        self.tick_count = 0
        self.screen_shake = 0
        
        if self.game_mode == "1PLAYER":
            self.players.append(Player(GAME_W // 2, SCREEN_H // 2, name=self.p1_name, p_id=1, is_bot=False))
        elif self.game_mode == "2PLAYERS":
            self.players.append(Player(GAME_W // 3, SCREEN_H // 2, name=self.p1_name, p_id=1, is_bot=False))
            self.players.append(Player((GAME_W // 3) * 2, SCREEN_H // 2, name=self.p2_name, p_id=2, is_bot=False))
        elif self.game_mode == "BOT_MODE":
            self.players.append(Player(GAME_W // 2, SCREEN_H // 2, name="BOT_MATEMÁTICO_IA", p_id=3, is_bot=True))
            
        self.setup_biome_assets()
        self.spawn_wave()
        self.state = "PLAYING"
        snd_mgr.play_sweep(200, 600, duration=0.3, wave_type="sine")

    def setup_biome_assets(self):
        b_id = ((self.wave - 1) % 6) + 1
        theme = BIOMES[b_id]["theme"]
        self.advanced_decor = AdvancedBiomeDecor(theme)

    def spawn_wave(self):
        self.setup_biome_assets()
        self.wave_notif_timer = 120 
        
        if self.wave == 10:
            self.enemies.append(Enemy(GAME_W // 2, -50, e_type="boss", wave=self.wave))
            self.float_texts.append(FloatingText("¡NÚCLEO VECTORIAL DESPIERTO!", GAME_W//2, SCREEN_H//2 - 100, C["magenta"], 24, 90))
            snd_mgr.play_sweep(100, 50, duration=0.8, wave_type="square")
            return
            
        n_normal = 4 + self.wave * 2
        n_fast = self.wave - 1 if self.wave > 1 else 0
        n_tank = self.wave // 3 if self.wave >= 3 else 0
        
        for _ in range(n_normal): self.spawn_enemy_perimeter("normal")
        for _ in range(n_fast):   self.spawn_enemy_perimeter("fast")
        for _ in range(n_tank):   self.spawn_enemy_perimeter("tank")
        
    def spawn_enemy_perimeter(self, e_type):
        angle = random.uniform(0, 2 * math.pi)
        r = max(GAME_W, SCREEN_H) * 0.6
        cx, cy = GAME_W // 2, SCREEN_H // 2
        self.enemies.append(Enemy(cx + r * math.cos(angle), cy + r * math.sin(angle), e_type, self.wave))

    def execute_weapon_attack(self, player):
        if player.cd_timer > 0 or not player.alive: return
        
        w_idx = player.active_weapon
        w = WEAPONS[w_idx]
        player.cd_timer = int(w["cd"] * 60)
        player.attack_ring_r = 10
        player.attack_ring_color = w["color"]
        
        snd_mgr.play(180 + w_idx * 70, duration=0.08, wave_type="square" if w_idx%2==0 else "sine")
        
        if w_idx == 2: # Arco de Hielo (Física Lineal Explicita)
            self.projectiles.append(Projectile(player.pos.copy(), player.dir * 8.5, "ice", w["damage"], player.p_id))
            return
        elif w_idx == 6: # Bomba Vectorial
            self.projectiles.append(Projectile(player.pos.copy(), player.dir * 6.0, "bomb", w["damage"], player.p_id))
            return
            
        targets_hit = []
        for e in self.enemies:
            v_rel = e.pos - player.pos
            dist = np.linalg.norm(v_rel)
            if dist <= w["range"] and dist > 0:
                u_rel = v_rel / dist
                dot_p = np.dot(player.dir, u_rel)
                if dot_p >= math.cos(w["arc"]):
                    targets_hit.append((e, dist))
                    if not w["pierce"]: break
                        
        if w_idx == 5 and len(targets_hit) > 0: # Rayo Encadenado (Vecindad mínima)
            targets_hit.sort(key=lambda item: item[1])
            chain_count = min(3, len(targets_hit))
            for i in range(chain_count):
                en = targets_hit[i][0]
                en.hp -= w["damage"]
                self.float_texts.append(FloatingText(f"-{w['damage']}", en.pos[0], en.pos[1] - 15, w["color"], 15))
                if i > 0:
                    pygame.draw.line(self.screen, C["yellow"], targets_hit[i-1][0].pos, en.pos, 3)
        else:
            for en, dist in targets_hit:
                en.hp -= w["damage"]
                self.float_texts.append(FloatingText(f"-{w['damage']}", en.pos[0], en.pos[1] - 15, w["color"], 15))
                if w_idx == 3: # Onda Mágica: Empuje radial simétrico inverso
                    v_push = en.pos - player.pos
                    dp = np.linalg.norm(v_push)
                    if dp > 0: en.pos += (v_push / dp) * 45.0

    def trigger_bomb_explosion(self, proj_pos, damage):
        snd_mgr.play(90, duration=0.25, wave_type="noise", volume=0.6)
        self.float_texts.append(FloatingText("¡DISPERSIÓN!", proj_pos[0], proj_pos[1] - 20, C["red"], 22, 50))
        for e in self.enemies:
            v_rel = e.pos - proj_pos
            d = np.linalg.norm(v_rel)
            if d <= 135 and d > 0:
                e.hp -= damage
                self.float_texts.append(FloatingText(f"-{damage}", e.pos[0], e.pos[1] - 12, C["orange"], 16))
                e.pos += (v_rel / d) * 35.0

    def run(self):
        while True:
            self.tick_count += 1
            self.clock.tick(60)
            
            events = pygame.event.get()
            keys = pygame.key.get_pressed()
            m_pos = pygame.mouse.get_pos()
            
            for event in events:
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                    
                if self.state == "MENU":
                    self.handle_menu_events(event)
                elif self.state == "PLAYING":
                    self.handle_playing_events(event, keys)
                elif self.state == "GAMEOVER":
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                        self.state = "MENU"

            if self.state == "PLAYING": self.update_game_logic(keys, m_pos)
            self.render_pipeline(m_pos)
            pygame.display.flip()

    def handle_menu_events(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            if 450 <= mx <= 700 and 240 <= my <= 275:   self.active_input_box = 1
            elif 450 <= mx <= 700 and 290 <= my <= 325: self.active_input_box = 2
                
            if 300 <= mx <= 500 and 420 <= my <= 470:
                self.game_mode = "1PLAYER"
                self.start_game()
            elif 550 <= mx <= 750 and 420 <= my <= 470:
                self.game_mode = "2PLAYERS"
                self.start_game()
            elif 425 <= mx <= 675 and 500 <= my <= 550:
                self.game_mode = "BOT_MODE"
                self.start_game()
                
        elif event.type == pygame.KEYDOWN:
            curr_attr = self.p1_name if self.active_input_box == 1 else self.p2_name
            if event.key == pygame.K_BACKSPACE: curr_attr = curr_attr[:-1]
            elif len(curr_attr) < 14 and (event.unicode.isalnum() or event.unicode == ' '):
                curr_attr += event.unicode
                
            if self.active_input_box == 1: self.p1_name = curr_attr
            else:                          self.p2_name = curr_attr

    def handle_playing_events(self, event, keys):
        if event.type == pygame.KEYDOWN:
            # INTERCAMBIO SEGURO DE ARSENAL DE ACUERDO AL MAPEO INDEPENDIENTE SOLICITADO
            for p in self.players:
                if p.p_id == 1 or p.p_id == 3: # J1 o BOT
                    if event.key in J1_WEAPON_KEYS:
                        p.active_weapon = J1_WEAPON_KEYS.index(event.key) + 1
                if p.p_id == 2: # J2
                    if event.key in J2_WEAPON_KEYS:
                        p.active_weapon = J2_WEAPON_KEYS.index(event.key) + 1
                        
            # Gatillo de Disparo Manual del J1 por Teclado (Tecla ENTER)
            if event.key == pygame.K_RETURN:
                for p in self.players:
                    if p.p_id == 1: self.execute_weapon_attack(p)
            if event.key == pygame.K_q: self.state = "MENU"
                
        # Gatillo de Disparo Manual del J1 por Ratón (Click Izquierdo)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for p in self.players:
                if p.p_id == 1: self.execute_weapon_attack(p)

    def update_game_logic(self, keys, m_pos):
        living_positions = [p.pos.copy() for p in self.players if p.alive]
        if len(living_positions) == 0:
            self.state = "GAMEOVER"
            self.save_highscore()
            snd_mgr.play_sweep(300, 80, duration=0.7, wave_type="square")
            return
            
        for p in self.players:
            if not p.alive: continue
            if p.is_bot:
                decision = self.bot_brain.compute_action(p, self.enemies, self.projectiles)
                if decision == "ATTACK": self.execute_weapon_attack(p)
            else:
                p.process_input(keys, m_pos)
                if p.p_id == 2 and keys[pygame.K_k]: self.execute_weapon_attack(p)
            p.update_physics()
            
        for e in self.enemies:
            if e.e_type == "boss":
                e.update(living_positions)
                if self.tick_count % 35 == 0:
                    snd_mgr.play(220, duration=0.05, wave_type="sine")
                    for i in range(8):
                        ang = (2 * math.pi / 8) * i + (self.tick_count * 0.02)
                        self.projectiles.append(Projectile(e.pos.copy(), np.array([math.cos(ang)*4.0, math.sin(ang)*4.0]), "boss_bullet", 15, owner=99))
                break
        else:
            for e in self.enemies: e.update(living_positions)
                
        for pr in self.projectiles[:]:
            pr.update()
            if not pr.alive:
                if pr in self.projectiles: self.projectiles.remove(pr)
                continue
                
            if pr.owner != 99:
                for e in self.enemies[:]:
                    if np.linalg.norm(pr.pos - e.pos) <= (e.radius + pr.radius):
                        pr.alive = False
                        if pr.p_type == "bomb":     self.trigger_bomb_explosion(pr.pos, pr.damage)
                        else:
                            e.hp -= pr.damage
                            self.float_texts.append(FloatingText(f"-{pr.damage}", e.pos[0], e.pos[1]-10, C["cyan"], 14))
                            if pr.p_type == "ice": e.slow_timer = 150
                        if pr in self.projectiles: self.projectiles.remove(pr)
                        break
            else:
                for p in self.players:
                    if p.alive and np.linalg.norm(pr.pos - p.pos) <= (p.radius + pr.radius):
                        p.hp -= pr.damage
                        self.screen_shake = 12
                        self.float_texts.append(FloatingText(f"-{pr.damage} HP", p.pos[0], p.pos[1]-18, C["red"], 16))
                        pr.alive = False
                        if pr in self.projectiles: self.projectiles.remove(pr)
                        break

        for e in self.enemies[:]:
            if e.hp <= 0:
                snd_mgr.play(120, duration=0.06, wave_type="noise", volume=0.3)
                for p in self.players:
                    if p.alive:
                        p.score += e.score_value
                        p.kills += 1
                        if p.score > self.highscore: self.highscore = p.score
                self.float_texts.append(FloatingText(f"+{e.score_value}", e.pos[0], e.pos[1], C["yellow"], 16))
                self.enemies.remove(e)
                continue
                
            for p in self.players:
                if p.alive and np.linalg.norm(e.pos - p.pos) <= (p.radius + e.radius):
                    p.hp -= 0.65
                    self.screen_shake = 6
                    if p.hp <= 0: p.alive = False

        for ft in self.float_texts[:]:
            ft.update()
            if not ft.alive: self.float_texts.remove(ft)
            
        if self.wave_notif_timer > 0: self.wave_notif_timer -= 1
        if len(self.enemies) == 0 and self.wave_notif_timer == 0:
            self.wave += 1
            self.spawn_wave()

    def render_pipeline(self, m_pos):
        ox = random.randint(-self.screen_shake, self.screen_shake) if self.screen_shake > 0 else 0
        oy = random.randint(-self.screen_shake, self.screen_shake) if self.screen_shake > 0 else 0
        if self.screen_shake > 0: self.screen_shake -= 1
            
        game_surf = pygame.Surface((GAME_W, SCREEN_H))
        b_id = ((self.wave - 1) % 6) + 1
        game_surf.fill(BIOMES[b_id]["bg"])
        
        # 1. RENDERIZADO DEL FONDO PARALLAX GEOMÉTRICO
        main_player = self.players[0] if len(self.players) > 0 else None
        self.parallax_bg.draw(game_surf, main_player.pos if main_player else None, BIOMES[b_id]["accent"])
        
        # Malla Cartesiana
        for gx in range(0, GAME_W, 50):   pygame.draw.line(game_surf, C["grid"], (gx, 0), (gx, SCREEN_H), 1)
        for gy in range(0, SCREEN_H, 50): pygame.draw.line(game_surf, C["grid"], (0, gy), (GAME_W, gy), 1)
            
        # Adornos complejos del escenario
        if self.advanced_decor: self.advanced_decor.draw(game_surf, self.tick_count)
            
        for pr in self.projectiles: pr.draw(game_surf)
        for e in self.enemies: e.draw(game_surf)
        
        # 2. RENDERIZADO EDUCATIVO DIRECTO SOBRE EL MAPA (MÓDULO Y ÁNGULO THETA)
        for p in self.players:
            if p.alive and len(self.enemies) > 0:
                # Localizar el blanco más próximo al personaje evaluado
                c_enemy = min(self.enemies, key=lambda en: np.linalg.norm(en.pos - p.pos))
                v_rel = c_enemy.pos - p.pos
                magnitude = np.linalg.norm(v_rel)
                
                if magnitude > 0:
                    # Inversión matemática para adaptarlo a la visualización de coordenadas estándar de libros
                    ang_rad = math.atan2(-v_rel[1], v_rel[0])
                    ang_deg = math.degrees(ang_rad)
                    if ang_deg < 0: ang_deg += 360.0
                    
                    # Línea elástica elocuente
                    pygame.draw.line(game_surf, (255, 255, 255, 45), p.pos, c_enemy.pos, 1)
                    
                    # Dibujo de las etiquetas del Módulo y Ángulo flotando en el Punto Medio del Vector
                    mx = int((p.pos[0] + c_enemy.pos[0]) / 2)
                    my = int((p.pos[1] + c_enemy.pos[1]) / 2) - 10
                    
                    lbl_geo = self.f_xs.render(f"||V||={magnitude:.0f}px θ={ang_deg:.1f}°", True, C["yellow"])
                    # Pequeña caja de fondo para asegurar total legibilidad sobre fondos oscuros o claros
                    bg_rect = pygame.Rect(mx - lbl_geo.get_width()//2 - 4, my - 2, lbl_geo.get_width() + 8, 16)
                    pygame.draw.rect(game_surf, (15, 15, 30, 200), bg_rect, border_radius=3)
                    game_surf.blit(lbl_geo, (mx - lbl_geo.get_width()//2, my))

        # Proyección ortogonal lateral para el HUD
        lead_p = next((p for p in self.players if p.alive and (p.p_id == 1 or p.p_id == 3)), None)
        if lead_p and len(self.enemies) > 0:
            c_e = min(self.enemies, key=lambda en: np.linalg.norm(en.pos - lead_p.pos))
            v_rel = c_e.pos - lead_p.pos
            dot_p = np.dot(v_rel, lead_p.dir)
            proj_pt = lead_p.pos + dot_p * lead_p.dir
            draw_arrow(game_surf, lead_p.pos, proj_pt, C["orange"], size=6, width=2)
            pygame.draw.line(game_surf, C["muted"], proj_pt, c_e.pos, 1)

        for p in self.players: p.draw(game_surf)
        
        # Mostrar el panel de telemetría de la IA encima de su cuerpo si el BOT está activo
        if self.game_mode == "BOT_MODE" and lead_p:
            self.bot_brain.draw_brain_overlay(game_surf, lead_p)
            
        for ft in self.float_texts: ft.draw(game_surf)
        
        if self.wave_notif_timer > 0:
            overlay = pygame.Surface((GAME_W, SCREEN_H), pygame.SRCALPHA)
            overlay.fill((10, 10, 20, 180))
            game_surf.blit(overlay, (0,0))
            txt_wave = self.f_xl.render(f"OLEADA {self.wave}", True, BIOMES[b_id]["accent"])
            txt_biome = self.f_md.render(BIOMES[b_id]["name"], True, C["white"])
            game_surf.blit(txt_wave, (GAME_W//2 - txt_wave.get_width()//2, SCREEN_H//2 - 60))
            game_surf.blit(txt_biome, (GAME_W//2 - txt_biome.get_width()//2, SCREEN_H//2 + 10))
            
        self.screen.blit(game_surf, (ox, oy))
        self.render_scientific_dashboard(lead_p)
        
        if self.state == "MENU":          self.render_main_menu()
        elif self.state == "GAMEOVER":    self.render_game_over_screen()

    def render_main_menu(self):
        bg_fade = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        bg_fade.fill((8, 10, 24, 245))
        self.screen.blit(bg_fade, (0, 0))
        
        t1 = self.f_xl.render("NÚCLEO VECTORIAL v4.5", True, C["cyan"])
        t2 = self.f_sm.render("Módulo de Álgebra Lineal y Geometría Analítica en Videojuegos", True, C["purple"])
        self.screen.blit(t1, (SCREEN_W // 2 - t1.get_width() // 2, 45))
        self.screen.blit(t2, (SCREEN_W // 2 - t2.get_width() // 2, 105))
        
        intro_box = pygame.Rect(150, 145, SCREEN_W - 300, 75)
        draw_rounded_rect(self.screen, intro_box, (22, 25, 50), radius=10)
        pygame.draw.rect(self.screen, C["purple"], intro_box, 1, border_radius=10)
        
        p_desc = [
            "MÓDULO DEMOSTRATIVO DE ÁLGEBRA APLICADA: Observa la matemática directamente en acción.",
            "Cada línea muestra en tiempo real el Módulo ||V|| (distancia) y la inclinación angular Theta (θ).",
            "El modo BOT despliega su telemetría mental revelando las ecuaciones lineales con las que gana solo."
        ]
        for i, line in enumerate(p_desc):
            self.screen.blit(self.f_xs.render(line, True, C["white"]), (intro_box.x + 20, intro_box.y + 10 + i * 19))
            
        # Cajas de Identidades
        pygame.draw.rect(self.screen, C["cyan"] if self.active_input_box == 1 else C["ui_border"], (450, 240, 250, 35), 1, border_radius=6)
        self.screen.blit(self.f_sm.render(f"Nombre Jugador 1: {self.p1_name}", True, C["white"]), (180, 248))
        
        pygame.draw.rect(self.screen, C["green"] if self.active_input_box == 2 else C["ui_border"], (450, 290, 250, 35), 1, border_radius=6)
        self.screen.blit(self.f_sm.render(f"Nombre Jugador 2: {self.p2_name}", True, C["white"]), (180, 298))
        
        # Botones de Modos de Juego
        btn_j1 = pygame.Rect(300, 420, 200, 50)
        draw_rounded_rect(self.screen, btn_j1, (15, 45, 35))
        pygame.draw.rect(self.screen, C["green"], btn_j1, 1, border_radius=8)
        self.screen.blit(self.f_md.render("MODO 1 JUGADOR", True, C["white"]), (btn_j1.x + btn_j1.w//2 - self.f_md.size("MODO 1 JUGADOR")[0]//2, btn_j1.y + 15))
        
        btn_j2 = pygame.Rect(550, 420, 200, 50)
        draw_rounded_rect(self.screen, btn_j2, (15, 35, 60))
        pygame.draw.rect(self.screen, C["cyan"], btn_j2, 1, border_radius=8)
        self.screen.blit(self.f_md.render("COOPERATIVO LOCAL", True, C["white"]), (btn_j2.x + btn_j2.w//2 - self.f_md.size("COOPERATIVO LOCAL")[0]//2, btn_j2.y + 15))
        
        btn_bot = pygame.Rect(425, 500, 250, 50)
        draw_rounded_rect(self.screen, btn_bot, (45, 40, 15))
        pygame.draw.rect(self.screen, C["yellow"], btn_bot, 1, border_radius=8)
        self.screen.blit(self.f_md.render("DEMOSTRACIÓN BOT IA", True, C["white"]), (btn_bot.x + btn_bot.w//2 - self.f_md.size("DEMOSTRACIÓN BOT IA")[0]//2, btn_bot.y + 15))
        
        ctrl_box = pygame.Rect(150, 585, SCREEN_W - 300, 100)
        draw_rounded_rect(self.screen, ctrl_box, C["bg_ui"], radius=10)
        pygame.draw.rect(self.screen, C["ui_border"], ctrl_box, 1, border_radius=10)
        
        ctrl_lines = [
            "MAPEADOS ASIGNADOS DE ARMAMENTO Y GATILLOS:",
            "  * Jugador 1: Flechas de movimiento | Disparo: ENTER o CLICK MOUSE | Slot Armas: [ 7, 8, 9, 0, -, = ]",
            "  * Jugador 2: Teclas W, A, S, D     | Disparo: Tecla K             | Slot Armas: [ 1, 2, 3, 4, 5, 6 ]",
            "  * Datos en Pantalla: Las líneas elásticas reflejan la distancia física y el ángulo exacto en grados."
        ]
        for idx, l in enumerate(ctrl_lines):
            self.screen.blit(self.f_xs.render(l, True, C["yellow"] if idx == 0 else C["muted"]), (ctrl_box.x + 20, ctrl_box.y + 8 + idx * 21))

    def render_game_over_screen(self):
        ov = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        ov.fill((8, 5, 18, 230))
        self.screen.blit(ov, (0, 0))
        
        g_txt = self.f_xl.render("SIMULACIÓN TERMINADA", True, C["red"])
        self.screen.blit(g_txt, (SCREEN_W // 2 - g_txt.get_width() // 2, SCREEN_H // 2 - 120))
        
        p_total = sum([p.score for p in self.players])
        k_total = sum([p.kills for p in self.players])
        
        self.screen.blit(self.f_md.render(f"Puntaje Absoluto Compartido: {p_total}   |   Kills Totales: {k_total}", True, C["white"]), (SCREEN_W // 2 - 220, SCREEN_H // 2 - 40))
        self.screen.blit(self.f_sm.render(f"Colapso de las Vidas en la Oleada: {self.wave}", True, C["purple"]), (SCREEN_W // 2 - 140, SCREEN_H // 2))
        self.screen.blit(self.f_md.render(f"RÉCORD PERSISTENTE HISTÓRICO: {self.highscore}", True, C["yellow"]), (SCREEN_W // 2 - 170, SCREEN_H // 2 + 35))
        self.screen.blit(self.f_lg.render("[ R ] VOLVER AL MENÚ PRINCIPAL", True, C["cyan"]), (SCREEN_W // 2 - 250, SCREEN_H // 2 + 120))

    def render_scientific_dashboard(self, target_player):
        ui_rect = pygame.Rect(GAME_W, 0, UI_W, SCREEN_H)
        pygame.draw.rect(self.screen, C["bg_ui"], ui_rect)
        pygame.draw.line(self.screen, C["ui_border"], (GAME_W, 0), (GAME_W, SCREEN_H), 2)
        
        self.screen.blit(self.f_md.render("DASHBOARD MATEMÁTICO", True, C["cyan"]), (GAME_W + 20, 15))
        pygame.draw.line(self.screen, C["ui_border"], (GAME_W + 15, 45), (SCREEN_W - 15, 45), 1)
        
        y_offset = 55
        for p in self.players:
            pygame.draw.rect(self.screen, (20, 20, 42), (GAME_W + 15, y_offset, UI_W - 30, 65), border_radius=6)
            self.screen.blit(self.f_sm.render(f"{p.name} ({'BOT' if p.is_bot else 'J' + str(p.p_id)})", True, p.color), (GAME_W + 25, y_offset + 6))
            
            pygame.draw.rect(self.screen, (55, 15, 15), (GAME_W + 25, y_offset + 26, 160, 10), border_radius=2)
            if p.alive:
                pygame.draw.rect(self.screen, C["green"], (GAME_W + 25, y_offset + 26, int(160 * max(0.0, min(1.0, p.hp / p.max_hp))), 10), border_radius=2)
            self.screen.blit(self.f_xs.render(f"{int(p.hp)}/100 HP", True, C["white"]), (GAME_W + 195, y_offset + 24))
            self.screen.blit(self.f_xs.render(f"SCORE: {p.score}  |  KILLS: {p.kills} | Arma Slot: {p.active_weapon}", True, C["muted"]), (GAME_W + 25, y_offset + 44))
            y_offset += 75
            
        pygame.draw.line(self.screen, C["ui_border"], (GAME_W + 15, y_offset), (SCREEN_W - 15, y_offset), 1)
        y_offset += 10
        self.screen.blit(self.f_sm.render("MATRIZ GEOMÉTRICA DE AMENAZAS:", True, C["yellow"]), (GAME_W + 20, y_offset))
        y_offset += 25
        
        if target_player and len(self.enemies) > 0:
            closest_enemy = min(self.enemies, key=lambda en: np.linalg.norm(en.pos - target_player.pos))
            v_rel = closest_enemy.pos - target_player.pos
            magnitude = np.linalg.norm(v_rel)
            
            ang_rad = math.atan2(-v_rel[1], v_rel[0])
            ang_deg = math.degrees(ang_rad)
            if ang_deg < 0: ang_deg += 360.0
            
            u_player = target_player.dir
            u_enemy_rel = v_rel / (magnitude if magnitude > 0 else 1.0)
            dot_product = np.dot(u_player, u_enemy_rel)
            
            data_list = [
                f"Vector Objetivo de Referencia:",
                f"  -> Módulo ||V||      : {magnitude:.1f} píxeles",
                f"  -> Componente X i_hat : {v_rel[0]:+.1f}",
                f"  -> Componente Y j_hat : {v_rel[1]:+.1f}",
                f"  -> Ángulo Theta (θ)   : {ang_deg:.1f}° sexag.",
                f"Fórmula del Producto Punto (Dot Product):",
                f"  -> V_dir • U_rel      : {dot_product:+.3f}",
                f"  -> Sector del FOV     : {'AL FRENTE' if dot_product >= 0.0 else 'A LA ESPALDA'}"
            ]
            
            for line in data_list:
                col = C["white"]
                if "Módulo" in line: col = C["cyan"]
                elif "Componente" in line: col = C["purple"]
                elif "Ángulo" in line: col = C["orange"]
                elif "Producto" in line or "V_dir" in line: col = C["yellow"]
                elif "AL FRENTE" in line: col = C["green"]
                elif "A LA ESPALDA" in line: col = C["red"]
                
                self.screen.blit(self.f_xs.render(line, True, col), (GAME_W + 20, y_offset))
                y_offset += 20
        else:
            self.screen.blit(self.f_xs.render("Buscando trazas de objetivos...", True, C["muted"]), (GAME_W + 20, y_offset))
            y_offset += 25
            
        y_offset = max(y_offset + 10, SCREEN_H - 225)
        pygame.draw.line(self.screen, C["ui_border"], (GAME_W + 15, y_offset), (SCREEN_W - 15, y_offset), 1)
        y_offset += 8
        self.screen.blit(self.f_sm.render("TABLA DE ARSENAL DISPONIBLE:", True, C["magenta"]), (GAME_W + 20, y_offset))
        y_offset += 22
        
        for i in range(1, 7):
            w = WEAPONS[i]
            is_active = any([p.active_weapon == i and p.alive for p in self.players])
            
            box_rect = pygame.Rect(GAME_W + 15, y_offset, UI_W - 30, 26)
            bg_col = (30, 26, 60) if is_active else (18, 18, 32)
            
            draw_rounded_rect(self.screen, box_rect, bg_col, radius=4)
            pygame.draw.rect(self.screen, w["color"] if is_active else C["ui_border"], box_rect, 1, border_radius=4)
            
            # Recordatorio pedagógico de los controles independientes asignados en el panel
            # --- SOLUCIÓN ALTERNATIVA: F-string con comillas triples para evitar escapes ---
            w_text = f"""Slot [{i}/{i+6 if i<=4 else '¿' if i==6 else "'"}] : {w['name']} - Daño: {w['damage']}"""
            self.screen.blit(self.f_xs.render(w_text, True, C["white"] if is_active else C["muted"]), (box_rect.x + 10, box_rect.y + 5))
            y_offset += 30

if __name__ == "__main__":
    engine = GameEngine()
    engine.run()

