import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import sqlite3
from datetime import datetime
import hashlib  

class JobFinderSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Job Finder - Système de Recrutement")
        self.root.geometry("1100x900")
        self.root.configure(bg="#ffffff")
        
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        self.colors = {
            "dark_blue": "#1a237e",
            "medium_blue": "#283593",
            "light_blue": "#3949ab",
            "accent_blue": "#536dfe",
            "dark_gray": "#263238",
            "medium_gray": "#37474f",
            "light_gray": "#455a64",
            "white": "#ffffff",
            "light_bg": "#f5f5f5",
            "success": "#388e3c",
            "warning": "#f57c00",
            "error": "#d32f2f",
            "info": "#0288d1"
        }
        
        self.init_database()
        
        self.user_type = None
        self.user_id = None
        
        self.show_home_page()

    def init_database(self):
        self.conn = sqlite3.connect('recrutement.db')
        self.cursor = self.conn.cursor()

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS utilisateurs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                type TEXT NOT NULL
            )
        ''')

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS offres (
                code TEXT PRIMARY KEY,
                nom_entreprise TEXT NOT NULL,
                adresse TEXT,
                telephone TEXT,
                email TEXT,
                domaine TEXT,
                localisation TEXT,
                diplome TEXT,
                qualifications TEXT,
                experience TEXT,
                mission TEXT,
                date_creation TEXT
            )
        ''')

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS candidats (
                cin TEXT PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                nom TEXT NOT NULL,
                adresse TEXT,
                telephone TEXT,
                email TEXT,
                diplomes TEXT,
                experience TEXT,
                competences TEXT
            )
        ''')

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS candidatures (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code_offre TEXT,
                cin_candidat TEXT,
                date_candidature TEXT,
                FOREIGN KEY (code_offre) REFERENCES offres(code),
                FOREIGN KEY (cin_candidat) REFERENCES candidats(cin)
            )
        ''')

        try:
            password_hash = hashlib.sha256("faresghassen".encode()).hexdigest()
            self.cursor.execute(
                "INSERT INTO utilisateurs (username, password, type) VALUES (?, ?, ?)",
                ("faresghassen", password_hash, "admin")
            )
            self.conn.commit()
        except sqlite3.IntegrityError:
            pass

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def create_header(self, title, show_back=True):
        header_frame = tk.Frame(self.root, bg=self.colors["dark_blue"], height=70)
        header_frame.pack(fill="x", side="top")
        header_frame.pack_propagate(False)
        center_container = tk.Frame(header_frame, bg=self.colors["dark_blue"])
        center_container.place(relx=0.5, rely=0.5, anchor="center")
        title_label = tk.Label(
            center_container,
            text=title,
            font=("Segoe UI", 20, "bold"),
            bg=self.colors["dark_blue"],
            fg=self.colors["white"]
        )
        title_label.pack()
        
        if show_back:
            back_btn = tk.Button(
                header_frame,
                text="Retour",
                command=self.show_home_page,
                font=("Segoe UI", 10),
                bg=self.colors["light_blue"],
                fg=self.colors["white"],
                cursor="hand2",
                relief="flat",
                bd=0,
                padx=20,
                pady=8,
                activebackground=self.colors["medium_blue"],
                activeforeground=self.colors["white"]
            )
            back_btn.place(relx=0.95, rely=0.5, anchor="e")
        
        return header_frame

    def create_button(self, parent, text, command, color=None):
        if color is None:
            color = self.colors["light_blue"]
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            font=("Segoe UI", 11, "bold"),
            bg=color,
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            bd=0,
            padx=30,
            pady=12,
            width=25,
            activebackground=self.colors["medium_blue"],
            activeforeground=self.colors["white"]
        )
        return btn

    def show_home_page(self):
        self.clear_window()
        self.create_header("JOB FINDER", show_back=False)
        main_frame = tk.Frame(self.root, bg=self.colors["light_bg"])
        main_frame.pack(fill="both", expand=True, padx=50, pady=40)

        tk.Label(
            main_frame,
            text="Bienvenue sur Job Finder",
            font=("Segoe UI", 28, "bold"),
            bg=self.colors["light_bg"],
            fg=self.colors["dark_gray"],
            pady=20
        ).pack()
        
        tk.Label(
            main_frame,
            text="La plateforme de recrutement professionnelle",
            font=("Segoe UI", 14),
            bg=self.colors["light_bg"],
            fg=self.colors["light_gray"],
            pady=10
        ).pack()
        buttons_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        buttons_frame.pack(expand=True, pady=40)
    
        buttons = [
            ("Administrateur", lambda: self.show_login_page("admin"), self.colors["dark_blue"]),
            ("Candidat", lambda: self.show_login_page("candidat"), self.colors["medium_blue"]),
            ("Nouveau Candidat", self.show_register_page, self.colors["light_blue"]),
            ("A propos", self.show_about, self.colors["info"]),
            ("Quitter", self.root.quit, self.colors["error"])
        ]
        
        for text, command, color in buttons:
            btn = self.create_button(buttons_frame, text, command, color)
            btn.pack(pady=12, fill="x")
            
            btn.bind("<Enter>", lambda e, b=btn: b.configure(bg=self.lighten_color(b.cget("bg"))))
            btn.bind("<Leave>", lambda e, b=btn, c=color: b.configure(bg=c))
    
    def lighten_color(self, color):
        rgb = tuple(int(color.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
        lighter = tuple(min(255, c + 30) for c in rgb)
        return f'#{lighter[0]:02x}{lighter[1]:02x}{lighter[2]:02x}'
    
    def show_login_page(self, user_type):
        self.clear_window()
        self.create_header(f"Connexion {user_type.capitalize()}")
        main_frame = tk.Frame(self.root, bg=self.colors["light_bg"])
        main_frame.pack(fill="both", expand=True, padx=100, pady=40)
    
        tk.Label(
            main_frame,
            text=f"Connectez-vous à votre espace {user_type}",
            font=("Segoe UI", 22, "bold"),
            bg=self.colors["light_bg"],
            fg=self.colors["dark_gray"],
            pady=20
        ).pack()
        
        form_frame = tk.Frame(main_frame, bg=self.colors["white"], relief="flat", bd=1)
        form_frame.pack(fill="both", expand=True, pady=20)
        
        form_content = tk.Frame(form_frame, bg=self.colors["white"], padx=40, pady=40)
        form_content.pack(expand=True)
        
        tk.Label(
            form_content,
            text="Nom d'utilisateur",
            font=("Segoe UI", 11, "bold"),
            bg=self.colors["white"],
            fg=self.colors["dark_gray"],
            anchor="w"
        ).pack(fill="x", pady=(0, 5))
        
        username_entry = tk.Entry(
            form_content,
            font=("Segoe UI", 12),
            relief="solid",
            bd=1,
            highlightthickness=1,
            highlightcolor=self.colors["light_blue"],
            highlightbackground=self.colors["light_gray"],
            width=40
        )
        username_entry.pack(pady=(0, 20), ipady=8)
        username_entry.focus()
        
        tk.Label(
            form_content,
            text="Mot de passe",
            font=("Segoe UI", 11, "bold"),
            bg=self.colors["white"],
            fg=self.colors["dark_gray"],
            anchor="w"
        ).pack(fill="x", pady=(0, 5))
        
        password_entry = tk.Entry(
            form_content,
            font=("Segoe UI", 12),
            relief="solid",
            bd=1,
            show="•",
            highlightthickness=1,
            highlightcolor=self.colors["light_blue"],
            highlightbackground=self.colors["light_gray"],
            width=40
        )
        password_entry.pack(pady=(0, 20), ipady=8)
        
        options_frame = tk.Frame(form_content, bg=self.colors["white"])
        options_frame.pack(fill="x", pady=(0, 30))
        
        remember_var = tk.BooleanVar()
        
        login_btn = self.create_button(
            form_content,
            "Se Connecter",
            lambda: self.login_user(username_entry, password_entry, user_type, remember_var),
            self.colors["dark_blue"]
        )
        login_btn.pack(pady=(0, 20))
        
        if user_type == "candidat":
            link_frame = tk.Frame(form_content, bg=self.colors["white"])
            link_frame.pack()
            
            tk.Label(
                link_frame,
                text="Pas encore inscrit ? ",
                bg=self.colors["white"],
                fg=self.colors["light_gray"],
                font=("Segoe UI", 10)
            ).pack(side="left")
            
            signup_link = tk.Label(
                link_frame,
                text="Créer un Compte",
                bg=self.colors["white"],
                fg=self.colors["light_blue"],
                font=("Segoe UI", 10, "bold"),
                cursor="hand2"
            )
            signup_link.pack(side="left")
            signup_link.bind("<Button-1>", lambda e: self.show_register_page())
        
        cancel_btn = self.create_button(
            form_content,
            "Annuler",
            self.show_home_page,
            self.colors["light_gray"]
        )
        cancel_btn.pack()
    
    def login_user(self, username_entry, password_entry, user_type, remember_var):
        username = username_entry.get().strip()
        password = password_entry.get().strip()
        
        if not username or not password:
            messagebox.showerror("Erreur", "Veuillez remplir tous les champs")
            return
        
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        self.cursor.execute(
            "SELECT id, type FROM utilisateurs WHERE username=? AND password=? AND type=?",
            (username, password_hash, user_type)
        )
        result = self.cursor.fetchone()
        
        if result:
            self.user_id = result[0]
            self.user_type = result[1]
            messagebox.showinfo("Succès", "Connexion réussie !")
            
            if user_type == "admin":
                self.show_admin_dashboard()
            else:
                self.show_candidat_dashboard()
        else:
            messagebox.showerror("Erreur", "Identifiants incorrects")
    
    def show_register_page(self):
        self.clear_window()
        self.create_header("Création de Compte Candidat")
        main_frame = tk.Frame(self.root, bg=self.colors["light_bg"])
        main_frame.pack(fill="both", expand=True, padx=50, pady=20)
    
        tk.Label(
            main_frame,
            text="Créez votre compte candidat",
            font=("Segoe UI", 22, "bold"),
            bg=self.colors["light_bg"],
            fg=self.colors["dark_gray"],
            pady=10
        ).pack()
        
        tk.Label(
            main_frame,
            text="Remplissez tous les champs pour finaliser votre inscription",
            font=("Segoe UI", 12),
            bg=self.colors["light_bg"],
            fg=self.colors["light_gray"],
            pady=5
        ).pack()

        canvas_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        canvas_frame.pack(fill="both", expand=True, pady=20)
        canvas = tk.Canvas(canvas_frame, bg=self.colors["light_bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(canvas_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.colors["light_bg"])

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        fields = {}
        field_definitions = [
            ("CIN", "cin", False),
            ("Nom d'utilisateur", "username", False),
            ("Mot de passe", "password", True),
            ("Confirmer mot de passe", "confirm_password", True),
            ("Nom complet", "nom", False),
            ("Téléphone", "telephone", False),
            ("Email", "email", False),
            ("Adresse", "adresse", False),
            ("Diplômes", "diplomes", False),
            ("Expérience", "experience", False),
            ("Compétences", "competences", False)
        ]
        
        for label_text, field_name, is_password in field_definitions:
            field_frame = tk.Frame(scrollable_frame, bg=self.colors["light_bg"])
            field_frame.pack(fill="x", pady=8)
            
            tk.Label(
                field_frame,
                text=label_text,
                font=("Segoe UI", 10, "bold"),
                bg=self.colors["light_bg"],
                fg=self.colors["dark_gray"],
                width=20,
                anchor="w"
            ).pack(side="left", padx=(0, 10))
            
            if field_name in ["diplomes", "experience", "competences"]:
                entry = scrolledtext.ScrolledText(field_frame, height=3, width=40, font=("Segoe UI", 10))
            else:
                entry = tk.Entry(
                    field_frame,
                    font=("Segoe UI", 10),
                    show="•" if is_password else "",
                    width=40
                )
            entry.pack(side="left", fill="x", expand=True, ipady=5)
            fields[field_name] = entry
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        checkbox_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        checkbox_frame.pack(pady=10)
        
        terms_var = tk.BooleanVar()
        terms_check = tk.Checkbutton(
            checkbox_frame,
            text="J'accepte les conditions générales",
            variable=terms_var,
            bg=self.colors["light_bg"],
            fg=self.colors["dark_gray"],
            font=("Segoe UI", 10)
        )
        terms_check.pack(anchor="w")
        
        button_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        button_frame.pack(pady=20)
        
        tk.Button(
            button_frame,
            text="S'inscrire",
            command=lambda: self.register_candidat(fields, terms_var),
            font=("Segoe UI", 11, "bold"),
            bg=self.colors["success"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
        
        tk.Button(
            button_frame,
            text="Annuler",
            command=self.show_home_page,
            font=("Segoe UI", 11),
            bg=self.colors["light_gray"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
    
    def register_candidat(self, fields, terms_var):
        data = {}
        for key, widget in fields.items():
            if isinstance(widget, scrolledtext.ScrolledText):
                data[key] = widget.get("1.0", "end-1c").strip()
            else:
                data[key] = widget.get().strip()
        
        if not all(data.values()):
            messagebox.showerror("Erreur", "Tous les champs sont obligatoires")
            return
        
        if data['password'] != data['confirm_password']:
            messagebox.showerror("Erreur", "Les mots de passe ne correspondent pas")
            return
        
        if not terms_var.get():
            messagebox.showerror("Erreur", "Vous devez accepter les conditions")
            return
        
        try:
            password_hash = hashlib.sha256(data['password'].encode()).hexdigest()
            self.cursor.execute(
                "INSERT INTO utilisateurs (username, password, type) VALUES (?, ?, ?)",
                (data['username'], password_hash, "candidat")
            )
            self.cursor.execute('''
                INSERT INTO candidats (cin, username, nom, adresse, telephone, email, diplomes, experience, competences)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                data['cin'], data['username'], data['nom'], data['adresse'],
                data['telephone'], data['email'], data['diplomes'],
                data['experience'], data['competences']
            ))
            
            self.conn.commit()
            messagebox.showinfo("Succès", "Inscription réussie !\nVous pouvez maintenant vous connecter.")
            self.show_login_page("candidat")
            
        except sqlite3.IntegrityError as e:
            messagebox.showerror("Erreur", "Erreur d'inscription :\nCIN ou nom d'utilisateur déjà existant")
    
    def show_admin_dashboard(self):
        self.clear_window()
        self.create_header("Tableau de Bord Administrateur")
        main_frame = tk.Frame(self.root, bg=self.colors["light_bg"])
        main_frame.pack(fill="both", expand=True, padx=50, pady=40)

        tk.Label(
            main_frame,
            text="Panel d'Administration",
            font=("Segoe UI", 24, "bold"),
            bg=self.colors["light_bg"],
            fg=self.colors["dark_gray"],
            pady=20
        ).pack()
        
        buttons_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        buttons_frame.pack(expand=True)
        
        admin_buttons = [
            ("Ajouter une offre", self.add_offre, self.colors["dark_blue"]),
            ("Modifier une offre", self.modify_offre, self.colors["medium_blue"]),
            ("Supprimer une offre", self.delete_offre, self.colors["error"]),
            ("Voir les candidats", self.view_candidatures, self.colors["light_blue"]),
            ("Toutes les offres", self.view_all_offres, self.colors["info"]),
            ("Statistiques", self.show_stats, self.colors["light_gray"]),
            ("Déconnexion", self.show_home_page, self.colors["dark_gray"])
        ]
        
        for i, (text, command, color) in enumerate(admin_buttons):
            row = i // 2
            col = i % 2
            
            btn = self.create_button(buttons_frame, text, command, color)
            btn.grid(row=row, column=col, padx=15, pady=10, sticky="nsew")
        
            buttons_frame.grid_columnconfigure(col, weight=1)
            buttons_frame.grid_rowconfigure(row, weight=1)
    
    def show_candidat_dashboard(self):
        self.clear_window()
        self.create_header("Espace Candidat")
        main_frame = tk.Frame(self.root, bg=self.colors["light_bg"])
        main_frame.pack(fill="both", expand=True, padx=50, pady=40)
        self.cursor.execute(
            "SELECT username FROM utilisateurs WHERE id=?",
            (self.user_id,)
        )
        username = self.cursor.fetchone()[0]
        
        self.cursor.execute(
            "SELECT nom FROM candidats WHERE username=?",
            (username,)
        )
        nom = self.cursor.fetchone()[0]
    
        tk.Label(
            main_frame,
            text=f"Bienvenue, {nom}",
            font=("Segoe UI", 24, "bold"),
            bg=self.colors["light_bg"],
            fg=self.colors["dark_gray"],
            pady=20
        ).pack()
        
        tk.Label(
            main_frame,
            text="Que souhaitez-vous faire aujourd'hui ?",
            font=("Segoe UI", 14),
            bg=self.colors["light_bg"],
            fg=self.colors["light_gray"],
            pady=10
        ).pack()
        
        buttons_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        buttons_frame.pack(expand=True, pady=30)
        candidat_buttons = [
            ("Rechercher une offre", self.search_offre, self.colors["dark_blue"]),
            ("Mes candidatures", self.view_my_candidatures, self.colors["light_blue"]),
            ("Modifier mon profil", self.update_profile, self.colors["medium_blue"]),
            ("Offres récentes", self.show_recent_offres, self.colors["info"]),
            ("Mon profil", self.show_my_profile, self.colors["light_gray"]),
            ("Déconnexion", self.show_home_page, self.colors["dark_gray"])
        ]
    
        for i, (text, command, color) in enumerate(candidat_buttons):
            row = i // 2
            col = i % 2
            
            btn = self.create_button(buttons_frame, text, command, color)
            btn.grid(row=row, column=col, padx=15, pady=10, sticky="nsew")
            buttons_frame.grid_columnconfigure(col, weight=1)
            buttons_frame.grid_rowconfigure(row, weight=1)
    
    def add_offre(self):
        self.clear_window()
        self.create_header("Ajouter une Nouvelle Offre")
        main_frame = tk.Frame(self.root, bg=self.colors["light_bg"])
        main_frame.pack(fill="both", expand=True, padx=50, pady=20)

        tk.Label(
            main_frame,
            text="Nouvelle Offre d'Emploi",
            font=("Segoe UI", 22, "bold"),
            bg=self.colors["light_bg"],
            fg=self.colors["dark_gray"],
            pady=10
        ).pack()
        
        canvas_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        canvas_frame.pack(fill="both", expand=True, pady=20)
        canvas = tk.Canvas(canvas_frame, bg=self.colors["light_bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(canvas_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.colors["light_bg"])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
    
        fields = {}
        field_definitions = [
            ("Code de l'offre", "code"),
            ("Nom de l'entreprise", "nom_entreprise"),
            ("Adresse", "adresse"),
            ("Téléphone", "telephone"),
            ("Email", "email"),
            ("Domaine", "domaine"),
            ("Localisation", "localisation"),
            ("Diplôme requis", "diplome"),
            ("Qualifications", "qualifications"),
            ("Expérience requise", "experience"),
            ("Description de la mission", "mission")
        ]
        
        for label_text, field_name in field_definitions:
            field_frame = tk.Frame(scrollable_frame, bg=self.colors["light_bg"])
            field_frame.pack(fill="x", pady=8)
            
            tk.Label(
                field_frame,
                text=label_text,
                font=("Segoe UI", 10, "bold"),
                bg=self.colors["light_bg"],
                fg=self.colors["dark_gray"],
                width=20,
                anchor="w"
            ).pack(side="left", padx=(0, 10))
            
            if field_name in ["qualifications", "mission"]:
                entry = scrolledtext.ScrolledText(field_frame, height=4, width=40, font=("Segoe UI", 10))
            else:
                entry = tk.Entry(field_frame, font=("Segoe UI", 10), width=40)
            
            entry.pack(side="left", fill="x", expand=True, ipady=5)
            fields[field_name] = entry
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        button_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        button_frame.pack(pady=20)
        
        tk.Button(
            button_frame,
            text="Enregistrer",
            command=lambda: self.save_offre(fields),
            font=("Segoe UI", 11, "bold"),
            bg=self.colors["success"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
        
        tk.Button(
            button_frame,
            text="Annuler",
            command=self.show_admin_dashboard,
            font=("Segoe UI", 11),
            bg=self.colors["light_gray"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
    
    def save_offre(self, fields):
        """Sauvegarder une nouvelle offre"""
        data = {}
        for key, widget in fields.items():
            if isinstance(widget, scrolledtext.ScrolledText):
                data[key] = widget.get("1.0", "end-1c").strip()
            else:
                data[key] = widget.get().strip()
        
        if not all(data.values()):
            messagebox.showerror("Erreur", "Tous les champs sont obligatoires")
            return
        
        try:
            self.cursor.execute('''
                INSERT INTO offres (code, nom_entreprise, adresse, telephone, email, domaine, 
                localisation, diplome, qualifications, experience, mission, date_creation)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                data['code'], data['nom_entreprise'], data['adresse'], data['telephone'],
                data['email'], data['domaine'], data['localisation'], data['diplome'],
                data['qualifications'], data['experience'], data['mission'],
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ))
            
            self.conn.commit()
            messagebox.showinfo("Succès", "Offre ajoutée avec succès !")
            self.show_admin_dashboard()
            
        except sqlite3.IntegrityError:
            messagebox.showerror("Erreur", "Ce code d'offre existe déjà")
    
    def modify_offre(self):
        self.clear_window()
        self.create_header("Modifier une Offre")
    
        main_frame = tk.Frame(self.root, bg=self.colors["light_bg"])
        main_frame.pack(fill="both", expand=True, padx=100, pady=50)
        
        tk.Label(
            main_frame,
            text="Rechercher une offre à modifier",
            font=("Segoe UI", 22, "bold"),
            bg=self.colors["light_bg"],
            fg=self.colors["dark_gray"],
            pady=20
        ).pack()
    
        search_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        search_frame.pack(pady=20)
        
        tk.Label(
            search_frame,
            text="Code de l'offre :",
            font=("Segoe UI", 12),
            bg=self.colors["light_bg"],
            fg=self.colors["dark_gray"]
        ).pack(side="left", padx=(0, 10))
        
        code_entry = tk.Entry(
            search_frame,
            font=("Segoe UI", 12),
            width=20
        )
        code_entry.pack(side="left", padx=(0, 20))
        code_entry.focus()
        
        button_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        button_frame.pack(pady=30)
        
        tk.Button(
            button_frame,
            text="Rechercher",
            command=lambda: self.load_offre_for_edit(code_entry),
            font=("Segoe UI", 11, "bold"),
            bg=self.colors["dark_blue"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
        
        tk.Button(
            button_frame,
            text="Voir toutes les offres",
            command=self.view_all_offres,
            font=("Segoe UI", 11),
            bg=self.colors["info"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
        
        tk.Button(
            button_frame,
            text="Annuler",
            command=self.show_admin_dashboard,
            font=("Segoe UI", 11),
            bg=self.colors["light_gray"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
    
    def load_offre_for_edit(self, code_entry):
        code = code_entry.get().strip()
        if not code:
            messagebox.showerror("Erreur", "Veuillez entrer un code d'offre")
            return
        
        self.cursor.execute("SELECT * FROM offres WHERE code=?", (code,))
        result = self.cursor.fetchone()
        
        if not result:
            messagebox.showerror("Erreur", "Offre introuvable")
            return
        
        self.show_edit_offre_form(result)
    
    def show_edit_offre_form(self, offre_data):
        self.clear_window()
        self.create_header(f"Modifier l'offre: {offre_data[0]}")
    
        main_frame = tk.Frame(self.root, bg=self.colors["light_bg"])
        main_frame.pack(fill="both", expand=True, padx=50, pady=20)

        tk.Label(
            main_frame,
            text=f"Modification de l'offre {offre_data[0]}",
            font=("Segoe UI", 22, "bold"),
            bg=self.colors["light_bg"],
            fg=self.colors["dark_gray"],
            pady=10
        ).pack()
        
        canvas_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        canvas_frame.pack(fill="both", expand=True, pady=20)
        canvas = tk.Canvas(canvas_frame, bg=self.colors["light_bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(canvas_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.colors["light_bg"])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
    
        fields = {}
        field_definitions = [
            ("Nom de l'entreprise", "nom_entreprise", 1),
            ("Adresse", "adresse", 2),
            ("Téléphone", "telephone", 3),
            ("Email", "email", 4),
            ("Domaine", "domaine", 5),
            ("Localisation", "localisation", 6),
            ("Diplôme requis", "diplome", 7),
            ("Qualifications", "qualifications", 8),
            ("Expérience requise", "experience", 9),
            ("Description de la mission", "mission", 10)
        ]
        
        for label_text, field_name, idx in field_definitions:
            field_frame = tk.Frame(scrollable_frame, bg=self.colors["light_bg"])
            field_frame.pack(fill="x", pady=8)
            
            tk.Label(
                field_frame,
                text=label_text,
                font=("Segoe UI", 10, "bold"),
                bg=self.colors["light_bg"],
                fg=self.colors["dark_gray"],
                width=20,
                anchor="w"
            ).pack(side="left", padx=(0, 10))
            
            if field_name in ["qualifications", "mission"]:
                entry = scrolledtext.ScrolledText(field_frame, height=4, width=40, font=("Segoe UI", 10))
                entry.insert("1.0", offre_data[idx])
            else:
                entry = tk.Entry(field_frame, font=("Segoe UI", 10), width=40)
                entry.insert(0, offre_data[idx])
            
            entry.pack(side="left", fill="x", expand=True, ipady=5)
            fields[field_name] = entry
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        button_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        button_frame.pack(pady=20)
        
        tk.Button(
            button_frame,
            text="Enregistrer les modifications",
            command=lambda: self.update_offre(fields, offre_data[0]),
            font=("Segoe UI", 11, "bold"),
            bg=self.colors["success"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=25
        ).pack(side="left", padx=10)
        
        tk.Button(
            button_frame,
            text="Annuler",
            command=self.modify_offre,
            font=("Segoe UI", 11),
            bg=self.colors["light_gray"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
    
    def update_offre(self, fields, code):
        data = {}
        for key, widget in fields.items():
            if isinstance(widget, scrolledtext.ScrolledText):
                data[key] = widget.get("1.0", "end-1c").strip()
            else:
                data[key] = widget.get().strip()

        if not all(data.values()):
            messagebox.showerror("Erreur", "Tous les champs sont obligatoires")
            return
        
        try:
            self.cursor.execute('''
                UPDATE offres SET nom_entreprise=?, adresse=?, telephone=?, email=?, 
                domaine=?, localisation=?, diplome=?, qualifications=?, experience=?, mission=?
                WHERE code=?
            ''', (
                data['nom_entreprise'], data['adresse'], data['telephone'], data['email'],
                data['domaine'], data['localisation'], data['diplome'], data['qualifications'],
                data['experience'], data['mission'], code
            ))
            
            self.conn.commit()
            messagebox.showinfo("Succès", "Offre modifiée avec succès !")
            self.show_admin_dashboard()
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la modification : {str(e)}")
    
    def delete_offre(self):
        self.clear_window()
        self.create_header("Supprimer une Offre")
        main_frame = tk.Frame(self.root, bg=self.colors["light_bg"])
        main_frame.pack(fill="both", expand=True, padx=100, pady=50)
        
        tk.Label(
            main_frame,
            text="Supprimer une offre d'emploi",
            font=("Segoe UI", 22, "bold"),
            bg=self.colors["light_bg"],
            fg=self.colors["dark_gray"],
            pady=20
        ).pack()

        search_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        search_frame.pack(pady=20)
        
        tk.Label(
            search_frame,
            text="Code de l'offre :",
            font=("Segoe UI", 12),
            bg=self.colors["light_bg"],
            fg=self.colors["dark_gray"]
        ).pack(side="left", padx=(0, 10))
        
        code_entry = tk.Entry(
            search_frame,
            font=("Segoe UI", 12),
            width=20
        )
        code_entry.pack(side="left", padx=(0, 20))
        code_entry.focus()
        
        button_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        button_frame.pack(pady=30)
        
        tk.Button(
            button_frame,
            text="Vérifier l'offre",
            command=lambda: self.verify_offre_for_deletion(code_entry),
            font=("Segoe UI", 11, "bold"),
            bg=self.colors["warning"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
        
        tk.Button(
            button_frame,
            text="Voir toutes les offres",
            command=self.view_all_offres,
            font=("Segoe UI", 11),
            bg=self.colors["info"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
        
        tk.Button(
            button_frame,
            text="Annuler",
            command=self.show_admin_dashboard,
            font=("Segoe UI", 11),
            bg=self.colors["light_gray"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
    
    def verify_offre_for_deletion(self, code_entry):
        code = code_entry.get().strip()
        if not code:
            messagebox.showerror("Erreur", "Veuillez entrer un code d'offre")
            return
        
        self.cursor.execute("SELECT * FROM offres WHERE code=?", (code,))
        result = self.cursor.fetchone()
        
        if not result:
            messagebox.showerror("Erreur", "Offre introuvable")
            return
        
        response = messagebox.askyesno(
            "Confirmation",
            f"Êtes-vous sûr de vouloir supprimer l'offre '{code}' ?\n\n"
            f"Entreprise: {result[1]}\n"
            f"Cette action est irréversible !"
        )
        
        if response:
            self.cursor.execute("DELETE FROM candidatures WHERE code_offre=?", (code,))
            self.cursor.execute("DELETE FROM offres WHERE code=?", (code,))
            self.conn.commit()
            messagebox.showinfo("Succès", "Offre supprimée avec succès !")
            self.show_admin_dashboard()
    
    def view_candidatures(self):
        self.clear_window()
        self.create_header("Gestion des Candidatures")
        main_frame = tk.Frame(self.root, bg=self.colors["light_bg"])
        main_frame.pack(fill="both", expand=True, padx=50, pady=40)
        
        tk.Label(
            main_frame,
            text="Gestion des Candidatures",
            font=("Segoe UI", 24, "bold"),
            bg=self.colors["light_bg"],
            fg=self.colors["dark_gray"],
            pady=20
        ).pack()
        
        buttons_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        buttons_frame.pack(expand=True)
        
        options = [
            ("Tous les candidats", self.show_all_candidats, self.colors["dark_blue"]),
            ("Candidats par offre", self.show_candidats_by_offre, self.colors["light_blue"]),
            ("Statistiques", self.show_stats, self.colors["info"]),
            ("Retour au tableau de bord", self.show_admin_dashboard, self.colors["light_gray"]),
        ]
        
        for text, command, color in options:
            btn = self.create_button(buttons_frame, text, command, color)
            btn.pack(pady=10, fill="x")
    
    def show_all_candidats(self):
        self.clear_window()
        self.create_header("Liste des Candidats")

        main_frame = tk.Frame(self.root, bg=self.colors["light_bg"])
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        tk.Label(
            main_frame,
            text="Liste complète des candidats",
            font=("Segoe UI", 22, "bold"),
            bg=self.colors["light_bg"],
            fg=self.colors["dark_gray"],
            pady=10
        ).pack()
    
        self.cursor.execute('''
            SELECT DISTINCT c.cin, c.nom, c.telephone, c.email, COUNT(ca.code_offre) as nb_candidatures
            FROM candidats c
            LEFT JOIN candidatures ca ON c.cin = ca.cin_candidat
            GROUP BY c.cin, c.nom, c.telephone, c.email
            ORDER BY c.nom
        ''')
        
        candidats = self.cursor.fetchall()
        
        if not candidats:
            tk.Label(
                main_frame,
                text="Aucun candidat trouvé",
                font=("Segoe UI", 14),
                bg=self.colors["light_bg"],
                fg=self.colors["light_gray"],
                pady=50
            ).pack()
        else:

            canvas_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
            canvas_frame.pack(fill="both", expand=True, pady=20)
            
            canvas = tk.Canvas(canvas_frame, bg=self.colors["light_bg"], highlightthickness=0)
            scrollbar = ttk.Scrollbar(canvas_frame, orient="vertical", command=canvas.yview)
            scrollable_frame = tk.Frame(canvas, bg=self.colors["light_bg"])
            
            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )
            
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            
            for i, candidat in enumerate(candidats):
                candidat_frame = tk.Frame(
                    scrollable_frame,
                    bg=self.colors["white"] if i % 2 == 0 else self.colors["light_bg"],
                    relief="solid",
                    bd=1,
                    padx=20,
                    pady=15
                )
                candidat_frame.pack(fill="x", pady=5, padx=5)

                info_frame = tk.Frame(candidat_frame, bg=candidat_frame.cget("bg"))
                info_frame.pack(fill="x")
                
                tk.Label(
                    info_frame,
                    text=candidat[1],
                    font=("Segoe UI", 12, "bold"),
                    bg=candidat_frame.cget("bg"),
                    fg=self.colors["dark_gray"]
                ).pack(anchor="w")
                
                tk.Label(
                    info_frame,
                    text=f"CIN: {candidat[0]} | Téléphone: {candidat[2]} | Email: {candidat[3]}",
                    font=("Segoe UI", 10),
                    bg=candidat_frame.cget("bg"),
                    fg=self.colors["light_gray"]
                ).pack(anchor="w", pady=(5, 0))
                
                tk.Label(
                    info_frame,
                    text=f"Nombre de candidatures: {candidat[4]}",
                    font=("Segoe UI", 10, "bold"),
                    bg=candidat_frame.cget("bg"),
                    fg=self.colors["dark_blue"]
                ).pack(anchor="w", pady=(5, 0))
            
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
        
        button_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        button_frame.pack(pady=20)
        
        tk.Button(
            button_frame,
            text="Retour",
            command=self.view_candidatures,
            font=("Segoe UI", 11),
            bg=self.colors["dark_blue"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
        
        tk.Button(
            button_frame,
            text="Accueil Admin",
            command=self.show_admin_dashboard,
            font=("Segoe UI", 11),
            bg=self.colors["light_gray"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
    
    def show_candidats_by_offre(self):
        self.clear_window()
        self.create_header("Candidats par Offre")

        main_frame = tk.Frame(self.root, bg=self.colors["light_bg"])
        main_frame.pack(fill="both", expand=True, padx=100, pady=50)
        
        tk.Label(
            main_frame,
            text="Rechercher une offre",
            font=("Segoe UI", 22, "bold"),
            bg=self.colors["light_bg"],
            fg=self.colors["dark_gray"],
            pady=20
        ).pack()
        
        search_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        search_frame.pack(pady=20)
        
        tk.Label(
            search_frame,
            text="Code de l'offre :",
            font=("Segoe UI", 12),
            bg=self.colors["light_bg"],
            fg=self.colors["dark_gray"]
        ).pack(side="left", padx=(0, 10))
        
        code_entry = tk.Entry(
            search_frame,
            font=("Segoe UI", 12),
            width=20
        )
        code_entry.pack(side="left", padx=(0, 20))
        code_entry.focus()
        
        button_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        button_frame.pack(pady=30)
        
        tk.Button(
            button_frame,
            text="Rechercher les candidats",
            command=lambda: self.display_candidats_for_offre(code_entry.get().strip()),
            font=("Segoe UI", 11, "bold"),
            bg=self.colors["dark_blue"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=25
        ).pack(side="left", padx=10)
        
        tk.Button(
            button_frame,
            text="Voir toutes les offres",
            command=self.view_all_offres,
            font=("Segoe UI", 11),
            bg=self.colors["info"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
        
        tk.Button(
            button_frame,
            text="Retour",
            command=self.view_candidatures,
            font=("Segoe UI", 11),
            bg=self.colors["light_gray"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
    
    def display_candidats_for_offre(self, code):
        if not code:
            messagebox.showerror("Erreur", "Veuillez entrer un code d'offre")
            return

        self.cursor.execute("SELECT nom_entreprise FROM offres WHERE code=?", (code,))
        offre_info = self.cursor.fetchone()
        
        if not offre_info:
            messagebox.showerror("Erreur", "Offre introuvable")
            return
        
        self.clear_window()
        
        self.create_header(f"Candidats - Offre {code}")
        
        main_frame = tk.Frame(self.root, bg=self.colors["light_bg"])
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        tk.Label(
            main_frame,
            text=f"Candidats pour l'offre {code}",
            font=("Segoe UI", 22, "bold"),
            bg=self.colors["light_bg"],
            fg=self.colors["dark_gray"],
            pady=10
        ).pack()
        
        tk.Label(
            main_frame,
            text=f"Entreprise: {offre_info[0]}",
            font=("Segoe UI", 14),
            bg=self.colors["light_bg"],
            fg=self.colors["light_gray"],
            pady=5
        ).pack()

        self.cursor.execute('''
            SELECT c.cin, c.nom, c.telephone, c.email, ca.date_candidature
            FROM candidats c
            JOIN candidatures ca ON c.cin = ca.cin_candidat
            WHERE ca.code_offre = ?
            ORDER BY ca.date_candidature DESC
        ''', (code,))
        
        candidats = self.cursor.fetchall()
        
        if not candidats:
            tk.Label(
                main_frame,
                text="Aucun candidat pour cette offre",
                font=("Segoe UI", 16),
                bg=self.colors["light_bg"],
                fg=self.colors["warning"],
                pady=50
            ).pack()
        else:
            canvas_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
            canvas_frame.pack(fill="both", expand=True, pady=20)
            
            canvas = tk.Canvas(canvas_frame, bg=self.colors["light_bg"], highlightthickness=0)
            scrollbar = ttk.Scrollbar(canvas_frame, orient="vertical", command=canvas.yview)
            scrollable_frame = tk.Frame(canvas, bg=self.colors["light_bg"])
            
            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )
            
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            
            for i, candidat in enumerate(candidats):
                candidat_frame = tk.Frame(
                    scrollable_frame,
                    bg=self.colors["white"] if i % 2 == 0 else self.colors["light_bg"],
                    relief="solid",
                    bd=1,
                    padx=20,
                    pady=15
                )
                candidat_frame.pack(fill="x", pady=5, padx=5)

                tk.Label(
                    candidat_frame,
                    text=candidat[1],
                    font=("Segoe UI", 12, "bold"),
                    bg=candidat_frame.cget("bg"),
                    fg=self.colors["dark_gray"]
                ).pack(anchor="w")
                
                tk.Label(
                    candidat_frame,
                    text=f"CIN: {candidat[0]} | Téléphone: {candidat[2]} | Email: {candidat[3]}",
                    font=("Segoe UI", 10),
                    bg=candidat_frame.cget("bg"),
                    fg=self.colors["light_gray"]
                ).pack(anchor="w", pady=(5, 0))
                
                tk.Label(
                    candidat_frame,
                    text=f"Date de candidature: {candidat[4]}",
                    font=("Segoe UI", 10),
                    bg=candidat_frame.cget("bg"),
                    fg=self.colors["info"]
                ).pack(anchor="w", pady=(5, 0))
            
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")

        button_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        button_frame.pack(pady=20)
        
        tk.Button(
            button_frame,
            text="Retour",
            command=self.show_candidats_by_offre,
            font=("Segoe UI", 11),
            bg=self.colors["dark_blue"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
        
        tk.Button(
            button_frame,
            text="Autre recherche",
            command=self.show_candidats_by_offre,
            font=("Segoe UI", 11),
            bg=self.colors["info"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
        
        tk.Button(
            button_frame,
            text="Accueil Admin",
            command=self.show_admin_dashboard,
            font=("Segoe UI", 11),
            bg=self.colors["light_gray"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
    
    def view_all_offres(self):
        self.clear_window()
        self.create_header("Toutes les Offres")

        main_frame = tk.Frame(self.root, bg=self.colors["light_bg"])
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        tk.Label(
            main_frame,
            text="Liste complète des offres",
            font=("Segoe UI", 22, "bold"),
            bg=self.colors["light_bg"],
            fg=self.colors["dark_gray"],
            pady=10
        ).pack()

        self.cursor.execute('''
            SELECT code, nom_entreprise, domaine, localisation, date_creation
            FROM offres
            ORDER BY date_creation DESC
        ''')
        
        offres = self.cursor.fetchall()
        
        if not offres:
            tk.Label(
                main_frame,
                text="Aucune offre disponible",
                font=("Segoe UI", 16),
                bg=self.colors["light_bg"],
                fg=self.colors["light_gray"],
                pady=50
            ).pack()
        else:
            canvas_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
            canvas_frame.pack(fill="both", expand=True, pady=20)
            
            canvas = tk.Canvas(canvas_frame, bg=self.colors["light_bg"], highlightthickness=0)
            scrollbar = ttk.Scrollbar(canvas_frame, orient="vertical", command=canvas.yview)
            scrollable_frame = tk.Frame(canvas, bg=self.colors["light_bg"])
            
            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )
            
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
    
            for i, offre in enumerate(offres):
                offre_frame = tk.Frame(
                    scrollable_frame,
                    bg=self.colors["white"] if i % 2 == 0 else self.colors["light_bg"],
                    relief="solid",
                    bd=1,
                    padx=20,
                    pady=15
                )
                offre_frame.pack(fill="x", pady=5, padx=5)
                
                info_frame = tk.Frame(offre_frame, bg=offre_frame.cget("bg"))
                info_frame.pack(fill="x")
                
                tk.Label(
                    info_frame,
                    text=offre[1],
                    font=("Segoe UI", 12, "bold"),
                    bg=offre_frame.cget("bg"),
                    fg=self.colors["dark_gray"]
                ).pack(anchor="w")
                
                tk.Label(
                    info_frame,
                    text=f"Code: {offre[0]} | Domaine: {offre[2]} | Localisation: {offre[3]}",
                    font=("Segoe UI", 10),
                    bg=offre_frame.cget("bg"),
                    fg=self.colors["light_gray"]
                ).pack(anchor="w", pady=(5, 0))
                
                tk.Label(
                    info_frame,
                    text=f"Date de création: {offre[4]}",
                    font=("Segoe UI", 10),
                    bg=offre_frame.cget("bg"),
                    fg=self.colors["info"]
                ).pack(anchor="w", pady=(5, 0))
            
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
        
        button_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        button_frame.pack(pady=20)
        
        tk.Button(
            button_frame,
            text="Retour",
            command=self.show_admin_dashboard,
            font=("Segoe UI", 11),
            bg=self.colors["dark_blue"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
        
        tk.Button(
            button_frame,
            text="Nouvelle offre",
            command=self.add_offre,
            font=("Segoe UI", 11),
            bg=self.colors["success"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
        
        tk.Button(
            button_frame,
            text="Accueil Admin",
            command=self.show_admin_dashboard,
            font=("Segoe UI", 11),
            bg=self.colors["light_gray"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
    
    def search_offre(self):
        self.clear_window()
        self.create_header("Recherche d'Offres")
    
        main_frame = tk.Frame(self.root, bg=self.colors["light_bg"])
        main_frame.pack(fill="both", expand=True, padx=50, pady=20)
        
        tk.Label(
            main_frame,
            text="Rechercher une offre d'emploi",
            font=("Segoe UI", 22, "bold"),
            bg=self.colors["light_bg"],
            fg=self.colors["dark_gray"],
            pady=20
        ).pack()
        
        search_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        search_frame.pack(pady=20)
        
        tk.Label(
            search_frame,
            text="Rechercher par :",
            font=("Segoe UI", 11, "bold"),
            bg=self.colors["light_bg"],
            fg=self.colors["dark_gray"]
        ).grid(row=0, column=0, padx=5, pady=10, sticky="w")
        
        search_type = tk.StringVar(value="domaine")
        
        types_frame = tk.Frame(search_frame, bg=self.colors["light_bg"])
        types_frame.grid(row=0, column=1, columnspan=3, padx=5, pady=10)
        
        tk.Radiobutton(
            types_frame,
            text="Domaine",
            variable=search_type,
            value="domaine",
            bg=self.colors["light_bg"],
            font=("Segoe UI", 10)
        ).pack(side="left", padx=10)
        
        tk.Radiobutton(
            types_frame,
            text="Localisation",
            variable=search_type,
            value="localisation",
            bg=self.colors["light_bg"],
            font=("Segoe UI", 10)
        ).pack(side="left", padx=10)
        
        tk.Radiobutton(
            types_frame,
            text="Entreprise",
            variable=search_type,
            value="nom_entreprise",
            bg=self.colors["light_bg"],
            font=("Segoe UI", 10)
        ).pack(side="left", padx=10)
        
        tk.Label(
            search_frame,
            text="Mot-clé :",
            font=("Segoe UI", 11, "bold"),
            bg=self.colors["light_bg"],
            fg=self.colors["dark_gray"]
        ).grid(row=1, column=0, padx=5, pady=10, sticky="w")
        
        search_entry = tk.Entry(
            search_frame,
            font=("Segoe UI", 12),
            width=40
        )
        search_entry.grid(row=1, column=1, columnspan=3, padx=5, pady=10, sticky="ew")
        search_entry.focus()
    
        button_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        button_frame.pack(pady=20)
        
        tk.Button(
            button_frame,
            text="Lancer la recherche",
            command=lambda: self.perform_offre_search(search_type.get(), search_entry.get().strip()),
            font=("Segoe UI", 11, "bold"),
            bg=self.colors["dark_blue"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=25
        ).pack(side="left", padx=10)
        
        tk.Button(
            button_frame,
            text="Voir toutes les offres",
            command=lambda: self.perform_offre_search("all", ""),
            font=("Segoe UI", 11),
            bg=self.colors["info"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
        
        tk.Button(
            button_frame,
            text="Annuler",
            command=self.show_candidat_dashboard,
            font=("Segoe UI", 11),
            bg=self.colors["light_gray"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
    
    def perform_offre_search(self, search_type, keyword):
        if search_type == "all" or not keyword:
            query = "SELECT * FROM offres ORDER BY date_creation DESC"
            self.cursor.execute(query)
        else:
            query = f"SELECT * FROM offres WHERE {search_type} LIKE ? ORDER BY date_creation DESC"
            self.cursor.execute(query, (f"%{keyword}%",))
        
        results = self.cursor.fetchall()
        self.display_search_results(results, keyword)
    
    def display_search_results(self, results, keyword):
        self.clear_window()
        self.create_header("Résultats de Recherche")
        
        main_frame = tk.Frame(self.root, bg=self.colors["light_bg"])
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        if keyword:
            title_text = f"Résultats pour '{keyword}'"
        else:
            title_text = "Toutes les offres disponibles"
        
        tk.Label(
            main_frame,
            text=title_text,
            font=("Segoe UI", 22, "bold"),
            bg=self.colors["light_bg"],
            fg=self.colors["dark_gray"],
            pady=10
        ).pack()
        
        tk.Label(
            main_frame,
            text=f"Nombre d'offres trouvées : {len(results)}",
            font=("Segoe UI", 14),
            bg=self.colors["light_bg"],
            fg=self.colors["light_gray"],
            pady=5
        ).pack()
        
        if not results:
            tk.Label(
                main_frame,
                text="Aucune offre ne correspond à votre recherche",
                font=("Segoe UI", 16),
                bg=self.colors["light_bg"],
                fg=self.colors["warning"],
                pady=50
            ).pack()
        else:
            canvas_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
            canvas_frame.pack(fill="both", expand=True, pady=20)
            
            canvas = tk.Canvas(canvas_frame, bg=self.colors["light_bg"], highlightthickness=0)
            scrollbar = ttk.Scrollbar(canvas_frame, orient="vertical", command=canvas.yview)
            scrollable_frame = tk.Frame(canvas, bg=self.colors["light_bg"])
            
            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )
            
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)

            for i, offre in enumerate(results):
                offre_frame = tk.Frame(
                    scrollable_frame,
                    bg=self.colors["white"] if i % 2 == 0 else self.colors["light_bg"],
                    relief="solid",
                    bd=1,
                    padx=20,
                    pady=15
                )
                offre_frame.pack(fill="x", pady=5, padx=5)
            
                tk.Label(
                    offre_frame,
                    text=offre[1],
                    font=("Segoe UI", 14, "bold"),
                    bg=offre_frame.cget("bg"),
                    fg=self.colors["dark_gray"]
                ).pack(anchor="w")
                
                tk.Label(
                    offre_frame,
                    text=f"Code: {offre[0]} | Domaine: {offre[5]} | Localisation: {offre[6]}",
                    font=("Segoe UI", 11),
                    bg=offre_frame.cget("bg"),
                    fg=self.colors["light_gray"]
                ).pack(anchor="w", pady=(5, 0))
                
                tk.Label(
                    offre_frame,
                    text=f"Diplôme: {offre[7]} | Expérience: {offre[9]}",
                    font=("Segoe UI", 10),
                    bg=offre_frame.cget("bg"),
                    fg=self.colors["info"]
                ).pack(anchor="w", pady=(5, 0))
                
                tk.Button(
                    offre_frame,
                    text="Postuler à cette offre",
                    command=lambda o=offre: self.apply_to_offre(o),
                    font=("Segoe UI", 10, "bold"),
                    bg=self.colors["success"],
                    fg=self.colors["white"],
                    cursor="hand2",
                    relief="flat",
                    padx=20,
                    pady=5
                ).pack(anchor="w", pady=(10, 0))
            
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
        
        button_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        button_frame.pack(pady=20)
        
        tk.Button(
            button_frame,
            text="Nouvelle recherche",
            command=self.search_offre,
            font=("Segoe UI", 11),
            bg=self.colors["dark_blue"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
        
        tk.Button(
            button_frame,
            text="Mes candidatures",
            command=self.view_my_candidatures,
            font=("Segoe UI", 11),
            bg=self.colors["info"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
        
        tk.Button(
            button_frame,
            text="Espace candidat",
            command=self.show_candidat_dashboard,
            font=("Segoe UI", 11),
            bg=self.colors["light_gray"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
    
    def apply_to_offre(self, offre):
        self.cursor.execute(
            "SELECT username FROM utilisateurs WHERE id=?",
            (self.user_id,)
        )
        username = self.cursor.fetchone()[0]
        
        self.cursor.execute(
            "SELECT cin FROM candidats WHERE username=?",
            (username,)
        )
        cin = self.cursor.fetchone()[0]
        self.cursor.execute(
            "SELECT * FROM candidatures WHERE code_offre=? AND cin_candidat=?",
            (offre[0], cin)
        )
        
        if self.cursor.fetchone():
            messagebox.showinfo("Information", "Vous avez déjà postulé à cette offre")
            return
        
        response = messagebox.askyesno(
            "Confirmation",
            f"Voulez-vous postuler à l'offre suivante ?\n\n"
            f"Entreprise: {offre[1]}\n"
            f"Code: {offre[0]}\n"
            f"Domaine: {offre[5]}\n\n"
            f"Votre candidature sera envoyée immédiatement."
        )
        
        if response:
            self.cursor.execute(
                "INSERT INTO candidatures (code_offre, cin_candidat, date_candidature) VALUES (?, ?, ?)",
                (offre[0], cin, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            )
            self.conn.commit()
            messagebox.showinfo("Succès", "Candidature envoyée avec succès !")
    
    def view_my_candidatures(self):
        self.clear_window()
        self.create_header("Mes Candidatures")

        main_frame = tk.Frame(self.root, bg=self.colors["light_bg"])
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        self.cursor.execute(
            "SELECT username FROM utilisateurs WHERE id=?",
            (self.user_id,)
        )
        username = self.cursor.fetchone()[0]
        
        self.cursor.execute(
            "SELECT cin, nom FROM candidats WHERE username=?",
            (username,)
        )
        cin, nom = self.cursor.fetchone()
        
        tk.Label(
            main_frame,
            text="Mes candidatures",
            font=("Segoe UI", 22, "bold"),
            bg=self.colors["light_bg"],
            fg=self.colors["dark_gray"],
            pady=10
        ).pack()
        
        tk.Label(
            main_frame,
            text=f"Candidat: {nom}",
            font=("Segoe UI", 14),
            bg=self.colors["light_bg"],
            fg=self.colors["light_gray"],
            pady=5
        ).pack()
        
        self.cursor.execute('''
            SELECT o.code, o.nom_entreprise, o.domaine, o.localisation, ca.date_candidature
            FROM candidatures ca
            JOIN offres o ON ca.code_offre = o.code
            WHERE ca.cin_candidat = ?
            ORDER BY ca.date_candidature DESC
        ''', (cin,))
        
        candidatures = self.cursor.fetchall()
        
        if not candidatures:
            tk.Label(
                main_frame,
                text="Vous n'avez postulé à aucune offre pour le moment",
                font=("Segoe UI", 16),
                bg=self.colors["light_bg"],
                fg=self.colors["warning"],
                pady=50
            ).pack()
        else:
            canvas_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
            canvas_frame.pack(fill="both", expand=True, pady=20)
            
            canvas = tk.Canvas(canvas_frame, bg=self.colors["light_bg"], highlightthickness=0)
            scrollbar = ttk.Scrollbar(canvas_frame, orient="vertical", command=canvas.yview)
            scrollable_frame = tk.Frame(canvas, bg=self.colors["light_bg"])
            
            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )
            
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
             
            for i, candidature in enumerate(candidatures):
                cand_frame = tk.Frame(
                    scrollable_frame,
                    bg=self.colors["white"] if i % 2 == 0 else self.colors["light_bg"],
                    relief="solid",
                    bd=1,
                    padx=20,
                    pady=15
                )
                cand_frame.pack(fill="x", pady=5, padx=5)
        
                tk.Label(
                    cand_frame,
                    text=candidature[1],
                    font=("Segoe UI", 12, "bold"),
                    bg=cand_frame.cget("bg"),
                    fg=self.colors["dark_gray"]
                ).pack(anchor="w")
                
                tk.Label(
                    cand_frame,
                    text=f"Code: {candidature[0]} | Domaine: {candidature[2]} | Localisation: {candidature[3]}",
                    font=("Segoe UI", 10),
                    bg=cand_frame.cget("bg"),
                    fg=self.colors["light_gray"]
                ).pack(anchor="w", pady=(5, 0))
                
                tk.Label(
                    cand_frame,
                    text=f"Date de candidature: {candidature[4]}",
                    font=("Segoe UI", 10),
                    bg=cand_frame.cget("bg"),
                    fg=self.colors["info"]
                ).pack(anchor="w", pady=(5, 0))
            
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
        
        button_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        button_frame.pack(pady=20)
        
        tk.Button(
            button_frame,
            text="Rechercher des offres",
            command=self.search_offre,
            font=("Segoe UI", 11),
            bg=self.colors["dark_blue"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=25
        ).pack(side="left", padx=10)
        
        tk.Button(
            button_frame,
            text="Modifier mon profil",
            command=self.update_profile,
            font=("Segoe UI", 11),
            bg=self.colors["warning"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
        
        tk.Button(
            button_frame,
            text="Espace candidat",
            command=self.show_candidat_dashboard,
            font=("Segoe UI", 11),
            bg=self.colors["light_gray"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
    
    def update_profile(self):
        self.clear_window()
        self.create_header("Mise à Jour du Profil")
        
        self.cursor.execute(
            "SELECT username FROM utilisateurs WHERE id=?",
            (self.user_id,)
        )
        username = self.cursor.fetchone()[0]
        
        self.cursor.execute(
            "SELECT * FROM candidats WHERE username=?",
            (username,)
        )
        candidat_data = self.cursor.fetchone()
        
        main_frame = tk.Frame(self.root, bg=self.colors["light_bg"])
        main_frame.pack(fill="both", expand=True, padx=50, pady=20)
        
        tk.Label(
            main_frame,
            text="Mettre à jour mon profil",
            font=("Segoe UI", 22, "bold"),
            bg=self.colors["light_bg"],
            fg=self.colors["dark_gray"],
            pady=10
        ).pack()
        
        tk.Label(
            main_frame,
            text="Modifiez les informations que vous souhaitez changer",
            font=("Segoe UI", 12),
            bg=self.colors["light_bg"],
            fg=self.colors["light_gray"],
            pady=5
        ).pack()
        
        canvas_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        canvas_frame.pack(fill="both", expand=True, pady=20)
        
        canvas = tk.Canvas(canvas_frame, bg=self.colors["light_bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(canvas_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.colors["light_bg"])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        fields = {}
        field_definitions = [
            ("Nom complet", "nom", 2),
            ("Adresse", "adresse", 3),
            ("Téléphone", "telephone", 4),
            ("Email", "email", 5),
            ("Diplômes", "diplomes", 6),
            ("Expérience", "experience", 7),
            ("Compétences", "competences", 8)
        ]
        
        for label_text, field_name, idx in field_definitions:
            field_frame = tk.Frame(scrollable_frame, bg=self.colors["light_bg"])
            field_frame.pack(fill="x", pady=8)
            
            tk.Label(
                field_frame,
                text=label_text,
                font=("Segoe UI", 10, "bold"),
                bg=self.colors["light_bg"],
                fg=self.colors["dark_gray"],
                width=20,
                anchor="w"
            ).pack(side="left", padx=(0, 10))
            
            if field_name in ["diplomes", "experience", "competences"]:
                entry = scrolledtext.ScrolledText(field_frame, height=3, width=40, font=("Segoe UI", 10))
                entry.insert("1.0", candidat_data[idx] if candidat_data[idx] else "")
            else:
                entry = tk.Entry(field_frame, font=("Segoe UI", 10), width=40)
                entry.insert(0, candidat_data[idx] if candidat_data[idx] else "")
            
            entry.pack(side="left", fill="x", expand=True, ipady=5)
            fields[field_name] = entry
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        button_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        button_frame.pack(pady=20)
        
        tk.Button(
            button_frame,
            text="Enregistrer les modifications",
            command=lambda: self.save_profile_update(fields, candidat_data[0]),
            font=("Segoe UI", 11, "bold"),
            bg=self.colors["success"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=25
        ).pack(side="left", padx=10)
        
        tk.Button(
            button_frame,
            text="Annuler",
            command=self.show_candidat_dashboard,
            font=("Segoe UI", 11),
            bg=self.colors["light_gray"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
    
    def save_profile_update(self, fields, cin):
        data = {}
        for key, widget in fields.items():
            if isinstance(widget, scrolledtext.ScrolledText):
                data[key] = widget.get("1.0", "end-1c").strip()
            else:
                data[key] = widget.get().strip()
        
        required_fields = ['nom', 'telephone', 'email']
        for field in required_fields:
            if not data.get(field):
                messagebox.showerror("Erreur", f"Le champ '{field}' est obligatoire")
                return
        
        try:
            self.cursor.execute('''
                UPDATE candidats SET nom=?, adresse=?, telephone=?, email=?, 
                diplomes=?, experience=?, competences=?
                WHERE cin=?
            ''', (
                data['nom'], data['adresse'], data['telephone'], data['email'],
                data['diplomes'], data['experience'], data['competences'], cin
            ))
            
            self.conn.commit()
            messagebox.showinfo("Succès", "Profil mis à jour avec succès !")
            self.show_candidat_dashboard()
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la mise à jour : {str(e)}")
    
    def show_my_profile(self):

        self.clear_window()
        self.create_header("Mon Profil")
        
        self.cursor.execute(
            "SELECT username FROM utilisateurs WHERE id=?",
            (self.user_id,)
        )
        username = self.cursor.fetchone()[0]
        
        self.cursor.execute(
            "SELECT * FROM candidats WHERE username=?",
            (username,)
        )
        candidat_data = self.cursor.fetchone()

        main_frame = tk.Frame(self.root, bg=self.colors["light_bg"])
        main_frame.pack(fill="both", expand=True, padx=50, pady=30)

        tk.Label(
            main_frame,
            text="Mon profil",
            font=("Segoe UI", 24, "bold"),
            bg=self.colors["light_bg"],
            fg=self.colors["dark_gray"],
            pady=10
        ).pack()

        info_frame = tk.Frame(main_frame, bg=self.colors["white"], relief="solid", bd=1)
        info_frame.pack(fill="both", expand=True, pady=20, padx=20)

        sections = [
            ("Informations d'identité", [
                ("CIN", candidat_data[0]),
                ("Nom complet", candidat_data[2])
            ]),
            ("Coordonnées", [
                ("Adresse", candidat_data[3]),
                ("Téléphone", candidat_data[4]),
                ("Email", candidat_data[5])
            ]),
            ("Formation", [
                ("Diplômes", candidat_data[6])
            ]),
            ("Expérience professionnelle", [
                ("Expérience", candidat_data[7])
            ]),
            ("Compétences", [
                ("Compétences", candidat_data[8])
            ])
        ]
        
        for section_title, fields in sections:
            section_label = tk.Label(
                info_frame,
                text=section_title,
                font=("Segoe UI", 12, "bold"),
                bg=self.colors["white"],
                fg=self.colors["dark_blue"],
                anchor="w"
            )
            section_label.pack(fill="x", padx=20, pady=(20, 10))
            
            for field_name, field_value in fields:
                field_frame = tk.Frame(info_frame, bg=self.colors["white"])
                field_frame.pack(fill="x", padx=40, pady=5)
                
                tk.Label(
                    field_frame,
                    text=f"{field_name} :",
                    font=("Segoe UI", 10, "bold"),
                    bg=self.colors["white"],
                    fg=self.colors["dark_gray"],
                    width=20,
                    anchor="w"
                ).pack(side="left")
                
                tk.Label(
                    field_frame,
                    text=field_value if field_value else "Non renseigné",
                    font=("Segoe UI", 10),
                    bg=self.colors["white"],
                    fg=self.colors["light_gray"],
                    anchor="w",
                    wraplength=400,
                    justify="left"
                ).pack(side="left", fill="x", expand=True)
        
        button_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        button_frame.pack(pady=20)
        
        tk.Button(
            button_frame,
            text="Modifier mon profil",
            command=self.update_profile,
            font=("Segoe UI", 11, "bold"),
            bg=self.colors["warning"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
        
        tk.Button(
            button_frame,
            text="Retour",
            command=self.show_candidat_dashboard,
            font=("Segoe UI", 11),
            bg=self.colors["dark_blue"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
    
    def show_recent_offres(self):

        self.clear_window()
        self.create_header("Offres Récentes")
        
        main_frame = tk.Frame(self.root, bg=self.colors["light_bg"])
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        tk.Label(
            main_frame,
            text="Offres récentes",
            font=("Segoe UI", 22, "bold"),
            bg=self.colors["light_bg"],
            fg=self.colors["dark_gray"],
            pady=10
        ).pack()
        
        tk.Label(
            main_frame,
            text="Les dernières offres publiées",
            font=("Segoe UI", 14),
            bg=self.colors["light_bg"],
            fg=self.colors["light_gray"],
            pady=5
        ).pack()
        
        self.cursor.execute('''
            SELECT code, nom_entreprise, domaine, localisation, date_creation
            FROM offres
            WHERE date(date_creation) >= date('now', '-7 days')
            ORDER BY date_creation DESC
            LIMIT 20
        ''')
        
        offres = self.cursor.fetchall()
        
        if not offres:
            tk.Label(
                main_frame,
                text="Aucune offre récente",
                font=("Segoe UI", 16),
                bg=self.colors["light_bg"],
                fg=self.colors["warning"],
                pady=50
            ).pack()
        else:
            canvas_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
            canvas_frame.pack(fill="both", expand=True, pady=20)
            
            canvas = tk.Canvas(canvas_frame, bg=self.colors["light_bg"], highlightthickness=0)
            scrollbar = ttk.Scrollbar(canvas_frame, orient="vertical", command=canvas.yview)
            scrollable_frame = tk.Frame(canvas, bg=self.colors["light_bg"])
            
            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )
            
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            
            for i, offre in enumerate(offres):
                offre_frame = tk.Frame(
                    scrollable_frame,
                    bg=self.colors["white"] if i % 2 == 0 else self.colors["light_bg"],
                    relief="solid",
                    bd=1,
                    padx=20,
                    pady=15
                )
                offre_frame.pack(fill="x", pady=5, padx=5)
                
                tk.Label(
                    offre_frame,
                    text=offre[1],
                    font=("Segoe UI", 12, "bold"),
                    bg=offre_frame.cget("bg"),
                    fg=self.colors["dark_gray"]
                ).pack(anchor="w")
                
                tk.Label(
                    offre_frame,
                    text=f"Code: {offre[0]} | Domaine: {offre[2]} | Localisation: {offre[3]}",
                    font=("Segoe UI", 10),
                    bg=offre_frame.cget("bg"),
                    fg=self.colors["light_gray"]
                ).pack(anchor="w", pady=(5, 0))
                
                tk.Label(
                    offre_frame,
                    text=f"Publiée le: {offre[4]}",
                    font=("Segoe UI", 10),
                    bg=offre_frame.cget("bg"),
                    fg=self.colors["info"]
                ).pack(anchor="w", pady=(5, 0))
                
                tk.Button(
                    offre_frame,
                    text="Voir détails et postuler",
                    command=lambda o=offre: self.view_offre_details(o),
                    font=("Segoe UI", 10, "bold"),
                    bg=self.colors["success"],
                    fg=self.colors["white"],
                    cursor="hand2",
                    relief="flat",
                    padx=20,
                    pady=5
                ).pack(anchor="w", pady=(10, 0))
            
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            
        button_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        button_frame.pack(pady=20)
        
        tk.Button(
            button_frame,
            text="Recherche avancée",
            command=self.search_offre,
            font=("Segoe UI", 11),
            bg=self.colors["dark_blue"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
        
        tk.Button(
            button_frame,
            text="Retour",
            command=self.show_candidat_dashboard,
            font=("Segoe UI", 11),
            bg=self.colors["light_gray"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
    
    def view_offre_details(self, offre_info):
        self.cursor.execute("SELECT * FROM offres WHERE code=?", (offre_info[0],))
        offre = self.cursor.fetchone()
        self.clear_window()

        self.create_header(f"Détails de l'offre {offre[0]}")

        main_frame = tk.Frame(self.root, bg=self.colors["light_bg"])
        main_frame.pack(fill="both", expand=True, padx=50, pady=30)
        
        tk.Label(
            main_frame,
            text=offre[1],
            font=("Segoe UI", 24, "bold"),
            bg=self.colors["light_bg"],
            fg=self.colors["dark_gray"],
            pady=10
        ).pack()

        details_frame = tk.Frame(main_frame, bg=self.colors["white"], relief="solid", bd=1)
        details_frame.pack(fill="both", expand=True, pady=20, padx=20)
         
        sections = [
            ("Informations générales", [
                ("Code", offre[0]),
                ("Domaine", offre[5]),
                ("Localisation", offre[6]),
                ("Date de publication", offre[11])
            ]),
            ("Informations entreprise", [
                ("Nom", offre[1]),
                ("Adresse", offre[2]),
                ("Téléphone", offre[3]),
                ("Email", offre[4])
            ]),
            ("Profil recherché", [
                ("Diplôme requis", offre[7]),
                ("Qualifications", offre[8]),
                ("Expérience requise", offre[9])
            ]),
            ("Description de la mission", [
                ("Mission", offre[10])
            ])
        ]
        
        for section_title, fields in sections:
            section_label = tk.Label(
                details_frame,
                text=section_title,
                font=("Segoe UI", 12, "bold"),
                bg=self.colors["white"],
                fg=self.colors["dark_blue"],
                anchor="w"
            )
            section_label.pack(fill="x", padx=20, pady=(20, 10))
            
            for field_name, field_value in fields:
                field_frame = tk.Frame(details_frame, bg=self.colors["white"])
                field_frame.pack(fill="x", padx=40, pady=5)
                
                tk.Label(
                    field_frame,
                    text=f"{field_name} :",
                    font=("Segoe UI", 10, "bold"),
                    bg=self.colors["white"],
                    fg=self.colors["dark_gray"],
                    width=20,
                    anchor="w"
                ).pack(side="left")
                
                if field_name == "Mission" or field_name == "Qualifications":
                    text_widget = scrolledtext.ScrolledText(
                        field_frame,
                        height=4,
                        font=("Segoe UI", 10),
                        bg=self.colors["light_bg"],
                        relief="flat"
                    )
                    text_widget.insert("1.0", field_value)
                    text_widget.configure(state="disabled")
                    text_widget.pack(side="left", fill="x", expand=True, ipady=5)
                else:
                    tk.Label(
                        field_frame,
                        text=field_value,
                        font=("Segoe UI", 10),
                        bg=self.colors["white"],
                        fg=self.colors["light_gray"],
                        anchor="w",
                        wraplength=400,
                        justify="left"
                    ).pack(side="left", fill="x", expand=True)
        
        button_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        button_frame.pack(pady=20)
        
        tk.Button(
            button_frame,
            text="Postuler à cette offre",
            command=lambda: self.apply_to_offre(offre),
            font=("Segoe UI", 11, "bold"),
            bg=self.colors["success"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=25
        ).pack(side="left", padx=10)
        
        tk.Button(
            button_frame,
            text="Retour aux offres récentes",
            command=self.show_recent_offres,
            font=("Segoe UI", 11),
            bg=self.colors["dark_blue"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=25
        ).pack(side="left", padx=10)
        
        tk.Button(
            button_frame,
            text="Espace candidat",
            command=self.show_candidat_dashboard,
            font=("Segoe UI", 11),
            bg=self.colors["light_gray"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
    
    def show_stats(self):
        self.clear_window()
        self.create_header("Statistiques")

        main_frame = tk.Frame(self.root, bg=self.colors["light_bg"])
        main_frame.pack(fill="both", expand=True, padx=50, pady=30)

        tk.Label(
            main_frame,
            text="Statistiques du système",
            font=("Segoe UI", 24, "bold"),
            bg=self.colors["light_bg"],
            fg=self.colors["dark_gray"],
            pady=10
        ).pack()

        self.cursor.execute("SELECT COUNT(*) FROM offres")
        nb_offres = self.cursor.fetchone()[0]
        
        self.cursor.execute("SELECT COUNT(*) FROM candidats")
        nb_candidats = self.cursor.fetchone()[0]
        
        self.cursor.execute("SELECT COUNT(*) FROM candidatures")
        nb_candidatures = self.cursor.fetchone()[0]
        
        self.cursor.execute('''
            SELECT COUNT(DISTINCT cin_candidat) FROM candidatures
        ''')
        nb_candidats_actifs = self.cursor.fetchone()[0]
        
        stats_frame = tk.Frame(main_frame, bg=self.colors["white"], relief="solid", bd=1)
        stats_frame.pack(fill="both", expand=True, pady=20, padx=20)
        
        stats = [
            ("Nombre d'offres", nb_offres, self.colors["dark_blue"]),
            ("Nombre de candidats", nb_candidats, self.colors["info"]),
            ("Nombre de candidatures", nb_candidatures, self.colors["success"]),
            ("Candidats actifs", nb_candidats_actifs, self.colors["warning"])
        ]
        
        for stat_name, stat_value, color in stats:
            stat_frame = tk.Frame(stats_frame, bg=self.colors["white"])
            stat_frame.pack(fill="x", padx=40, pady=20)
            
            tk.Label(
                stat_frame,
                text=stat_name,
                font=("Segoe UI", 12, "bold"),
                bg=self.colors["white"],
                fg=self.colors["dark_gray"],
                anchor="w"
            ).pack(side="left", fill="x", expand=True)
            
            tk.Label(
                stat_frame,
                text=str(stat_value),
                font=("Segoe UI", 20, "bold"),
                bg=self.colors["white"],
                fg=color,
                anchor="e"
            ).pack(side="right")

        button_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        button_frame.pack(pady=20)
        
        tk.Button(
            button_frame,
            text="Retour",
            command=self.show_admin_dashboard if self.user_type == "admin" else self.show_candidat_dashboard,
            font=("Segoe UI", 11),
            bg=self.colors["dark_blue"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
        
        tk.Button(
            button_frame,
            text="Actualiser",
            command=self.show_stats,
            font=("Segoe UI", 11),
            bg=self.colors["success"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack(side="left", padx=10)
    
    def show_about(self):
        """Afficher la page À propos"""
        self.clear_window()

        self.create_header("À propos")

        main_frame = tk.Frame(self.root, bg=self.colors["light_bg"])
        main_frame.pack(fill="both", expand=True, padx=50, pady=50)

        tk.Label(
            main_frame,
            text="À propos de Job Finder",
            font=("Segoe UI", 28, "bold"),
            bg=self.colors["light_bg"],
            fg=self.colors["dark_gray"],
            pady=10
        ).pack()

        about_text = """
Job Finder est une plateforme de recrutement professionnelle 
développée pour simplifier le processus de recherche d'emploi 
et de gestion des candidatures.

Dernière mise à jour :
Décembre 2024

Développé par :
Med Fares Nemissi
Ghassen Debbich

"""
        
        about_label = tk.Label(
            main_frame,
            text=about_text,
            font=("Segoe UI", 12),
            bg=self.colors["light_bg"],
            fg=self.colors["dark_gray"],
            justify="left",
            wraplength=600
        )
        about_label.pack(pady=30)
        
        button_frame = tk.Frame(main_frame, bg=self.colors["light_bg"])
        button_frame.pack(pady=20)
        
        tk.Button(
            button_frame,
            text="Retour à l'accueil",
            command=self.show_home_page,
            font=("Segoe UI", 11, "bold"),
            bg=self.colors["dark_blue"],
            fg=self.colors["white"],
            cursor="hand2",
            relief="flat",
            padx=30,
            pady=10,
            width=20
        ).pack()

root = tk.Tk()
app = JobFinderSystem(root)
root.mainloop()
    
