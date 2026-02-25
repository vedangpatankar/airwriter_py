import customtkinter as ctk
from airwriter import config
import os

class ControlPanel(ctk.CTk):
    def __init__(self, state):
        super().__init__()
        self.app_state = state
        self.title("Air Writing Pro - Broadcast")
        self.geometry("450x780")
        
        # Setup pure dark mode like NVIDIA Broadcast
        ctk.set_appearance_mode("dark")
        self.configure(fg_color="#141414")
        
        # Load Icon (we will generate a png offline for this)
        if os.path.exists("icon.png"):
            from PIL import Image, ImageTk
            icon_img = ImageTk.PhotoImage(Image.open("icon.png"))
            self.wm_iconphoto(True, icon_img)

        self.protocol("WM_DELETE_WINDOW", self.on_close)
        
        # 1. SPLASH SCREEN
        self.splash_frame = ctk.CTkFrame(self, fg_color="#141414", corner_radius=0)
        self.splash_frame.pack(fill="both", expand=True)
        
        self.logo_label = ctk.CTkLabel(self.splash_frame, text="▶", font=ctk.CTkFont(size=90, weight="bold"), text_color="#76B900")
        self.logo_label.pack(pady=(220, 5))
        
        self.title_label = ctk.CTkLabel(self.splash_frame, text="AIR WRITING", font=ctk.CTkFont(size=30, weight="bold"), text_color="white")
        self.title_label.pack()
        
        self.sub_label = ctk.CTkLabel(self.splash_frame, text="Broadcast", font=ctk.CTkFont(size=20), text_color="#888888")
        self.sub_label.pack()
        
        self.loading_label = ctk.CTkLabel(self.splash_frame, text="Initializing Engine...", font=ctk.CTkFont(size=12), text_color="#76B900")
        self.loading_label.pack(side="bottom", pady=60)

        # Transition seamlessly to main UI after 2.5s
        self.after(2500, self.build_main_ui)

    def build_main_ui(self):
        self.splash_frame.destroy()
        
        # Top Header Bar - Minimalist
        self.header_frame = ctk.CTkFrame(self, fg_color="#0F0F0F", corner_radius=0)
        self.header_frame.pack(fill="x", pady=0)
        
        self.logo_top = ctk.CTkLabel(self.header_frame, text="▶ AIR WRITING BROADCAST", font=ctk.CTkFont(size=15, weight="bold"), text_color="#76B900")
        self.logo_top.pack(anchor="w", padx=20, pady=(15, 2))
        
        self.label_status = ctk.CTkLabel(self.header_frame, text="● Camera Active & Processing", text_color="#AAAAAA", font=ctk.CTkFont(size=12))
        self.label_status.pack(anchor="w", padx=20, pady=(0, 15))

        # Main scrollable area
        self.main_scroll = ctk.CTkScrollableFrame(self, fg_color="#141414")
        self.main_scroll.pack(fill="both", expand=True, padx=0, pady=0)

        # Settings Card
        self.frame_controls = ctk.CTkFrame(self.main_scroll, fg_color="#1E1E1E", corner_radius=0)
        self.frame_controls.pack(pady=10, padx=10, fill="both", expand=True)

        self.lbl_controls = ctk.CTkLabel(self.frame_controls, text="EFFECTS & SETTINGS", font=ctk.CTkFont(size=12, weight="bold"), text_color="#76B900")
        self.lbl_controls.pack(anchor="w", padx=20, pady=(20, 10))

        # Master Drawing Toggle
        self.switch_drawing = ctk.CTkSwitch(self.frame_controls, text="Air Drawing Engine", font=ctk.CTkFont(weight="bold"), 
                                            fg_color="#333333", progress_color="#76B900", command=self.toggle_drawing)
        self.switch_drawing.select() if self.app_state.drawing_enabled else self.switch_drawing.deselect()
        self.switch_drawing.pack(anchor="w", padx=20, pady=(10, 15))

        # Color Palette
        self.lbl_color = ctk.CTkLabel(self.frame_controls, text="Brush Color", text_color="#AAAAAA", font=ctk.CTkFont(size=12))
        self.lbl_color.pack(anchor="w", padx=20, pady=(10, 5))
        
        self.color_frame = ctk.CTkFrame(self.frame_controls, fg_color="transparent")
        self.color_frame.pack(anchor="w", padx=15, pady=5)
        
        def bgr_to_hex(bgr):
            return f"#{bgr[2]:02x}{bgr[1]:02x}{bgr[0]:02x}"
            
        self.color_buttons = []
        for i, color_bgr in enumerate(config.COLORS):
            hex_color = bgr_to_hex(color_bgr)
            btn = ctk.CTkButton(self.color_frame, text="", width=24, height=24, 
                                fg_color=hex_color, hover_color=hex_color,
                                corner_radius=12, border_width=2, border_color="#1E1E1E",
                                command=lambda idx=i: self.set_color(idx))
            btn.grid(row=0, column=i, padx=5)
            self.color_buttons.append(btn)
            
        self.set_color(self.app_state.current_color_index)

        # Brush Size Slider
        self.lbl_brush = ctk.CTkLabel(self.frame_controls, text="Brush Thickness", text_color="#AAAAAA", font=ctk.CTkFont(size=12))
        self.lbl_brush.pack(anchor="w", padx=20, pady=(15, 5))
        
        self.slider_brush = ctk.CTkSlider(self.frame_controls, from_=config.MIN_BRUSH_THICKNESS, to=config.MAX_BRUSH_THICKNESS, 
                                          progress_color="#76B900", button_color="#76B900", button_hover_color="#88D400", command=self.update_brush)
        self.slider_brush.set(self.app_state.brush_size)
        self.slider_brush.pack(pady=5, padx=20, fill="x")

        # Divider
        ctk.CTkFrame(self.frame_controls, height=1, fg_color="#333333").pack(fill="x", padx=20, pady=(20, 10))

        # Create elegant rows for switches
        switches_info = [
            ("Tracked Skeleton Overlay", 'switch_skeleton', self.toggle_skeleton, self.app_state.show_skeleton),
            ("Auto-Shape Recognition", 'switch_shape', self.toggle_shape, self.app_state.auto_shape_mode),
            ("Two-Hand Core Processing", 'switch_two_hand', self.toggle_two_hand, self.app_state.two_hand_drawing),
            ("Transparent Screen Capture", 'switch_screen', self.toggle_screen, self.app_state.screen_capture_mode)
        ]

        for text, attr_name, command, state_val in switches_info:
            row = ctk.CTkFrame(self.frame_controls, fg_color="transparent")
            row.pack(fill="x", padx=20, pady=8)
            ctk.CTkLabel(row, text=text, text_color="#FFFFFF", font=ctk.CTkFont(size=13)).pack(side="left")
            switch = ctk.CTkSwitch(row, text="", progress_color="#76B900", width=40, command=command)
            setattr(self, attr_name, switch)
            switch.select() if state_val else switch.deselect()
            switch.pack(side="right")
        
        # Gestures Guide Card
        self.frame_instructions = ctk.CTkFrame(self.main_scroll, fg_color="#1E1E1E", corner_radius=0)
        self.frame_instructions.pack(pady=10, padx=10, fill="x")
        
        self.lbl_inst = ctk.CTkLabel(self.frame_instructions, text="GESTURES DIRECTORY", font=ctk.CTkFont(size=12, weight="bold"), text_color="#76B900")
        self.lbl_inst.pack(anchor="w", padx=20, pady=(15, 5))
        
        instructions = [
            ("✍️ Draw Line", "Index Finger Pointing UP"),
            ("✋ Hover Cursor", "Index + Middle UP (Peace Sign)"),
            ("🧹 Erase Canvas", "3 Fingers UP (Index, Middle, Ring)"),
            ("✊ Pan Canvas", "Closed Fist (Grab and Move)"),
            ("🤏 Zoom", "Pinch Scale with Two Hands")
        ]
        
        for name, desc in instructions:
            lbl = ctk.CTkLabel(self.frame_instructions, text=f"{name}:  {desc}", text_color="#AAAAAA", font=ctk.CTkFont(size=13), anchor="w", justify="left")
            lbl.pack(padx=20, pady=4, fill="x")
        
        # Maintenance Card
        self.frame_tools = ctk.CTkFrame(self.main_scroll, fg_color="#1E1E1E", corner_radius=0)
        self.frame_tools.pack(pady=0, padx=10, fill="x")

        self.lbl_tools = ctk.CTkLabel(self.frame_tools, text="WORKSPACE", font=ctk.CTkFont(size=12, weight="bold"), text_color="#76B900")
        self.lbl_tools.pack(anchor="w", padx=20, pady=(15, 10))

        self.btn_reset_view = ctk.CTkButton(self.frame_tools, text="Recenter Viewport", fg_color="#2A2A2A", hover_color="#3A3A3A", text_color="white", command=self.reset_view)
        self.btn_reset_view.pack(pady=5, padx=20, fill="x")

        self.btn_save = ctk.CTkButton(self.frame_tools, text="Export Canvas", fg_color="#2A2A2A", hover_color="#3A3A3A", text_color="white", command=self.save_project)
        self.btn_save.pack(pady=5, padx=20, fill="x")

        self.btn_load = ctk.CTkButton(self.frame_tools, text="Import Canvas", fg_color="#2A2A2A", hover_color="#3A3A3A", text_color="white", command=self.load_project)
        self.btn_load.pack(pady=5, padx=20, fill="x")
        
        self.btn_clear = ctk.CTkButton(self.frame_tools, text="Format Working Canvas", fg_color="#E74C3C", hover_color="#C0392B", text_color="white", command=self.clear_canvas)
        self.btn_clear.pack(pady=(15, 20), padx=20, fill="x")

    def set_color(self, index):
        self.app_state.current_color_index = index
        for i, btn in enumerate(self.color_buttons):
            if i == index:
                btn.configure(border_color="#FFFFFF")
            else:
                btn.configure(border_color="#555555")

    def update_brush(self, value):
        self.app_state.brush_size = int(value)
        self.lbl_brush.configure(text=f"Brush Size: {self.app_state.brush_size}px")
        
    def toggle_skeleton(self):
        self.app_state.show_skeleton = bool(self.switch_skeleton.get())
        
    def toggle_drawing(self):
        self.app_state.drawing_enabled = bool(self.switch_drawing.get())
        
    def toggle_two_hand(self):
        self.app_state.two_hand_drawing = bool(self.switch_two_hand.get())
        
    def clear_canvas(self):
        self.app_state.clear_requested = True

    def toggle_shape(self):
        self.app_state.auto_shape_mode = bool(self.switch_shape.get())

    def toggle_screen(self):
        self.app_state.screen_capture_mode = bool(self.switch_screen.get())

    def reset_view(self):
        self.app_state.reset_view_requested = True

    def save_project(self):
        from tkinter import filedialog
        path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG files", "*.png")])
        if path:
            self.app_state.save_project_path = path

    def load_project(self):
        from tkinter import filedialog
        path = filedialog.askopenfilename(filetypes=[("PNG files", "*.png")])
        if path:
            self.app_state.load_project_path = path

    def on_close(self):
        # Graceful shutdown handler
        self.app_state.running = False
        self.destroy()
