# ⚙ Simulador de Máquina de Turing

Simulador con interfaz gráfica hecho en Python (Tkinter).

## Requisitos
- Python 3.8 o superior
- No hace falta instalar librerías

## Cómo ejecutarlo
1. Descarga `simulador_turing.py`.
2. Haz clic derecho sobre el archivo y elige **Edit with IDLE** (o **Editar con IDLE**).
3. Presiona **F5**.

Se abrirá la ventana del simulador. También puedes abrir el archivo en VS Code y pulsar el botón ▶ de ejecutar.

## Cómo usarlo
1. Elige un ejemplo.
2. Escribe una cadena y pulsa **Cargar**.
3. Pulsa **Ejecutar** o **Un paso**.
4. Con **Cadenas** verás cuáles acepta y cuáles no.
5. En **Crear mi tabla** puedes armar tu propia máquina.

## Cómo llenar la tabla
La fila es el estado actual, la columna es el símbolo leído y la celda indica `nuevo_estado escribe movimiento`, por ejemplo `q1 a R`.

| Notación | Significado |
|---|---|
| `q0` | Estado inicial |
| `qF` | Acepta |
| `qR` | Rechaza |
| `B` | Casillero en blanco |
| `R`, `L`, `N` | Derecha, izquierda, no moverse |

Una celda vacía también rechaza.

## Ejemplos incluidos
- Contiene al menos una `a`, una `b` y un `1`
- Lenguaje aⁿbⁿ
- Palíndromos con `a` y `b`
- Sumar 1 en binario
