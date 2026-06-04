import os
import warnings
import pygame
import random
import math
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
from PIL import Image

# Uyarıları ve pygame mesajını gizle
warnings.filterwarnings("ignore", category=UserWarning, module='pygame.pkgdata')
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"

# --- DEĞİŞKENLER ---
textures = {}
ship_x = 0.0
ground_offset = 0.0
score = 0
nadir_item_count = 0
game_state = "MOON"  # MOON -> MARS -> EARTH -> FINISHED
portal_spawned = False
portal_obj = None
objects = []
transition_start_time = 0
target_planet = ""


# --- YARDIMCI FONKSİYONLAR ---
def load_texture(filename):
    path = os.path.join("textures", filename)
    if not os.path.exists(path):
        print(f"HATA: {path} bulunamadı!")
        return None
    try:
        img = Image.open(path)
        img = img.transpose(Image.FLIP_TOP_BOTTOM)
        img_data = img.convert("RGBA").tobytes()
        width, height = img.size
        tex_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, tex_id)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, img_data)
        return tex_id
    except Exception as e:
        print(f"HATA: {filename} yüklenirken sorun çıktı: {e}")
        return None


def draw_text(x, y, text, size=32, color=(255, 255, 255)):
    font = pygame.font.SysFont('Arial', size)
    text_surface = font.render(text, True, color)
    text_data = pygame.image.tostring(text_surface, "RGBA", True)
    width, height = text_surface.get_size()
    glWindowPos2d(x, y)
    glDrawPixels(width, height, GL_RGBA, GL_UNSIGNED_BYTE, text_data)


# --- GEOMETRİ VE ÇİZİM FONKSİYONLARI ---
def draw_cube():
    glBegin(GL_QUADS)
    glTexCoord2f(0, 0);
    glVertex3f(-0.5, -0.5, 0.5)
    glTexCoord2f(1, 0);
    glVertex3f(0.5, -0.5, 0.5)
    glTexCoord2f(1, 1);
    glVertex3f(0.5, 0.5, 0.5)
    glTexCoord2f(0, 1);
    glVertex3f(-0.5, 0.5, 0.5)
    glVertex3f(-0.5, -0.5, -0.5);
    glVertex3f(0.5, -0.5, -0.5);
    glVertex3f(0.5, 0.5, -0.5);
    glVertex3f(-0.5, 0.5, -0.5)
    glVertex3f(-0.5, 0.5, -0.5);
    glVertex3f(0.5, 0.5, -0.5);
    glVertex3f(0.5, 0.5, 0.5);
    glVertex3f(-0.5, 0.5, 0.5)
    glVertex3f(-0.5, -0.5, -0.5);
    glVertex3f(0.5, -0.5, -0.5);
    glVertex3f(0.5, -0.5, 0.5);
    glVertex3f(-0.5, -0.5, 0.5)
    glVertex3f(0.5, -0.5, -0.5);
    glVertex3f(0.5, 0.5, -0.5);
    glVertex3f(0.5, 0.5, 0.5);
    glVertex3f(0.5, -0.5, 0.5)
    glVertex3f(-0.5, -0.5, -0.5);
    glVertex3f(-0.5, 0.5, -0.5);
    glVertex3f(-0.5, 0.5, 0.5);
    glVertex3f(-0.5, -0.5, 0.5)
    glEnd()

#arka plan çizim fonksiyonu
def draw_background(texture_id):
    glDisable(GL_DEPTH_TEST)
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, texture_id)
    glColor3f(1, 1, 1)
    glPushMatrix()
    glLoadIdentity()
    glBegin(GL_QUADS)
    glTexCoord2f(0, 0);
    glVertex3f(-1.0, -1.0, -0.99)
    glTexCoord2f(1, 0);
    glVertex3f(1.0, -1.0, -0.99)
    glTexCoord2f(1, 1);
    glVertex3f(1.0, 1.0, -0.99)
    glTexCoord2f(0, 1);
    glVertex3f(-1.0, 1.0, -0.99)
    glEnd()
    glPopMatrix()
    glEnable(GL_DEPTH_TEST)


def draw_ground(texture_id):
    global ground_offset
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, texture_id)
    glColor3f(1, 1, 1)
    glBegin(GL_QUADS)
    glTexCoord2f(0, 0 + ground_offset);
    glVertex3f(-15, -1, 15)
    glTexCoord2f(1, 0 + ground_offset);
    glVertex3f(15, -1, 15)
    glTexCoord2f(1, 30 + ground_offset);
    glVertex3f(15, -1, -150)
    glTexCoord2f(0, 30 + ground_offset);
    glVertex3f(-15, -1, -150)
    glEnd()
    glDisable(GL_TEXTURE_2D)
    ground_offset += 0.03


def draw_ship(texture_id, x_pos):
    if texture_id is not None:
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, texture_id)
        glColor3f(1, 1, 1)
    glPushMatrix()
    glTranslatef(x_pos, -0.2, 5)
    glScalef(4, 4, 4)
    glBegin(GL_QUADS)
    glTexCoord2f(0, 0);
    glVertex3f(-0.8, 0, 1)
    glTexCoord2f(1, 0);
    glVertex3f(0.8, 0, 1)
    glTexCoord2f(1, 1);
    glVertex3f(0.8, 0, -1)
    glTexCoord2f(0, 1);
    glVertex3f(-0.8, 0, -1)
    glEnd()
    glPopMatrix()
    glDisable(GL_TEXTURE_2D)


# --- OYUN MANTIĞI ---
def spawn_object():
    global nadir_item_count, objects
    if nadir_item_count >= 3:
        return
    x = random.uniform(-10, 10)
    y = 0.8
    z = -100
    tip = random.choices([0, 1, 2, 3], weights=[41, 39, 5, 15], k=1)[0]
    #weightler = 0: asteroid, 1: star, 2: nadir taş, 3: kara delik
    objects.append([x, y, z, tip])


def check_portal():
    global portal_obj, portal_spawned, nadir_item_count, ship_x, game_state, textures, transition_start_time, target_planet
    if nadir_item_count >= 3 and not portal_spawned:
        portal_obj = [0, 1.5, -100]
        portal_spawned = True
    if portal_spawned and portal_obj:
        portal_obj[2] += 0.4

        # Dünya'da portal yerine "İniş Bölgesi" (Landing Zone) çiziyoruz
        glEnable(GL_TEXTURE_2D)
        if game_state == "EARTH":
            glBindTexture(GL_TEXTURE_2D, textures.get("landing_zone", textures["portal"]))
        else:
            glBindTexture(GL_TEXTURE_2D, textures["portal"])

        glPushMatrix()
        glTranslatef(portal_obj[0], portal_obj[1], portal_obj[2])
        glScalef(8, 8, 1)
        if game_state != "EARTH":  # Portal döner, iniş pisti sabit kalır
            glRotatef(pygame.time.get_ticks() * 0.2, 0, 0, 1)
        draw_cube()
        glPopMatrix()

        if abs(portal_obj[0] - ship_x) < 5.0 and abs(portal_obj[2] - 5) < 2.0:
            if game_state == "MOON":
                target_planet = "MARS"
                game_state = "TRANSITION"
                transition_start_time = pygame.time.get_ticks()
            elif game_state == "MARS":
                target_planet = "DUNYA"
                game_state = "TRANSITION"
                transition_start_time = pygame.time.get_ticks()
            elif game_state == "EARTH":
                game_state = "FINISHED"  # Oyun Bitti!

            portal_spawned = False
            portal_obj = None


def draw_objects(textures):
    global objects, score, nadir_item_count, ship_x
    for obj in objects[:]:
        obj[2] += 0.5
        dist_x = abs(obj[0] - ship_x)
        dist_z = abs(obj[2] - 5)
        if obj[3] == 3:  # Kara Delik
            if dist_x < 3.5 and dist_z < 2.0:
                score -= 10
                objects.remove(obj);
                continue
        elif dist_x < 2.0 and dist_z < 1.0:
            if obj[3] == 0:
                score -= 5
            elif obj[3] == 1:
                score += 10
            elif obj[3] == 2:
                nadir_item_count += 1
            objects.remove(obj);
            continue
        if obj[2] > 15:
            objects.remove(obj);
            continue

        glEnable(GL_TEXTURE_2D)
        if obj[3] == 0:
            glBindTexture(GL_TEXTURE_2D, textures['asteroid'])
        elif obj[3] == 1:
            glBindTexture(GL_TEXTURE_2D, textures['star'])
        elif obj[3] == 2:
            glBindTexture(GL_TEXTURE_2D, textures['moon_stone'])
        elif obj[3] == 3:
            glBindTexture(GL_TEXTURE_2D, textures["blackhole"])
        glPushMatrix()
        glTranslatef(obj[0], obj[1], obj[2])
        if obj[3] == 3: glScalef(2.2, 2.2, 2.2)
        glScalef(2, 2, 2)
        draw_cube()
        glPopMatrix()


# --- ANA FONKSİYON ---
def main():
    global ship_x, textures, score, nadir_item_count, game_state, portal_spawned, objects, transition_start_time, target_planet
    pygame.init()
    display = (800, 600)
    pygame.display.set_mode(display, DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Uzay Yolculuğu: Final")
    glMatrixMode(GL_PROJECTION)
    gluPerspective(45, (display[0] / display[1]), 0.1, 200.0)
    glMatrixMode(GL_MODELVIEW)
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    # Dokuları Yükle
    textures["moon"] = load_texture("moon_ground.jpg")
    textures["ship"] = load_texture("spaceship.png")
    textures["asteroid"] = load_texture("asteroid.png")
    textures["star"] = load_texture("star.png")
    textures["moon_stone"] = load_texture("moon_stone.png")
    textures["blackhole"] = load_texture("kara_delik.png")
    textures["space"] = load_texture("space.jpg")
    textures["portal"] = load_texture("portal.png")
    textures["landing_zone"] = load_texture("landing_zone.png")  # Dünya finali için pist

    tex_mars_ground = load_texture("mars_ground.jpg")
    tex_mars_stone = load_texture("mars_stone.png")
    tex_earth_ground = load_texture("earth_ground.jpg")
    tex_earth_stone = load_texture("earth_stone.png")

    clock = pygame.time.Clock()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); quit()

        # --- DURUM: FINISHED (OYUN BİTTİ EKRANI) ---
        if game_state == "FINISHED":
            glClearColor(0, 0, 0, 1)
            glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
            glDisable(GL_DEPTH_TEST)
            draw_text(250, 450, "GÖREV TAMAMLANDI!", 48, (0, 255, 0))
            draw_text(300, 350, "DÜNYA'YA HOŞ GELDİNİZ", 32)
            draw_text(320, 250, f"TOPLAM SKOR: {score}", 32, (255, 215, 0))
            draw_text(240, 150, "Çıkmak için pencereyi kapatın.", 24, (200, 200, 200))
            pygame.display.flip()
            continue

        # --- DURUM: TRANSITION ---
        if game_state == "TRANSITION":
            current_t = pygame.time.get_ticks()
            if current_t - transition_start_time < 3000:
                r = (math.sin(current_t * 0.01) + 1) / 2
                g = (math.sin(current_t * 0.01 + 2) + 1) / 2
                b = (math.sin(current_t * 0.01 + 4) + 1) / 2
                glClearColor(r, g, b, 1)
                glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
                glDisable(GL_DEPTH_TEST)
                draw_text(220, 350, "SOLUCAN DELİĞİ AKTİF!", 32)
                draw_text(280, 280, f"HEDEF: {target_planet}", 32)
                glEnable(GL_DEPTH_TEST)
                pygame.display.flip()
                continue
            else:
                if target_planet == "MARS":
                    game_state = "MARS"
                    textures["moon"] = tex_mars_ground
                    textures["moon_stone"] = tex_mars_stone
                    glClearColor(0.2, 0, 0, 1)
                elif target_planet == "DUNYA":
                    game_state = "EARTH"
                    textures["moon"] = tex_earth_ground
                    textures["moon_stone"] = tex_earth_stone
                    glClearColor(0, 0.1, 0.3, 1)
                nadir_item_count = 0
                objects.clear()

        keys = pygame.key.get_pressed()
        if (keys[K_a] or keys[K_LEFT]) and ship_x > -12: ship_x -= 0.2
        if (keys[K_d] or keys[K_RIGHT]) and ship_x < 12: ship_x += 0.2

        if game_state in ["MOON", "MARS", "EARTH"]:
            if random.random() < 0.02: spawn_object()

        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        if "space" in textures: draw_background(textures["space"])
        glLoadIdentity()
        gluLookAt(0, 8, 25, 0, 0, 0, 0, 1, 0)

        if "moon" in textures: draw_ground(textures["moon"])
        draw_objects(textures)
        check_portal()

        if "ship" in textures: draw_ship(textures["ship"], ship_x)

        # UI
        glDisable(GL_DEPTH_TEST)
        draw_text(10, 560, f"Skor: {score}")
        draw_text(10, 520, f"Nadir Taş: {nadir_item_count}/3")
        draw_text(600, 560, f"KONUM: {game_state}")

        if nadir_item_count >= 3:
            msg = "INIŞ BÖLGESINE YÖNEL!" if game_state == "EARTH" else "SOLUCAN DELİĞİNE GİR!"
            draw_text(220, 400, msg, 32, (255, 255, 0))
        glEnable(GL_DEPTH_TEST)

        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()