"""Simulador de Máquina de Turing (un solo archivo).

Para ejecutarlo:  python simulador_turing.py
"""

import json
import math
import tkinter as tk
from itertools import product
from tkinter import filedialog, messagebox, ttk

# ========== Lógica de la máquina ==========
BLANCO = "B"
ACEPTA, RECHAZA = "qF", "qR"
MOVIMIENTOS = {"L": -1, "R": 1, "N": 0}  # Izquierda, Derecha, No moverse


def leer_celda(texto, simbolo):
    """'q1 a R' -> ('q1', 'a', 'R').  'qR' -> rechazar.  Vacío -> None."""
    partes = texto.split()
    if not partes or partes == ["-"]:
        return None
    if partes == [RECHAZA]:
        return (RECHAZA, simbolo, "N")
    if len(partes) != 3:
        raise ValueError("escribe: estado símbolo movimiento (ej. q1 a R), qR o déjala vacía")
    nuevo, escribe, mueve = partes
    mueve = mueve.upper()
    if len(escribe) != 1:
        raise ValueError("el símbolo a escribir debe ser un solo carácter")
    if mueve not in MOVIMIENTOS:
        raise ValueError("el movimiento debe ser R, L o N")
    return (nuevo, escribe, mueve)


def leer_tabla(estados, simbolos, celdas):
    """Convierte la tabla (lista de filas) en un diccionario de reglas."""
    if len(set(estados)) != len(estados):
        raise ValueError("Hay estados repetidos.")
    if len(set(simbolos)) != len(simbolos):
        raise ValueError("Hay símbolos repetidos.")
    if any(len(s) != 1 or s.isspace() for s in simbolos):
        raise ValueError("Cada símbolo de columna debe ser un solo carácter.")
    reglas = {}
    for estado, fila in zip(estados, celdas):
        for simbolo, texto in zip(simbolos, fila):
            try:
                regla = leer_celda(texto, simbolo)
            except ValueError as error:
                raise ValueError(f"Celda ({estado}, {simbolo}): {error}.") from None
            if regla is None:
                continue
            if regla[0] not in (*estados, ACEPTA, RECHAZA):
                raise ValueError(f"Celda ({estado}, {simbolo}): el estado {regla[0]} "
                                 "no tiene fila en la tabla.")
            reglas[(estado, simbolo)] = regla
    return reglas


class MaquinaTuring:
    def __init__(self, reglas, entrada="", inicial="q0"):
        self.reglas = reglas
        self.inicial = inicial
        self.reiniciar(entrada)

    def reiniciar(self, entrada):
        # Diccionario posición -> símbolo: así la cinta es "infinita"
        self.cinta = {i: s for i, s in enumerate(entrada) if s != BLANCO}
        self.cabezal = 0
        self.estado = self.inicial
        self.pasos = 0
        self.ultima_regla = None
        self.anteriores = []  # fotos para poder retroceder

    def retroceder(self):
        """Deshace el último paso."""
        if not self.anteriores:
            return False
        (self.cinta, self.cabezal, self.estado,
         self.pasos, self.ultima_regla) = self.anteriores.pop()
        return True

    def configuracion(self):
        """Descripción instantánea, ej: ab[q3]1"""
        usados = [*self.cinta, self.cabezal]
        texto = ""
        for i in range(min(usados), max(usados) + 1):
            texto += (f"[{self.estado}]" if i == self.cabezal else "") + self.leer(i)
        return texto

    def leer(self, pos=None):
        return self.cinta.get(self.cabezal if pos is None else pos, BLANCO)

    @property
    def resultado(self):
        """None si aún puede avanzar; si no, 'ACEPTADA' o 'RECHAZADA'."""
        if self.estado == ACEPTA:
            return "ACEPTADA"
        if self.estado == RECHAZA or (self.estado, self.leer()) not in self.reglas:
            return "RECHAZADA"
        return None

    def paso(self):
        """Aplica una regla. Devuelve False si la máquina ya se detuvo."""
        if self.resultado:
            return False
        clave = (self.estado, self.leer())
        nuevo, escribe, mueve = self.reglas[clave]
        self.anteriores.append((dict(self.cinta), self.cabezal, self.estado,
                                self.pasos, self.ultima_regla))
        if escribe == BLANCO:
            self.cinta.pop(self.cabezal, None)
        else:
            self.cinta[self.cabezal] = escribe
        self.cabezal += MOVIMIENTOS[mueve]
        self.estado = nuevo
        self.pasos += 1
        self.ultima_regla = clave
        return True

    def contenido(self):
        """Texto de la cinta, sin los blancos de los extremos."""
        if not self.cinta:
            return ""
        return "".join(self.leer(i) for i in range(min(self.cinta), max(self.cinta) + 1))


def evaluar(reglas, cadena, limite=2000):
    """Corre una cadena completa: 'ACEPTADA', 'RECHAZADA' o 'SIN DECIDIR'."""
    m = MaquinaTuring(reglas, cadena)
    while m.pasos < limite and m.paso():
        pass
    return m.resultado or "SIN DECIDIR"


def generar_cadenas(alfabeto, largo_max):
    """Todas las cadenas del alfabeto, de la vacía hasta largo_max."""
    for largo in range(largo_max + 1):
        for letras in product(alfabeto, repeat=largo):
            yield "".join(letras)


# ========== Ejemplos ==========
def ejemplo(descripcion, alfabeto, simbolos, entrada, pruebas, filas):
    return dict(descripcion=descripcion, alfabeto=alfabeto, simbolos=simbolos.split(),
                entrada=entrada, pruebas=pruebas, filas=filas)


EJEMPLOS = {
    "Contiene a, b y 1": ejemplo(
        "Acepta cadenas con al menos una a, una b y un 1", "ab1", "a b 1 B",
        "ab1", "ab1, 1ba, aab11b, ab, a1, b1, aaa",
        {"q0": ["q1 a R", "q2 b R", "q5 1 R", "qR"],
         "q1": ["q1 a R", "q3 b R", "q6 1 R", "qR"],
         "q2": ["q3 a R", "q2 b R", "q7 1 R", "qR"],
         "q3": ["q3 a R", "q3 b R", "q8 1 R", "qR"],
         "q5": ["q6 a R", "q7 b R", "q5 1 R", "qR"],
         "q6": ["q6 a R", "q8 b R", "q6 1 R", "qR"],
         "q7": ["q8 a R", "q7 b R", "q7 1 R", "qR"],
         "q8": ["q8 a R", "q8 b R", "q8 1 R", "qF B R"]}),
    "Lenguaje aⁿbⁿ": ejemplo(
        "Acepta la misma cantidad de a y luego de b", "ab", "a b X Y B",
        "aaabbb", "ab, aabb, aaabbb, aab, abb, ba, abab",
        {"q0": ["q1 X R", "", "", "q3 Y R", "qF B N"],
         "q1": ["q1 a R", "q2 Y L", "", "q1 Y R", ""],
         "q2": ["q2 a L", "", "q0 X R", "q2 Y L", ""],
         "q3": ["", "", "", "q3 Y R", "qF B N"]}),
    "Palíndromos (a, b)": ejemplo(
        "Acepta cadenas que se leen igual al derecho y al revés", "ab", "a b B",
        "abbba", "a, aa, aba, abba, ab, aab, abab",
        {"q0": ["q1 B R", "q2 B R", "qF B N"],
         "q1": ["q1 a R", "q1 b R", "q3 B L"],
         "q2": ["q2 a R", "q2 b R", "q4 B L"],
         "q3": ["q5 B L", "qR", "qF B N"],
         "q4": ["qR", "q5 B L", "qF B N"],
         "q5": ["q5 a L", "q5 b L", "q0 B R"]}),
    "Sumar 1 en binario": ejemplo(
        "Suma 1 al número binario (acepta y muestra el resultado en la cinta)", "01", "0 1 B",
        "1011", "0, 1, 1011, 111",
        {"q0": ["q0 0 R", "q0 1 R", "q1 B L"],
         "q1": ["qF 1 N", "q1 0 L", "qF 1 N"]}),
}


# ========== Interfaz gráfica ==========
# Paleta de colores (cámbialos aquí)
FONDO, PANEL, TEXTO = "#12101f", "#2a2347", "#ffffff"
MORADO, VERDE, ROJO, GRIS = "#c084fc", "#4ade80", "#fb7185", "#c4bfe0"
FILA = "#5b3f94"       # fila del estado actual
CABEZAL = "#facc15"    # casillero que se está leyendo
LETRA = "#f0e4ff"      # letras de la cadena
LETRA_B = "#a78bfa"    # letra B (blanco)
CELDA = 60  # ancho de cada casillero en píxeles


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Simulador de Máquina de Turing")
        self.geometry(f"1100x{min(860, self.winfo_screenheight() - 80)}")
        self.minsize(1020, 680)
        self.configure(bg=FONDO)
        self.maquina = None
        self.tarea = None  # animación en curso
        self.estados, self.simbolos, self.celdas = [], [], []  # widgets de la tabla
        self._estilos()
        self._crear_widgets()
        self.cargar_ejemplo()

    # ---------- Construcción de la ventana ----------
    def _estilos(self):
        estilo = ttk.Style(self)
        estilo.theme_use("clam")
        estilo.configure("TNotebook", background=FONDO, borderwidth=0)
        estilo.configure("TNotebook.Tab", background=PANEL, foreground=TEXTO,
                         padding=(18, 6), font=("Segoe UI", 11, "bold"))
        estilo.map("TNotebook.Tab", background=[("selected", MORADO)],
                   foreground=[("selected", FONDO)])

    def _boton(self, padre, texto, accion, color=PANEL, letra=TEXTO):
        b = tk.Button(padre, text=texto, command=accion, bg=color, fg=letra,
                      activebackground=MORADO, activeforeground=FONDO, relief="flat",
                      font=("Segoe UI", 10, "bold"), padx=12, pady=5, cursor="hand2")
        b.pack(side="left", padx=4)
        return b

    def _etiqueta(self, padre, texto, **kw):
        opciones = dict(bg=FONDO, fg=TEXTO, font=("Segoe UI", 11))
        opciones.update(kw)
        return tk.Label(padre, text=texto, **opciones)

    def _campo(self, padre, ancho, **kw):
        opciones = dict(bg=PANEL, fg=TEXTO, relief="flat", insertbackground=TEXTO,
                        font=("Consolas", 12), justify="center")
        opciones.update(kw)
        return tk.Entry(padre, width=ancho, **opciones)

    def _fila(self, padre, **pack):
        fila = tk.Frame(padre, bg=FONDO)
        fila.pack(**{"pady": 4, **pack})
        return fila

    def _crear_widgets(self):
        self._etiqueta(self, "⚙ Máquina de Turing", fg=MORADO,
                       font=("Segoe UI", 20, "bold")).pack(pady=(10, 4))

        fila = self._fila(self)
        self._etiqueta(fila, "Ejemplo:").pack(side="left", padx=5)
        self.combo = ttk.Combobox(fila, values=list(EJEMPLOS), state="readonly", width=22)
        self.combo.current(0)
        self.combo.bind("<<ComboboxSelected>>", lambda e: self.cargar_ejemplo())
        self.combo.pack(side="left", padx=5)
        self._etiqueta(fila, "Cadena:").pack(side="left", padx=(16, 5))
        self.entrada = self._campo(fila, 20)
        self.entrada.pack(side="left", padx=5, ipady=4)
        self.entrada.bind("<Return>", lambda e: self.cargar_maquina())
        self._boton(fila, "Cargar", self.cargar_maquina, MORADO, FONDO)
        self._boton(fila, "💾 Guardar", self.guardar)
        self._boton(fila, "📂 Abrir", self.abrir)
        self.bind("<F5>", lambda e: self.ejecutar())
        self.bind("<F6>", lambda e: self.pausar())
        self.bind("<F7>", lambda e: self.paso_atras())
        self.bind("<F8>", lambda e: self.un_paso())
        self.descripcion = self._etiqueta(self, "", fg=GRIS)
        self.descripcion.pack()

        # Cinta
        self.lienzo = tk.Canvas(self, height=140, bg=FONDO, highlightthickness=0)
        self.lienzo.pack(fill="x", padx=20)
        self.lienzo.bind("<Configure>", lambda e: self.dibujar())
        self.info = self._etiqueta(self, "", font=("Segoe UI", 13, "bold"))
        self.info.pack()

        controles = self._fila(self)
        self._etiqueta(self, "Teclas:  F5 ejecutar · F6 pausar · F7 atrás · F8 un paso",
                       fg=GRIS, font=("Segoe UI", 9)).pack()
        self._boton(controles, "▶ Ejecutar", self.ejecutar, VERDE, FONDO)
        self._boton(controles, "⏸ Pausar", self.pausar)
        self._boton(controles, "⏮ Atrás", self.paso_atras)
        self._boton(controles, "⏭ Un paso", self.un_paso)
        self._boton(controles, "↺ Reiniciar", self.cargar_maquina)
        self._boton(controles, "✔✘ Cadenas", self.ver_cadenas, MORADO, FONDO)
        self._etiqueta(controles, "Velocidad").pack(side="left", padx=(16, 5))
        self.velocidad = tk.Scale(controles, from_=1, to=20, orient="horizontal",
                                  bg=FONDO, fg=TEXTO, highlightthickness=0,
                                  troughcolor=PANEL, length=130)
        self.velocidad.set(4)
        self.velocidad.pack(side="left")

        pestanas = ttk.Notebook(self)
        pestanas.pack(fill="both", expand=True, padx=20, pady=(4, 14))
        paginas = []
        for titulo in ("Tabla de transiciones", "Diagrama de estados", "Crear mi tabla",
                       "Definición formal", "Historial"):
            pagina = tk.Frame(pestanas, bg=FONDO)
            pestanas.add(pagina, text=titulo)
            paginas.append(pagina)
        self._crear_tabla(paginas[0])
        self.diagrama = tk.Canvas(paginas[1], bg=FONDO, highlightthickness=0, height=100)
        self.diagrama.pack(fill="both", expand=True)
        self.diagrama.bind("<Configure>", lambda e: self.dibujar_diagrama())
        self._crear_propia(paginas[2])
        self.definicion = tk.Text(paginas[3], bg=PANEL, fg=TEXTO, relief="flat", height=8,
                                  font=("Consolas", 12), padx=14, pady=10, wrap="word")
        self.definicion.pack(fill="both", expand=True, pady=8)
        self.pestanas = pestanas
        # Las listas de cadenas viven en una ventana aparte (oculta al inicio)
        self.ventana_cadenas = tk.Toplevel(self, bg=FONDO)
        self.ventana_cadenas.title("Cadenas que acepta y no acepta")
        self.ventana_cadenas.geometry("760x480")
        self.ventana_cadenas.withdraw()
        self.ventana_cadenas.protocol("WM_DELETE_WINDOW", self.ventana_cadenas.withdraw)
        self._crear_cadenas(self.ventana_cadenas)
        self.historial = tk.Text(paginas[4], bg=PANEL, fg=TEXTO, relief="flat",
                                 font=("Consolas", 11), padx=10, pady=8, height=8)
        self.historial.pack(fill="both", expand=True, pady=8)

    def _crear_tabla(self, pagina):
        barra = self._fila(pagina, pady=6)
        self._boton(barra, "+ Estado", self.agregar_estado)
        self._boton(barra, "− Estado", self.quitar_estado)
        self._boton(barra, "+ Símbolo", self.agregar_simbolo)
        self._boton(barra, "− Símbolo", self.quitar_simbolo)
        self._etiqueta(pagina, f"Celda: nuevo_estado escribe mueve(R/L/N)  ·  "
                       f"{ACEPTA} = acepta  ·  {RECHAZA} = rechaza  ·  {BLANCO} = blanco",
                       fg=GRIS, font=("Segoe UI", 10)).pack()
        # Zona con barra de desplazamiento para tablas grandes
        zona = tk.Frame(pagina, bg=FONDO)
        zona.pack(fill="both", expand=True, pady=4)
        lienzo = tk.Canvas(zona, bg=FONDO, highlightthickness=0, height=100)
        barra_y = ttk.Scrollbar(zona, orient="vertical", command=lienzo.yview)
        barra_y.pack(side="right", fill="y")
        lienzo.pack(side="left", fill="both", expand=True)
        lienzo.configure(yscrollcommand=barra_y.set)
        self.tabla = tk.Frame(lienzo, bg=FONDO)
        ventana = lienzo.create_window(0, 0, window=self.tabla, anchor="n")

        def acomodar(evento=None):
            """Centra la tabla y ajusta la zona de desplazamiento."""
            ancho = lienzo.winfo_width()
            lienzo.coords(ventana, ancho // 2, 0)
            lienzo.configure(scrollregion=(0, 0, ancho, self.tabla.winfo_reqheight()))

        lienzo.bind("<Configure>", acomodar)
        self.tabla.bind("<Configure>", acomodar)
        self.lienzo_tabla = lienzo
        # Rueda del mouse (Windows/Mac y Linux)
        self.bind_all("<MouseWheel>", lambda e: self._rueda(e, -1 if e.delta > 0 else 1))
        self.bind_all("<Button-4>", lambda e: self._rueda(e, -1))
        self.bind_all("<Button-5>", lambda e: self._rueda(e, 1))

    def _rueda(self, evento, sentido):
        sobre_tabla = str(evento.widget).startswith(str(self.lienzo_tabla))
        if sobre_tabla and self.tabla.winfo_height() > self.lienzo_tabla.winfo_height():
            self.lienzo_tabla.yview_scroll(sentido, "units")

    def _crear_propia(self, pagina):
        self._etiqueta(pagina, "Crea tu propia tabla", fg=MORADO,
                       font=("Segoe UI", 15, "bold")).pack(pady=(20, 10))
        fila = self._fila(pagina, pady=8)
        self._etiqueta(fila, "Número de estados:").pack(side="left", padx=5)
        self.num_estados = tk.Spinbox(fila, from_=1, to=20, width=4, font=("Consolas", 12))
        self.num_estados.delete(0, "end")
        self.num_estados.insert(0, "3")
        self.num_estados.pack(side="left", padx=5)
        fila = self._fila(pagina, pady=8)
        self._etiqueta(fila, "Símbolos (ej. a b 1):").pack(side="left", padx=5)
        self.nuevos_simbolos = self._campo(fila, 16)
        self.nuevos_simbolos.insert(0, "a b")
        self.nuevos_simbolos.pack(side="left", padx=5, ipady=3)
        self._boton(self._fila(pagina, pady=12), "Crear tabla vacía", self.crear_tabla_vacia,
                    VERDE, FONDO)
        self._etiqueta(pagina, f"La columna {BLANCO} (blanco) se agrega sola.", fg=GRIS).pack()

    def crear_tabla_vacia(self):
        texto = self.nuevos_simbolos.get().replace(",", "").replace(" ", "")
        simbolos = [s for s in dict.fromkeys(texto) if s != BLANCO]
        try:
            n = int(self.num_estados.get())
        except ValueError:
            n = 0
        if not 1 <= n <= 20 or not 1 <= len(simbolos) <= 5:
            messagebox.showerror("Datos no válidos",
                                 "Usa de 1 a 20 estados y de 1 a 5 símbolos.")
            return
        self.pausar()
        self.combo.set("Mi propia tabla")
        self.descripcion.config(text="Completa las celdas, escribe una cadena y pulsa Cargar")
        for campo, valor in ((self.entrada, ""), (self.pruebas, ""),
                             (self.alfabeto, "".join(simbolos))):
            campo.delete(0, "end")
            campo.insert(0, valor)
        columnas = simbolos + [BLANCO]
        self.construir_tabla([f"q{i}" for i in range(n)], columnas,
                             [[""] * len(columnas) for _ in range(n)])
        for titulo, lista in zip(self.titulos, self.listas):
            titulo.config(text="")
            lista.delete(0, "end")
        self.cargar_maquina()
        self.pestanas.select(0)
        self.lienzo_tabla.yview_moveto(0)

    def ver_cadenas(self):
        self.probar_cadenas()
        self.ventana_cadenas.deiconify()
        self.ventana_cadenas.lift()

    def _crear_cadenas(self, pagina):
        arriba = self._fila(pagina, pady=6)
        self._etiqueta(arriba, "Probar (separadas por comas):").pack(side="left")
        self.pruebas = self._campo(arriba, 40, justify="left")
        self.pruebas.pack(side="left", padx=5, ipady=3)
        self.pruebas.bind("<Return>", lambda e: self.probar_cadenas())
        self._boton(arriba, "Probar", self.probar_cadenas, MORADO, FONDO)
        medio = self._fila(pagina)
        self._etiqueta(medio, "Alfabeto:").pack(side="left")
        self.alfabeto = self._campo(medio, 8)
        self.alfabeto.pack(side="left", padx=5)
        self._etiqueta(medio, "Longitud máxima:").pack(side="left", padx=(12, 0))
        self.largo = tk.Spinbox(medio, from_=1, to=6, width=3, font=("Consolas", 12))
        self.largo.delete(0, "end")
        self.largo.insert(0, "4")
        self.largo.pack(side="left", padx=5)
        self._boton(medio, "Generar todas", self.generar)

        listas = tk.Frame(pagina, bg=FONDO)
        listas.pack(fill="both", expand=True)
        listas.columnconfigure((0, 1), weight=1, uniform="col")
        listas.rowconfigure(1, weight=1)
        self.titulos, self.listas = [], []
        for col, color in enumerate((VERDE, ROJO)):
            titulo = self._etiqueta(listas, "", fg=color, font=("Segoe UI", 11, "bold"))
            titulo.grid(row=0, column=col)
            lista = tk.Listbox(listas, bg=PANEL, fg=color, relief="flat", height=6,
                               font=("Consolas", 12), highlightthickness=0)
            lista.grid(row=1, column=col, sticky="nsew", padx=5, pady=(0, 6))
            lista.bind("<Double-Button-1>", self.simular_seleccion)
            self.titulos.append(titulo)
            self.listas.append(lista)

    # ---------- Tabla de transiciones ----------
    def construir_tabla(self, estados, simbolos, filas):
        for widget in self.tabla.winfo_children():
            widget.destroy()
        self._etiqueta(self.tabla, "δ", fg=MORADO,
                       font=("Segoe UI", 13, "bold")).grid(row=0, column=0, padx=2)
        self.simbolos = []
        for col, simbolo in enumerate(simbolos, 1):
            campo = self._campo(self.tabla, 10, fg=MORADO)
            campo.insert(0, simbolo)
            campo.grid(row=0, column=col, padx=2, pady=2)
            self.simbolos.append(campo)
        self.estados, self.celdas = [], []
        for num, (estado, fila) in enumerate(zip(estados, filas), 1):
            nombre = self._campo(self.tabla, 6, fg=MORADO)
            nombre.insert(0, estado)
            nombre.grid(row=num, column=0, padx=2, pady=2, ipady=1)
            self.estados.append(nombre)
            campos = []
            for col, texto in enumerate(fila, 1):
                campo = self._campo(self.tabla, 10)
                campo.insert(0, texto)
                campo.grid(row=num, column=col, padx=2, pady=2, ipady=1)
                campos.append(campo)
            self.celdas.append(campos)

    def leer_widgets(self):
        """Devuelve (estados, símbolos, filas) tal como están escritos."""
        return ([e.get().strip() for e in self.estados],
                [s.get().strip() for s in self.simbolos],
                [[c.get().strip() for c in fila] for fila in self.celdas])

    def agregar_estado(self):
        estados, simbolos, filas = self.leer_widgets()
        n = 0
        while f"q{n}" in estados:
            n += 1
        self.construir_tabla(estados + [f"q{n}"], simbolos, filas + [[""] * len(simbolos)])
        self.update_idletasks()
        self.lienzo_tabla.yview_moveto(1)

    def quitar_estado(self):
        estados, simbolos, filas = self.leer_widgets()
        if len(estados) > 1:  # q0 siempre se queda
            self.construir_tabla(estados[:-1], simbolos, filas[:-1])

    def agregar_simbolo(self):
        estados, simbolos, filas = self.leer_widgets()
        if len(simbolos) >= 7:
            return
        nuevo = next(s for s in "cdefghij" if s not in simbolos)
        self.construir_tabla(estados, simbolos + [nuevo], [f + [""] for f in filas])

    def quitar_simbolo(self):
        estados, simbolos, filas = self.leer_widgets()
        if len(simbolos) > 1:
            self.construir_tabla(estados, simbolos[:-1], [f[:-1] for f in filas])

    def reglas_actuales(self):
        """Lee la tabla; si tiene un error lo muestra y devuelve None."""
        try:
            return leer_tabla(*self.leer_widgets())
        except ValueError as error:
            messagebox.showerror("Error en la tabla", str(error))
            return None

    # ---------- Cadenas ----------
    def clasificar(self, cadenas):
        reglas = self.reglas_actuales()
        if reglas is None:
            return
        grupos = ([], [])
        for cadena in cadenas:
            resultado = evaluar(reglas, cadena)
            texto = cadena or "ε (vacía)"
            if resultado == "SIN DECIDIR":
                texto += "   (no se detiene)"
            grupos[resultado != "ACEPTADA"].append(texto)
        for titulo, lista, nombre, grupo in zip(self.titulos, self.listas,
                                                ("✔ Acepta", "✘ No acepta"), grupos):
            titulo.config(text=f"{nombre} ({len(grupo)})")
            lista.delete(0, "end")
            lista.insert("end", *grupo)

    def probar_cadenas(self):
        self.clasificar([c.strip() for c in self.pruebas.get().split(",") if c.strip()])

    def generar(self):
        alfabeto = "".join(dict.fromkeys(self.alfabeto.get().replace(" ", "").replace(",", "")))
        try:
            largo = int(self.largo.get())
        except ValueError:
            largo = 0
        if not alfabeto or len(alfabeto) > 5 or not 1 <= largo <= 6:
            messagebox.showerror("Datos no válidos",
                                 "Usa de 1 a 5 símbolos y una longitud de 1 a 6.")
            return
        self.clasificar(generar_cadenas(alfabeto, largo))

    def simular_seleccion(self, evento):
        """Doble clic en una cadena: la lleva a la cinta."""
        seleccion = evento.widget.curselection()
        if not seleccion:
            return
        cadena = evento.widget.get(seleccion[0]).split()[0]
        self.entrada.delete(0, "end")
        self.entrada.insert(0, "" if cadena == "ε" else cadena)
        self.cargar_maquina()

    # ---------- Simulación ----------
    def cargar_ejemplo(self):
        ej = EJEMPLOS[self.combo.get()]
        self.descripcion.config(text=ej["descripcion"])
        for campo, valor in ((self.entrada, ej["entrada"]), (self.pruebas, ej["pruebas"]),
                             (self.alfabeto, ej["alfabeto"])):
            campo.delete(0, "end")
            campo.insert(0, valor)
        self.construir_tabla(list(ej["filas"]), ej["simbolos"], list(ej["filas"].values()))
        self.lienzo_tabla.yview_moveto(0)
        self.cargar_maquina()
        self.probar_cadenas()

    def cargar_maquina(self):
        self.pausar()
        reglas = self.reglas_actuales()
        if reglas is None:
            self.maquina = None
        else:
            estados = self.leer_widgets()[0]
            self.maquina = MaquinaTuring(reglas, self.entrada.get().strip(), estados[0])
        self.texto_cargado = (self.leer_widgets(), self.entrada.get())
        self.historial.delete("1.0", "end")
        if self.maquina:
            self.historial.insert("end", f"   0. {self.maquina.configuracion()}\n")
            self.mostrar_definicion()
        self.dibujar()
        self.dibujar_diagrama()

    def _sin_cambios(self):
        """Si editaron la tabla o la cadena, recarga antes de avanzar."""
        actual = (self.leer_widgets(), self.entrada.get())
        if self.maquina is None or actual != self.texto_cargado:
            self.cargar_maquina()
        return self.maquina is not None

    def un_paso(self):
        self.pausar()
        if self._sin_cambios():
            self._avanzar()

    def ejecutar(self):
        self.pausar()
        if self._sin_cambios():
            self._animar()

    def pausar(self):
        if self.tarea:
            self.after_cancel(self.tarea)
            self.tarea = None

    def _animar(self):
        self.tarea = None
        if not self._avanzar() or self.maquina.resultado:
            return
        if self.maquina.pasos >= 2000:  # protección contra bucles infinitos
            messagebox.showwarning("Aviso", "Van 2000 pasos: podría ser un bucle infinito.")
            return
        self.tarea = self.after(1000 // self.velocidad.get(), self._animar)

    def _avanzar(self):
        m = self.maquina
        estado, simbolo = m.estado, m.leer()
        if not m.paso():
            return False
        nuevo, escribe, mueve = m.reglas[(estado, simbolo)]
        self.historial.insert("end", f"{m.pasos:>4}. δ({estado}, {simbolo}) = "
                                     f"({nuevo}, {escribe}, {mueve})      ⊢ {m.configuracion()}\n")
        self.historial.see("end")
        self.dibujar()
        self.dibujar_diagrama()
        return True

    def paso_atras(self):
        self.pausar()
        if self._sin_cambios() and self.maquina.retroceder():
            self.historial.delete("end-2l", "end-1l")
            self.dibujar()
            self.dibujar_diagrama()

    # ---------- Guardar y abrir ----------
    def guardar(self):
        ruta = filedialog.asksaveasfilename(defaultextension=".json",
                                            filetypes=[("Máquina de Turing", "*.json")])
        if not ruta:
            return
        estados, simbolos, celdas = self.leer_widgets()
        datos = dict(estados=estados, simbolos=simbolos, celdas=celdas,
                     entrada=self.entrada.get(), pruebas=self.pruebas.get(),
                     alfabeto=self.alfabeto.get())
        try:
            with open(ruta, "w", encoding="utf-8") as archivo:
                json.dump(datos, archivo, ensure_ascii=False, indent=2)
        except OSError as error:
            messagebox.showerror("No se pudo guardar", str(error))

    def abrir(self):
        ruta = filedialog.askopenfilename(filetypes=[("Máquina de Turing", "*.json")])
        if not ruta:
            return
        try:
            with open(ruta, encoding="utf-8") as archivo:
                d = json.load(archivo)
            self.pausar()
            self.construir_tabla(d["estados"], d["simbolos"], d["celdas"])
            for campo, clave in ((self.entrada, "entrada"), (self.pruebas, "pruebas"),
                                 (self.alfabeto, "alfabeto")):
                campo.delete(0, "end")
                campo.insert(0, d[clave])
        except (OSError, ValueError, KeyError, TypeError):
            messagebox.showerror("No se pudo abrir", "El archivo no es una máquina válida.")
            return
        self.combo.set("Mi propia tabla")
        self.descripcion.config(text="Máquina abierta desde archivo")
        self.cargar_maquina()

    # ---------- Definición formal ----------
    def mostrar_definicion(self):
        estados, simbolos, _ = self.leer_widgets()
        entrada = [s for s in self.alfabeto.get() if s not in (BLANCO, " ", ",")]
        lineas = ["M = (Q, Σ, Γ, δ, q0, B, F)", "",
                  f"Q  (estados)              = {{{', '.join([*estados, ACEPTA, RECHAZA])}}}",
                  f"Σ  (alfabeto de entrada)  = {{{', '.join(entrada)}}}",
                  f"Γ  (alfabeto de la cinta) = {{{', '.join(simbolos)}}}",
                  f"q0 (estado inicial)       = {estados[0]}",
                  f"B  (símbolo blanco)       = {BLANCO}",
                  f"F  (estados finales)      = {{{ACEPTA}}}", "",
                  "δ  (transiciones):"]
        lineas += [f"   δ({q}, {s}) = ({n}, {e}, {d})"
                   for (q, s), (n, e, d) in self.maquina.reglas.items()]
        self.definicion.config(state="normal")
        self.definicion.delete("1.0", "end")
        self.definicion.insert("end", "\n".join(lineas))
        self.definicion.config(state="disabled")

    # ---------- Diagrama de estados ----------
    def _posiciones(self):
        """Ordena los estados en columnas según su distancia desde el inicial."""
        estados = self.leer_widgets()[0]
        nivel, cola = {estados[0]: 0}, [estados[0]]
        for q in cola:
            for (origen, _), (destino, _, _) in self.maquina.reglas.items():
                if origen == q and destino not in nivel and destino not in (ACEPTA, RECHAZA):
                    nivel[destino] = nivel[q] + 1
                    cola.append(destino)
        ultimo = max(nivel.values())
        for q in estados:  # estados a los que no se llega
            nivel.setdefault(q, ultimo)
        nivel[ACEPTA] = max(nivel.values()) + 1
        columnas = {}
        for q, n in nivel.items():
            columnas.setdefault(n, []).append(q)
        ancho, alto = self.diagrama.winfo_width(), self.diagrama.winfo_height()
        paso_x = (ancho - 140) / max(1, len(columnas) - 1)
        posiciones = {}
        for i, n in enumerate(sorted(columnas)):
            for j, q in enumerate(columnas[n]):
                posiciones[q] = (70 + i * paso_x,
                                 20 + (alto - 20) * (j + 0.6) / len(columnas[n]))
        return posiciones

    def dibujar_diagrama(self):
        c, m = self.diagrama, self.maquina
        c.delete("all")
        if m is None or c.winfo_width() < 200:
            return
        pos = self._posiciones()
        flechas, usada = {}, None
        for (q, s), (n, e, d) in m.reglas.items():
            if n == RECHAZA:  # no se dibujan para no llenar el diagrama
                continue
            flechas.setdefault((q, n), []).append(f"{s}/{e},{d}")
            if (q, s) == m.ultima_regla:
                usada = (q, n)
        radio = 19
        for (q, n), textos in flechas.items():
            color = CABEZAL if (q, n) == usada else GRIS
            (x1, y1), (x2, y2) = pos[q], pos[n]
            if q == n:  # bucle sobre el mismo estado
                c.create_line(x1 - 10, y1 - 16, x1 - 26, y1 - 44, x1 + 26, y1 - 44,
                              x1 + 10, y1 - 17, smooth=True, arrow="last",
                              fill=color, width=2)
                tx, ty, ancla = x1, y1 - 40, "s"
            else:
                dx, dy = x2 - x1, y2 - y1
                largo = math.hypot(dx, dy) or 1
                ux, uy = dx / largo, dy / largo
                # las flechas largas se curvan más para no tapar otros estados
                columna = (c.winfo_width() - 140) / max(1, len({p[0] for p in pos.values()}) - 1)
                curva = 24 + 55 * max(0, round(abs(dx) / columna) - 1)
                if curva > 24 and dx > 0 and y1 > c.winfo_height() * 0.7:
                    curva = -curva  # desde abajo, la flecha larga rodea por abajo
                mx = (x1 + x2) / 2 + uy * curva
                my = (y1 + y2) / 2 - ux * curva
                c.create_line(x1 + ux * radio, y1 + uy * radio, mx, my,
                              x2 - ux * radio, y2 - uy * radio, smooth=True,
                              arrow="last", fill=color, width=2)
                # la etiqueta va más cerca del origen para que no choquen en los cruces
                k = 0.34
                tx = (1 - k) ** 2 * x1 + 2 * k * (1 - k) * mx + k ** 2 * x2
                ty = (1 - k) ** 2 * y1 + 2 * k * (1 - k) * my + k ** 2 * y2
                ancla = "center"
            etiqueta = c.create_text(tx, ty, text="\n".join(textos), anchor=ancla,
                                     fill=CABEZAL if color == CABEZAL else LETRA,
                                     font=("Consolas", 9, "bold"))
            caja = c.create_rectangle(c.bbox(etiqueta), fill=FONDO, outline="")
            c.tag_lower(caja, etiqueta)
        for q, (x, y) in pos.items():
            actual = q == m.estado
            c.create_oval(x - radio, y - radio, x + radio, y + radio, width=2,
                          fill=CABEZAL if actual else PANEL,
                          outline=VERDE if q == ACEPTA else MORADO)
            if q == ACEPTA:  # doble círculo = estado final
                c.create_oval(x - 15, y - 15, x + 15, y + 15, outline=VERDE)
            c.create_text(x, y, text=q, fill=FONDO if actual else TEXTO,
                          font=("Segoe UI", 10, "bold"))
        x, y = pos[self.leer_widgets()[0][0]]
        c.create_line(x - 55, y, x - radio, y, arrow="last", fill=VERDE, width=3)
        c.create_text(c.winfo_width() - 8, c.winfo_height() - 8, anchor="se", fill=GRIS,
                      text="Lo que no tiene flecha se rechaza (qR)", font=("Segoe UI", 9))

    # ---------- Dibujo ----------
    def dibujar(self):
        c, m = self.lienzo, self.maquina
        c.delete("all")
        if m is None:
            self.info.config(text="Corrige la tabla y pulsa Cargar", fg=ROJO)
            return
        centro = c.winfo_width() // 2
        visibles = centro // CELDA + 1
        for d in range(-visibles, visibles + 1):
            x, activo = centro + d * CELDA, d == 0
            c.create_rectangle(x - 28, 48, x + 28, 108, width=3 if activo else 1,
                               fill=CABEZAL if activo else PANEL,
                               outline=TEXTO if activo else MORADO)
            c.create_text(x, 78, text=m.leer(m.cabezal + d), font=("Consolas", 22, "bold"),
                          fill=FONDO if activo else
                          LETRA_B if m.leer(m.cabezal + d) == BLANCO else LETRA)
            c.create_text(x, 122, text=m.cabezal + d, fill=GRIS, font=("Segoe UI", 8))
        c.create_polygon(centro - 12, 24, centro + 12, 24, centro, 44, fill=VERDE)
        c.create_text(centro, 11, text=m.estado, fill=VERDE, font=("Segoe UI", 12, "bold"))

        resultado = m.resultado
        color = {"ACEPTADA": VERDE, "RECHAZADA": ROJO, None: TEXTO}[resultado]
        mensaje = f"Estado: {m.estado}    Pasos: {m.pasos}"
        if resultado:
            mensaje += f"    →  {resultado}    Cinta final: {m.contenido() or '(vacía)'}"
        if not m.reglas:  # tabla recién creada
            mensaje, color = "Completa la tabla para empezar", GRIS
        self.info.config(text=mensaje, fg=color)
        self._resaltar()

    def _resaltar(self):
        """Pinta la fila del estado actual y la última celda usada."""
        estados, simbolos, _ = self.leer_widgets()
        for estado, fila in zip(estados, self.celdas):
            for simbolo, campo in zip(simbolos, fila):
                usada = (estado, simbolo) == self.maquina.ultima_regla
                fondo = MORADO if usada else FILA if estado == self.maquina.estado else PANEL
                campo.config(bg=fondo, fg=FONDO if usada else TEXTO)


if __name__ == "__main__":
    App().mainloop()
    