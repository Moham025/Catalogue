"""
Moteur de catalogue - Gestion des projets et catégories
Version corrigée avec encodage UTF-8 propre
"""
import os
import json
import glob
import tkinter as tk
from tkinter import filedialog

# --- CONFIGURATION DU STOCKAGE MACHINE ---
APP_NAME = "NGniorConception"
DOSSIER_CACHE = os.path.join(os.getenv('APPDATA', os.path.expanduser("~")), APP_NAME)
FICHIER_LIEN = os.path.join(DOSSIER_CACHE, "catalogue_path.json")
CHEMIN_DEFAUT = r"H:\Mon Drive\Catalogue\Habitation"

def obtenir_chemin_catalogue():
    """
    Récupère le chemin du catalogue Habitation.
    
    Ordre de priorité:
    1. Chemin sauvegardé dans le cache
    2. Chemin par défaut si existe
    3. Demande à l'utilisateur
    
    Returns:
        str: Chemin du catalogue ou None si annulé
    """
    # Vérification du cache
    if os.path.exists(FICHIER_LIEN):
        try:
            with open(FICHIER_LIEN, 'r', encoding='utf-8') as f:
                config = json.load(f)
                chemin = config.get("chemin_catalogue")
                if chemin and os.path.exists(chemin):
                    return chemin
        except Exception as e:
            print(f"Erreur lecture cache: {e}")

    # Vérification du chemin par défaut
    if os.path.exists(CHEMIN_DEFAUT):
        chemin_choisi = CHEMIN_DEFAUT
    else:
        # Demande à l'utilisateur
        root = tk.Tk()
        root.withdraw()
        chemin_choisi = filedialog.askdirectory(
            title="Sélectionnez le dossier Habitation du catalogue")
        root.destroy()

    # Sauvegarde du choix
    if chemin_choisi:
        try:
            if not os.path.exists(DOSSIER_CACHE):
                os.makedirs(DOSSIER_CACHE)
            with open(FICHIER_LIEN, 'w', encoding='utf-8') as f:
                json.dump({"chemin_catalogue": chemin_choisi}, f, indent=4)
            return chemin_choisi
        except Exception as e:
            print(f"Erreur sauvegarde chemin: {e}")
            return chemin_choisi
    
    return None


def charger_tous_les_projets():
    """
    Charge tous les projets depuis le catalogue.
    
    Structure attendue:
    Habitation/
        Villa/
            Projet1/
                infos.json
                vignette.jpg
                image1.jpg
            Projet2/
                ...
        Etage/
            Projet3/
                ...
    
    Returns:
        tuple: (liste_projets, liste_categories)
    """
    chemin_racine = obtenir_chemin_catalogue()
    if not chemin_racine:
        return [], []

    projets = []
    categories = ["Tous"]
    
    # Récupération des catégories (dossiers directs dans Habitation)
    try:
        for nom in os.listdir(chemin_racine):
            chemin_complet = os.path.join(chemin_racine, nom)
            if os.path.isdir(chemin_complet):
                categories.append(nom)
    except Exception as e:
        print(f"Erreur lecture catégories: {e}")
        return [], ["Tous"]

    # Scan récursif des fichiers infos.json
    fichiers_json = glob.glob(os.path.join(chemin_racine, "**", "infos.json"), 
                              recursive=True)
    
    print(f"Chargement de {len(fichiers_json)} projets...")
    
    for f_json in fichiers_json:
        try:
            # Chargement du JSON
            with open(f_json, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Chemin du dossier projet
            dossier_projet = os.path.dirname(f_json)
            data["_chemin_dossier"] = dossier_projet
            
            # Catégorie = Nom du dossier parent (Villa, Etage, etc.)
            data["_categorie"] = os.path.basename(os.path.dirname(dossier_projet))
            
            # Scan des images dans le dossier
            data["_images"] = scanner_images(dossier_projet)
            
            projets.append(data)
            
        except json.JSONDecodeError as e:
            print(f"Erreur JSON dans {f_json}: {e}")
        except Exception as e:
            print(f"Erreur chargement {f_json}: {e}")
    
    print(f"✓ {len(projets)} projets chargés dans {len(categories)-1} catégories")
    
    return projets, sorted(categories)


def scanner_images(dossier):
    """
    Scanne les images d'un dossier projet.
    
    Priorité:
    1. Images commençant par "vignette"
    2. Autres images par ordre alphabétique
    
    Args:
        dossier: Chemin du dossier à scanner
        
    Returns:
        list: Liste des chemins d'images triés
    """
    extensions = ["*.jpg", "*.png", "*.jpeg", "*.PNG", "*.JPG", "*.JPEG"]
    vignettes = []
    autres = []
    
    for ext in extensions:
        pattern = os.path.join(dossier, ext)
        for fichier in glob.glob(pattern):
            nom_fichier = os.path.basename(fichier).lower()
            
            if nom_fichier.startswith("vignette"):
                vignettes.append(fichier)
            else:
                autres.append(fichier)
    
    # Suppression des doublons et tri
    vignettes = sorted(list(set(vignettes)))
    autres = sorted(list(set(autres)))
    
    return vignettes + autres


def filtrer_projets(liste_projets, categorie="Tous", recherche="", budget_max=0):
    """
    Filtre les projets selon les critères sélectionnés.
    
    Args:
        liste_projets: Liste complète des projets
        categorie: Catégorie à filtrer ("Tous" pour toutes)
        recherche: Texte de recherche (nom ou usage)
        budget_max: Budget maximum (0 = pas de limite)
        
    Returns:
        list: Liste des projets filtrés
    """
    resultats = []
    recherche_lower = recherche.lower()
    
    for projet in liste_projets:
        # Extraction des données
        nom = projet.get("nom_projet", "").lower()
        usage = projet.get("usage", "").lower()
        cat_projet = projet.get("_categorie", "")
        
        # Budget du projet
        budget = 0
        try:
            financier = projet.get("financier", {})
            budget = financier.get("cout_construction_estime_fcfa", 0)
        except:
            pass
        
        # Critères de filtrage
        match_categorie = (categorie == "Tous" or cat_projet == categorie)
        match_texte = (recherche_lower in nom or recherche_lower in usage)
        match_budget = (budget_max == 0 or budget <= budget_max)
        
        # Ajoute si tous les critères sont remplis
        if match_categorie and match_texte and match_budget:
            resultats.append(projet)
    
    return resultats


def obtenir_statistiques(liste_projets):
    """
    Calcule des statistiques sur les projets.
    
    Args:
        liste_projets: Liste des projets
        
    Returns:
        dict: Statistiques diverses
    """
    if not liste_projets:
        return {
            'total': 0,
            'par_categorie': {},
            'surface_moyenne': 0,
            'budget_moyen': 0
        }
    
    stats = {
        'total': len(liste_projets),
        'par_categorie': {},
        'surface_moyenne': 0,
        'budget_moyen': 0
    }
    
    surfaces = []
    budgets = []
    
    for projet in liste_projets:
        # Catégorie
        cat = projet.get('_categorie', 'Autre')
        stats['par_categorie'][cat] = stats['par_categorie'].get(cat, 0) + 1
        
        # Surface
        surface = projet.get('surface_habitable_m2', 0)
        if surface > 0:
            surfaces.append(surface)
        
        # Budget
        try:
            budget = projet.get('financier', {}).get('cout_construction_estime_fcfa', 0)
            if budget > 0:
                budgets.append(budget)
        except:
            pass
    
    # Moyennes
    if surfaces:
        stats['surface_moyenne'] = sum(surfaces) / len(surfaces)
    if budgets:
        stats['budget_moyen'] = sum(budgets) / len(budgets)
    
    return stats


# Test du module si exécuté directement
if __name__ == "__main__":
    print("=== Test du moteur de catalogue ===\n")
    
    projets, cats = charger_tous_les_projets()
    
    print(f"\nCatégories trouvées: {cats}")
    print(f"Nombre de projets: {len(projets)}")
    
    if projets:
        stats = obtenir_statistiques(projets)
        print(f"\nStatistiques:")
        print(f"  - Par catégorie: {stats['par_categorie']}")
        print(f"  - Surface moyenne: {stats['surface_moyenne']:.0f} m²")
        print(f"  - Budget moyen: {stats['budget_moyen']:,.0f} FCFA")
        
        print(f"\nPremier projet:")
        p = projets[0]
        print(f"  - Nom: {p.get('nom_projet')}")
        print(f"  - Catégorie: {p.get('_categorie')}")
        print(f"  - Images: {len(p.get('_images', []))}")