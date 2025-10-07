import tkinter as tk
from tkinter import ttk, messagebox
import math

class Point:
    """Clase simple para representar un punto con coordenadas x, y."""
    def __init__(self, x, y):
        self.x = x
        self.y = y
    
    def __repr__(self):
        return f"({self.x}, {self.y})"

class DDA_Graphics:
    """
    Aplicación gráfica para visualizar el algoritmo DDA (Analizador Diferencial Digital)
    para el trazado de líneas, implementando un sistema de 11 casos.
    """
    def __init__(self, root):
        self.root = root
        self.root.title("Algoritmo DDA - 11 Casos de Línea Recta")
        self.root.geometry("1200x800")
        self.root.configure(bg='#ffffff')
        
        # --- Variables de estado para la vista del lienzo ---
        self.zoom_level = 1.0
        self.min_zoom = 0.5
        self.max_zoom = 3.0
        self.zoom_step = 0.1
        self.view_offset_x = 0
        self.view_offset_y = 0
        self.dragging = False
        self.last_drag_x = 0
        self.last_drag_y = 0
        
        self.setup_styles()
        
        # --- Variables de Tkinter para la UI ---
        self.xa_var = tk.StringVar(value="")
        self.ya_var = tk.StringVar(value="")
        self.xb_var = tk.StringVar(value="")
        self.yb_var = tk.StringVar(value="")
        self.m_var = tk.StringVar()
        self.caso_var = tk.StringVar()
        self.tipo_caso_var = tk.StringVar()
        
        # Almacena los puntos de la última línea generada
        self.points_history = []
        
        self.setup_ui()
        # Dibuja el sistema de coordenadas inicial
        self.root.after(100, self.actualizar_vista)

    def setup_styles(self):
        """Configura los estilos personalizados para los widgets de ttk."""
        style = ttk.Style()
        style.theme_use('clam')
        
        bg_color = "#ffffff"
        fg_color = '#000000'
        accent_color = '#1da4ba'
        secondary_color = '#f0f0f0'
        border_color = '#cccccc'
        success_color = '#1da4ba'
        
        style.configure('TFrame', background=bg_color)
        style.configure('TLabel', background=bg_color, foreground=fg_color, font=('Consolas', 9))
        style.configure('TButton', background=secondary_color, foreground=fg_color, 
                        borderwidth=1, focusthickness=3, focuscolor='none')
        style.map('TButton', background=[('active', accent_color), ('pressed', '#1a8fa3')])
        style.configure('TEntry', fieldbackground=secondary_color, foreground=fg_color, 
                        borderwidth=1, insertcolor=fg_color)
        style.configure('TLabelFrame', background=bg_color, foreground=accent_color,
                        borderwidth=2, relief='solid')
        style.configure('TLabelFrame.Label', background=bg_color, foreground=accent_color)
        
        style.configure('Accent.TButton', background=accent_color, foreground='white')
        style.map('Accent.TButton', background=[('active', '#1a8fa3'), ('pressed', '#167b8b')])
        
        style.configure('Readonly.TEntry', fieldbackground='#e8e8e8', foreground=success_color)
        
        style.configure('Treeview', background=secondary_color, foreground=fg_color,
                        fieldbackground=secondary_color, borderwidth=0)
        style.configure('Treeview.Heading', background=border_color, foreground=fg_color,
                        relief='flat')
        style.map('Treeview', background=[('selected', accent_color)])

    def setup_ui(self):
        """Crea y organiza todos los widgets de la interfaz de usuario."""
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)


        # --- Contenido Principal (Gráfico a la izq, controles a la der) ---
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # --- Panel Izquierdo: Gráfico ---
        graph_frame = ttk.LabelFrame(content_frame, text="SISTEMA DE COORDENADAS [0-500]")
        graph_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 15))
        
        self.canvas = tk.Canvas(graph_frame, bg="#FFFFFF", highlightthickness=1, highlightbackground='#cccccc')
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        
        # --- Eventos del Canvas para Zoom y Arrastre ---
        self.canvas.bind("<Configure>", self.on_canvas_configure)
        self.canvas.bind("<MouseWheel>", self.on_mousewheel)  # Windows
        self.canvas.bind("<Button-4>", self.on_mousewheel)    # Linux (Scroll Up)
        self.canvas.bind("<Button-5>", self.on_mousewheel)    # Linux (Scroll Down)
        self.canvas.bind("<ButtonPress-3>", self.on_drag_start) # Iniciar arrastre con click derecho
        self.canvas.bind("<B3-Motion>", self.on_drag_motion)
        self.canvas.bind("<ButtonRelease-3>", self.on_drag_release)
        
        # --- Panel Derecho: Controles ---
        right_frame = ttk.Frame(content_frame, width=320)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y)
        right_frame.pack_propagate(False)
        
        self.create_controls_panel(right_frame)
        self.create_results_panel(right_frame)
        self.create_table_panel(right_frame)

        # --- Barra de Estado ---
        status_frame = ttk.Frame(main_frame)
        status_frame.pack(fill=tk.X, pady=(10, 0))
        self.status_label = tk.Label(status_frame, text="Listo", font=('Consolas', 8),
                                     bg='#1da4ba', fg='white', anchor='w', padx=10, pady=4)
        self.status_label.pack(fill=tk.X)
        self.update_status_bar()
        
    def create_controls_panel(self, parent):
        """Crea el panel de entrada de coordenadas y botones de acción."""
        input_frame = ttk.LabelFrame(parent, text="COORDENADAS DE ENTRADA")
        input_frame.pack(fill=tk.X, pady=(0, 12))
        
        input_grid = ttk.Frame(input_frame)
        input_grid.pack(fill=tk.X, padx=8, pady=8)
        
        labels = ["Punto A (Xa):", "Punto A (Ya):", "Punto B (Xb):", "Punto B (Yb):"]
        variables = [self.xa_var, self.ya_var, self.xb_var, self.yb_var]
        
        for i, (label_text, var) in enumerate(zip(labels, variables)):
            ttk.Label(input_grid, text=label_text, font=('Consolas', 9)).grid(row=i, column=0, padx=5, pady=4, sticky="w")
            entry = ttk.Entry(input_grid, textvariable=var, width=12, font=('Consolas', 9))
            entry.grid(row=i, column=1, padx=5, pady=4, sticky="ew")
        input_grid.columnconfigure(1, weight=1)

        btn_frame = ttk.Frame(input_frame)
        btn_frame.pack(fill=tk.X, padx=8, pady=8)
        ttk.Button(btn_frame, text="CALCULAR PENDIENTE", command=self.calcular_pendiente, style='Accent.TButton').pack(fill=tk.X, pady=3)
        ttk.Button(btn_frame, text="GENERAR LÍNEA DDA", command=self.generar_linea, style='Accent.TButton').pack(fill=tk.X, pady=3)
        ttk.Button(btn_frame, text="LIMPIAR SISTEMA", command=self.limpiar).pack(fill=tk.X, pady=3)
        
        self.create_zoom_controls(input_frame)

    def create_zoom_controls(self, parent):
        """Crea los botones de control de zoom."""
        zoom_frame = ttk.LabelFrame(parent, text="CONTROLES DE VISTA")
        zoom_frame.pack(fill=tk.X, padx=8, pady=8)
        
        zoom_btn_frame = ttk.Frame(zoom_frame)
        zoom_btn_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(zoom_btn_frame, text="🔍 +", command=self.zoom_in).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        ttk.Button(zoom_btn_frame, text="🔍 -", command=self.zoom_out).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        ttk.Button(zoom_btn_frame, text="⟲ Reset", command=self.reset_view).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        
        zoom_info_frame = ttk.Frame(zoom_frame)
        zoom_info_frame.pack(fill=tk.X, padx=5, pady=2)
        
        ttk.Label(zoom_info_frame, text="Zoom:", font=('Consolas', 8)).pack(side=tk.LEFT)
        self.zoom_label = ttk.Label(zoom_info_frame, text="100%", font=('Consolas', 8, 'bold'), foreground='#1da4ba')
        self.zoom_label.pack(side=tk.LEFT, padx=(5,0))
        ttk.Label(zoom_info_frame, text="| Mover: Click Derecho", font=('Consolas', 7), foreground='#666666').pack(side=tk.RIGHT)
        
    def create_results_panel(self, parent):
        """Crea el panel para mostrar los resultados del cálculo."""
        results_frame = ttk.LabelFrame(parent, text="SALIDA DEL SISTEMA")
        results_frame.pack(fill=tk.X, pady=(0, 12))
        
        results_grid = ttk.Frame(results_frame)
        results_grid.pack(fill=tk.X, padx=8, pady=8)
        
        labels = ["Pendiente (M):", "Caso:", "Tipo:"]
        variables = [self.m_var, self.caso_var, self.tipo_caso_var]

        for i, (label_text, var) in enumerate(zip(labels, variables)):
            ttk.Label(results_grid, text=label_text, font=('Consolas', 9)).grid(row=i, column=0, padx=5, pady=3, sticky="w")
            entry = ttk.Entry(results_grid, textvariable=var, font=('Consolas', 9), style='Readonly.TEntry', state='readonly')
            entry.grid(row=i, column=1, padx=5, pady=3, sticky="ew")
        results_grid.columnconfigure(1, weight=1)

    def create_table_panel(self, parent):
        """Crea la tabla para mostrar las coordenadas generadas."""
        table_frame = ttk.LabelFrame(parent, text="TABLA DE COORDENADAS")
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        table_container = ttk.Frame(table_frame)
        table_container.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        
        columns = ('k', 'x', 'y')
        self.table = ttk.Treeview(table_container, columns=columns, show='headings', height=12)
        
        self.table.heading('k', text='K')
        self.table.heading('x', text='COORD-X')
        self.table.heading('y', text='COORD-Y')
        self.table.column('k', width=40, anchor='center')
        self.table.column('x', width=100, anchor='center')
        self.table.column('y', width=100, anchor='center')
        
        scrollbar = ttk.Scrollbar(table_container, orient=tk.VERTICAL, command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        
        self.table.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    # ========== MANEJO DE VISTA (ZOOM Y ARRASTRE) ==========
    
    def on_mousewheel(self, event):
        """Maneja el zoom con la rueda del ratón de forma multiplataforma."""
        if event.num == 5 or event.delta < 0:
            self.zoom_out()
        elif event.num == 4 or event.delta > 0:
            self.zoom_in()

    def zoom_in(self):
        if self.zoom_level < self.max_zoom:
            self.zoom_level += self.zoom_step
            self.actualizar_vista()

    def zoom_out(self):
        if self.zoom_level > self.min_zoom:
            self.zoom_level = max(self.min_zoom, self.zoom_level - self.zoom_step)
            self.actualizar_vista()

    def reset_view(self):
        self.zoom_level = 1.0
        self.view_offset_x = 0
        self.view_offset_y = 0
        self.actualizar_vista()

    def on_drag_start(self, event):
        """Inicia el arrastre del lienzo."""
        self.dragging = True
        self.last_drag_x = event.x
        self.last_drag_y = event.y
        self.canvas.config(cursor="fleur")

    def on_drag_motion(self, event):
        """Mueve el lienzo durante el arrastre."""
        if self.dragging:
            dx = event.x - self.last_drag_x
            dy = event.y - self.last_drag_y
            self.view_offset_x += dx
            self.view_offset_y += dy
            self.last_drag_x = event.x
            self.last_drag_y = event.y
            self.actualizar_vista()

    def on_drag_release(self, event):
        """Finaliza el arrastre del lienzo."""
        self.dragging = False
        self.canvas.config(cursor="")

    def actualizar_vista(self):
        """Redibuja el lienzo y la línea actual con el zoom y desplazamiento aplicados."""
        self.zoom_label.config(text=f"{int(self.zoom_level * 100)}%")
        self.update_status_bar()
        self.dibujar_sistema_coordenadas()
        if self.points_history:
            self.dibujar_linea_en_grafico(self.points_history)

    def on_canvas_configure(self, event):
        """Se activa cuando el tamaño del lienzo cambia para redibujar."""
        self.actualizar_vista()

    def update_status_bar(self):
        """Actualiza el texto de la barra de estado."""
        status_text = f"Listo | Escala: 0-500 | Zoom: {int(self.zoom_level * 100)}% | Algoritmo DDA v2.1"
        self.status_label.config(text=status_text)
        
    # ========== DIBUJO DEL SISTEMA DE COORDENADAS ==========
    
    def dibujar_sistema_coordenadas(self):
        """Dibuja los ejes X e Y, las marcas y las etiquetas en el lienzo."""
        self.canvas.delete("all")
        width, height = self.canvas.winfo_width(), self.canvas.winfo_height()
        if width <= 1 or height <= 1: return

        # Transformaciones de vista (zoom y pan)
        center_x = width / 2 + self.view_offset_x
        center_y = height / 2 + self.view_offset_y
        
        # Dimensiones efectivas del gráfico con zoom
        effective_width = (width - 80) * self.zoom_level
        effective_height = (height - 80) * self.zoom_level
        
        # Origen (0,0) del gráfico en coordenadas del canvas
        origin_x = center_x - effective_width / 2
        origin_y = center_y + effective_height / 2
        
        # Dibujar ejes
        self.canvas.create_line(origin_x, origin_y, origin_x + effective_width, origin_y, fill="#000", width=2) # Eje X
        self.canvas.create_line(origin_x, origin_y, origin_x, origin_y - effective_height, fill="#000", width=2) # Eje Y
        
        # Escala para mapear coordenadas lógicas (0-500) a píxeles
        x_scale = effective_width / 500
        y_scale = effective_height / 500
        
        # Dibujar marcas y números en los ejes
        for i in range(0, 501, 50):
            # Eje X
            x = origin_x + i * x_scale
            self.canvas.create_line(x, origin_y - 5, x, origin_y + 5, fill="#666")
            if i % 100 == 0:
                self.canvas.create_text(x, origin_y + 15, text=str(i), font=('Consolas', 8), fill="#000")
            # Eje Y
            y = origin_y - i * y_scale
            self.canvas.create_line(origin_x - 5, y, origin_x + 5, y, fill="#666")
            if i % 100 == 0 and i > 0:
                self.canvas.create_text(origin_x - 20, y, text=str(i), font=('Consolas', 8), fill="#000")

        # Etiquetas de los ejes
        self.canvas.create_text(origin_x + effective_width + 15, origin_y, text="X", font=('Consolas', 12, 'bold'), fill="#1da4ba")
        self.canvas.create_text(origin_x, origin_y - effective_height - 15, text="Y", font=('Consolas', 12, 'bold'), fill="#1da4ba")
    
    # ========== LÓGICA DEL ALGORITMO DDA ==========

    def limpiar(self):
        """Limpia todos los campos de entrada, resultados, tabla y gráfico."""
        self.xa_var.set("")
        self.ya_var.set("")
        self.xb_var.set("")
        self.yb_var.set("")
        self.m_var.set("")
        self.caso_var.set("")
        self.tipo_caso_var.set("")
        self.points_history.clear()
        for item in self.table.get_children():
            self.table.delete(item)
        self.reset_view()
        messagebox.showinfo("Limpieza", "✅ Sistema reiniciado correctamente.")

    def calcular_pendiente(self):
        """Calcula la pendiente y clasifica el caso sin generar la línea."""
        try:
            xa = float(self.xa_var.get())
            ya = float(self.ya_var.get())
            xb = float(self.xb_var.get())
            yb = float(self.yb_var.get())
            
            if not all(0 <= val <= 500 for val in [xa, ya, xb, yb]):
                messagebox.showerror("Error de Rango", "❌ Las coordenadas deben estar entre 0 y 500.")
                return
            
            dx = xb - xa
            dy = yb - ya

            if dx == 0:
                self.m_var.set("∞ (Vertical)")
                m = "vertical"
            else:
                m = dy / dx
                self.m_var.set(f"{m:.4f}")
            
            self.clasificar_caso_completo(m, dx, dy)

        except ValueError:
            messagebox.showerror("Error de Entrada", "❌ Ingrese valores numéricos válidos en todas las coordenadas.")
            
    def clasificar_caso_completo(self, m, dx, dy):
        """Clasifica la línea en uno de los 11 casos según su pendiente y dirección."""
        # Casos Especiales
        if m == "vertical":
            caso = "CASO 10: M = ∞ (Vertical)"
            tipo = "ESPECIAL " + ("↑" if dy > 0 else "↓")
        elif m == 0:
            caso = "CASO 9: M = 0 (Horizontal)"
            tipo = "ESPECIAL " + ("→" if dx > 0 else "←")
        elif abs(m - 1.0) < 1e-9:
            caso = "CASO 11: M = 1 (45°)"
            tipo = "ESPECIAL " + ("↗" if dx > 0 else "↖")
        elif abs(m + 1.0) < 1e-9:
            caso = "CASO 11: M = -1 (-45°)"
            tipo = "ESPECIAL " + ("↘" if dx > 0 else "↙")
        # Casos Positivos y Negativos - CORREGIDO
        else:
            if dx > 0:  # Izquierda a Derecha
                if dy > 0:  # Abajo a Arriba (Cuadrante I)
                    caso = "CASO 1: 0 < +M < 1" if abs(m) < 1 else "CASO 3: +M > 1"
                    tipo = "POSITIVO ↗"
                else:  # Arriba a Abajo (Cuadrante IV)
                    caso = "CASO 5: -1 < -M < 0" if abs(m) < 1 else "CASO 6: -M > 1"
                    tipo = "NEGATIVO ↘"
            else:  # Derecha a Izquierda
                if dy > 0:  # Abajo a Arriba (Cuadrante II)
                    caso = "CASO 8: -1 < -M < 0" if abs(m) < 1 else "CASO 7: -M > 1"
                    tipo = "NEGATIVO ↖"
                else:  # Arriba a Abajo (Cuadrante III)
                    caso = "CASO 2: 0 < +M < 1" if abs(m) < 1 else "CASO 4: +M > 1"
                    tipo = "POSITIVO ↙"
        
        self.caso_var.set(caso)
        self.tipo_caso_var.set(tipo)

    def generar_linea(self):
        """Valida entradas, ejecuta el algoritmo DDA, y actualiza la UI con los resultados."""
        try:
            xa = float(self.xa_var.get())
            ya = float(self.ya_var.get())
            xb = float(self.xb_var.get())
            yb = float(self.yb_var.get())

            if not all(0 <= val <= 500 for val in [xa, ya, xb, yb]):
                messagebox.showerror("Error de Rango", "❌ Las coordenadas deben estar entre 0 y 500.")
                return
            if xa == xb and ya == yb:
                messagebox.showerror("Error de Puntos", "❌ Los puntos A y B no pueden ser iguales.")
                return

            self.calcular_pendiente()
            
            for item in self.table.get_children():
                self.table.delete(item)
            
            puntos = self.algoritmo_dda_11_casos(xa, ya, xb, yb)
            self.points_history = puntos
            
            # MOSTRAR VALORES EXACTOS SIN REDONDEAR - CORREGIDO
            for i, p in enumerate(puntos):
                self.table.insert("", tk.END, values=(i, f"{p.x:.2f}", f"{p.y:.2f}"))
            
            self.dibujar_linea_en_grafico(puntos)
            messagebox.showinfo("Éxito", f"✅ Línea generada con {len(puntos)} puntos.\n{self.caso_var.get()}")
            
        except ValueError:
            messagebox.showerror("Error de Entrada", "❌ Ingrese valores numéricos válidos para generar la línea.")

    def algoritmo_dda_11_casos(self, x1, y1, x2, y2):
        """
        Algoritmo DDA mejorado para los 11 casos específicos.
        Para pendientes |m| > 1, usa muestreo en Y.
        Para pendientes |m| <= 1, usa muestreo en X.
        """
        puntos = []
        dx = x2 - x1
        dy = y2 - y1
        
        # Caso 10: Línea vertical
        if dx == 0:
            step = 1 if y2 > y1 else -1
            y = y1
            while (step > 0 and y <= y2) or (step < 0 and y >= y2):
                puntos.append(Point(x1, y))
                y += step
            return puntos
        
        # Caso 9: Línea horizontal  
        if dy == 0:
            step = 1 if x2 > x1 else -1
            x = x1
            while (step > 0 and x <= x2) or (step < 0 and x >= x2):
                puntos.append(Point(x, y1))
                x += step
            return puntos
        
        m = dy / dx
        
        # Caso 11: Pendiente 1 o -1
        if abs(abs(m) - 1.0) < 1e-9:
            step_x = 1 if x2 > x1 else -1
            x = x1
            y = y1
            while (step_x > 0 and x <= x2) or (step_x < 0 and x >= x2):
                puntos.append(Point(x, y))
                x += step_x
                y += m * step_x
            return puntos
        
        # Para otros casos
        if abs(m) <= 1:
            # Muestreo en X (Casos 1, 4, 5, 8)
            step_x = 1 if x2 > x1 else -1
            x = x1
            y = y1
            while (step_x > 0 and x <= x2) or (step_x < 0 and x >= x2):
                puntos.append(Point(x, y))
                x += step_x
                y += m * step_x
        else:
            # Muestreo en Y (Casos 2, 3, 6, 7)
            step_y = 1 if y2 > y1 else -1
            inv_m = dx / dy  # 1/m
            x = x1
            y = y1
            while (step_y > 0 and y <= y2) or (step_y < 0 and y >= y2):
                puntos.append(Point(x, y))
                y += step_y
                x += inv_m * step_y
        
        return puntos

    def dibujar_linea_en_grafico(self, puntos):
        """Dibuja los puntos y la línea en el lienzo, transformando coordenadas."""
        self.dibujar_sistema_coordenadas()
        if not puntos or len(puntos) < 2: return

        width, height = self.canvas.winfo_width(), self.canvas.winfo_height()
        if width <= 1 or height <= 1: return

        # Reutilizar cálculos de transformación de la vista
        center_x = width / 2 + self.view_offset_x
        center_y = height / 2 + self.view_offset_y
        effective_width = (width - 80) * self.zoom_level
        effective_height = (height - 80) * self.zoom_level
        origin_x = center_x - effective_width / 2
        origin_y = center_y + effective_height / 2
        x_scale = effective_width / 500
        y_scale = effective_height / 500

        # Convertir puntos lógicos a coordenadas de canvas
        canvas_points = []
        for p in puntos:
            canvas_x = origin_x + p.x * x_scale
            canvas_y = origin_y - p.y * y_scale
            canvas_points.append((canvas_x, canvas_y))

        # Dibujar línea y puntos
        line_width = max(1.5, 2 * self.zoom_level)
        self.canvas.create_line(canvas_points, fill='#1da4ba', width=line_width)

        # Dibujar puntos inicial y final
        self.dibujar_punto_extremo(canvas_points[0], "A")
        self.dibujar_punto_extremo(canvas_points[-1], "B")
        
        # Dibujar flecha en el punto final
        if len(canvas_points) > 1:
            self.dibujar_flecha(canvas_points[-2], canvas_points[-1])
        
    def dibujar_punto_extremo(self, coords, label):
        """Dibuja un círculo y una etiqueta para los puntos A y B."""
        x, y = coords
        size = max(2, 4 * self.zoom_level)
        font_size = max(8, int(10 * self.zoom_level))
        
        self.canvas.create_oval(x-size, y-size, x+size, y+size, fill='#d9534f', outline='#d9534f')
        self.canvas.create_text(x, y - size * 3, text=label, font=('Consolas', font_size, 'bold'), fill='#d9534f')

    def dibujar_flecha(self, p1, p2):
        """Dibuja una punta de flecha al final de la línea para indicar la dirección."""
        x1, y1 = p1
        x2, y2 = p2
        angle = math.atan2(y2 - y1, x2 - x1)
        size = max(8, 10 * self.zoom_level)
        
        # Coordenadas de los dos puntos que forman la punta de la flecha
        p3_x = x2 - size * math.cos(angle - math.pi / 6)
        p3_y = y2 - size * math.sin(angle - math.pi / 6)
        p4_x = x2 - size * math.cos(angle + math.pi / 6)
        p4_y = y2 - size * math.sin(angle + math.pi / 6)
        
        self.canvas.create_polygon(x2, y2, p3_x, p3_y, p4_x, p4_y, fill='#d9534f', outline='#d9534f')


if __name__ == "__main__":
    root = tk.Tk()
    app = DDA_Graphics(root)
    root.mainloop()