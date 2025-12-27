"""
NGnior Conception - Interface catalogue optimisée
Version 2.0 avec cache d'images et performances améliorées
"""
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import os
import subprocess
import moteur_catalogue
import gestionnaire_images

class CatalogueApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("NGnior Conception - Architecture Digital Gallery")
        self.geometry("1400x900")
        self.state('zoomed')  # Plein écran par défaut
        self.config(bg="#ffffff")

        # Couleurs et Styles
        self.color_bg = "#f5f7fa"
        self.color_sidebar = "#ffffff"
        self.color_accent = "#2c3e50"
        self.color_primary = "#3498db"
        self.color_active = "#f0f7ff"

        # Données
        self.tous_les_projets = []
        self.categories = []
        self.projets_a_afficher = []
        self.categorie_active = "Tous"
        self.projet_selectionne = None
        self.idx_img_carousel = 0
        
        # Référence au gestionnaire d'images
        self.gestionnaire_img = gestionnaire_images.get_gestionnaire()
        
        # Références aux boutons de catégories
        self.boutons_categories = {}

        self.setup_ui()
        self.charger_donnees_initiales()

    def setup_ui(self):
        """Initialise la structure de base (Sidebar + Conteneur de pages)"""
        # Sidebar
        self.sidebar = tk.Frame(self, bg=self.color_sidebar, width=280, relief="flat", bd=0)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Logo / Titre
        tk.Label(self.sidebar, text="NGnior", font=("Arial", 24, "bold"), 
                bg="white", fg=self.color_accent).pack(pady=(30, 0))
        tk.Label(self.sidebar, text="CONCEPTION", font=("Arial", 10, "bold"), 
                bg="white", fg=self.color_primary).pack(pady=(0, 20))

        # Zone Filtres
        tk.Label(self.sidebar, text="CATÉGORIES", font=("Arial", 9, "bold"), 
                bg="white", fg="#999").pack(anchor="w", padx=20, pady=(20, 10))
        self.frame_cats = tk.Frame(self.sidebar, bg="white")
        self.frame_cats.pack(fill="x", padx=10)

        # Barre de recherche
        tk.Label(self.sidebar, text="RECHERCHE", font=("Arial", 9, "bold"), 
                bg="white", fg="#999").pack(anchor="w", padx=20, pady=(30, 5))
        self.ent_search = tk.Entry(self.sidebar, font=("Arial", 10), 
                                   bg="#f0f2f5", relief="flat", bd=5)
        self.ent_search.pack(fill="x", padx=20)
        self.ent_search.bind("<KeyRelease>", lambda e: self.refresh_gallery())

        # Budget - Amélioré avec Slider + Entry
        tk.Label(self.sidebar, text="BUDGET MAX (FCFA)", font=("Arial", 9, "bold"), 
                bg="white", fg="#999").pack(anchor="w", padx=20, pady=(20, 5))
        
        budget_frame = tk.Frame(self.sidebar, bg="white")
        budget_frame.pack(fill="x", padx=20)
        
        self.budget_var = tk.IntVar(value=0)
        self.scale_budget = tk.Scale(budget_frame, from_=0, to=500000000, 
                                     variable=self.budget_var, orient="horizontal",
                                     resolution=10000000, command=self.on_budget_change,
                                     bg="white", highlightthickness=0, 
                                     troughcolor="#f0f2f5", activebackground=self.color_primary)
        self.scale_budget.pack(fill="x")
        
        self.lbl_budget = tk.Label(budget_frame, text="Tous budgets", 
                                   font=("Arial", 9), bg="white", fg="#666")
        self.lbl_budget.pack()

        # Zone Principale (Pages)
        self.container = tk.Frame(self, bg=self.color_bg)
        self.container.pack(side="right", fill="both", expand=True)

        # Page Galerie avec Canvas scrollable
        self.page_galerie = tk.Frame(self.container, bg=self.color_bg)
        
        self.canvas_galerie = tk.Canvas(self.page_galerie, bg=self.color_bg, 
                                       highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self.page_galerie, orient="vertical", 
                                      command=self.canvas_galerie.yview)
        self.scrollable_frame = tk.Frame(self.canvas_galerie, bg=self.color_bg)

        self.scrollable_frame.bind("<Configure>", 
            lambda e: self.canvas_galerie.configure(scrollregion=self.canvas_galerie.bbox("all")))
        self.canvas_galerie.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas_galerie.configure(yscrollcommand=self.scrollbar.set)

        # Activation du scroll avec la molette
        self.canvas_galerie.bind_all("<MouseWheel>", self.on_mousewheel)

        self.canvas_galerie.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        # Page Détails
        self.page_details = tk.Frame(self.container, bg="white")

    def on_mousewheel(self, event):
        """Gère le scroll avec la molette de souris"""
        self.canvas_galerie.yview_scroll(int(-1*(event.delta/120)), "units")

    def on_budget_change(self, value):
        """Callback quand le slider budget change"""
        val = int(float(value))
        if val == 0:
            self.lbl_budget.config(text="Tous budgets")
        else:
            self.lbl_budget.config(text=f"{val:,.0f} FCFA".replace(',', ' '))
        self.refresh_gallery()

    def charger_donnees_initiales(self):
        """Récupère les projets et catégories"""
        self.tous_les_projets, self.categories = moteur_catalogue.charger_tous_les_projets()
        self.creer_boutons_categories()
        self.set_category("Tous")

    def creer_boutons_categories(self):
        """Génère les boutons de dossiers dans la sidebar"""
        for widget in self.frame_cats.winfo_children(): 
            widget.destroy()
        self.boutons_categories = {}
        
        for cat in self.categories:
            btn = tk.Button(self.frame_cats, text=cat, font=("Arial", 10), anchor="w",
                           bg="white", fg=self.color_accent, relief="flat", pady=8, padx=15,
                           command=lambda c=cat: self.set_category(c))
            btn.pack(fill="x")
            self.boutons_categories[cat] = btn
            
            # Effet hover
            btn.bind("<Enter>", lambda e, b=btn: self.on_hover(b, True))
            btn.bind("<Leave>", lambda e, b=btn: self.on_hover(b, False))

    def on_hover(self, btn, enter):
        """Gère l'effet hover des boutons catégories"""
        cat_btn = [k for k, v in self.boutons_categories.items() if v == btn]
        if cat_btn and cat_btn[0] == self.categorie_active:
            return
            
        if enter:
            btn.config(bg="#f9f9f9", fg=self.color_primary)
        else:
            btn.config(bg="white", fg=self.color_accent)

    def set_category(self, cat):
        """Change la catégorie active"""
        self.categorie_active = cat
        
        # Mise à jour visuelle des boutons
        for nom, btn in self.boutons_categories.items():
            if nom == cat:
                btn.config(bg=self.color_active, fg=self.color_primary, 
                          font=("Arial", 10, "bold"), relief="sunken")
            else:
                btn.config(bg="white", fg=self.color_accent, 
                          font=("Arial", 10), relief="flat")
        
        self.refresh_gallery()

    def refresh_gallery(self):
        """Filtre et redessine la grille - VERSION OPTIMISÉE"""
        txt = self.ent_search.get()
        bud = self.budget_var.get()
        
        self.projets_a_afficher = moteur_catalogue.filtrer_projets(
            self.tous_les_projets, self.categorie_active, txt, bud)
        
        # Précharge les images des projets visibles
        images_a_precharger = []
        for proj in self.projets_a_afficher[:20]:
            if proj.get("_images"):
                images_a_precharger.append(proj["_images"][0])
        
        if images_a_precharger:
            self.gestionnaire_img.precharger_images(images_a_precharger)
        
        self.show_gallery()

    def show_gallery(self):
        """Affiche la grille de projets - VERSION OPTIMISÉE"""
        self.page_details.pack_forget()
        self.page_galerie.pack(fill="both", expand=True)
        
        # Nettoyage
        for widget in self.scrollable_frame.winfo_children(): 
            widget.destroy()

        # En-tête avec compteur
        titre_section = f"Habitation / {self.categorie_active}" if self.categorie_active != "Tous" else "Tous les Projets"
        nb_projets = len(self.projets_a_afficher)
        
        header_frame = tk.Frame(self.scrollable_frame, bg=self.color_bg)
        header_frame.grid(row=0, column=0, columnspan=4, sticky="w", padx=30, pady=30)
        
        tk.Label(header_frame, text=titre_section, font=("Arial", 18, "bold"), 
                bg=self.color_bg, fg=self.color_accent).pack(side="left")
        tk.Label(header_frame, text=f"  •  {nb_projets} projet{'s' if nb_projets > 1 else ''}", 
                font=("Arial", 12), bg=self.color_bg, fg="#999").pack(side="left")

        if not self.projets_a_afficher:
             tk.Label(self.scrollable_frame, text="Aucun projet trouvé pour ces critères.", 
                 font=("Arial", 12, "italic"), bg=self.color_bg, 
                 fg="#777").grid(row=1, column=0, columnspan=4, pady=20)
             return

        col_count = 0
        row_count = 1
        
        for i, proj in enumerate(self.projets_a_afficher):
            card = tk.Frame(self.scrollable_frame, bg="white", cursor="hand2", 
                           relief="flat", bd=1)
            card.grid(row=row_count, column=col_count, padx=15, pady=15, sticky="nsew")
            
            # Effet hover sur carte
            card.bind("<Enter>", lambda e, c=card: c.config(relief="raised"))
            card.bind("<Leave>", lambda e, c=card: c.config(relief="flat"))
            
            # Vignette - UTILISE LE CACHE
            img_path = proj["_images"][0] if proj["_images"] else None
            if img_path:
                photo = self.gestionnaire_img.get_thumbnail(img_path, (300, 200))
                if photo:
                    lbl_img = tk.Label(card, image=photo, bg="white")
                    lbl_img.image = photo  # Référence
                    lbl_img.pack(fill="x")
                else:
                    tk.Label(card, text="Image non disponible", height=10, 
                            bg="#f0f0f0").pack()
            else:
                tk.Label(card, text="Pas d'image", height=10, bg="#f0f0f0").pack()
            
            # Textes
            tk.Label(card, text=proj.get("nom_projet", "Projet").upper(), 
                    font=("Arial", 10, "bold"), bg="white", 
                    fg=self.color_accent).pack(pady=(10, 0), anchor="w", padx=10)
            
            surface = proj.get('surface_habitable_m2', 0)
            categorie = proj.get('_categorie', '')
            tk.Label(card, text=f"{surface} m² - {categorie}", 
                    font=("Arial", 9), bg="white", fg="#777").pack(pady=(2, 10), 
                                                                   anchor="w", padx=10)

            # Événement clic
            card.bind("<Button-1>", lambda e, p=proj: self.show_details(p))
            if img_path and photo:
                lbl_img.bind("<Button-1>", lambda e, p=proj: self.show_details(p))
            
            col_count += 1
            if col_count > 3:  # 4 colonnes
                col_count = 0
                row_count += 1

    def show_details(self, proj):
        """Affiche la page détaillée d'un projet"""
        self.projet_selectionne = proj
        self.idx_img_carousel = 0
        self.page_galerie.pack_forget()
        self.page_details.pack(fill="both", expand=True)

        for widget in self.page_details.winfo_children(): 
            widget.destroy()

        # Header avec bouton retour
        head = tk.Frame(self.page_details, bg="white", pady=10)
        head.pack(fill="x", padx=30)
        tk.Button(head, text="← Retour à la galerie", font=("Arial", 10), relief="flat", 
                  bg="white", fg=self.color_primary, 
                  command=self.show_gallery).pack(side="left")

        # Layout : Gauche (Images) / Droite (Infos)
        body = tk.Frame(self.page_details, bg="white")
        body.pack(fill="both", expand=True, padx=30, pady=20)

        # --- CAROUSEL (GAUCHE) ---
        f_left = tk.Frame(body, bg="#000", width=800, height=600)
        f_left.pack(side="left", fill="both", expand=True, padx=(0, 20))
        f_left.pack_propagate(False)

        self.lbl_big_img = tk.Label(f_left, bg="black")
        self.lbl_big_img.pack(fill="both", expand=True)

        # Flèches navigation
        tk.Button(f_left, text="<", bg="#222", fg="white", font=("Arial", 20), 
                 relief="flat", command=self.carousel_prev).place(relx=0.05, rely=0.5, 
                                                                   anchor="center")
        tk.Button(f_left, text=">", bg="#222", fg="white", font=("Arial", 20), 
                 relief="flat", command=self.carousel_next).place(relx=0.95, rely=0.5, 
                                                                   anchor="center")

        # --- INFOS (DROITE) ---
        f_right = tk.Frame(body, bg="white", width=400)
        f_right.pack(side="right", fill="y")
        f_right.pack_propagate(False)

        # Scroll pour les infos
        canvas_info = tk.Canvas(f_right, bg="white", highlightthickness=0)
        scrollbar_info = ttk.Scrollbar(f_right, orient="vertical", 
                                       command=canvas_info.yview)
        frame_info_scroll = tk.Frame(canvas_info, bg="white")
        
        frame_info_scroll.bind("<Configure>", 
            lambda e: canvas_info.configure(scrollregion=canvas_info.bbox("all")))
        canvas_info.create_window((0, 0), window=frame_info_scroll, anchor="nw")
        canvas_info.configure(yscrollcommand=scrollbar_info.set)
        
        canvas_info.pack(side="left", fill="both", expand=True)
        scrollbar_info.pack(side="right", fill="y")

        # Contenu des infos
        tk.Label(frame_info_scroll, text=proj.get("nom_projet", "").upper(), 
                font=("Arial", 22, "bold"), bg="white", fg=self.color_accent, 
                wraplength=350, justify="left").pack(anchor="w", pady=(0, 10))
        
        # Tags
        tags = tk.Frame(frame_info_scroll, bg="white")
        tags.pack(anchor="w", pady=10)
        for t in [proj.get("_categorie"), f"{proj.get('surface_habitable_m2')} m²"]:
            tk.Label(tags, text=t, bg="#ebf5ff", fg=self.color_primary, 
                    font=("Arial", 9, "bold"), padx=10, pady=5).pack(side="left", padx=5)

        # Description
        desc = proj.get("description_marketing", "")
        tk.Label(frame_info_scroll, text=desc, font=("Arial", 11), bg="white", 
                fg="#555", wraplength=350, justify="left").pack(anchor="w", pady=20)

        # Détails techniques
        details = proj.get('details_techniques', {})
        tech = f"• Étages: {proj.get('nombre_etages', 'N/A')}\n"
        tech += f"• Chambres: {details.get('chambres', 'N/A')}\n"
        tech += f"• Salons: {details.get('salons', 'N/A')}"
        tk.Label(frame_info_scroll, text=tech, font=("Arial", 10), bg="white", 
                fg="#777", justify="left").pack(anchor="w", pady=10)

        # Budget
        budget = proj.get("financier", {}).get("cout_construction_estime_fcfa", 0)
        if budget > 0:
            tk.Label(frame_info_scroll, text=f"Budget estimé: {budget:,.0f} FCFA".replace(',', ' '), 
                    font=("Arial", 11, "bold"), bg="white", 
                    fg=self.color_primary).pack(anchor="w", pady=10)

        # Bouton Ouvrir Dossier
        tk.Button(frame_info_scroll, text="📂 OUVRIR LE DOSSIER", bg=self.color_primary, 
                 fg="white", font=("Arial", 11, "bold"), relief="flat", pady=12,
                 command=lambda p=proj["_chemin_dossier"]: self.ouvrir_dossier_local(p)
                 ).pack(fill="x", pady=40)

        self.update_carousel()

    def ouvrir_dossier_local(self, chemin):
        """Ouvre l'explorateur de fichiers sur le chemin donné"""
        try:
            os.startfile(chemin)
        except:
            subprocess.Popen(['explorer', chemin])

    def update_carousel(self):
        """Met à jour l'image affichée dans le carrousel - VERSION OPTIMISÉE"""
        images = self.projet_selectionne.get("_images", [])
        if not images: 
            return
        
        # Utilise le cache pour les grandes images
        photo = self.gestionnaire_img.get_grande_image(
            images[self.idx_img_carousel], (1000, 750))
        
        if photo:
            self.lbl_big_img.config(image=photo)
            self.lbl_big_img.image = photo

    def carousel_next(self):
        """Image suivante du carrousel"""
        nb = len(self.projet_selectionne.get("_images", []))
        if nb:
            self.idx_img_carousel = (self.idx_img_carousel + 1) % nb
            self.update_carousel()

    def carousel_prev(self):
        """Image précédente du carrousel"""
        nb = len(self.projet_selectionne.get("_images", []))
        if nb:
            self.idx_img_carousel = (self.idx_img_carousel - 1) % nb
            self.update_carousel()


if __name__ == "__main__":
    # Si lancé directement (sans main.py)
    app = CatalogueApp()
    app.mainloop()