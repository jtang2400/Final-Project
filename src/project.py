import random
import pygame
import math

def main():
    pygame.init()
    pygame.display.set_caption("Digital Rain")
    clock = pygame.time.Clock()
    dt = 0

    resolution = (1920, 1080)
    screen = pygame.display.set_mode(resolution)
    wave = Accumulation.snow_pile(1920, 200, (245, 245, 250))
    ground = SnowGround(resolution)
    rain = Rain(resolution)
    sun = Sun(resolution)

    running = True
    while running:

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_r:
                    ground = SnowGround(resolution)

        if all(layer["progress"] >= 1.0 for layer in ground.layers) and sun.state == 0:
            sun.start()
        if sun.state == 2 and ground.direction == 1:
            ground.direction = -1
        if sun.state == 2 and all(layer["progress"] <= 0 for layer in ground.layers):
            sun.state = 3
        if sun.state == 0 and ground.direction == -1:
            ground = SnowGround(resolution)
            

           
        rain.update(dt)
        ground.update(dt)
        sun.update(dt)

        background = pygame.Color(110, 140, 240)
        screen.fill(background)
        rain.draw(screen)
        ground.draw(screen)
        screen.blit(wave, (0,1000))
        sun.draw(screen)
        surf = pygame.Surface
        pygame.display.flip()
        dt = clock.tick(12)
    pygame.quit()
    
class Particle():

    def __init__(self, pos=(0,0), size=15, life=1000, sway=600):
        self.base_x = pos[0]
        self.pos = list(pos)
        self.size = size
        self.sway = sway
        self.shinig_phase = random.uniform(0,5)
        self.color = random.choice([
            pygame.Color(180, 215, 255),
            pygame.Color(220, 230, 240),
            pygame.Color(255,255,255)
        ])
        self.shape = random.choice(["circle", "star", "hexagon"])

        self.age = 0
        self.life = life
        self.dead = False
        self.alpha = 255
        self.surface = self.update_surface()

    def update(self,dt):
        self.age += dt
        if self.age >= self.life:
            self.dead = True
        fade = 1 - (self.age / self.life)
        shining = 0.8 + 0.5 * math.sin(self.age *0.01 + self.shinig_phase)
        self.alpha = 255 * fade * shining
        self.pos[1] += self.size * 0.2
        self.pos[0] = self.base_x + self.sway * math.sin(self.age * 0.005)

    def update_surface(self):
        s = int(self.size * 1)
        surf = pygame.Surface((s * 2, s * 2),pygame.SRCALPHA)
        if self.shape == "circle":
            pygame.draw.circle(surf, self.color, (s, s), s // 2)

        elif self.shape == "star":
            ss = int(self.size * 1)
            surf = pygame.Surface((ss, ss), pygame.SRCALPHA)
            sx, sy = ss // 2, ss // 2

            outer = self.size * 0.6
            inner = outer * 0.25

            points = []
            for i in range(8):
                r = outer if i % 2 == 0 else inner
                angle = i * math.pi / 4 - math.pi / 2
                x = sx + r * math.cos(angle)
                y = sy + r * math.sin(angle)
                points.append((x,y))
            pygame.draw.polygon(surf, self.color, points)

        else:
            hx, hy = s, s
            pygame.draw.polygon(surf, self.color, [
                (hx + s * 0.5 * math.cos(a), hy + s * 0.5 * math.sin(a))
                for a in [i * math.pi / 3 for i in range(6)]], 2)

        return surf

    def draw(self, surface):
        if self.dead:
            return
        self.surface.set_alpha(self.alpha)
        surface.blit(self.surface, self.pos)

class ParticleTrail():

    def __init__(self, pos, size, life):
        self.pos = pos
        self.size = size
        self.life = life
        self.particles = []

    def update(self, dt):
        particle = Particle(self.pos, size=self.size, life=self.life)
        self.particles.insert(0,particle)
        self._update_particles(dt)
        self._update_pos()

    def _update_particles(self, dt):
        for idx, particle in enumerate(self.particles):
            particle.update(dt)
            if particle.dead:
                del self.particles[idx]

    def _update_pos(self):
        x, y = self.pos
        y += self.size
        self.pos = (x, y)

    def draw(self, surface):
        for particle in self.particles:
            particle.draw(surface)

class Rain():
    def __init__(self, screen_res):
        self.screen_res = screen_res
        self.particle_size = 15
        self.birth_rate = 1
        self.trails = []

    def update(self, dt):
        self._birth_new_trails()
        self._update_trails(dt)

    def _update_trails(self, dt):
        for idx, trail in enumerate(self.trails):
            trail.update(dt)
            if self._trail_is_offscreen(trail):
                del self.trails[idx]

    def _trail_is_offscreen(self, trail):
        trail_is_offscreen = trail.particles[-1].pos[-1]>self.screen_res[-1]
        return trail_is_offscreen

    def _birth_new_trails(self):
        for count in range(self.birth_rate):
            screen_width = self.screen_res[0]
            x = random.randrange(0,screen_width, self.particle_size)
            pos = (x, 0)
            life = random.randrange(1000, 3000)
            trail = ParticleTrail(pos, self.particle_size, life)
            self.trails.insert(0, trail)

    def draw(self, surface):
            for trail in self.trails:
                trail.draw(surface)

class Accumulation():
    def snow_pile(width, height, color, wave_amplitude=8, wave_frequency=0.01, phase=0):
        surf = pygame.Surface((width, height), pygame.SRCALPHA)
        points = []
        points.append((0, 0))

        for x in range(0, width + 1, 5):
            y = wave_amplitude + math.sin(x * wave_frequency + phase) * wave_amplitude
            points.append((x, y))

        points.append((width, 0))
        points.append((width, height))
        points.append((0, height))

        pygame.draw.polygon(surf, color, points)
        return surf

class SnowGround():
    def __init__(self, screen_res):
        self.width, self.height = screen_res
        self.snow_color = (245, 245, 250)
        self.layers = []
        self.direction = 1

        for i in range(10):
            snow_pile_height = 0.1 + i * 0.1
            surf_height = int(self.height * snow_pile_height)
            phase = random.uniform(0, math.pi * 2)
            surf = Accumulation.snow_pile(self.width, surf_height, self.snow_color, phase=phase)

            self.layers.append({
                "surf": surf,
                "snow_pile_height": snow_pile_height,
                "phase": phase,
                "progress": 0.0,
                "delay": 5.0 + i * 1.2 
            })

        self.time_passed = 0

    def update(self, dt):
        self.time_passed += dt * self.direction

        for i, layer in enumerate(self.layers):
            active_time = (self.time_passed - layer["delay"] * 1000) / 1000.0

            if active_time > 0:
                layer["progress"] = min(1.0, active_time / 1.5)
            else:
                layer["progress"] = max(0.0, active_time / 1.5)

    def draw(self, screen):
        for i, layer in enumerate(self.layers):
            if layer["progress"] > 0:
                alpha = int(layer["progress"] * 255)
                layer["surf"].set_alpha(alpha)
                draw_y = self.height - layer["surf"].get_height()
                screen.blit(layer["surf"], (0, draw_y))

class Sun:
    def __init__(self, screen_res):
        self.width, self.height = screen_res
        self.state = 0
        self.radius = 150
        self.y = self.height + 200
        self.middle = self.height // 2
        self.speed = 200

    def start(self):
        self.state = 1

    def update(self, dt):
        dt_sec = dt / 1000.0

        if self.state == 1:
            self.y -= self.speed * dt_sec
            if self.y <= self.middle:
                self.y = self.middle
                self.state = 2

        elif self.state == 2:
            pass

        elif self.state == 3:
            self.y += self.speed * dt_sec
            if self.y > self.height + 200:
                self.state = 0
                self.y = self.height + 200

    def draw(self, screen):
        if self.state == 0:
            return

        sx, sy = self.width // 2, int(self.y)
        time = pygame.time.get_ticks() / 1000.0
        rays = 12
        ray_length = self.radius + 200

        for i in range(rays):
            angle = (i * (360 / rays)) + (time * 30)
            rad = math.radians(angle)
            
            start_x = sx + math.cos(rad) * (self.radius + 15)
            start_y = sy + math.sin(rad) * (self.radius + 15)
            end_x = sx + math.cos(rad) * ray_length
            end_y = sy + math.sin(rad) * ray_length
            
            pygame.draw.line(screen, (255, 200, 50), (start_x, start_y), (end_x, end_y), 4)

        points = []
        rotation = -time * 0.5
        for i in range(5):
            angle = (i * 2 * math.pi / 5) - (math.pi / 2) + rotation
            x = sx + math.cos(angle) * self.radius
            y = sy + math.sin(angle) * self.radius
            points.append((x, y))


        pygame.draw.polygon(screen, (255, 150, 0), points)
        


if __name__=="__main__":
    main()