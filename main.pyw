"""
NGnior Conception - Point d'entrée principal
Lance l'application avec splash screen et préchargement
"""
import tkinter as tk
from tkinter import ttk
import threading
import time
import sys

class SplashScreen:
    """Écran de chargement au démarrage"""
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("NGnior Conception")
        
        # Dimensions et centrage
        width, height = 500, 300
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
        
        # Sans bordure pour un look moderne
        self.root.overrideredirect(True)
        self.root.config(bg='#2c3e50')
        
        # Conteneur principal
        container = tk.Frame(self.root, bg='#2c3e50')
        container.pack(expand=True, fill='both', padx=40, pady=40)
        
        # Logo / Titre
        tk.Label(container, text="NGnior", font=("Arial", 36, "bold"), 
                bg='#2c3e50', fg='white').pack(pady=(20, 0))
        tk.Label(container, text="CONCEPTION", font=("Arial", 14, "bold"), 
                bg='#2c3e50', fg='#3498db').pack(pady=(0, 30))
        
        # Message de chargement
        self.label_status = tk.Label(container, text="Initialisation...", 
                                     font=("Arial", 11), bg='#2c3e50', fg='#ecf0f1')
        self.label_status.pack(pady=20)
        
        # Barre de progression
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Custom.Horizontal.TProgressbar", 
                       troughcolor='#34495e', 
                       background='#3498db',
                       borderwidth=0,
                       thickness=6)
        
        self.progress = ttk.Progressbar(container, length=400, mode='determinate',
                                       style="Custom.Horizontal.TProgressbar")
        self.progress.pack(pady=10)
        
        # Version
        tk.Label(container, text="Architecture Digital Gallery v2.0", 
                font=("Arial", 8), bg='#2c3e50', fg='#7f8c8d').pack(side='bottom')
        
        self.root.update()
    
    def update_progress(self, value, message):
        """Met à jour la barre de progression et le message"""
        self.progress['value'] = value
        self.label_status.config(text=message)
        self.root.update()
    
    def close(self):
        """Ferme le splash screen avec animation"""
        self.root.destroy()


def charger_application(splash):
    """Charge les composants de l'application en arrière-plan"""
    try:
        # Étape 1 : Import des modules principaux
        splash.update_progress(20, "Chargement des modules...")
        time.sleep(0.3)
        import moteur_catalogue
        
        # Étape 2 : Initialisation du gestionnaire d'images
        splash.update_progress(40, "Initialisation du cache d'images...")
        time.sleep(0.2)
        import gestionnaire_images
        
        # Étape 3 : Chargement des projets
        splash.update_progress(60, "Chargement du catalogue...")
        projets, categories = moteur_catalogue.charger_tous_les_projets()
        
        # Étape 4 : Préchargement du cache
        splash.update_progress(80, "Optimisation des performances...")
        gestionnaire_images.initialiser_cache(projets)
        time.sleep(0.2)
        
        # Étape 5 : Lancement de l'interface
        splash.update_progress(100, "Ouverture de l'application...")
        time.sleep(0.3)
        
        return True
        
    except Exception as e:
        print(f"Erreur lors du chargement: {e}")
        splash.update_progress(0, f"Erreur: {str(e)}")
        time.sleep(3)
        return False


def main():
    """Point d'entrée principal"""
    # Affichage du splash screen
    splash = SplashScreen()
    
    # Chargement en arrière-plan
    success = charger_application(splash)
    
    if success:
        # Fermeture du splash
        splash.close()
        
        # Lancement de l'interface principale
        import interface_catalogue
        app = interface_catalogue.CatalogueApp()
        app.mainloop()
    else:
        splash.close()
        sys.exit(1)


if __name__ == "__main__":
    main()