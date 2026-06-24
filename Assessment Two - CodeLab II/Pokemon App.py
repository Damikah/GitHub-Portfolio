import tkinter as tk
import json
import random
import requests
import os
import io
import time
from PIL import Image, ImageTk, ImageDraw
import pygame
import numpy as np

# Initialize pygame mixer ONLY for audio
pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)

# ========== EXACT SAME COORDINATES FROM PYGAME CODE ==========
SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 600

# Colors (in RGB)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
YELLOW = (255, 255, 0)
BLUE = (30, 144, 255)
RED = (255, 50, 50)
GREEN = (50, 205, 50)
PURPLE = (147, 112, 219)
GRAY = (200, 200, 200)
LIGHT_GRAY = (240, 240, 240)
DARK_GRAY = (60, 60, 60)

# Typing colors
TYPE_COLORS = {
    "normal": (168, 167, 122), "fire": (238, 129, 48), "water": (99, 144, 240),
    "electric": (247, 208, 44), "grass": (122, 199, 76), "ice": (150, 217, 214),
    "fighting": (194, 46, 40), "poison": (163, 62, 161), "ground": (226, 191, 101),
    "flying": (169, 143, 243), "psychic": (249, 85, 135), "bug": (166, 185, 26),
    "rock": (182, 161, 54), "ghost": (115, 87, 151), "dragon": (111, 53, 252),
    "dark": (112, 87, 70), "steel": (183, 183, 206), "fairy": (214, 133, 173)
}

# ========== YOUR FOUND BUTTON COORDINATES ==========
BUTTON_COORDS = {
    # Start Page
    "start_start": (639, 472, 779, 514),
    
    # Menu Page
    "menu_back": (615, 464, 783, 525),
    "menu_search": (37, 253, 121, 336),
    "menu_favorites": (919, 257, 957, 337),
    
    # Search Name Page
    "search_name_home": (28, 16, 192, 51),
    "search_name_back": (837, 538, 979, 586),
    "search_name_search": (827, 122, 987, 156),
    "search_name_input": (288, 138, 707, 190),
    "search_name_random": (824, 308, 987, 346),
    "search_name_random_pokemon": (824, 308, 987, 346),
    "search_name_play_cry": (820, 372, 987, 412),
    "search_name_add_favorites": (821, 180, 989, 220),
    "search_name_compare": (823, 242, 990, 284),
    "search_name_search_type_button": (448, 510, 528, 571),
    
    # Search Type Page
    "search_type_home": (36, 10, 197, 46),
    "search_type_back": (841, 530, 979, 584),
    "search_type_search": (824, 111, 985, 152),
    "search_type_input": (287, 243, 706, 292),
    "search_type_random": (822, 304, 985, 342),
    "search_type_random_pokemon": (822, 304, 985, 342),
    "search_type_play_cry": (823, 365, 986, 406),
    "search_type_add_to_favorites": (826, 174, 987, 214),
    "search_type_compare": (821, 237, 982, 277),
    "search_type_search_name_button": (457, 37, 550, 92),
    
    # Search Results Page
    "results_home": (45, 18, 185, 41),
    "results_back": (849, 509, 970, 552),
    "results_add_fav": (430, 423, 588, 449),
    "results_play_cry": (438, 526, 585, 552),
    "results_sprite": (374, 184, 648, 346),
    "results_battle": (771, 148, 988, 482),
    "results_info": (34, 140, 256, 474),
    "results_compare": (436, 475, 585, 499),
    
    # Search Results Page (Alternative keys)
    "search_results_home": (33, 14, 197, 51),
    "search_results_back": (846, 536, 977, 590),
    "search_results_play_cry": (436, 551, 594, 584),
    "search_results_pokemon_sprite_output_box": (372, 182, 657, 368),
    "search_results_battle_stats": (769, 146, 991, 508),
    "search_results_information": (29, 145, 261, 510),
    "search_results_add_to_favorites": (431, 443, 593, 480),
    "search_results_compare": (427, 499, 595, 535),
    
    # Favorites Page
    "favorites_home": (31, 18, 197, 58),
    "favorites_back": (844, 530, 979, 586),
    "favorites_output": (312, 154, 717, 414),
    "favorites_favorites_ioutput_box": (312, 154, 717, 414),
    
    # Compare Page
    "compare_home": (33, 10, 201, 49),
    "compare_back": (841, 536, 995, 592),
    "compare_sprite1": (277, 153, 471, 246),
    "compare_sprite2": (555, 151, 749, 244),
    "compare_output": (279, 282, 750, 468),
    "compare_pokemon_sprite_one": (277, 153, 471, 246),
    "compare_pokemon_sprite_two": (555, 151, 749, 244),
    "compare_battle_stats_output_box": (279, 282, 750, 468),
    
    # No Pages
    "no_favorites_home": (29, 22, 196, 62),
    "no_favorites_back": (813, 518, 965, 578),
    "no_compare_home": (27, 18, 194, 58),
    "no_compare_back": (811, 512, 966, 576),
    "no_page_home": (38, 29, 190, 53),
    "no_page_back": (814, 502, 954, 543),
    
    # Loading Page
    "loading_yes": (351, 307, 475, 344),
    "loading_no": (551, 308, 675, 343),
}

# Caches
pokemon_cache = {}
image_cache = {}
sound_cache = {}

# Helper function
def is_click_in_area(pos, area):
    x, y = pos
    x1, y1, x2, y2 = area
    return x1 <= x <= x2 and y1 <= y <= y2

# Check if a button belongs to a specific screen
def is_button_for_screen(button_name, screen_name):
    """Check if a button belongs to a specific screen."""
    screen_prefixes = {
        "start": ["start_"],
        "menu": ["menu_"],
        "search_name": ["search_name_"],
        "search_type": ["search_type_"],
        "search_results": ["results_", "search_results_"],
        "favorites": ["favorites_"],
        "compare": ["compare_"],
        "no_favorites": ["no_favorites_", "no_page_"],
        "no_compare": ["no_compare_", "no_page_"],
        "loading": ["loading_"]
    }
    
    if screen_name in screen_prefixes:
        for prefix in screen_prefixes[screen_name]:
            if button_name.startswith(prefix):
                return True
    return False

# Convert RGB to hex for Tkinter
def rgb_to_hex(rgb):
    return f'#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}'

class PokemonApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Pokémon Battle Stats & Information")
        
        self.root.geometry(f"{SCREEN_WIDTH}x{SCREEN_HEIGHT}")
        self.root.resizable(False, False)
        
        # Application state
        self.current_screen = "start"
        self.search_query = ""
        self.selected_pokemon = None
        self.favorites = []
        self.compare_pokemon = []
        self.favorites_scroll_offset = 0
        self.max_scroll_offset = 0
        
        # Audio state
        self.music_playing = False
        self.cry_playing = False
        self.cry_end_time = 0
        
        # Load screen images
        self.screens = {}
        self.load_screen_images()
        
        # Create main canvas
        self.canvas = tk.Canvas(root, width=SCREEN_WIDTH, height=SCREEN_HEIGHT, 
                               bg="black", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        
        # Bind events
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        self.canvas.bind("<MouseWheel>", self.on_mouse_wheel)
        self.root.bind("<Key>", self.on_key_press)
        
        # Setup background music
        self.setup_background_music()
        
        # Load favorites
        self.load_favorites()
        
        # Draw initial screen
        self.draw_current_screen()
        
        # Start audio monitoring
        self.monitor_audio()
    
    def load_screen_images(self):
        """Load all screen images from images folder."""
        image_files = {
            "start": "Start Page.png",
            "menu": "Menu Page.png", 
            "search_name": "Search Page Name.png",
            "search_type": "Search Page Type.png",
            "search_results": "Search Page Result.png",
            "favorites": "Favorites Page.png",
            "compare": "Compare Page.png",
            "loading": "Loading Page.png",
            "no_compare": "No Compare.png",
            "no_favorites": "No Favorites.png"
        }
        
        images_folder = "images"
        if not os.path.exists(images_folder):
            print(f"ERROR: '{images_folder}' folder not found!")
            print("Creating placeholder images...")
            self.create_placeholder_images()
            return
        
        print(f"Loading images from '{images_folder}' folder...")
        
        for screen_name, filename in image_files.items():
            filepath = os.path.join(images_folder, filename)
            try:
                if os.path.exists(filepath):
                    img = Image.open(filepath)
                    if img.size != (SCREEN_WIDTH, SCREEN_HEIGHT):
                        img = img.resize((SCREEN_WIDTH, SCREEN_HEIGHT), Image.Resampling.LANCZOS)
                    
                    photo = ImageTk.PhotoImage(img)
                    self.screens[screen_name] = photo
                else:
                    self.create_placeholder(screen_name)
                    
            except Exception as e:
                print(f"Error loading {filename}: {e}")
                self.create_placeholder(screen_name)
    
    def create_placeholder(self, screen_name):
        """Create placeholder image."""
        img = Image.new('RGB', (SCREEN_WIDTH, SCREEN_HEIGHT), color=(50, 50, 100))
        draw = ImageDraw.Draw(img)
        draw.text((50, 50), f"Screen: {screen_name}", fill=(255, 255, 255))
        draw.text((50, 100), f"images/{screen_name.replace('_', ' ')}.png", fill=(255, 200, 200))
        photo = ImageTk.PhotoImage(img)
        self.screens[screen_name] = photo
    
    def create_placeholder_images(self):
        """Create all placeholder images."""
        image_files = {
            "start": "Start Page.png",
            "menu": "Menu Page.png", 
            "search_name": "Search Page Name.png",
            "search_type": "Search Page Type.png",
            "search_results": "Search Page Result.png",
            "favorites": "Favorites Page.png",
            "compare": "Compare Page.png",
            "loading": "Loading Page.png",
            "no_compare": "No Compare.png",
            "no_favorites": "No Favorites.png"
        }
        for screen_name in image_files.keys():
            self.create_placeholder(screen_name)
    
    def draw_current_screen(self):
        """Draw the current screen."""
        self.canvas.delete("all")
        
        if self.current_screen in self.screens:
            self.canvas.create_image(0, 0, anchor="nw", image=self.screens[self.current_screen])
        
        if self.current_screen in ["search_name", "search_type"] and self.search_query:
            self.draw_search_query()
        
        if self.current_screen == "search_results" and self.selected_pokemon:
            self.draw_pokemon_info()
        
        if self.current_screen == "compare" and len(self.compare_pokemon) >= 2:
            self.draw_compare_info()
        
        if self.current_screen == "favorites":
            self.draw_favorites_list()
    
    def draw_search_query(self):
        """Draw search query text box."""
        if self.current_screen == "search_name":
            key = "search_name_input"
        else:
            key = "search_type_input"
        
        if key in BUTTON_COORDS:
            x1, y1, x2, y2 = BUTTON_COORDS[key]
            self.canvas.create_rectangle(x1, y1, x2, y2, fill="white", outline="black", width=2)
            
            text_x = (x1 + x2) // 2
            text_y = (y1 + y2) // 2
            self.canvas.create_text(text_x, text_y, text=self.search_query, 
                                   font=("Arial", 20, "bold"), fill="black")
    
    def draw_pokemon_info(self):
        """Draw Pokémon information on results page."""
        pokemon = self.selected_pokemon
        
        sprite_keys = ["results_sprite", "search_results_pokemon_sprite_output_box"]
        sprite_coords = None
        for key in sprite_keys:
            if key in BUTTON_COORDS:
                sprite_coords = BUTTON_COORDS[key]
                break
        
        if sprite_coords:
            x1, y1, x2, y2 = sprite_coords
            sprite = self.load_sprite_image(pokemon.get("sprite_url"))
            if sprite:
                center_x = (x1 + x2) // 2
                center_y = (y1 + y2) // 2
                self.canvas.create_image(center_x, center_y, image=sprite, anchor="center")
        
        info_keys = ["results_info", "search_results_information"]
        info_coords = None
        for key in info_keys:
            if key in BUTTON_COORDS:
                info_coords = BUTTON_COORDS[key]
                break
        
        if info_coords:
            self.draw_pokemon_basic_info(pokemon, info_coords)
        
        battle_keys = ["results_battle", "search_results_battle_stats"]
        battle_coords = None
        for key in battle_keys:
            if key in BUTTON_COORDS:
                battle_coords = BUTTON_COORDS[key]
                break
        
        if battle_coords:
            self.draw_pokemon_stats(pokemon, battle_coords)
    
    def draw_pokemon_basic_info(self, pokemon, coords):
        """Draw basic Pokémon info."""
        x1, y1, x2, y2 = coords
        
        name_y = y1 + 20
        self.canvas.create_text(x1 + 10, name_y, anchor="nw",
                               text=f"{pokemon['name']} #{pokemon['id']}", 
                               font=("Arial", 20, "bold"), fill=rgb_to_hex(BLUE))
        
        type_y = name_y + 40
        for i, poke_type in enumerate(pokemon["types"]):
            type_color = TYPE_COLORS.get(poke_type.lower(), BLUE)
            type_width = len(poke_type) * 10 + 20
            type_x = x1 + 10 + (i * (type_width + 10))
            
            if type_x + type_width < x2 - 10:
                self.canvas.create_rectangle(type_x, type_y, type_x + type_width, type_y + 30,
                                           fill=rgb_to_hex(type_color), outline="black", width=1)
                self.canvas.create_text(type_x + type_width // 2, type_y + 15,
                                       text=poke_type, font=("Arial", 12), fill="white")
        
        stats_y = type_y + 50
        self.canvas.create_text(x1 + 10, stats_y, anchor="nw",
                               text=f"Height: {pokemon['height']}", font=("Arial", 12), fill="black")
        self.canvas.create_text(x1 + 10, stats_y + 25, anchor="nw",
                               text=f"Weight: {pokemon['weight']}", font=("Arial", 12), fill="black")
        
        abilities_y = stats_y + 60
        self.canvas.create_text(x1 + 10, abilities_y, anchor="nw",
                               text="Abilities:", font=("Arial", 12, "bold"), fill="black")
        
        for i, ability in enumerate(pokemon["abilities"][:3]):
            ability_y = abilities_y + 25 + (i * 20)
            if ability_y < y2 - 20:
                self.canvas.create_text(x1 + 20, ability_y, anchor="nw",
                                       text=f"• {ability}", font=("Arial", 12), fill="black")
    
    def draw_pokemon_stats(self, pokemon, coords):
        """Draw Pokémon stats with bars."""
        x1, y1, x2, y2 = coords
        
        self.canvas.create_text(x1 + 10, y1 + 10, anchor="nw",
                               text="Base Stats", font=("Arial", 20, "bold"), fill=rgb_to_hex(RED))
        
        primary_type = pokemon["types"][0].lower()
        stat_color = TYPE_COLORS.get(primary_type, BLUE)
        
        stats = [
            ("HP", pokemon["hp"]),
            ("Attack", pokemon["attack"]),
            ("Defense", pokemon["defense"]),
            ("Sp. Atk", pokemon["special_attack"]),
            ("Sp. Def", pokemon["special_defense"]),
            ("Speed", pokemon["speed"])
        ]
        
        stat_y = y1 + 60
        for i, (stat_name, value) in enumerate(stats):
            current_y = stat_y + (i * 50)
            self.draw_stat_bar(x1 + 10, current_y, stat_name, value, rgb_to_hex(stat_color))
    
    def draw_stat_bar(self, x, y, label, value, color=None):
        """Draw a stat bar."""
        bar_width = 180
        bar_height = 20
        
        self.canvas.create_text(x, y, anchor="nw",
                               text=f"{label}: {value}", font=("Arial", 12, "bold"), fill="black")
        
        self.canvas.create_rectangle(x, y + 25, x + bar_width, y + 25 + bar_height,
                                    fill=rgb_to_hex(GRAY), outline="black", width=1)
        
        fill_width = int((value / 255) * bar_width)
        if not color:
            color = {
                "HP": rgb_to_hex(RED), "Attack": "#FF8C00", "Defense": rgb_to_hex(BLUE), 
                "Speed": rgb_to_hex(PURPLE), "Sp. Atk": rgb_to_hex(PURPLE), "Sp. Def": "#009696"
            }.get(label, rgb_to_hex(GREEN))
        
        self.canvas.create_rectangle(x, y + 25, x + fill_width, y + 25 + bar_height,
                                    fill=color, outline="black", width=1)
    
    def draw_compare_info(self):
        """Draw comparison screen."""
        if len(self.compare_pokemon) < 2:
            return
        
        poke1, poke2 = self.compare_pokemon
        
        sprite1_keys = ["compare_sprite1", "compare_pokemon_sprite_one"]
        sprite2_keys = ["compare_sprite2", "compare_pokemon_sprite_two"]
        
        sprite1_coords = None
        sprite2_coords = None
        
        for key in sprite1_keys:
            if key in BUTTON_COORDS:
                sprite1_coords = BUTTON_COORDS[key]
                break
        
        for key in sprite2_keys:
            if key in BUTTON_COORDS:
                sprite2_coords = BUTTON_COORDS[key]
                break
        
        if sprite1_coords and sprite2_coords:
            s1_x1, s1_y1, s1_x2, s1_y2 = sprite1_coords
            s2_x1, s2_y1, s2_x2, s2_y2 = sprite2_coords
            
            self.canvas.create_text((s1_x1 + s1_x2) // 2, s1_y1 - 20,
                                   text=poke1["name"], font=("Arial", 14), fill=rgb_to_hex(BLUE))
            self.canvas.create_text((s2_x1 + s2_x2) // 2, s2_y1 - 20,
                                   text=poke2["name"], font=("Arial", 14), fill=rgb_to_hex(BLUE))
            
            sprite1 = self.load_sprite_image(poke1.get("sprite_url"))
            sprite2 = self.load_sprite_image(poke2.get("sprite_url"))
            
            if sprite1:
                self.canvas.create_image((s1_x1 + s1_x2) // 2, (s1_y1 + s1_y2) // 2, image=sprite1, anchor="center")
            if sprite2:
                self.canvas.create_image((s2_x1 + s2_x2) // 2, (s2_y1 + s2_y2) // 2, image=sprite2, anchor="center")
            
            self.draw_comparison_stats(poke1, poke2)
    
    def draw_comparison_stats(self, poke1, poke2):
        """Draw comparison stats."""
        output_keys = ["compare_output", "compare_battle_stats_output_box"]
        output_coords = None
        
        for key in output_keys:
            if key in BUTTON_COORDS:
                output_coords = BUTTON_COORDS[key]
                break
        
        if output_coords:
            x1, y1, x2, y2 = output_coords
            
            self.canvas.create_rectangle(x1, y1, x2, y2, 
                                        fill=rgb_to_hex(LIGHT_GRAY), outline="black", width=2)
            
            stats = [
                ("HP", poke1["hp"], poke2["hp"]),
                ("Attack", poke1["attack"], poke2["attack"]),
                ("Defense", poke1["defense"], poke2["defense"]),
                ("Sp. Atk", poke1["special_attack"], poke2["special_attack"]),
                ("Sp. Def", poke1["special_defense"], poke2["special_defense"]),
                ("Speed", poke1["speed"], poke2["speed"])
            ]
            
            type1 = poke1["types"][0].lower()
            type2 = poke2["types"][0].lower()
            color1 = rgb_to_hex(TYPE_COLORS.get(type1, BLUE))
            color2 = rgb_to_hex(TYPE_COLORS.get(type2, BLUE))
            
            stat_y = y1 + 10
            for i, (stat_name, val1, val2) in enumerate(stats):
                current_y = stat_y + (i * 22)
                
                self.canvas.create_text(x1 + 10, current_y, anchor="nw",
                                       text=stat_name, font=("Arial", 12), fill="black")
                
                self.canvas.create_text(x1 + 100, current_y, anchor="nw",
                                       text=str(val1), font=("Arial", 12), fill="black")
                self.draw_small_bar(x1 + 135, current_y + 2, val1, color1)
                
                self.canvas.create_text(x1 + 310, current_y, anchor="nw",
                                       text=str(val2), font=("Arial", 12), fill="black")
                self.draw_small_bar(x1 + 345, current_y + 2, val2, color2)
    
    def draw_small_bar(self, x, y, value, color):
        """Draw small comparison bar."""
        bar_width = 60
        bar_height = 8
        fill_width = int((value / 255) * bar_width)
        
        self.canvas.create_rectangle(x, y, x + bar_width, y + bar_height,
                                    fill=rgb_to_hex(GRAY), outline="")
        self.canvas.create_rectangle(x, y, x + fill_width, y + bar_height,
                                    fill=color, outline="")
    
    def draw_favorites_list(self):
        """Draw favorites list with scrollbar."""
        output_keys = ["favorites_output", "favorites_favorites_ioutput_box"]
        output_coords = None
        
        for key in output_keys:
            if key in BUTTON_COORDS:
                output_coords = BUTTON_COORDS[key]
                break
        
        if output_coords:
            x1, y1, x2, y2 = output_coords
            
            self.canvas.create_rectangle(x1, y1, x2, y2, fill="white", outline="black", width=2)
            
            if not self.favorites:
                self.canvas.create_text((x1 + x2) // 2, (y1 + y2) // 2,
                                       text="No favorites yet!", font=("Arial", 14), fill="black")
                return
            
            box_width = x2 - x1
            box_height = y2 - y1
            
            card_height = 100
            card_spacing = 10
            content_height = len(self.favorites) * (card_height + card_spacing) + 30
            
            if content_height > box_height:
                self.max_scroll_offset = content_height - box_height + 30
            else:
                self.max_scroll_offset = 0
                self.favorites_scroll_offset = 0
            
            for i, pokemon in enumerate(self.favorites):
                card_y = y1 + 15 + (i * (card_height + card_spacing)) - self.favorites_scroll_offset
                
                if card_y + card_height > y1 and card_y < y2:
                    self.draw_favorite_card(pokemon, x1 + 20, card_y, box_width - 40)
            
            if content_height > box_height:
                self.draw_scrollbar(x1, y1, x2, y2, content_height)
    
    def draw_favorite_card(self, pokemon, x, y, width):
        """Draw a single favorite card."""
        card_height = 100
        
        self.canvas.create_rectangle(x, y, x + width, y + card_height,
                                    fill=rgb_to_hex(LIGHT_GRAY), outline="black", width=1)
        
        self.canvas.create_text(x + 10, y + 10, anchor="nw",
                               text=f"{pokemon['name']} #{pokemon['id']}", 
                               font=("Arial", 14, "bold"), fill=rgb_to_hex(BLUE))
        
        type_y = y + 40
        types = pokemon["type_str"].split("/")
        
        badge_x = x + 10
        for t in types:
            type_text = t.upper()[:8]
            badge_width = min(100, len(type_text) * 10 + 20)
            type_color = TYPE_COLORS.get(t.lower(), BLUE)
            
            self.canvas.create_rectangle(badge_x, type_y, badge_x + badge_width, type_y + 24,
                                       fill=rgb_to_hex(type_color), outline="black", width=1)
            self.canvas.create_text(badge_x + badge_width // 2, type_y + 12,
                                   text=type_text, font=("Arial", 10), fill="white")
            badge_x += badge_width + 8
        
        button_y = y + card_height - 35
        button_width = 70
        button_height = 26
        
        view_x = x + 5
        self.canvas.create_rectangle(view_x, button_y, view_x + button_width, button_y + button_height,
                                    fill=rgb_to_hex(GREEN), outline="black", width=1)
        self.canvas.create_text(view_x + button_width // 2, button_y + button_height // 2,
                               text="View", font=("Arial", 10), fill="white")
        
        cry_x = view_x + button_width + 5
        self.canvas.create_rectangle(cry_x, button_y, cry_x + button_width, button_y + button_height,
                                    fill=rgb_to_hex(BLUE), outline="black", width=1)
        self.canvas.create_text(cry_x + button_width // 2, button_y + button_height // 2,
                               text="Play Cry", font=("Arial", 10), fill="white")
        
        remove_x = cry_x + button_width + 5
        self.canvas.create_rectangle(remove_x, button_y, remove_x + button_width, button_y + button_height,
                                    fill=rgb_to_hex(RED), outline="black", width=1)
        self.canvas.create_text(remove_x + button_width // 2, button_y + button_height // 2,
                               text="Remove", font=("Arial", 10), fill="white")
    
    def draw_scrollbar(self, x1, y1, x2, y2, content_height):
        """Draw scrollbar."""
        scrollbar_width = 12
        scrollbar_x = x2 - scrollbar_width - 5
        box_height = y2 - y1
        
        visible_ratio = box_height / content_height
        scrollbar_thumb_height = max(30, int(box_height * visible_ratio))
        
        max_scroll = content_height - box_height + 30
        if max_scroll <= 0:
            return
            
        scroll_ratio = self.favorites_scroll_offset / max_scroll
        scrollbar_thumb_y = y1 + (scroll_ratio * (box_height - scrollbar_thumb_height))
        
        self.canvas.create_rectangle(scrollbar_x, y1, scrollbar_x + scrollbar_width, y2,
                                    fill=rgb_to_hex((200, 200, 200)), 
                                    outline=rgb_to_hex((150, 150, 150)), width=1)
        
        self.canvas.create_rectangle(scrollbar_x, scrollbar_thumb_y,
                                    scrollbar_x + scrollbar_width, scrollbar_thumb_y + scrollbar_thumb_height,
                                    fill=rgb_to_hex((100, 100, 100)), outline="black", width=1)
    
    def load_sprite_image(self, url):
        """Load and cache Pokémon sprite."""
        if not url:
            return None
        
        if url in image_cache:
            return image_cache[url]
        
        try:
            response = requests.get(url, timeout=5)
            img = Image.open(io.BytesIO(response.content))
            img = img.resize((100, 100), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            image_cache[url] = photo
            return photo
        except:
            return None
    
    # ========== API FUNCTIONS ==========
    
    def fetch_pokemon_from_api(self, identifier):
        """Fetch Pokémon data from API."""
        try:
            cache_key = str(identifier).lower()
            if cache_key in pokemon_cache:
                return pokemon_cache[cache_key]
            
            print(f"Fetching Pokémon: {identifier}")
            
            url = f"https://pokeapi.co/api/v2/pokemon/{identifier}"
            response = requests.get(url, timeout=10)
            
            # If the response is not successful, try with a different ID
            if response.status_code != 200:
                print(f"Failed to fetch Pokémon {identifier}, status code: {response.status_code}")
                return None
            
            data = response.json()
            
            # Extract Pokémon data
            pokemon = {
                "id": data["id"],
                "name": data["name"].title(),
                "types": [t["type"]["name"].title() for t in data["types"]],
                "type_str": "/".join([t["type"]["name"].title() for t in data["types"]]),
                "hp": data["stats"][0]["base_stat"],
                "attack": data["stats"][1]["base_stat"],
                "defense": data["stats"][2]["base_stat"],
                "special_attack": data["stats"][3]["base_stat"],
                "special_defense": data["stats"][4]["base_stat"],
                "speed": data["stats"][5]["base_stat"],
                "height": f"{data['height'] / 10:.1f} m",
                "weight": f"{data['weight'] / 10:.1f} kg",
                "abilities": [a["ability"]["name"].replace("-", " ").title() for a in data["abilities"]],
                "sprite_url": data["sprites"]["front_default"],
                "cry_url": data["cries"].get("latest") or data["cries"].get("legacy", "")
            }
            
            # Cache the result
            pokemon_cache[cache_key] = pokemon
            pokemon_cache[str(pokemon["id"])] = pokemon
            pokemon_cache[pokemon["name"].lower()] = pokemon
            
            return pokemon
            
        except requests.RequestException as e:
            print(f"Error fetching Pokémon {identifier}: {e}")
            return None
        except (KeyError, IndexError) as e:
            print(f"Error parsing Pokémon data for {identifier}: {e}")
            return None
    
    def fetch_pokemon_by_type(self, pokemon_type):
        """Fetch Pokémon by type."""
        try:
            url = f"https://pokeapi.co/api/v2/type/{pokemon_type.lower()}"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            pokemon_list = data["pokemon"]
            
            if pokemon_list:
                random_pokemon = random.choice(pokemon_list)
                pokemon_name = random_pokemon["pokemon"]["name"]
                return self.fetch_pokemon_from_api(pokemon_name)
            
        except requests.RequestException:
            pass
        
        return None
    
    def search_pokemon(self, query):
        """Search for a Pokémon."""
        query = query.strip()
        if not query:
            return False
        
        self.current_screen = "loading"
        self.draw_current_screen()
        self.root.update()
        
        pokemon = self.fetch_pokemon_from_api(query)
        
        if not pokemon:
            pokemon = self.fetch_pokemon_by_type(query)
        
        if pokemon:
            self.selected_pokemon = pokemon
            
            cry_duration = self.play_pokemon_cry(str(pokemon["id"]))
            if cry_duration > 0:
                self.cry_playing = True
                self.cry_end_time = time.time() + cry_duration
            
            self.current_screen = "search_results"
            self.draw_current_screen()
            return True
        
        self.current_screen = "search_name"
        self.draw_current_screen()
        return False
    
    def search_random(self):
        """Search for a truly random Pokémon with multiple fallback strategies."""
        print("RANDOM POKÉMON SEARCH INITIATED")
        
        # List of reliable Pokémon that are known to work
        reliable_pokemon_ids = [
            25, 1, 4, 7, 10, 16, 19, 21, 25, 35, 39, 41, 52, 54, 60, 66, 72, 74, 
            81, 84, 86, 90, 92, 95, 98, 102, 104, 108, 109, 111, 113, 114, 115,
            120, 122, 123, 124, 125, 126, 127, 128, 129, 131, 133, 134, 135, 136,
            137, 138, 140, 142, 143, 144, 145, 146, 147, 148, 149, 150
        ]
        
        pokemon = None
        
        # Strategy 1: Try a truly random ID (1-1025)
        random_id = random.randint(1, 1025)
        print(f"Trying random ID: {random_id}")
        pokemon = self.fetch_pokemon_from_api(random_id)
        
        # Strategy 2: If random ID fails, try from reliable list
        if not pokemon:
            print("Random ID failed, trying reliable Pokémon...")
            for poke_id in random.sample(reliable_pokemon_ids, len(reliable_pokemon_ids)):
                pokemon = self.fetch_pokemon_from_api(poke_id)
                if pokemon:
                    break
        
        # Strategy 3: Try by type as last resort
        if not pokemon:
            print("Trying random type...")
            random_type = random.choice(list(TYPE_COLORS.keys()))
            pokemon = self.fetch_pokemon_by_type(random_type)
        
        if pokemon:
            print(f"FOUND RANDOM POKÉMON: {pokemon['name']}")
            self.selected_pokemon = pokemon
            
            # Play cry
            cry_duration = self.play_pokemon_cry(str(pokemon["id"]))
            if cry_duration > 0:
                self.cry_playing = True
                self.cry_end_time = time.time() + cry_duration
            
            # Go to results page
            self.current_screen = "search_results"
            self.draw_current_screen()
            return True
        
        print("FAILED TO FIND RANDOM POKÉMON")
        # Fallback to Pikachu if everything fails
        pokemon = self.fetch_pokemon_from_api(25)
        if pokemon:
            self.selected_pokemon = pokemon
            self.current_screen = "search_results"
            self.draw_current_screen()
            return True
        
        return False
    
    # ========== AUDIO FUNCTIONS ==========
    
    def setup_background_music(self):
        """Setup background music that loops forever."""
        try:
            music_files = [
                "Pokemon_Ruby_Sapphire_Emerald-_Littleroot_Town_128k.mp3",
                "background_music.mp3",
                "music.mp3"
            ]
            
            for music_file in music_files:
                if os.path.exists(music_file):
                    try:
                        pygame.mixer.music.load(music_file)
                        pygame.mixer.music.set_volume(0.3)
                        pygame.mixer.music.play(-1)
                        self.music_playing = True
                        print(f"Playing background music: {music_file}")
                        return
                    except Exception as e:
                        print(f"Could not load {music_file}: {e}")
                        continue
            
            self.create_fallback_music()
            
        except Exception as e:
            print(f"Error setting up background music: {e}")
            self.create_fallback_music()
    
    def create_fallback_music(self):
        """Create fallback music."""
        try:
            sample_rate = 22050
            duration = 5.0
            
            n_samples = int(round(duration * sample_rate))
            buf = np.zeros((n_samples, 2), dtype=np.int16)
            max_sample = 2**(16 - 1) - 1
            
            for s in range(n_samples):
                t = float(s) / sample_rate
                
                freq1 = 440.0
                freq2 = 523.25
                freq3 = 659.25
                
                cycle_pos = t % 1.5
                if cycle_pos < 0.5:
                    freq = freq1
                elif cycle_pos < 1.0:
                    freq = freq2
                else:
                    freq = freq3
                
                wave = max_sample * 0.15 * np.sin(2.0 * np.pi * freq * t)
                buf[s][0] = wave
                buf[s][1] = wave
            
            sound = pygame.sndarray.make_sound(buf)
            sound.set_volume(0.05)
            sound.play(-1)
            self.music_playing = True
            print("Playing fallback background music")
            
        except Exception as e:
            print(f"Could not create fallback music: {e}")
    
    def play_pokemon_cry(self, pokemon_id_or_name):
        """Play Pokémon cry and pause music, will resume automatically."""
        try:
            if pokemon_id_or_name in sound_cache:
                sound = sound_cache[pokemon_id_or_name]
            else:
                if self.selected_pokemon and str(self.selected_pokemon["id"]) == str(pokemon_id_or_name):
                    pokemon = self.selected_pokemon
                else:
                    pokemon = self.fetch_pokemon_from_api(pokemon_id_or_name)
                    
                if not pokemon or not pokemon.get("cry_url"):
                    return 0
                
                audio_response = requests.get(pokemon["cry_url"], timeout=5)
                audio_data = io.BytesIO(audio_response.content)
                
                sound = pygame.mixer.Sound(audio_data)
                sound.set_volume(0.5)
                sound_cache[pokemon_id_or_name] = sound
            
            if pygame.mixer.music.get_busy():
                pygame.mixer.music.pause()
                self.music_playing = False
            
            sound.play()
            
            return sound.get_length()
            
        except Exception as e:
            print(f"Error playing Pokémon cry: {e}")
            if not self.music_playing:
                pygame.mixer.music.unpause()
                self.music_playing = True
            return 0
    
    def monitor_audio(self):
        """Monitor audio to resume music after cries."""
        if self.cry_playing and time.time() >= self.cry_end_time:
            self.cry_playing = False
            if not self.music_playing:
                pygame.mixer.music.unpause()
                self.music_playing = True
        
        self.root.after(100, self.monitor_audio)
    
    # ========== EVENT HANDLERS ==========
    
    def on_canvas_click(self, event):
        """Handle canvas clicks."""
        mouse_pos = (event.x, event.y)
        current_screen = self.current_screen
        
        # IMPROVED RANDOM BUTTON HANDLING
        if current_screen == "search_name":
            # Check all possible random button coordinates for search_name page
            random_keys = ["search_name_random", "search_name_random_pokemon"]
            for key in random_keys:
                if key in BUTTON_COORDS:
                    x1, y1, x2, y2 = BUTTON_COORDS[key]
                    if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                        print("RANDOM POKÉMON BUTTON CLICKED ON SEARCH NAME PAGE")
                        self.search_random()
                        return
        
        elif current_screen == "search_type":
            # Check all possible random button coordinates for search_type page
            random_keys = ["search_type_random", "search_type_random_pokemon"]
            for key in random_keys:
                if key in BUTTON_COORDS:
                    x1, y1, x2, y2 = BUTTON_COORDS[key]
                    if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                        print("RANDOM POKÉMON BUTTON CLICKED ON SEARCH TYPE PAGE")
                        self.search_random()
                        return
        
        # Handle other clicks
        for key, coords in BUTTON_COORDS.items():
            if is_button_for_screen(key, current_screen) and is_click_in_area(mouse_pos, coords):
                
                # ===== START PAGE =====
                if current_screen == "start":
                    if "start" in key:
                        self.current_screen = "menu"
                        self.draw_current_screen()
                        return
                
                # ===== MENU PAGE =====
                elif current_screen == "menu":
                    if "back" in key:
                        self.current_screen = "start"
                        self.draw_current_screen()
                        return
                    elif "search" in key:
                        self.current_screen = "search_name"
                        self.search_query = ""
                        self.selected_pokemon = None
                        self.draw_current_screen()
                        return
                    elif "favorites" in key:
                        if not self.favorites:
                            self.current_screen = "no_favorites"
                        else:
                            self.current_screen = "favorites"
                        self.draw_current_screen()
                        return
                
                # ===== SEARCH NAME PAGE =====
                elif current_screen == "search_name":
                    if "home" in key:
                        self.current_screen = "start"
                        self.search_query = ""
                        self.selected_pokemon = None
                        self.draw_current_screen()
                        return
                    elif "back" in key:
                        self.current_screen = "menu"
                        self.search_query = ""
                        self.selected_pokemon = None
                        self.draw_current_screen()
                        return
                    elif "search" in key and not ("input" in key or "name_input" in key or "type_button" in key):
                        if self.search_query:
                            self.search_pokemon(self.search_query)
                        else:
                            self.draw_current_screen()
                        return
                    elif "type_button" in key or ("search_type" in key and "button" in key):
                        self.current_screen = "search_type"
                        self.search_query = ""
                        self.selected_pokemon = None
                        self.draw_current_screen()
                        return
                    elif "add_favorites" in key or "add_fav" in key:
                        if self.selected_pokemon:
                            self.add_to_favorites()
                        self.draw_current_screen()
                        return
                    elif "compare" in key:
                        if not self.selected_pokemon:
                            self.current_screen = "no_compare"
                        else:
                            if self.add_to_compare():
                                if len(self.compare_pokemon) == 2:
                                    self.current_screen = "compare"
                        self.draw_current_screen()
                        return
                    elif "play_cry" in key:
                        if self.selected_pokemon:
                            cry_duration = self.play_pokemon_cry(str(self.selected_pokemon["id"]))
                            if cry_duration > 0:
                                self.cry_playing = True
                                self.cry_end_time = time.time() + cry_duration
                        self.draw_current_screen()
                        return
                
                # ===== SEARCH TYPE PAGE =====
                elif current_screen == "search_type":
                    if "home" in key:
                        self.current_screen = "start"
                        self.search_query = ""
                        self.selected_pokemon = None
                        self.draw_current_screen()
                        return
                    elif "back" in key:
                        self.current_screen = "menu"
                        self.search_query = ""
                        self.selected_pokemon = None
                        self.draw_current_screen()
                        return
                    elif "name_button" in key or ("search_name" in key and "button" in key):
                        self.current_screen = "search_name"
                        self.search_query = ""
                        self.selected_pokemon = None
                        self.draw_current_screen()
                        return
                    elif "search" in key and not ("input" in key or "type_input" in key or "name_button" in key):
                        if self.search_query:
                            self.search_pokemon(self.search_query)
                        else:
                            self.draw_current_screen()
                        return
                    elif "add_to_favorites" in key or "add_favorites" in key or "add_fav" in key:
                        if self.selected_pokemon:
                            self.add_to_favorites()
                        self.draw_current_screen()
                        return
                    elif "compare" in key:
                        if not self.selected_pokemon:
                            self.current_screen = "no_compare"
                        else:
                            if self.add_to_compare():
                                if len(self.compare_pokemon) == 2:
                                    self.current_screen = "compare"
                        self.draw_current_screen()
                        return
                    elif "play_cry" in key:
                        if self.selected_pokemon:
                            cry_duration = self.play_pokemon_cry(str(self.selected_pokemon["id"]))
                            if cry_duration > 0:
                                self.cry_playing = True
                                self.cry_end_time = time.time() + cry_duration
                        self.draw_current_screen()
                        return
                
                # ===== SEARCH RESULTS PAGE =====
                elif current_screen == "search_results":
                    if "home" in key:
                        self.current_screen = "start"
                        self.search_query = ""
                        self.selected_pokemon = None
                        self.draw_current_screen()
                        return
                    elif "back" in key:
                        self.current_screen = "search_name"
                        self.search_query = ""
                        self.draw_current_screen()
                        return
                    elif "add_fav" in key or "add_to_favorites" in key or "add_favorites" in key:
                        if self.selected_pokemon:
                            self.add_to_favorites()
                        self.draw_current_screen()
                        return
                    elif "play_cry" in key:
                        if self.selected_pokemon:
                            cry_duration = self.play_pokemon_cry(str(self.selected_pokemon["id"]))
                            if cry_duration > 0:
                                self.cry_playing = True
                                self.cry_end_time = time.time() + cry_duration
                        self.draw_current_screen()
                        return
                    elif "compare" in key:
                        if self.selected_pokemon:
                            if self.add_to_compare():
                                if len(self.compare_pokemon) == 2:
                                    self.current_screen = "compare"
                        self.draw_current_screen()
                        return
                
                # ===== FAVORITES PAGE =====
                elif current_screen == "favorites":
                    if "home" in key:
                        self.current_screen = "start"
                        self.selected_pokemon = None
                        self.draw_current_screen()
                        return
                    elif "back" in key:
                        self.current_screen = "menu"
                        self.selected_pokemon = None
                        self.draw_current_screen()
                        return
                
                # ===== COMPARE PAGE =====
                elif current_screen == "compare":
                    if "home" in key:
                        self.current_screen = "start"
                        self.selected_pokemon = None
                        self.compare_pokemon = []
                        self.draw_current_screen()
                        return
                    elif "back" in key:
                        self.current_screen = "search_results"
                        self.compare_pokemon = []
                        self.draw_current_screen()
                        return
                
                # ===== NO PAGES =====
                elif current_screen in ["no_favorites", "no_compare", "loading"]:
                    if "home" in key:
                        self.current_screen = "start"
                        self.selected_pokemon = None
                        self.draw_current_screen()
                        return
                    elif "back" in key:
                        self.current_screen = "menu"
                        self.selected_pokemon = None
                        self.draw_current_screen()
                        return
    
    def on_mouse_wheel(self, event):
        """Handle mouse wheel for scrolling."""
        if self.current_screen == "favorites" and self.favorites:
            scroll_amount = 60
            self.favorites_scroll_offset -= event.delta * scroll_amount // 120
            self.favorites_scroll_offset = max(0, min(self.favorites_scroll_offset, self.max_scroll_offset))
            self.draw_current_screen()
    
    def on_key_press(self, event):
        """Handle keyboard input."""
        if self.current_screen in ["search_name", "search_type"]:
            if event.keysym == "BackSpace":
                self.search_query = self.search_query[:-1]
            elif event.keysym == "Return":
                if self.search_query:
                    self.search_pokemon(self.search_query)
            elif event.keysym == "Escape":
                self.current_screen = "menu"
            elif event.keysym not in ["Shift_L", "Shift_R", "Caps_Lock"]:
                if event.char:
                    self.search_query += event.char
            
            self.draw_current_screen()
    
    # ========== FAVORITES AND COMPARE FUNCTIONS ==========
    
    def add_to_favorites(self):
        """Add to favorites."""
        if self.selected_pokemon:
            for fav in self.favorites:
                if fav["id"] == self.selected_pokemon["id"]:
                    return False
            
            self.favorites.append(self.selected_pokemon)
            self.save_favorites()
            self.calculate_max_scroll()
            return True
        return False
    
    def remove_from_favorites(self, pokemon_id):
        """Remove from favorites."""
        self.favorites = [p for p in self.favorites if p["id"] != pokemon_id]
        self.save_favorites()
        self.calculate_max_scroll()
    
    def add_to_compare(self):
        """Add to compare."""
        if self.selected_pokemon and len(self.compare_pokemon) < 2:
            if self.selected_pokemon not in self.compare_pokemon:
                self.compare_pokemon.append(self.selected_pokemon)
                return True
        return False
    
    def calculate_max_scroll(self):
        """Calculate max scroll."""
        if not self.favorites:
            self.max_scroll_offset = 0
            return
        
        output_keys = ["favorites_output", "favorites_favorites_ioutput_box"]
        output_coords = None
        for key in output_keys:
            if key in BUTTON_COORDS:
                output_coords = BUTTON_COORDS[key]
                break
        
        if output_coords:
            x1, y1, x2, y2 = output_coords
            box_height = y2 - y1
            
            card_height = 100
            card_spacing = 10
            
            total_height = len(self.favorites) * (card_height + card_spacing) + 30
            
            if total_height > box_height:
                self.max_scroll_offset = total_height - box_height + 30
            else:
                self.max_scroll_offset = 0
    
    def save_favorites(self):
        """Save favorites."""
        try:
            with open("favorites.json", "w") as f:
                json.dump([{"id": p["id"], "name": p["name"]} for p in self.favorites], f, indent=2)
        except:
            pass
    
    def load_favorites(self):
        """Load favorites."""
        try:
            if os.path.exists("favorites.json"):
                with open("favorites.json", "r") as f:
                    favorites_data = json.load(f)
                
                self.favorites = []
                for fav in favorites_data:
                    pokemon = self.fetch_pokemon_from_api(fav["id"])
                    if pokemon:
                        self.favorites.append(pokemon)
        except:
            self.favorites = []
        
        self.calculate_max_scroll()

def main():
    """Main function."""
    root = tk.Tk()
    app = PokemonApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()