import customtkinter as ctk
from core.config import COLORS, CTkToolTip
from database import database as db
from ui.modals import FormularioCliente
from CTkMessagebox import CTkMessagebox
from tkcalendar import DateEntry
import tkinter as tk

# Paleta Naranja para Gestión de Clientes
COLOR_NARANJA = "#ea580c"         # Naranja principal (Tailwind orange-600)
COLOR_NARANJA_HOVER = "#c2410c"   # Naranja oscuro hover (orange-700)
COLOR_NARANJA_LIGHT = "#fff7ed"   # Naranja muy claro para selección (orange-50)
COLOR_NARANJA_BORDER = "#fdba74"  # Borde naranja suave (orange-300)
COLOR_NARANJA_BADGE = "#fed7aa"   # Fondo badge (orange-200)

class TabClientes(ctk.CTkFrame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.seleccionados = {}       # id: {nombre, servicios}
        self._selected_cards = {}     # id: (card_widget, label_servicios)
        self.cliente_activo = None    # dict del cliente enfocado para edición/eliminación
        self.clientes_actuales = []   # lista de clientes filtrados actualmente
        self._search_job = None
        
        self._build_ui()
        self.reload_data()
        self.pack(fill="both", expand=True)

    def _build_ui(self):
        # Header y Filtros
        header = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=12)
        header.pack(fill="x", padx=0, pady=(0, 15))

        # --- Título y Buscador ---
        left_header = ctk.CTkFrame(header, fg_color="transparent")
        left_header.pack(side="left", fill="y", padx=10)

        ctk.CTkLabel(
            left_header, text="👥 Gestión de Clientes",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=COLOR_NARANJA
        ).pack(side="left", padx=10, pady=15)

        # Buscador
        search_frame = ctk.CTkFrame(left_header, fg_color=COLORS["bg_input"], corner_radius=8, width=220, height=35)
        search_frame.pack(side="left", padx=10, pady=15)
        search_frame.pack_propagate(False)

        ctk.CTkLabel(search_frame, text="🔍", font=ctk.CTkFont(size=14)).pack(side="left", padx=8)
        self.entry_buscar = ctk.CTkEntry(
            search_frame, placeholder_text="Buscar cliente...",
            fg_color="transparent", border_width=0, text_color=COLORS["text"]
        )
        self.entry_buscar.pack(side="left", fill="both", expand=True)
        self.entry_buscar.bind("<KeyRelease>", self._on_search_key_release)

        # --- Filtros de Periodo ---
        filtros_frame = ctk.CTkFrame(header, fg_color="transparent")
        filtros_frame.pack(side="left", padx=10, pady=15)

        self.filtro_var = ctk.StringVar(value="todo")
        opciones = [
            ("Hoy", "hoy", "Hoy"),
            ("Semana", "semana", "Esta Semana"),
            ("Mes", "mes", "Este Mes"),
            ("Todo", "todo", "Todo el historial")
        ]

        for texto, valor, desc in opciones:
            rb = ctk.CTkRadioButton(
                filtros_frame, text=texto, variable=self.filtro_var, value=valor,
                fg_color=COLOR_NARANJA, hover_color=COLOR_NARANJA_HOVER,
                border_color=COLOR_NARANJA_BORDER, text_color=COLORS["text"],
                font=ctk.CTkFont(size=12, weight="bold"), width=24,
                command=self._on_filter_changed
            )
            rb.pack(side="left", padx=4)
            CTkToolTip(rb, desc)

        # Filtro por calendario
        self.rb_fecha = ctk.CTkRadioButton(
            filtros_frame, text="📆 Rango", variable=self.filtro_var, value="fecha",
            fg_color=COLOR_NARANJA, hover_color=COLOR_NARANJA_HOVER,
            border_color=COLOR_NARANJA_BORDER, text_color=COLORS["text"],
            font=ctk.CTkFont(size=12, weight="bold"), width=24,
            command=self._on_filter_changed
        )
        self.rb_fecha.pack(side="left", padx=(8, 4))
        CTkToolTip(self.rb_fecha, "Filtrar por Rango de Fechas")

        # Contenedor de calendarios (oculto por defecto)
        self.cal_container = ctk.CTkFrame(header, fg_color="transparent")
        
        self.frame_desde = ctk.CTkFrame(self.cal_container, fg_color=COLORS["bg_input"], border_color=COLOR_NARANJA_BORDER, border_width=1, corner_radius=8, height=34)
        self.frame_desde.pack(side="left", padx=2)
        self.frame_desde.pack_propagate(False)

        self.cal_desde = DateEntry(
            self.frame_desde, width=11, background=COLOR_NARANJA,
            foreground="white", borderwidth=0, date_pattern="yyyy-mm-dd",
            locale="es_ES", font=("Segoe UI", 9),
            headersbackground=COLOR_NARANJA, headersforeground="white",
            selectbackground=COLOR_NARANJA, selectforeground="white",
            normalbackground=COLORS["bg_input"], normalforeground=COLORS["text"],
            weekendbackground=COLORS["bg_card"], weekendforeground=COLORS["text"],
            othermonthbackground=COLORS["table_row_2"], othermonthforeground=COLORS["text_muted"],
            relief="flat", cursor="hand2", state="readonly", showweeknumbers=False
        )
        self.cal_desde.pack(padx=6, pady=2, fill="both", expand=True)

        self.frame_hasta = ctk.CTkFrame(self.cal_container, fg_color=COLORS["bg_input"], border_color=COLOR_NARANJA_BORDER, border_width=1, corner_radius=8, height=34)
        self.frame_hasta.pack(side="left", padx=2)
        self.frame_hasta.pack_propagate(False)

        self.cal_hasta = DateEntry(
            self.frame_hasta, width=11, background=COLOR_NARANJA,
            foreground="white", borderwidth=0, date_pattern="yyyy-mm-dd",
            locale="es_ES", font=("Segoe UI", 9),
            headersbackground=COLOR_NARANJA, headersforeground="white",
            selectbackground=COLOR_NARANJA, selectforeground="white",
            normalbackground=COLORS["bg_input"], normalforeground=COLORS["text"],
            weekendbackground=COLORS["bg_card"], weekendforeground=COLORS["text"],
            othermonthbackground=COLORS["table_row_2"], othermonthforeground=COLORS["text_muted"],
            relief="flat", cursor="hand2", state="readonly", showweeknumbers=False
        )
        self.cal_hasta.pack(padx=6, pady=2, fill="both", expand=True)

        # Botón para aplicar filtro de fecha
        self.btn_filtrar_fecha = ctk.CTkButton(
            self.cal_container, text="🔍", width=36, height=34,
            fg_color=COLOR_NARANJA, hover_color=COLOR_NARANJA_HOVER,
            font=ctk.CTkFont(size=13, weight="bold"), corner_radius=8,
            command=self.reload_data
        )
        self.btn_filtrar_fecha.pack(side="left", padx=4)
        CTkToolTip(self.btn_filtrar_fecha, "Aplicar filtro de fechas seleccionado")

        # Botón Nuevo Cliente
        ctk.CTkButton(
            header, text="➕ Nuevo Cliente", 
            fg_color=COLORS["success"], hover_color="#219150",
            font=ctk.CTkFont(weight="bold"),
            command=self._abrir_formulario_nuevo
        ).pack(side="right", padx=15, pady=15)

        # Botón Exportar Excel
        ctk.CTkButton(
            header, text="📥 Exportar Excel", 
            fg_color=COLOR_NARANJA, hover_color=COLOR_NARANJA_HOVER,
            font=ctk.CTkFont(weight="bold"),
            command=self._exportar_excel
        ).pack(side="right", padx=(0, 5), pady=15)

        # Contenedor principal para Lista y Panel Derecho
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True)

        # ── Contenedor de Recuadros de Clientes (IZQUIERDA) ──
        self.tabla_frame = ctk.CTkFrame(self.main_container, fg_color=COLORS["bg_card"], corner_radius=12)
        self.tabla_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

        # Barra superior de acciones rápidas y totales
        acciones_frame = ctk.CTkFrame(self.tabla_frame, fg_color="transparent", height=45)
        acciones_frame.pack(fill="x", side="top", padx=15, pady=(10, 5))

        self.btn_edit = ctk.CTkButton(
            acciones_frame, text="✏️ Editar", width=95, height=32,
            fg_color=COLORS["warning"], hover_color="#d97706", text_color="white",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._abrir_formulario_editar
        )
        self.btn_edit.pack(side="left", padx=4)

        self.btn_delete = ctk.CTkButton(
            acciones_frame, text="🗑️ Eliminar", width=95, height=32,
            fg_color=COLORS["danger"], hover_color="#dc2626", text_color="white",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._eliminar_cliente
        )
        self.btn_delete.pack(side="left", padx=4)

        ctk.CTkLabel(
            acciones_frame, text="💡 Clic en un recuadro para seleccionar o deseleccionar",
            font=ctk.CTkFont(size=11, slant="italic"), text_color=COLORS["text_muted"]
        ).pack(side="left", padx=15)

        # Label Total Servicios General (Filtrados)
        self.lbl_total_general = ctk.CTkLabel(
            acciones_frame, text="Total servicios: 0",
            font=ctk.CTkFont(family="Arial", size=15, weight="bold"),
            text_color=COLOR_NARANJA
        )
        self.lbl_total_general.pack(side="right", padx=10)

        # Scrollable Frame para la cuadrícula de recuadros
        self.scroll_clientes = ctk.CTkScrollableFrame(self.tabla_frame, fg_color="transparent")
        self.scroll_clientes.pack(fill="both", expand=True, padx=10, pady=(5, 10))
        self.scroll_clientes.grid_columnconfigure(0, weight=1)
        self.scroll_clientes.grid_columnconfigure(1, weight=1)

        # ── Panel Derecho (SELECCIONADOS) ──
        self.derecha_panel = ctk.CTkFrame(self.main_container, fg_color=COLORS["bg_card"], width=300, corner_radius=12)
        self.derecha_panel.pack(side="right", fill="both", expand=False)
        self.derecha_panel.pack_propagate(False)

        ctk.CTkLabel(
            self.derecha_panel, text="📋 Clientes Seleccionados",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=COLOR_NARANJA
        ).pack(pady=15, padx=10)

        # Lista de seleccionados (Scrollable)
        self.scroll_seleccion = ctk.CTkScrollableFrame(
            self.derecha_panel, fg_color="transparent",
            label_text="Haga clic en un recuadro para añadir",
            label_font=ctk.CTkFont(size=11, slant="italic"),
            label_text_color=COLORS["text_muted"]
        )
        self.scroll_seleccion.pack(fill="both", expand=True, padx=10, pady=5)

        # Botones de Acción Panel Derecho
        self.acciones_derecha = ctk.CTkFrame(self.derecha_panel, fg_color="transparent")
        self.acciones_derecha.pack(fill="x", padx=10, pady=5)
        
        self.btn_guardar_grupo = ctk.CTkButton(
            self.acciones_derecha, text="📁 Crear Grupo", width=120, height=32,
            fg_color=COLOR_NARANJA, hover_color=COLOR_NARANJA_HOVER,
            font=ctk.CTkFont(weight="bold"),
            command=self._crear_grupo_de_seleccion
        )
        self.btn_guardar_grupo.pack(side="left", padx=2, fill="x", expand=True)

        self.btn_ver_grupos = ctk.CTkButton(
            self.acciones_derecha, text="📂 Ver Grupos", width=120, height=32,
            fg_color=COLORS["text_muted"], hover_color=COLORS["text"],
            font=ctk.CTkFont(weight="bold"),
            command=self._mostrar_modal_grupos
        )
        self.btn_ver_grupos.pack(side="left", padx=2, fill="x", expand=True)

        # Footer del panel derecho
        self.footer_derecha = ctk.CTkFrame(self.derecha_panel, fg_color="transparent", height=90)
        self.footer_derecha.pack(fill="x", side="bottom", padx=10, pady=10)

        ctk.CTkLabel(
            self.footer_derecha, text="TOTAL SELECCIÓN",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=COLORS["text_muted"]
        ).pack(pady=(5, 0))

        self.lbl_total_seleccion = ctk.CTkLabel(
            self.footer_derecha, text="0",
            font=ctk.CTkFont(size=30, weight="bold"),
            text_color=COLOR_NARANJA
        )
        self.lbl_total_seleccion.pack(pady=(0, 5))

    def _on_search_key_release(self, event=None):
        if self._search_job:
            self.after_cancel(self._search_job)
        self._search_job = self.after(150, self.reload_data)

    def reload_data(self):
        # Limpiar widgets actuales en scroll_clientes
        for w in self.scroll_clientes.winfo_children():
            w.destroy()

        busqueda = self.entry_buscar.get().strip()
        filtro = self.filtro_var.get()
        if filtro == "fecha":
            f_inicio = self.cal_desde.get_date().strftime("%Y-%m-%d")
            f_fin = self.cal_hasta.get_date().strftime("%Y-%m-%d")
            filtro = f"{f_inicio}..{f_fin}"

        self.clientes_actuales = db.obtener_clientes(busqueda, filtro=filtro)
        total_gral = sum(c.get("total_servicios", 0) for c in self.clientes_actuales)
        self.lbl_total_general.configure(text=f"Total servicios: {total_gral}")

        if not self.clientes_actuales:
            lbl_empty = ctk.CTkLabel(
                self.scroll_clientes,
                text="🔍 No se encontraron clientes con el filtro aplicado.",
                font=ctk.CTkFont(size=13, slant="italic"),
                text_color=COLORS["text_muted"]
            )
            lbl_empty.grid(row=0, column=0, columnspan=2, pady=40, sticky="ew")
            self._actualizar_datos_seleccionados()
            return

        # Renderizar clientes en recuadros modernos (Grid de 2 columnas)
        for i, c in enumerate(self.clientes_actuales):
            row = i // 2
            col = i % 2
            self._crear_recuadro_cliente(c, row, col)

        self._actualizar_datos_seleccionados()

    def _crear_recuadro_cliente(self, c, row, col):
        cid = c["id"]
        esta_seleccionado = cid in self.seleccionados
        es_activo = self.cliente_activo is not None and self.cliente_activo.get("id") == cid
        servicios = c.get("total_servicios", 0)
        ultima = c.get("ultima_fecha") or "Nunca"
        if ultima is None: ultima = "Nunca"

        # Colores según estado
        if esta_seleccionado:
            bg_card = COLOR_NARANJA_LIGHT
            b_color = COLOR_NARANJA
            b_width = 2
        elif es_activo:
            bg_card = "#fffbeb" # Fondo ámbar suave
            b_color = COLORS["warning"]
            b_width = 2
        else:
            bg_card = COLORS["bg_card"]
            b_color = COLORS["border"]
            b_width = 1

        card = ctk.CTkFrame(
            self.scroll_clientes, fg_color=bg_card, corner_radius=10,
            border_width=b_width, border_color=b_color, cursor="hand2"
        )
        card.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")

        # --- FILA SUPERIOR: Nombre y Badge de Servicios ---
        fila_sup = ctk.CTkFrame(card, fg_color="transparent")
        fila_sup.pack(fill="x", padx=12, pady=(10, 4))

        lbl_nombre = ctk.CTkLabel(
            fila_sup, text=f"👤 {c['nombre']}",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=COLORS["text"], anchor="w"
        )
        lbl_nombre.pack(side="left", fill="x", expand=True)

        # Badge de Servicios
        badge = ctk.CTkFrame(fila_sup, fg_color=COLOR_NARANJA_LIGHT, border_width=1, border_color=COLOR_NARANJA_BORDER, corner_radius=6)
        badge.pack(side="right", padx=(4, 0))
        lbl_badge = ctk.CTkLabel(
            badge, text=f"📦 {servicios} serv.",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=COLOR_NARANJA, padx=6, pady=2
        )
        lbl_badge.pack()

        # --- FILA CENTRAL: Contacto y Dirección ---
        fila_mid = ctk.CTkFrame(card, fg_color="transparent")
        fila_mid.pack(fill="x", padx=12, pady=(0, 4))

        tel_txt = f"📞 {c.get('telefono') or 'Sin teléfono'}"
        lbl_tel = ctk.CTkLabel(
            fila_mid, text=tel_txt,
            font=ctk.CTkFont(size=11), text_color=COLORS["text_muted"], anchor="w"
        )
        lbl_tel.pack(side="left", padx=(0, 10))

        dir_txt = f"📍 {c.get('direccion') or 'Sin dirección'}"
        lbl_dir = ctk.CTkLabel(
            fila_mid, text=dir_txt,
            font=ctk.CTkFont(size=11), text_color=COLORS["text_muted"], anchor="w"
        )
        lbl_dir.pack(side="left", fill="x", expand=True)

        # --- FILA INFERIOR: Último pedido y Botones de Acción ---
        fila_inf = ctk.CTkFrame(card, fg_color="transparent")
        fila_inf.pack(fill="x", padx=12, pady=(2, 8))

        lbl_fecha = ctk.CTkLabel(
            fila_inf, text=f"🕒 Último: {ultima}",
            font=ctk.CTkFont(size=10, slant="italic"), text_color=COLORS["text_muted"], anchor="w"
        )
        lbl_fecha.pack(side="left")

        # Indicador de selección
        txt_sel = "✓ Seleccionado" if esta_seleccionado else "＋ Añadir a grupo"
        color_sel = COLOR_NARANJA if esta_seleccionado else COLORS["text_muted"]
        lbl_sel_btn = ctk.CTkLabel(
            fila_inf, text=txt_sel,
            font=ctk.CTkFont(size=10, weight="bold" if esta_seleccionado else "normal"),
            text_color=color_sel
        )
        lbl_sel_btn.pack(side="right", padx=(8, 0))

        # Botón micro Eliminar
        btn_micro_del = ctk.CTkButton(
            fila_inf, text="🗑️", width=24, height=22,
            fg_color="transparent", hover_color=COLORS["danger"], text_color=COLORS["text_muted"],
            font=ctk.CTkFont(size=11),
            command=lambda _c=c: self._eliminar_cliente(_c)
        )
        btn_micro_del.pack(side="right", padx=2)
        CTkToolTip(btn_micro_del, f"Eliminar a {c['nombre']}")

        # Botón micro Editar
        btn_micro_edit = ctk.CTkButton(
            fila_inf, text="✏️", width=24, height=22,
            fg_color="transparent", hover_color=COLORS["warning"], text_color=COLORS["text_muted"],
            font=ctk.CTkFont(size=11),
            command=lambda _c=c: self._abrir_formulario_editar(_c)
        )
        btn_micro_edit.pack(side="right", padx=2)
        CTkToolTip(btn_micro_edit, f"Editar a {c['nombre']}")

        # Evento de clic en la tarjeta para alternar selección
        def on_card_click(event=None, _c=c):
            self._toggle_seleccion(_c)

        for w in (card, fila_sup, fila_mid, fila_inf, lbl_nombre, lbl_tel, lbl_dir, lbl_fecha, lbl_sel_btn, badge, lbl_badge):
            w.bind("<Button-1>", on_card_click)

    def _toggle_seleccion(self, c):
        cid = c["id"]
        self.cliente_activo = c
        if cid in self.seleccionados:
            del self.seleccionados[cid]
        else:
            self.seleccionados[cid] = {
                "nombre": c["nombre"],
                "servicios": c.get("total_servicios", 0)
            }
        self.reload_data()

    def _actualizar_datos_seleccionados(self):
        """Actualiza el contador de servicios de los clientes seleccionados basado en el filtro actual."""
        if not self.seleccionados:
            self._update_panel_derecho()
            return

        mapa_servicios = {c["id"]: c.get("total_servicios", 0) for c in self.clientes_actuales}
        for cid in list(self.seleccionados.keys()):
            if cid in mapa_servicios:
                serv_nuevos = mapa_servicios[cid]
                self.seleccionados[cid]["servicios"] = serv_nuevos
                if cid in self._selected_cards:
                    _, lbl_serv = self._selected_cards[cid]
                    lbl_serv.configure(text=str(serv_nuevos))

        self._update_panel_derecho()

    def _quitar_seleccion(self, cid):
        if cid in self.seleccionados:
            del self.seleccionados[cid]
            self.reload_data()

    def _update_panel_derecho(self):
        ids_nuevos = list(self.seleccionados.keys())
        ids_actuales = list(self._selected_cards.keys())

        for cid in ids_actuales:
            if cid not in ids_nuevos:
                card, _ = self._selected_cards.pop(cid)
                card.destroy()

        if not self.seleccionados:
            self.lbl_total_seleccion.configure(text="0")
            return

        self.scroll_seleccion.grid_columnconfigure(0, weight=1)
        total_seleccion = 0

        for i, (cid, info) in enumerate(self.seleccionados.items()):
            total_seleccion += info["servicios"]

            if cid not in self._selected_cards:
                card = ctk.CTkFrame(self.scroll_seleccion, fg_color=COLOR_NARANJA_LIGHT, corner_radius=6, border_width=1, border_color=COLOR_NARANJA_BORDER)
                card.grid(row=i, column=0, pady=2, padx=4, sticky="ew")

                ctk.CTkLabel(
                    card, text=f"👤 {info['nombre']}", 
                    font=ctk.CTkFont(size=12, weight="bold"), 
                    anchor="w", wraplength=150, text_color=COLORS["text"]
                ).pack(side="left", padx=8, pady=5)

                btn_remove = ctk.CTkButton(
                    card, text="✕", width=20, height=20, fg_color="transparent", 
                    hover_color=COLORS["danger"], text_color=COLORS["text_muted"],
                    command=lambda c=cid: self._quitar_seleccion(c)
                )
                btn_remove.pack(side="right", padx=5)

                lbl_serv = ctk.CTkLabel(
                    card, text=str(info["servicios"]), 
                    font=ctk.CTkFont(size=12, weight="bold"), 
                    text_color=COLOR_NARANJA
                )
                lbl_serv.pack(side="right", padx=5, pady=5)

                self._selected_cards[cid] = (card, lbl_serv)
            else:
                card, lbl_serv = self._selected_cards[cid]
                card.grid(row=i, column=0, pady=2, padx=4, sticky="ew")
                lbl_serv.configure(text=str(info["servicios"]))

        self.lbl_total_seleccion.configure(text=str(total_seleccion))

    def _on_filter_changed(self):
        self._actualizar_estado_calendarios()
        self.reload_data()

    def _actualizar_estado_calendarios(self):
        es_fecha = self.filtro_var.get() == "fecha"
        if es_fecha:
            self.cal_container.pack(side="left", padx=5)
        else:
            self.cal_container.pack_forget()

    def _abrir_formulario_nuevo(self):
        FormularioCliente(self.winfo_toplevel(), self._procesar_formulario)

    def _abrir_formulario_editar(self, cliente=None):
        target = cliente or self.cliente_activo
        if not target and len(self.seleccionados) == 1:
            sel_id = list(self.seleccionados.keys())[0]
            target = next((c for c in self.clientes_actuales if c["id"] == sel_id), None)

        if not target:
            CTkMessagebox(title="Aviso", message="Selecciona un cliente haciendo clic en su recuadro.", icon="warning")
            return

        cliente_data = {
            "id": target["id"],
            "nombre": target["nombre"],
            "direccion": target.get("direccion", ""),
            "telefono": target.get("telefono", "")
        }
        FormularioCliente(self.winfo_toplevel(), self._procesar_formulario, cliente_data)

    def _procesar_formulario(self, nombre, direccion, telefono, id_=None):
        if id_:
            db.actualizar_cliente(id_, nombre, direccion, telefono)
        else:
            db.crear_cliente(nombre, direccion, telefono)
        self.reload_data()

    def _eliminar_cliente(self, cliente=None):
        target = cliente or self.cliente_activo
        if not target and len(self.seleccionados) == 1:
            sel_id = list(self.seleccionados.keys())[0]
            target = next((c for c in self.clientes_actuales if c["id"] == sel_id), None)

        if not target:
            CTkMessagebox(title="Aviso", message="Selecciona un cliente haciendo clic en su recuadro para eliminar.", icon="warning")
            return

        nombre = target["nombre"]
        id_cliente = target["id"]

        def al_confirmar():
            if CTkMessagebox(title="Confirmar", message=f"¿Eliminar al cliente {nombre}?", icon="question", option_1="No", option_2="Sí").get() == "Sí":
                db.eliminar_cliente(id_cliente)
                if id_cliente in self.seleccionados:
                    del self.seleccionados[id_cliente]
                if self.cliente_activo and self.cliente_activo.get("id") == id_cliente:
                    self.cliente_activo = None
                self.reload_data()

        self._solicitar_password(
            titulo="🔒 Seguridad",
            mensaje=f"Ingresa la contraseña de Clientes para eliminar a: {nombre}",
            callback=al_confirmar
        )

    def _solicitar_password(self, titulo, mensaje, callback):
        modal = ctk.CTkToplevel(self)
        modal.title(titulo)
        modal.geometry("320x180")
        modal.resizable(False, False)
        modal.transient(self.winfo_toplevel())

        x = self.winfo_toplevel().winfo_x() + (self.winfo_toplevel().winfo_width() // 2) - 160
        y = self.winfo_toplevel().winfo_y() + (self.winfo_toplevel().winfo_height() // 2) - 90
        modal.geometry(f"320x180+{x}+{y}")

        modal.after(100, modal.grab_set)
        modal.after(100, modal.focus_force)

        ctk.CTkLabel(modal, text=mensaje, font=ctk.CTkFont(size=12), wraplength=280).pack(pady=(20, 8), padx=20)
        entry = ctk.CTkEntry(modal, show="*", width=200, border_color=COLOR_NARANJA)
        entry.pack(pady=5)
        entry.focus_set()

        def verificar(event=None):
            pw_target = db.get_app_password("tab_clientes")
            if not pw_target or entry.get() == pw_target:
                modal.destroy()
                callback()
            else:
                CTkMessagebox(title="Error", message="Contraseña incorrecta", icon="cancel")
                entry.delete(0, "end")
                entry.focus()

        ctk.CTkButton(modal, text="Verificar", command=verificar, fg_color=COLOR_NARANJA, hover_color=COLOR_NARANJA_HOVER).pack(pady=15)
        entry.bind("<Return>", verificar)

    # --- Grupos de Clientes ---
    def _crear_grupo_de_seleccion(self):
        if not self.seleccionados:
            CTkMessagebox(title="Aviso", message="No hay clientes seleccionados para agrupar.", icon="warning")
            return

        dialog = ctk.CTkInputDialog(text="Ingrese un nombre para el nuevo grupo:", title="Crear Grupo")
        nombre = dialog.get_input()

        if not nombre: return

        grupo_id = db.crear_grupo_clientes(nombre)
        if grupo_id == 0:
            CTkMessagebox(title="Error", message="Ya existe un grupo con ese nombre o hubo un error.", icon="cancel")
            return

        for cid in self.seleccionados.keys():
            db.agregar_cliente_a_grupo(grupo_id, cid)

        CTkMessagebox(title="Éxito", message=f"Grupo '{nombre}' creado con éxito.", icon="check")

    def _mostrar_modal_grupos(self):
        modal = ctk.CTkToplevel(self)
        modal.title("Gestión de Grupos")
        modal.geometry("520x520")
        modal.resizable(False, False)

        x = self.winfo_x() + (self.winfo_width() // 2) - 260
        y = self.winfo_y() + (self.winfo_height() // 2) - 260
        modal.geometry(f"+{x}+{y}")

        modal.after(10, modal.focus_force)
        modal.after(100, modal.grab_set)

        ctk.CTkLabel(modal, text="📂 Grupos de Clientes", font=ctk.CTkFont(size=18, weight="bold"), text_color=COLOR_NARANJA).pack(pady=10)

        frame_listas = ctk.CTkFrame(modal, fg_color="transparent")
        frame_listas.pack(fill="both", expand=True, padx=20, pady=10)

        # Lista de Grupos
        frame_grupos = ctk.CTkFrame(frame_listas)
        frame_grupos.pack(side="left", fill="both", expand=True, padx=(0, 5))
        ctk.CTkLabel(frame_grupos, text="Grupos", font=ctk.CTkFont(weight="bold")).pack(pady=5)

        listbox_grupos = tk.Listbox(frame_grupos, bg=COLORS["bg_input"], fg=COLORS["text"], font=("Arial", 11), selectbackground=COLOR_NARANJA)
        listbox_grupos.pack(fill="both", expand=True, padx=5, pady=5)

        # Lista de Clientes en Grupo
        frame_clientes = ctk.CTkFrame(frame_listas)
        frame_clientes.pack(side="right", fill="both", expand=True, padx=(5, 0))
        ctk.CTkLabel(frame_clientes, text="Clientes en el Grupo", font=ctk.CTkFont(weight="bold")).pack(pady=5)

        listbox_clientes = tk.Listbox(frame_clientes, bg=COLORS["bg_input"], fg=COLORS["text"], font=("Arial", 11), selectbackground=COLOR_NARANJA)
        listbox_clientes.pack(fill="both", expand=True, padx=5, pady=5)

        # Total Servicios del Grupo
        lbl_total_grupo = ctk.CTkLabel(frame_clientes, text="Total servicios: 0", font=ctk.CTkFont(weight="bold", size=13), text_color=COLOR_NARANJA)
        lbl_total_grupo.pack(pady=5)

        grupos_data = []
        clientes_data = []

        def cargar_grupos():
            listbox_grupos.delete(0, tk.END)
            nonlocal grupos_data
            grupos_data = db.obtener_grupos_clientes()
            for g in grupos_data:
                listbox_grupos.insert(tk.END, g["nombre"])

        def on_grupo_select(event):
            sel = listbox_grupos.curselection()
            if not sel: return
            idx = sel[0]
            grupo = grupos_data[idx]
            cargar_clientes_grupo(grupo["id"])

        def cargar_clientes_grupo(grupo_id):
            listbox_clientes.delete(0, tk.END)
            nonlocal clientes_data
            clientes_data = db.obtener_clientes_por_grupo(grupo_id)
            total = 0
            for c in clientes_data:
                listbox_clientes.insert(tk.END, c["nombre"])
                total += c.get("total_servicios", 0)
            lbl_total_grupo.configure(text=f"Total servicios: {total}")

        listbox_grupos.bind("<<ListboxSelect>>", on_grupo_select)
        cargar_grupos()

        # Botones de Acción para Grupo
        frame_acciones_grupo = ctk.CTkFrame(frame_grupos, fg_color="transparent")
        frame_acciones_grupo.pack(fill="x", padx=5, pady=5)

        def eliminar_grupo():
            sel = listbox_grupos.curselection()
            if not sel: return
            idx = sel[0]
            grupo = grupos_data[idx]
            if CTkMessagebox(title="Confirmar", message=f"¿Eliminar el grupo {grupo['nombre']}?", icon="question", option_1="No", option_2="Sí").get() == "Sí":
                db.eliminar_grupo_clientes(grupo["id"])
                cargar_grupos()
                listbox_clientes.delete(0, tk.END)
                lbl_total_grupo.configure(text="Total servicios: 0")

        def cargar_en_panel():
            sel = listbox_grupos.curselection()
            if not sel: return
            idx = sel[0]
            grupo = grupos_data[idx]
            cls = db.obtener_clientes_por_grupo(grupo["id"])
            self.seleccionados.clear()
            for c in cls:
                self.seleccionados[c["id"]] = {"nombre": c["nombre"], "servicios": c.get("total_servicios", 0)}
            self.reload_data()
            modal.destroy()

        ctk.CTkButton(frame_acciones_grupo, text="🗑️", width=30, fg_color=COLORS["danger"], hover_color="#dc2626", command=eliminar_grupo).pack(side="left", padx=2)
        ctk.CTkButton(frame_acciones_grupo, text="Cargar en Selección", fg_color=COLOR_NARANJA, hover_color=COLOR_NARANJA_HOVER, command=cargar_en_panel).pack(side="right", padx=2, fill="x", expand=True)

        # Botones de Acción para Cliente
        frame_acciones_cliente = ctk.CTkFrame(frame_clientes, fg_color="transparent")
        frame_acciones_cliente.pack(fill="x", padx=5, pady=5)

        def quitar_cliente():
            sel_g = listbox_grupos.curselection()
            sel_c = listbox_clientes.curselection()
            if not sel_g or not sel_c: return
            grupo_id = grupos_data[sel_g[0]]["id"]
            cliente_id = clientes_data[sel_c[0]]["id"]
            db.remover_cliente_de_grupo(grupo_id, cliente_id)
            cargar_clientes_grupo(grupo_id)

        def agregar_seleccion_a_grupo():
            sel_g = listbox_grupos.curselection()
            if not sel_g: return
            if not self.seleccionados:
                CTkMessagebox(title="Aviso", message="No hay clientes seleccionados en el panel principal.", icon="warning")
                return
            grupo_id = grupos_data[sel_g[0]]["id"]
            for cid in self.seleccionados.keys():
                db.agregar_cliente_a_grupo(grupo_id, cid)
            cargar_clientes_grupo(grupo_id)
            CTkMessagebox(title="Éxito", message="Clientes añadidos al grupo.", icon="check")

        ctk.CTkButton(frame_acciones_cliente, text="Quitar del Grupo", fg_color=COLORS["warning"], hover_color="#d97706", text_color="white", command=quitar_cliente).pack(side="left", padx=2, fill="x", expand=True)
        ctk.CTkButton(frame_acciones_cliente, text="➕ Selección Actual", fg_color=COLOR_NARANJA, hover_color=COLOR_NARANJA_HOVER, command=agregar_seleccion_a_grupo).pack(side="right", padx=2, fill="x", expand=True)

    def _exportar_excel(self):
        try:
            import openpyxl
            from tkinter import filedialog
            from datetime import datetime

            filepath = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
                initialfile=f"Clientes_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                title="Exportar Clientes"
            )

            if not filepath:
                return

            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Clientes"

            # Cabeceras
            headers = ["ID", "Nombre / Empresa", "Dirección", "Teléfono", "Servicios", "Último pedido"]
            ws.append(headers)

            for c in self.clientes_actuales:
                ws.append([
                    c["id"],
                    c["nombre"],
                    c.get("direccion") or "",
                    c.get("telefono") or "",
                    c.get("total_servicios", 0),
                    c.get("ultima_fecha") or "Nunca"
                ])

            wb.save(filepath)
            CTkMessagebox(title="Éxito", message="Datos exportados correctamente a Excel.", icon="check")
        except ImportError:
            CTkMessagebox(title="Error", message="Falta la librería openpyxl para exportar a Excel.", icon="cancel")
        except Exception as e:
            CTkMessagebox(title="Error", message=f"No se pudo exportar: {str(e)}", icon="cancel")
