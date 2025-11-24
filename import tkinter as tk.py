import tkinter as tk
from tkinter import ttk, messagebox
import json
import pygame
import threading
import random

class Login:
    def __init__(self):
        self.usuarios = self.cargar_usuarios()

    def cargar_usuarios(self):
        try:
            with open('usuarios.json', 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {"profesor": "1234"}

    def guardar_usuarios(self):
        with open('usuarios.json', 'w') as f:
            json.dump(self.usuarios, f, indent=4)

    def registrar_usuario(self, usuario, contrasena, tipo="profesor"):
        if usuario in self.usuarios:
            return False
        self.usuarios[usuario] = contrasena
        self.guardar_usuarios()
        return True

    def validar_login(self, usuario, contrasena, tipo="profesor"):
        return usuario in self.usuarios and self.usuarios[usuario] == contrasena

class RegistroNotas:
    def __init__(self):
        self.notas = self.cargar_notas()

    def cargar_notas(self):
        try:
            with open('notas.json', 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {}

    def guardar_notas(self):
        with open('notas.json', 'w') as f:
            json.dump(self.notas, f, indent=4)

    def calcular_promedio(self, ec, ep, ef):
        return (ec * 0.10) + (ep * 0.40) + (ef * 0.50)

    def agregar_o_modificar_nota(self, nombre, curso, ec, ep, ef):
        promedio = self.calcular_promedio(ec, ep, ef)
        if nombre not in self.notas:
            self.notas[nombre] = {}
        self.notas[nombre][curso] = {'EC': ec, 'EP': ep, 'EF': ef, 'Promedio': promedio}
        self.guardar_notas()

    def eliminar_nota(self, nombre):
        if nombre in self.notas:
            del self.notas[nombre]
            self.guardar_notas()
            return True
        return False

    def sumar_punto_extra(self, nombre):
        if nombre in self.notas:
            for curso, datos in self.notas[nombre].items():
                nuevo_prom = min(datos['Promedio'] + 1, 20)
                self.notas[nombre][curso]['Promedio'] = nuevo_prom
            self.guardar_notas()

class SistemaNotasApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🔥 Portal Escolar - Notas y Desafíos 🔥")
        self.root.geometry("700x700")
        self.login = Login()
        self.registro = RegistroNotas()
        self.modo_oscuro = False
        self.usuario_actual = None

        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.configurar_estilos()
        self.frame_login()

    def configurar_estilos(self):
        fondo = "#fff3e0" if not self.modo_oscuro else "#3e2723"
        texto = "#000000" if not self.modo_oscuro else "#ffffff"
        entrada = "#ffe0b2" if not self.modo_oscuro else "#5d4037"
        boton_bg = "#ef6c00"
        boton_fg = "#fffde7"

        self.root.configure(bg=fondo)
        self.style.configure("TLabel", background=fondo, foreground=texto, font=("Segoe UI", 11))
        self.style.configure("TEntry", fieldbackground=entrada, foreground=texto, font=("Segoe UI", 11))
        self.style.configure("TButton", background=boton_bg, foreground=boton_fg, font=("Segoe UI", 11, "bold"), padding=6)
        self.style.map("TButton",
                       background=[("active", "#fb8c00")],
                       foreground=[("active", "#ffffff")])

    def cambiar_modo(self):
        self.modo_oscuro = not self.modo_oscuro
        self.configurar_estilos()
        if self.usuario_actual is None:
            self.frame_login()
        elif self.usuario_actual == "profesor":
            self.menu_profesor()
        else:
            self.menu_estudiante(self.usuario_actual)

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def boton_modo(self):
        texto_boton = "🌙 Modo Oscuro" if not self.modo_oscuro else "☀️ Modo Claro"
        boton = ttk.Button(self.root, text=texto_boton, command=self.cambiar_modo)
        boton.place(relx=1.0, rely=1.0, anchor="se", x=-10, y=-10)

    def frame_login(self):
        self.clear_window()
        self.usuario_actual = None
        ttk.Label(self.root, text="📚", font=("Segoe UI", 50)).pack(pady=(20, 5))
        ttk.Label(self.root, text="🔥 Portal Escolar - Notas y Desafíos 🔥", font=("Segoe UI", 18, "bold")).pack(pady=10)
        self.boton_modo()

        frame_botones = ttk.Frame(self.root)
        frame_botones.pack(pady=40)

        ttk.Button(frame_botones, text="Login Profesor", width=30, command=self.login_profesor).pack(pady=10)
        ttk.Button(frame_botones, text="Login Estudiante", width=30, command=self.login_estudiante).pack(pady=10)
        ttk.Button(frame_botones, text="Registrar Nuevo Usuario", width=30, command=self.registrar_usuario).pack(pady=10)

    def login_profesor(self):
        self.clear_window()
        ttk.Label(self.root, text="Login Profesor", font=("Segoe UI", 16, "bold")).pack(pady=20)
        self.boton_modo()
        self.entry_usuario = self.crear_entrada("Usuario")
        self.entry_contrasena = self.crear_entrada("Contraseña", mostrar="*")
        ttk.Button(self.root, text="Ingresar", command=lambda: self.validar_login("profesor")).pack(pady=20)
        ttk.Button(self.root, text="Volver", command=self.frame_login).pack()

    def login_estudiante(self):
        self.clear_window()
        ttk.Label(self.root, text="Login Estudiante", font=("Segoe UI", 16, "bold")).pack(pady=20)
        self.boton_modo()
        self.entry_usuario = self.crear_entrada("Usuario")
        self.entry_contrasena = self.crear_entrada("Contraseña", mostrar="*")
        ttk.Button(self.root, text="Ingresar", command=lambda: self.validar_login("estudiante")).pack(pady=20)
        ttk.Button(self.root, text="Volver", command=self.frame_login).pack()

    def registrar_usuario(self):
        self.clear_window()
        ttk.Label(self.root, text="Registrar Nuevo Usuario", font=("Segoe UI", 16, "bold")).pack(pady=20)
        self.boton_modo()
        self.entry_usuario = self.crear_entrada("Nombre de Usuario")
        self.entry_contrasena = self.crear_entrada("Contraseña", mostrar="*")
        ttk.Button(self.root, text="Registrar", command=self.guardar_usuario).pack(pady=20)
        ttk.Button(self.root, text="Volver", command=self.frame_login).pack()

    def crear_entrada(self, texto, mostrar=None):
        ttk.Label(self.root, text=texto).pack()
        entrada = ttk.Entry(self.root, show=mostrar) if mostrar else ttk.Entry(self.root)
        entrada.pack(pady=5)
        return entrada

    def guardar_usuario(self):
        usuario = self.entry_usuario.get()
        contrasena = self.entry_contrasena.get()
        if self.login.registrar_usuario(usuario, contrasena):
            messagebox.showinfo("Éxito", "Usuario registrado exitosamente")
            self.frame_login()
        else:
            messagebox.showerror("Error", "El usuario ya existe")

    def validar_login(self, tipo):
        usuario = self.entry_usuario.get()
        contrasena = self.entry_contrasena.get()
        if self.login.validar_login(usuario, contrasena, tipo):
            self.usuario_actual = usuario if tipo == "estudiante" else "profesor"
            if tipo == "profesor":
                self.menu_profesor()
            else:
                self.menu_estudiante(usuario)
        else:
            messagebox.showerror("Error", "Usuario o contraseña incorrectos")
            self.frame_login()

    def menu_profesor(self):
        self.clear_window()
        self.usuario_actual = "profesor"
        ttk.Label(self.root, text="Menú Profesor", font=("Segoe UI", 16, "bold")).pack(pady=20)
        self.boton_modo()
        ttk.Button(self.root, text="Agregar/Modificar Nota", width=30, command=self.formulario_nota).pack(pady=5)
        ttk.Button(self.root, text="Ver Notas", width=30, command=self.ver_notas).pack(pady=5)
        ttk.Button(self.root, text="Eliminar Nota", width=30, command=self.eliminar_nota).pack(pady=5)
        ttk.Button(self.root, text="Ver Todos los Estudiantes", width=30, command=self.ver_todos).pack(pady=5)
        ttk.Button(self.root, text="Volver al Menú Principal", width=30, command=self.frame_login).pack(pady=5)
        ttk.Button(self.root, text="Salir", width=30, command=self.root.quit).pack(pady=20)

    def menu_estudiante(self, estudiante):
        self.clear_window()
        self.usuario_actual = estudiante
        ttk.Label(self.root, text=f"Notas de {estudiante}", font=("Segoe UI", 16, "bold")).pack(pady=20)
        self.boton_modo()
        if estudiante in self.registro.notas:
            for curso, datos in self.registro.notas[estudiante].items():
                info = f"Curso: {curso} | EC={datos['EC']}, EP={datos['EP']}, EF={datos['EF']}, Prom={datos['Promedio']:.2f}"
                ttk.Label(self.root, text=info).pack(pady=5)
        else:
            ttk.Label(self.root, text="No tienes notas registradas").pack()

        ttk.Button(self.root, text="🚗 Desafío Carrera", command=self.iniciar_juego_carrera).pack(pady=10)
        ttk.Button(self.root, text="🧩 Desafío Tetris", command=self.iniciar_juego_tetris).pack(pady=10)
        ttk.Button(self.root, text="Volver", command=self.frame_login).pack(pady=20)
    def formulario_nota(self):
        self.clear_window()
        ttk.Label(self.root, text="Registrar Nota", font=("Segoe UI", 16, "bold")).pack(pady=20)
        self.boton_modo()
        campos = ["Nombre", "Curso", "EC (10%)", "EP (40%)", "EF (50%)"]
        self.entries = {}
        for campo in campos:
            self.entries[campo] = self.crear_entrada(campo)

        ttk.Button(self.root, text="Guardar", command=self.guardar_nota).pack(pady=10)
        ttk.Button(self.root, text="Volver", command=self.menu_profesor).pack()

    def guardar_nota(self):
        nombre = self.entries["Nombre"].get().strip()
        curso = self.entries["Curso"].get().strip()
        try:
            if not nombre.replace(" ", "").isalpha():
                raise ValueError("El nombre debe contener solo letras.")
            if not curso:
                raise ValueError("El curso no puede estar vacío.")
            ec = float(self.entries["EC (10%)"].get())
            ep = float(self.entries["EP (40%)"].get())
            ef = float(self.entries["EF (50%)"].get())
            for nota, campo in zip([ec, ep, ef], ["EC", "EP", "EF"]):
                if not (0 <= nota <= 20):
                    raise ValueError(f"La nota de {campo} debe estar entre 0 y 20.")
            self.registro.agregar_o_modificar_nota(nombre, curso, ec, ep, ef)
            messagebox.showinfo("Éxito", f"Notas de {nombre} guardadas.")
            self.menu_profesor()
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def ver_notas(self):
        self.clear_window()
        ttk.Label(self.root, text="Notas Registradas", font=("Segoe UI", 16, "bold")).pack(pady=20)
        self.boton_modo()
        if not self.registro.notas:
            ttk.Label(self.root, text="No hay notas registradas").pack()
        else:
            for nombre, cursos in self.registro.notas.items():
                for curso, datos in cursos.items():
                    info = f"{nombre} - {curso}: EC={datos['EC']}, EP={datos['EP']}, EF={datos['EF']}, Prom={datos['Promedio']:.2f}"
                    ttk.Label(self.root, text=info).pack(pady=2)
        ttk.Button(self.root, text="Volver", command=self.menu_profesor).pack(pady=20)

    def eliminar_nota(self):
        self.clear_window()
        ttk.Label(self.root, text="Eliminar Nota", font=("Segoe UI", 16, "bold")).pack(pady=20)
        self.boton_modo()
        entry_nombre = self.crear_entrada("Nombre del Estudiante")

        def eliminar():
            nombre = entry_nombre.get().strip()
            if self.registro.eliminar_nota(nombre):
                messagebox.showinfo("Éxito", f"Nota de {nombre} eliminada.")
                self.menu_profesor()
            else:
                messagebox.showerror("Error", "El estudiante no tiene notas registradas.")

        ttk.Button(self.root, text="Eliminar", command=eliminar).pack(pady=10)
        ttk.Button(self.root, text="Volver", command=self.menu_profesor).pack(pady=5)

    def ver_todos(self):
        self.clear_window()
        ttk.Label(self.root, text="Todos los Estudiantes", font=("Segoe UI", 16, "bold")).pack(pady=20)
        self.boton_modo()
        if not self.registro.notas:
            ttk.Label(self.root, text="No hay estudiantes registrados.").pack()
        else:
            for nombre in self.registro.notas.keys():
                ttk.Label(self.root, text=nombre).pack(pady=2)
        ttk.Button(self.root, text="Volver", command=self.menu_profesor).pack(pady=20)
    def iniciar_juego_carrera(self):
        threading.Thread(target=self.juego_carrera, daemon=True).start()

    def juego_carrera(self):
        pygame.init()
        ancho, alto = 600, 400
        pantalla = pygame.display.set_mode((ancho, alto))
        pygame.display.set_caption("🚗 Desafío Carrera")

        reloj = pygame.time.Clock()
        fuente = pygame.font.SysFont("Arial", 24)

        BLANCO = (255, 255, 255)
        NEGRO = (0, 0, 0)
        ROJO = (255, 0, 0)
        VERDE = (0, 255, 0)

        coche = pygame.Rect(50, alto // 2 - 25, 50, 50)
        velocidad = 5

        puntos = 0
        meta_puntos = 50
        jugando = True

        obstaculos = [pygame.Rect(ancho + i * 300, random.randint(0, alto - 50), 50, 50) for i in range(5)]
        velocidad_obstaculos = 5

        while jugando:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    jugando = False

            teclas = pygame.key.get_pressed()
            if teclas[pygame.K_UP] and coche.top > 0:
                coche.y -= velocidad
            if teclas[pygame.K_DOWN] and coche.bottom < alto:
                coche.y += velocidad

            for obstaculo in obstaculos:
                obstaculo.x -= velocidad_obstaculos
                if obstaculo.right < 0:
                    obstaculo.x = ancho + random.randint(200, 400)
                    obstaculo.y = random.randint(0, alto - 50)
                    puntos += 10

            if any(coche.colliderect(obst) for obst in obstaculos):
                jugando = False

            if puntos >= meta_puntos:
                jugando = False
                self.registro.sumar_punto_extra(self.usuario_actual)
                messagebox.showinfo("¡Felicidades!", "¡Ganaste la carrera! +1 punto extra en tus notas.")
                self.menu_estudiante(self.usuario_actual)

            pantalla.fill(NEGRO)
            pygame.draw.rect(pantalla, VERDE, coche)
            for obstaculo in obstaculos:
                pygame.draw.rect(pantalla, ROJO, obstaculo)

            texto_puntos = fuente.render(f"Puntos: {puntos}", True, BLANCO)
            pantalla.blit(texto_puntos, (10, 10))

            pygame.display.flip()
            reloj.tick(30)

        if puntos < meta_puntos:
            messagebox.showinfo("Perdiste", "Has chocado. Intenta de nuevo.")
            self.menu_estudiante(self.usuario_actual)

        pygame.quit()

    def iniciar_juego_tetris(self):
        threading.Thread(target=self.juego_tetris, daemon=True).start()

    def juego_tetris(self):
        pygame.init()
        ANCHO, ALTO = 300, 600
        TAM_BLOQUE = 30
        pantalla = pygame.display.set_mode((ANCHO, ALTO))
        pygame.display.set_caption("🧩 Desafío Tetris Académico")

        reloj = pygame.time.Clock()
        fuente = pygame.font.SysFont("Arial", 24)

        colores = [
            (255, 87, 34), (255, 152, 0), (255, 193, 7),
            (255, 111, 0), (255, 171, 64)
        ]

        figuras = [
            [[1, 1, 1, 1]],
            [[1, 1], [1, 1]],
            [[0, 1, 0], [1, 1, 1]],
            [[1, 0, 0], [1, 1, 1]],
            [[0, 0, 1], [1, 1, 1]]
        ]

        tablero = [[0 for _ in range(10)] for _ in range(20)]

        def nueva_figura():
            forma = random.choice(figuras)
            color = random.choice(colores)
            return {"forma": forma, "color": color, "x": 3, "y": 0}

        figura_actual = nueva_figura()
        puntos = 0
        meta_puntos = 100
        bajada_rapida = False
        game_over = False

        def puede_moverse(fig, dx, dy):
            for y, fila in enumerate(fig["forma"]):
                for x, val in enumerate(fila):
                    if val:
                        nx, ny = fig["x"] + x + dx, fig["y"] + y + dy
                        if nx < 0 or nx >= 10 or ny >= 20:
                            return False
                        if ny >= 0 and tablero[ny][nx]:
                            return False
            return True

        def fijar_figura(fig):
            nonlocal puntos
            for y, fila in enumerate(fig["forma"]):
                for x, val in enumerate(fila):
                    if val:
                        tablero[fig["y"] + y][fig["x"] + x] = fig["color"]
            limpiar_lineas()

        def limpiar_lineas():
            nonlocal puntos
            nuevas = [fila for fila in tablero if any(cell == 0 for cell in fila)]
            eliminadas = 20 - len(nuevas)
            puntos += eliminadas * 10
            for _ in range(eliminadas):
                nuevas.insert(0, [0 for _ in range(10)])
            for i in range(20):
                tablero[i] = nuevas[i]

        tiempo_caida = 0
        while not game_over:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    pygame.quit()
                    return
                if evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_LEFT and puede_moverse(figura_actual, -1, 0):
                        figura_actual["x"] -= 1
                    if evento.key == pygame.K_RIGHT and puede_moverse(figura_actual, 1, 0):
                        figura_actual["x"] += 1
                    if evento.key == pygame.K_DOWN:
                        bajada_rapida = True

            tiempo_caida += reloj.get_rawtime()
            if tiempo_caida > (100 if bajada_rapida else 500):
                if puede_moverse(figura_actual, 0, 1):
                    figura_actual["y"] += 1
                else:
                    fijar_figura(figura_actual)
                    figura_actual = nueva_figura()
                    if not puede_moverse(figura_actual, 0, 0):
                        game_over = True
                tiempo_caida = 0
                bajada_rapida = False

            pantalla.fill((0, 0, 0))
            for y in range(20):
                for x in range(10):
                    color = tablero[y][x]
                    if color:
                        pygame.draw.rect(pantalla, color, (x * TAM_BLOQUE, y * TAM_BLOQUE, TAM_BLOQUE, TAM_BLOQUE))

            for y, fila in enumerate(figura_actual["forma"]):
                for x, val in enumerate(fila):
                    if val:
                        pygame.draw.rect(pantalla, figura_actual["color"],
                                         ((figura_actual["x"] + x) * TAM_BLOQUE, (figura_actual["y"] + y) * TAM_BLOQUE, TAM_BLOQUE, TAM_BLOQUE))

            texto_puntos = fuente.render(f"Puntos: {puntos}", True, (255, 255, 255))
            pantalla.blit(texto_puntos, (10, 10))

            pygame.display.flip()
            reloj.tick(30)

            if puntos >= meta_puntos:
                self.registro.sumar_punto_extra(self.usuario_actual)
                messagebox.showinfo("¡Felicidades!", "¡Ganaste el desafío Tetris! +1 punto extra en tus notas.")
                self.menu_estudiante(self.usuario_actual)
                pygame.quit()
                return

        messagebox.showinfo("Game Over", "Perdiste en Tetris. Intenta de nuevo.")
        self.menu_estudiante(self.usuario_actual)
        pygame.quit()
if __name__ == "__main__":
    import random
    root = tk.Tk()
    app = SistemaNotasApp(root)
    root.mainloop()
import tkinter as tk
from tkinter import ttk, messagebox
import json
import pygame
import threading
import random

class Login:
    def __init__(self):
        self.usuarios = self.cargar_usuarios()

    def cargar_usuarios(self):
        try:
            with open('usuarios.json', 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {"profesor": "1234"}

    def guardar_usuarios(self):
        with open('usuarios.json', 'w') as f:
            json.dump(self.usuarios, f, indent=4)

    def registrar_usuario(self, usuario, contrasena, tipo="profesor"):
        if usuario in self.usuarios:
            return False
        self.usuarios[usuario] = contrasena
        self.guardar_usuarios()
        return True

    def validar_login(self, usuario, contrasena, tipo="profesor"):
        return usuario in self.usuarios and self.usuarios[usuario] == contrasena

class RegistroNotas:
    def __init__(self):
        self.notas = self.cargar_notas()

    def cargar_notas(self):
        try:
            with open('notas.json', 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {}

    def guardar_notas(self):
        with open('notas.json', 'w') as f:
            json.dump(self.notas, f, indent=4)

    def calcular_promedio(self, ec, ep, ef):
        return (ec * 0.10) + (ep * 0.40) + (ef * 0.50)

    def agregar_o_modificar_nota(self, nombre, curso, ec, ep, ef):
        promedio = self.calcular_promedio(ec, ep, ef)
        if nombre not in self.notas:
            self.notas[nombre] = {}
        self.notas[nombre][curso] = {'EC': ec, 'EP': ep, 'EF': ef, 'Promedio': promedio}
        self.guardar_notas()

    def eliminar_nota(self, nombre):
        if nombre in self.notas:
            del self.notas[nombre]
            self.guardar_notas()
            return True
        return False

    def sumar_punto_extra(self, nombre):
        if nombre in self.notas:
            for curso, datos in self.notas[nombre].items():
                nuevo_prom = min(datos['Promedio'] + 1, 20)
                self.notas[nombre][curso]['Promedio'] = nuevo_prom
            self.guardar_notas()

class SistemaNotasApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🔥 Portal Escolar - Notas y Desafíos 🔥")
        self.root.geometry("700x700")
        self.login = Login()
        self.registro = RegistroNotas()
        self.modo_oscuro = False
        self.usuario_actual = None

        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.configurar_estilos()
        self.frame_login()

    def configurar_estilos(self):
        fondo = "#fff3e0" if not self.modo_oscuro else "#3e2723"
        texto = "#000000" if not self.modo_oscuro else "#ffffff"
        entrada = "#ffe0b2" if not self.modo_oscuro else "#5d4037"
        boton_bg = "#ef6c00"
        boton_fg = "#fffde7"

        self.root.configure(bg=fondo)
        self.style.configure("TLabel", background=fondo, foreground=texto, font=("Segoe UI", 11))
        self.style.configure("TEntry", fieldbackground=entrada, foreground=texto, font=("Segoe UI", 11))
        self.style.configure("TButton", background=boton_bg, foreground=boton_fg, font=("Segoe UI", 11, "bold"), padding=6)
        self.style.map("TButton",
                       background=[("active", "#fb8c00")],
                       foreground=[("active", "#ffffff")])

    def cambiar_modo(self):
        self.modo_oscuro = not self.modo_oscuro
        self.configurar_estilos()
        if self.usuario_actual is None:
            self.frame_login()
        elif self.usuario_actual == "profesor":
            self.menu_profesor()
        else:
            self.menu_estudiante(self.usuario_actual)

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def boton_modo(self):
        texto_boton = "🌙 Modo Oscuro" if not self.modo_oscuro else "☀️ Modo Claro"
        boton = ttk.Button(self.root, text=texto_boton, command=self.cambiar_modo)
        boton.place(relx=1.0, rely=1.0, anchor="se", x=-10, y=-10)

    def frame_login(self):
        self.clear_window()
        self.usuario_actual = None
        ttk.Label(self.root, text="📚", font=("Segoe UI", 50)).pack(pady=(20, 5))
        ttk.Label(self.root, text="🔥 Portal Escolar - Notas y Desafíos 🔥", font=("Segoe UI", 18, "bold")).pack(pady=10)
        self.boton_modo()

        frame_botones = ttk.Frame(self.root)
        frame_botones.pack(pady=40)

        ttk.Button(frame_botones, text="Login Profesor", width=30, command=self.login_profesor).pack(pady=10)
        ttk.Button(frame_botones, text="Login Estudiante", width=30, command=self.login_estudiante).pack(pady=10)
        ttk.Button(frame_botones, text="Registrar Nuevo Usuario", width=30, command=self.registrar_usuario).pack(pady=10)

    def login_profesor(self):
        self.clear_window()
        ttk.Label(self.root, text="Login Profesor", font=("Segoe UI", 16, "bold")).pack(pady=20)
        self.boton_modo()
        self.entry_usuario = self.crear_entrada("Usuario")
        self.entry_contrasena = self.crear_entrada("Contraseña", mostrar="*")
        ttk.Button(self.root, text="Ingresar", command=lambda: self.validar_login("profesor")).pack(pady=20)
        ttk.Button(self.root, text="Volver", command=self.frame_login).pack()

    def login_estudiante(self):
        self.clear_window()
        ttk.Label(self.root, text="Login Estudiante", font=("Segoe UI", 16, "bold")).pack(pady=20)
        self.boton_modo()
        self.entry_usuario = self.crear_entrada("Usuario")
        self.entry_contrasena = self.crear_entrada("Contraseña", mostrar="*")
        ttk.Button(self.root, text="Ingresar", command=lambda: self.validar_login("estudiante")).pack(pady=20)
        ttk.Button(self.root, text="Volver", command=self.frame_login).pack()

    def registrar_usuario(self):
        self.clear_window()
        ttk.Label(self.root, text="Registrar Nuevo Usuario", font=("Segoe UI", 16, "bold")).pack(pady=20)
        self.boton_modo()
        self.entry_usuario = self.crear_entrada("Nombre de Usuario")
        self.entry_contrasena = self.crear_entrada("Contraseña", mostrar="*")
        ttk.Button(self.root, text="Registrar", command=self.guardar_usuario).pack(pady=20)
        ttk.Button(self.root, text="Volver", command=self.frame_login).pack()

    def crear_entrada(self, texto, mostrar=None):
        ttk.Label(self.root, text=texto).pack()
        entrada = ttk.Entry(self.root, show=mostrar) if mostrar else ttk.Entry(self.root)
        entrada.pack(pady=5)
        return entrada

    def guardar_usuario(self):
        usuario = self.entry_usuario.get()
        contrasena = self.entry_contrasena.get()
        if self.login.registrar_usuario(usuario, contrasena):
            messagebox.showinfo("Éxito", "Usuario registrado exitosamente")
            self.frame_login()
        else:
            messagebox.showerror("Error", "El usuario ya existe")

    def validar_login(self, tipo):
        usuario = self.entry_usuario.get()
        contrasena = self.entry_contrasena.get()
        if self.login.validar_login(usuario, contrasena, tipo):
            self.usuario_actual = usuario if tipo == "estudiante" else "profesor"
            if tipo == "profesor":
                self.menu_profesor()
            else:
                self.menu_estudiante(usuario)
        else:
            messagebox.showerror("Error", "Usuario o contraseña incorrectos")
            self.frame_login()

    def menu_profesor(self):
        self.clear_window()
        self.usuario_actual = "profesor"
        ttk.Label(self.root, text="Menú Profesor", font=("Segoe UI", 16, "bold")).pack(pady=20)
        self.boton_modo()
        ttk.Button(self.root, text="Agregar/Modificar Nota", width=30, command=self.formulario_nota).pack(pady=5)
        ttk.Button(self.root, text="Ver Notas", width=30, command=self.ver_notas).pack(pady=5)
        ttk.Button(self.root, text="Eliminar Nota", width=30, command=self.eliminar_nota).pack(pady=5)
        ttk.Button(self.root, text="Ver Todos los Estudiantes", width=30, command=self.ver_todos).pack(pady=5)
        ttk.Button(self.root, text="Volver al Menú Principal", width=30, command=self.frame_login).pack(pady=5)
        ttk.Button(self.root, text="Salir", width=30, command=self.root.quit).pack(pady=20)

    def menu_estudiante(self, estudiante):
        self.clear_window()
        self.usuario_actual = estudiante
        ttk.Label(self.root, text=f"Notas de {estudiante}", font=("Segoe UI", 16, "bold")).pack(pady=20)
        self.boton_modo()
        if estudiante in self.registro.notas:
            for curso, datos in self.registro.notas[estudiante].items():
                info = f"Curso: {curso} | EC={datos['EC']}, EP={datos['EP']}, EF={datos['EF']}, Prom={datos['Promedio']:.2f}"
                ttk.Label(self.root, text=info).pack(pady=5)
        else:
            ttk.Label(self.root, text="No tienes notas registradas").pack()

        ttk.Button(self.root, text="🚗 Desafío Carrera", command=self.iniciar_juego_carrera).pack(pady=10)
        ttk.Button(self.root, text="🧩 Desafío Tetris", command=self.iniciar_juego_tetris).pack(pady=10)
        ttk.Button(self.root, text="Volver", command=self.frame_login).pack(pady=20)
    def formulario_nota(self):
        self.clear_window()
        ttk.Label(self.root, text="Registrar Nota", font=("Segoe UI", 16, "bold")).pack(pady=20)
        self.boton_modo()
        campos = ["Nombre", "Curso", "EC (10%)", "EP (40%)", "EF (50%)"]
        self.entries = {}
        for campo in campos:
            self.entries[campo] = self.crear_entrada(campo)

        ttk.Button(self.root, text="Guardar", command=self.guardar_nota).pack(pady=10)
        ttk.Button(self.root, text="Volver", command=self.menu_profesor).pack()

    def guardar_nota(self):
        nombre = self.entries["Nombre"].get().strip()
        curso = self.entries["Curso"].get().strip()
        try:
            if not nombre.replace(" ", "").isalpha():
                raise ValueError("El nombre debe contener solo letras.")
            if not curso:
                raise ValueError("El curso no puede estar vacío.")
            ec = float(self.entries["EC (10%)"].get())
            ep = float(self.entries["EP (40%)"].get())
            ef = float(self.entries["EF (50%)"].get())
            for nota, campo in zip([ec, ep, ef], ["EC", "EP", "EF"]):
                if not (0 <= nota <= 20):
                    raise ValueError(f"La nota de {campo} debe estar entre 0 y 20.")
            self.registro.agregar_o_modificar_nota(nombre, curso, ec, ep, ef)
            messagebox.showinfo("Éxito", f"Notas de {nombre} guardadas.")
            self.menu_profesor()
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def ver_notas(self):
        self.clear_window()
        ttk.Label(self.root, text="Notas Registradas", font=("Segoe UI", 16, "bold")).pack(pady=20)
        self.boton_modo()
        if not self.registro.notas:
            ttk.Label(self.root, text="No hay notas registradas").pack()
        else:
            for nombre, cursos in self.registro.notas.items():
                for curso, datos in cursos.items():
                    info = f"{nombre} - {curso}: EC={datos['EC']}, EP={datos['EP']}, EF={datos['EF']}, Prom={datos['Promedio']:.2f}"
                    ttk.Label(self.root, text=info).pack(pady=2)
        ttk.Button(self.root, text="Volver", command=self.menu_profesor).pack(pady=20)

    def eliminar_nota(self):
        self.clear_window()
        ttk.Label(self.root, text="Eliminar Nota", font=("Segoe UI", 16, "bold")).pack(pady=20)
        self.boton_modo()
        entry_nombre = self.crear_entrada("Nombre del Estudiante")

        def eliminar():
            nombre = entry_nombre.get().strip()
            if self.registro.eliminar_nota(nombre):
                messagebox.showinfo("Éxito", f"Nota de {nombre} eliminada.")
                self.menu_profesor()
            else:
                messagebox.showerror("Error", "El estudiante no tiene notas registradas.")

        ttk.Button(self.root, text="Eliminar", command=eliminar).pack(pady=10)
        ttk.Button(self.root, text="Volver", command=self.menu_profesor).pack(pady=5)

    def ver_todos(self):
        self.clear_window()
        ttk.Label(self.root, text="Todos los Estudiantes", font=("Segoe UI", 16, "bold")).pack(pady=20)
        self.boton_modo()
        if not self.registro.notas:
            ttk.Label(self.root, text="No hay estudiantes registrados.").pack()
        else:
            for nombre in self.registro.notas.keys():
                ttk.Label(self.root, text=nombre).pack(pady=2)
        ttk.Button(self.root, text="Volver", command=self.menu_profesor).pack(pady=20)
    def iniciar_juego_carrera(self):
        threading.Thread(target=self.juego_carrera, daemon=True).start()

    def juego_carrera(self):
        pygame.init()
        ancho, alto = 600, 400
        pantalla = pygame.display.set_mode((ancho, alto))
        pygame.display.set_caption("🚗 Desafío Carrera")

        reloj = pygame.time.Clock()
        fuente = pygame.font.SysFont("Arial", 24)

        BLANCO = (255, 255, 255)
        NEGRO = (0, 0, 0)
        ROJO = (255, 0, 0)
        VERDE = (0, 255, 0)

        coche = pygame.Rect(50, alto // 2 - 25, 50, 50)
        velocidad = 5

        puntos = 0
        meta_puntos = 50
        jugando = True

        obstaculos = [pygame.Rect(ancho + i * 300, random.randint(0, alto - 50), 50, 50) for i in range(5)]
        velocidad_obstaculos = 5

        while jugando:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    jugando = False

            teclas = pygame.key.get_pressed()
            if teclas[pygame.K_UP] and coche.top > 0:
                coche.y -= velocidad
            if teclas[pygame.K_DOWN] and coche.bottom < alto:
                coche.y += velocidad

            for obstaculo in obstaculos:
                obstaculo.x -= velocidad_obstaculos
                if obstaculo.right < 0:
                    obstaculo.x = ancho + random.randint(200, 400)
                    obstaculo.y = random.randint(0, alto - 50)
                    puntos += 10

            if any(coche.colliderect(obst) for obst in obstaculos):
                jugando = False

            if puntos >= meta_puntos:
                jugando = False
                self.registro.sumar_punto_extra(self.usuario_actual)
                messagebox.showinfo("¡Felicidades!", "¡Ganaste la carrera! +1 punto extra en tus notas.")
                self.menu_estudiante(self.usuario_actual)

            pantalla.fill(NEGRO)
            pygame.draw.rect(pantalla, VERDE, coche)
            for obstaculo in obstaculos:
                pygame.draw.rect(pantalla, ROJO, obstaculo)

            texto_puntos = fuente.render(f"Puntos: {puntos}", True, BLANCO)
            pantalla.blit(texto_puntos, (10, 10))

            pygame.display.flip()
            reloj.tick(30)

        if puntos < meta_puntos:
            messagebox.showinfo("Perdiste", "Has chocado. Intenta de nuevo.")
            self.menu_estudiante(self.usuario_actual)

        pygame.quit()

    def iniciar_juego_tetris(self):
        threading.Thread(target=self.juego_tetris, daemon=True).start()

    def juego_tetris(self):
        pygame.init()
        ANCHO, ALTO = 300, 600
        TAM_BLOQUE = 30
        pantalla = pygame.display.set_mode((ANCHO, ALTO))
        pygame.display.set_caption("🧩 Desafío Tetris Académico")

        reloj = pygame.time.Clock()
        fuente = pygame.font.SysFont("Arial", 24)

        colores = [
            (255, 87, 34), (255, 152, 0), (255, 193, 7),
            (255, 111, 0), (255, 171, 64)
        ]

        figuras = [
            [[1, 1, 1, 1]],
            [[1, 1], [1, 1]],
            [[0, 1, 0], [1, 1, 1]],
            [[1, 0, 0], [1, 1, 1]],
            [[0, 0, 1], [1, 1, 1]]
        ]

        tablero = [[0 for _ in range(10)] for _ in range(20)]

        def nueva_figura():
            forma = random.choice(figuras)
            color = random.choice(colores)
            return {"forma": forma, "color": color, "x": 3, "y": 0}

        figura_actual = nueva_figura()
        puntos = 0
        meta_puntos = 100
        bajada_rapida = False
        game_over = False

        def puede_moverse(fig, dx, dy):
            for y, fila in enumerate(fig["forma"]):
                for x, val in enumerate(fila):
                    if val:
                        nx, ny = fig["x"] + x + dx, fig["y"] + y + dy
                        if nx < 0 or nx >= 10 or ny >= 20:
                            return False
                        if ny >= 0 and tablero[ny][nx]:
                            return False
            return True

        def fijar_figura(fig):
            nonlocal puntos
            for y, fila in enumerate(fig["forma"]):
                for x, val in enumerate(fila):
                    if val:
                        tablero[fig["y"] + y][fig["x"] + x] = fig["color"]
            limpiar_lineas()

        def limpiar_lineas():
            nonlocal puntos
            nuevas = [fila for fila in tablero if any(cell == 0 for cell in fila)]
            eliminadas = 20 - len(nuevas)
            puntos += eliminadas * 10
            for _ in range(eliminadas):
                nuevas.insert(0, [0 for _ in range(10)])
            for i in range(20):
                tablero[i] = nuevas[i]

        tiempo_caida = 0
        while not game_over:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    pygame.quit()
                    return
                if evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_LEFT and puede_moverse(figura_actual, -1, 0):
                        figura_actual["x"] -= 1
                    if evento.key == pygame.K_RIGHT and puede_moverse(figura_actual, 1, 0):
                        figura_actual["x"] += 1
                    if evento.key == pygame.K_DOWN:
                        bajada_rapida = True

            tiempo_caida += reloj.get_rawtime()
            if tiempo_caida > (100 if bajada_rapida else 500):
                if puede_moverse(figura_actual, 0, 1):
                    figura_actual["y"] += 1
                else:
                    fijar_figura(figura_actual)
                    figura_actual = nueva_figura()
                    if not puede_moverse(figura_actual, 0, 0):
                        game_over = True
                tiempo_caida = 0
                bajada_rapida = False

            pantalla.fill((0, 0, 0))
            for y in range(20):
                for x in range(10):
                    color = tablero[y][x]
                    if color:
                        pygame.draw.rect(pantalla, color, (x * TAM_BLOQUE, y * TAM_BLOQUE, TAM_BLOQUE, TAM_BLOQUE))

            for y, fila in enumerate(figura_actual["forma"]):
                for x, val in enumerate(fila):
                    if val:
                        pygame.draw.rect(pantalla, figura_actual["color"],
                                         ((figura_actual["x"] + x) * TAM_BLOQUE, (figura_actual["y"] + y) * TAM_BLOQUE, TAM_BLOQUE, TAM_BLOQUE))

            texto_puntos = fuente.render(f"Puntos: {puntos}", True, (255, 255, 255))
            pantalla.blit(texto_puntos, (10, 10))

            pygame.display.flip()
            reloj.tick(30)

            if puntos >= meta_puntos:
                self.registro.sumar_punto_extra(self.usuario_actual)
                messagebox.showinfo("¡Felicidades!", "¡Ganaste el desafío Tetris! +1 punto extra en tus notas.")
                self.menu_estudiante(self.usuario_actual)
                pygame.quit()
                return

        messagebox.showinfo("Game Over", "Perdiste en Tetris. Intenta de nuevo.")
        self.menu_estudiante(self.usuario_actual)
        pygame.quit()
if __name__ == "__main__":
    import random
    root = tk.Tk()
    app = SistemaNotasApp(root)
    root.mainloop()