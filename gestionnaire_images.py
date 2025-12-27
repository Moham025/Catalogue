"""
Gestionnaire d'images avec cache intelligent
Optimise le chargement et la performance de l'application
"""
from PIL import Image, ImageTk
import threading
from collections import OrderedDict
import os

class GestionnaireImages:
    """Gère le cache d'images avec préchargement intelligent"""
    
    def __init__(self, taille_cache_max=100):
        # Cache principal : {chemin_image: PhotoImage}
        self.cache_thumbnails = OrderedDict()
        self.cache_grandes_images = OrderedDict()
        
        # Limite de mémoire
        self.taille_cache_max = taille_cache_max
        
        # Verrou pour thread-safety
        self.lock = threading.Lock()
        
        # File de préchargement
        self.queue_prechargement = []
        self.thread_actif = False
    
    def get_thumbnail(self, chemin_image, taille=(300, 200)):
        """
        Récupère une miniature depuis le cache ou la crée
        
        Args:
            chemin_image: Chemin vers l'image
            taille: Tuple (largeur, hauteur) de la miniature
            
        Returns:
            PhotoImage prête pour Tkinter ou None si erreur
        """
        if not chemin_image or not os.path.exists(chemin_image):
            return None
        
        # Clé unique pour le cache (inclut la taille)
        cache_key = f"{chemin_image}_{taille[0]}x{taille[1]}"
        
        # Vérification dans le cache
        with self.lock:
            if cache_key in self.cache_thumbnails:
                # Déplace en fin (LRU - Least Recently Used)
                self.cache_thumbnails.move_to_end(cache_key)
                return self.cache_thumbnails[cache_key]
        
        # Création de la miniature
        try:
            img = Image.open(chemin_image)
            img.thumbnail(taille, Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            
            # Ajout au cache
            with self.lock:
                self.cache_thumbnails[cache_key] = photo
                
                # Nettoyage si cache trop grand
                if len(self.cache_thumbnails) > self.taille_cache_max:
                    # Supprime la plus ancienne (début de l'OrderedDict)
                    self.cache_thumbnails.popitem(last=False)
            
            return photo
            
        except Exception as e:
            print(f"Erreur chargement image {chemin_image}: {e}")
            return None
    
    def get_grande_image(self, chemin_image, taille_max=(1000, 750)):
        """
        Récupère une grande image pour l'affichage détaillé
        
        Args:
            chemin_image: Chemin vers l'image
            taille_max: Taille maximum (largeur, hauteur)
            
        Returns:
            PhotoImage prête pour Tkinter ou None si erreur
        """
        if not chemin_image or not os.path.exists(chemin_image):
            return None
        
        cache_key = f"{chemin_image}_large_{taille_max[0]}x{taille_max[1]}"
        
        with self.lock:
            if cache_key in self.cache_grandes_images:
                self.cache_grandes_images.move_to_end(cache_key)
                return self.cache_grandes_images[cache_key]
        
        try:
            img = Image.open(chemin_image)
            img.thumbnail(taille_max, Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            
            with self.lock:
                self.cache_grandes_images[cache_key] = photo
                
                # Limite plus basse pour les grandes images (prennent plus de RAM)
                if len(self.cache_grandes_images) > 30:
                    self.cache_grandes_images.popitem(last=False)
            
            return photo
            
        except Exception as e:
            print(f"Erreur chargement grande image {chemin_image}: {e}")
            return None
    
    def precharger_images(self, liste_chemins, taille=(300, 200)):
        """
        Précharge une liste d'images en arrière-plan
        
        Args:
            liste_chemins: Liste des chemins d'images à précharger
            taille: Taille des miniatures
        """
        self.queue_prechargement = liste_chemins[:20]  # Limite à 20 pour éviter surcharge
        
        if not self.thread_actif:
            thread = threading.Thread(target=self._worker_prechargement, args=(taille,))
            thread.daemon = True
            thread.start()
    
    def _worker_prechargement(self, taille):
        """Thread worker qui précharge les images"""
        self.thread_actif = True
        
        while self.queue_prechargement:
            chemin = self.queue_prechargement.pop(0)
            
            # Vérifie si déjà en cache
            cache_key = f"{chemin}_{taille[0]}x{taille[1]}"
            with self.lock:
                if cache_key in self.cache_thumbnails:
                    continue
            
            # Précharge l'image
            self.get_thumbnail(chemin, taille)
        
        self.thread_actif = False
    
    def vider_cache(self):
        """Vide complètement le cache (libère la mémoire)"""
        with self.lock:
            self.cache_thumbnails.clear()
            self.cache_grandes_images.clear()
            self.queue_prechargement.clear()
    
    def get_taille_cache(self):
        """Retourne le nombre d'images en cache"""
        return {
            'thumbnails': len(self.cache_thumbnails),
            'grandes_images': len(self.cache_grandes_images)
        }


# Instance globale du gestionnaire (Singleton)
_gestionnaire_global = None

def get_gestionnaire():
    """Récupère l'instance unique du gestionnaire"""
    global _gestionnaire_global
    if _gestionnaire_global is None:
        _gestionnaire_global = GestionnaireImages()
    return _gestionnaire_global


def initialiser_cache(projets):
    """
    Initialise le cache avec les premières images des projets
    
    Args:
        projets: Liste des projets chargés
    """
    gestionnaire = get_gestionnaire()
    
    # Extrait les premières images de chaque projet
    images_a_precharger = []
    for proj in projets[:30]:  # Limite aux 30 premiers projets
        images = proj.get("_images", [])
        if images:
            images_a_precharger.append(images[0])
    
    # Lance le préchargement
    gestionnaire.precharger_images(images_a_precharger)


# Fonctions utilitaires pour simplifier l'usage
def charger_thumbnail(chemin, taille=(300, 200)):
    """Raccourci pour charger une miniature"""
    return get_gestionnaire().get_thumbnail(chemin, taille)

def charger_grande_image(chemin, taille=(1000, 750)):
    """Raccourci pour charger une grande image"""
    return get_gestionnaire().get_grande_image(chemin, taille)

def precharger(liste_chemins):
    """Raccourci pour précharger des images"""
    get_gestionnaire().precharger_images(liste_chemins)