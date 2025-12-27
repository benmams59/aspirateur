import pygame
import random
import sys

# Initialisation de Pygame
pygame.init()

# -- Constantes --

# Dimensions de la fenêtre
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 400
SCREEN_SIZE = (SCREEN_WIDTH, SCREEN_HEIGHT)

# Couleurs (R, G, B)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
BROWN = (139, 69, 19)
BLUE = (0, 0, 255)

# Polices de caractères
FONT_SIZE = 30
FONT = pygame.font.SysFont('Arial', FONT_SIZE)

# Paramètres du simulateur
# L'utilisateur peut facilement modifier cet intervalle pour les tests
# La valeur est en secondes (20 secondes)
INTERVALLE_NETTOYAGE = 20  # en secondes

# -- Configuration de la fenêtre --
screen = pygame.display.set_mode(SCREEN_SIZE)
pygame.display.set_caption("Simulateur d'Aspirateur à Réflexe Simple")

# -- Horloge pour contrôler la vitesse de rafraîchissement --
clock = pygame.time.Clock()

# --- Classes ---

class Chambre:
    """Représente une chambre avec son état (propre/sale) et son apparence."""
    def __init__(self, nom, rect, bordure=5):
        self.nom = nom
        self.rect = rect
        self.bordure = bordure
        self.etat = 'SALE'  # État initial
        self.saletes = []
        self.salir() # On ajoute des saletés dès l'initialisation

    def salir(self):
        """Marque la chambre comme 'SALE' et génère des points de saleté."""
        self.etat = 'SALE'
        self.saletes = []
        # Génère 10 à 20 points de saleté à des positions aléatoires
        for _ in range(random.randint(10, 20)):
            x = random.randint(self.rect.left + self.bordure, self.rect.right - self.bordure)
            y = random.randint(self.rect.top + self.bordure, self.rect.bottom - self.bordure)
            self.saletes.append((x, y))

    def nettoyer(self):
        """Marque la chambre comme 'PROPRE' et supprime les saletés."""
        self.etat = 'PROPRE'
        self.saletes = []

    def dessiner(self, surface):
        """Dessine la chambre, son état et les saletés sur la surface donnée."""
        # Dessine le rectangle de la chambre
        pygame.draw.rect(surface, BLACK, self.rect, self.bordure)
        
        # Affiche le nom de la chambre (A ou B)
        nom_texte = FONT.render(f"Chambre {self.nom}", True, BLACK)
        surface.blit(nom_texte, (self.rect.centerx - nom_texte.get_width() // 2, self.rect.top + 10))
        
        # Affiche l'état (PROPRE / SALE)
        couleur_etat = BROWN if self.etat == 'SALE' else BLUE
        etat_texte = FONT.render(self.etat, True, couleur_etat)
        surface.blit(etat_texte, (self.rect.centerx - etat_texte.get_width() // 2, self.rect.top + 50))

        # Dessine les points de saleté
        if self.etat == 'SALE':
            for pos in self.saletes:
                pygame.draw.circle(surface, BROWN, pos, 3) # Petits cercles pour la saleté

class Aspirateur:
    """Représente l'agent aspirateur et gère sa logique et son apparence."""
    def __init__(self, chambres):
        self.chambres = chambres
        # Commence dans une chambre aléatoire
        self.chambre_actuelle = random.choice(list(self.chambres.values()))
        self.x = self.chambre_actuelle.rect.centerx
        self.y = self.chambre_actuelle.rect.centery
        self.rayon = 20
        self.couleur = BLUE
        self.etat = 'EN_ATTENTE' # 'EN_ATTENTE', 'NETTOYAGE', 'DEPLACEMENT'
        self.cible_x = self.x # Pour l'animation de déplacement
        self.vitesse = 4 # Pixels par frame pour le déplacement
        self.temps_debut_action = 0 # Pour le timer de nettoyage (2 secondes)
        
        # Pour l'animation de nettoyage
        self.position_initiale_nettoyage_x = self.x
        self.direction_nettoyage = 1 # 1 pour droite, -1 pour gauche
        self.amplitude_nettoyage = 30 # Distance de déplacement de l'animation

    def decider_action(self):
        """Logique de décision principale de l'agent."""
        if self.etat == 'EN_ATTENTE':
            if self.chambre_actuelle.etat == 'SALE':
                self.commencer_nettoyage()
            else:
                self.commencer_deplacement()

    def commencer_nettoyage(self):
        """Démarre l'action de nettoyage, son timer et initialise l'animation."""
        self.etat = 'NETTOYAGE'
        self.temps_debut_action = pygame.time.get_ticks()
        self.position_initiale_nettoyage_x = self.x # Enregistrer le centre

    def commencer_deplacement(self):
        """Démarre l'animation de déplacement vers l'autre chambre."""
        self.etat = 'DEPLACEMENT'
        # Détermine la chambre cible
        autre_chambre_nom = 'B' if self.chambre_actuelle.nom == 'A' else 'A'
        self.cible_x = self.chambres[autre_chambre_nom].rect.centerx

    def update(self):
        """Met à jour l'état et la position de l'aspirateur à chaque frame."""
        # Si l'état est NETTOYAGE, on anime le nettoyage
        if self.etat == 'NETTOYAGE':
            temps_ecoule = pygame.time.get_ticks() - self.temps_debut_action
            
            # Animation de va-et-vient
            self.x += self.vitesse * self.direction_nettoyage
            if self.x > self.position_initiale_nettoyage_x + self.amplitude_nettoyage or \
               self.x < self.position_initiale_nettoyage_x - self.amplitude_nettoyage:
                self.direction_nettoyage *= -1 # Inverser la direction
            
            # Fin du nettoyage après 2 secondes
            if temps_ecoule >= 2000:
                self.chambre_actuelle.nettoyer()
                self.etat = 'EN_ATTENTE'
                self.x = self.position_initiale_nettoyage_x # Revenir au centre
        
        # Si l'état est DEPLACEMENT, on anime le mouvement
        elif self.etat == 'DEPLACEMENT':
            if self.x < self.cible_x:
                self.x += self.vitesse
                if self.x >= self.cible_x:
                    self.x = self.cible_x
                    self.finir_deplacement()
            elif self.x > self.cible_x:
                self.x -= self.vitesse
                if self.x <= self.cible_x:
                    self.x = self.cible_x
                    self.finir_deplacement()

    def finir_deplacement(self):
        """Termine le déplacement et met à jour la chambre actuelle."""
        self.etat = 'EN_ATTENTE'
        autre_chambre_nom = 'B' if self.chambre_actuelle.nom == 'A' else 'A'
        self.chambre_actuelle = self.chambres[autre_chambre_nom]

    def dessiner(self, surface):
        """Dessine l'aspirateur (un cercle) sur la surface."""
        pygame.draw.circle(surface, self.couleur, (int(self.x), int(self.y)), self.rayon)

# --- Fonctions principales ---

def dessiner_environnement(surface, chambres, aspirateur, temps_restant):
    """Dessine l'état actuel de l'environnement (chambres, aspirateur, textes)."""
    # Dessine chaque chambre
    for chambre in chambres.values():
        chambre.dessiner(surface)
    
    # Dessine l'aspirateur
    aspirateur.dessiner(surface)

    # Affiche le compte à rebours
    # On ajuste les positions Y pour éviter le chevauchement avec le texte des chambres
    temps_texte = FONT.render(f"Prochain check dans : {temps_restant:.1f}s", True, BLACK)
    surface.blit(temps_texte, (SCREEN_WIDTH // 2 - temps_texte.get_width() // 2, 90))

    # Affiche l'état de l'aspirateur
    etat_aspirateur_texte = FONT.render(f"Aspirateur : {aspirateur.etat}", True, BLUE)
    surface.blit(etat_aspirateur_texte, (SCREEN_WIDTH // 2 - etat_aspirateur_texte.get_width() // 2, 130))

# --- Boucle principale ---

def main():
    """Fonction principale du programme."""
    # Création des chambres
    demi_largeur = SCREEN_WIDTH // 2
    chambre_a = Chambre('A', pygame.Rect(0, 0, demi_largeur, SCREEN_HEIGHT))
    chambre_b = Chambre('B', pygame.Rect(demi_largeur, 0, demi_largeur, SCREEN_HEIGHT))
    chambres = {'A': chambre_a, 'B': chambre_b}

    # Création de l'aspirateur
    aspirateur = Aspirateur(chambres)

    # Timer pour l'intervalle de nettoyage
    temps_dernier_check = pygame.time.get_ticks()
    # Conversion de l'intervalle de secondes en millisecondes
    intervalle_ms = INTERVALLE_NETTOYAGE * 1000

    running = True
    
    # Boucle tant que 'running' est Vrai
    while running:
        # Gestion des événements
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_s:
                    # Salir aléatoirement une ou les deux chambres
                    if random.choice([True, False]):
                        chambres['A'].salir()
                    if random.choice([True, False]):
                        chambres['B'].salir()
        
        # Logique de mise à jour
        temps_actuel = pygame.time.get_ticks()
        
        # L'agent décide d'une action toutes les X secondes
        if temps_actuel - temps_dernier_check > intervalle_ms:
            aspirateur.decider_action()
            temps_dernier_check = temps_actuel # Réinitialiser le timer
            
        # Mettre à jour l'état de l'aspirateur (gère les animations)
        aspirateur.update()
        
        # Calcul du temps restant avant le prochain check
        temps_restant = (intervalle_ms - (temps_actuel - temps_dernier_check)) / 1000
        
        # Dessin
        screen.fill(WHITE)
        dessiner_environnement(screen, chambres, aspirateur, temps_restant)
        
        # Mise à jour de l'écran
        pygame.display.flip()
        
        # Limiter à 60 images par seconde
        clock.tick(60)

    # Quitter Pygame
    pygame.quit()
    sys.exit()

if __name__ == '__main__':
    main()
