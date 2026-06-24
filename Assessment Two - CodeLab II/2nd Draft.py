import tkinter as tk
from tkinter import ttk, messagebox, PhotoImage
import requests
from PIL import Image, ImageTk
import io
import json
import random
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pygame  # 🔊 For sound
import threading  # For non-blocking sound playback

class PokemonExplorerApp:
    def __init__(self, root):
        """Initialize the main application"""
        self.root = root
        self.root.title("Pokemon Explorer")
        self.root.geometry("900x700")
        
        # Data storage
        self.current_pokemon = None
        self.favorites = []
        self.compare_list = []
        
        # 🔊 Sound system
        pygame.mixer.init()
        self.current_sound = None
        self.sound_enabled = tk.BooleanVar(value=True)  # Sound on by default
        self.sound_cache = {}  
        
        # Load saved favorites
        self.load_favorites()
        
        # Create main container
        self.create_menu_bar()
        self.create_notebook_tabs()
        
        # Show instructions on first run
        self.check_first_run()
    
    def create_menu_bar(self):
        """Create top menu bar"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Instructions", command=self.show_instructions)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Settings menu 
        settings_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Settings", menu=settings_menu)
        settings_menu.add_checkbutton(label="🔊 Sound Effects", 
                                       variable=self.sound_enabled,
                                       onvalue=True, 
                                       offvalue=False)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)
    
    def create_notebook_tabs(self):
        """Create tabbed interface for different sections"""
        # Create notebook (tab container)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create frames for each tab
        self.search_frame = ttk.Frame(self.notebook)
        self.compare_frame = ttk.Frame(self.notebook)
        self.favorites_frame = ttk.Frame(self.notebook)
        
        # Add tabs to notebook
        self.notebook.add(self.search_frame, text="🔍 Search")
        self.notebook.add(self.compare_frame, text="⚖️ Compare")
        self.notebook.add(self.favorites_frame, text=f"❤️ Favorites ({len(self.favorites)})")
        
        # Build each tab
        self.build_search_tab()
        self.build_compare_tab()
        self.build_favorites_tab()
    
   
    def build_search_tab(self):
        """Build the search interface"""
        # Search controls frame (top section)
        controls_frame = ttk.LabelFrame(self.search_frame, text="Search Options", padding=10)
        controls_frame.pack(fill='x', padx=10, pady=10)
        
        # Search by Name/ID
        name_frame = ttk.Frame(controls_frame)
        name_frame.pack(fill='x', pady=5)
        
        ttk.Label(name_frame, text="Name or ID:").pack(side='left', padx=5)
        self.search_entry = ttk.Entry(name_frame, width=30)
        self.search_entry.pack(side='left', padx=5)
        self.search_entry.bind('<Return>', lambda e: self.search_by_name())
        
        ttk.Button(name_frame, text="Search", 
                   command=self.search_by_name).pack(side='left', padx=5)
        
        # Search by Type
        type_frame = ttk.Frame(controls_frame)
        type_frame.pack(fill='x', pady=5)
        
        ttk.Label(type_frame, text="Type:").pack(side='left', padx=5)
        self.type_var = tk.StringVar()
        self.type_combo = ttk.Combobox(type_frame, textvariable=self.type_var, 
                                       width=28, state='readonly')
        self.type_combo['values'] = ('normal', 'fire', 'water', 'electric', 'grass', 
                                      'ice', 'fighting', 'poison', 'ground', 'flying',
                                      'psychic', 'bug', 'rock', 'ghost', 'dragon', 
                                      'dark', 'steel', 'fairy')
        self.type_combo.pack(side='left', padx=5)
        
        ttk.Button(type_frame, text="Search Type", 
                   command=self.search_by_type).pack(side='left', padx=5)
        
        # Random button
        ttk.Button(controls_frame, text="🎲 Random Pokemon", 
                   command=self.search_random).pack(pady=5)
        
        # Pokemon display frame 
        self.pokemon_display_frame = ttk.Frame(self.search_frame)
        self.pokemon_display_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Initial message
        ttk.Label(self.pokemon_display_frame, 
                  text="Search for a Pokemon to get started!",
                  font=('Arial', 12)).pack(pady=50)
    
   
    
    def search_by_name(self):
        """Search Pokemon by name or ID"""
        query = self.search_entry.get().strip().lower()
        
        if not query:
            messagebox.showwarning("Warning", "Please enter a Pokemon name or ID")
            return
        
        self.fetch_pokemon(query)
    
    def search_by_type(self):
        """Search Pokemon by type"""
        pokemon_type = self.type_var.get()
        
        if not pokemon_type:
            messagebox.showwarning("Warning", "Please select a type")
            return
        
        try:
            # Fetch all Pokemon of this type
            response = requests.get(f"https://pokeapi.co/api/v2/type/{pokemon_type}")
            response.raise_for_status()
            data = response.json()
            
            # Pick random Pokemon from this type
            pokemon_list = data['pokemon']
            random_pokemon = random.choice(pokemon_list)
            pokemon_name = random_pokemon['pokemon']['name']
            
            self.fetch_pokemon(pokemon_name)
            
        except requests.RequestException as e:
            messagebox.showerror("Error", f"Failed to fetch type data: {str(e)}")
    
    def search_random(self):
        """Fetch a random Pokemon (1-1010)"""
        random_id = random.randint(1, 1010)
        self.fetch_pokemon(str(random_id))
    
    def fetch_pokemon(self, identifier):
        """Fetch Pokemon data from API"""
        try:
            # Show loading message
            for widget in self.pokemon_display_frame.winfo_children():
                widget.destroy()
            ttk.Label(self.pokemon_display_frame, 
                      text="Loading...", 
                      font=('Arial', 12)).pack(pady=50)
            self.root.update()
            
            # Make API request
            url = f"https://pokeapi.co/api/v2/pokemon/{identifier}"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            self.current_pokemon = response.json()
            self.display_pokemon(self.current_pokemon, self.pokemon_display_frame)
            
            # 🔊 Play pokemon cry
            self.play_pokemon_cry(self.current_pokemon)
            
            messagebox.showinfo("Success", f"Found {self.current_pokemon['name'].title()}!")
            
        except requests.RequestException as e:
            for widget in self.pokemon_display_frame.winfo_children():
                widget.destroy()
            ttk.Label(self.pokemon_display_frame, 
                      text="Pokemon not found! Try another name or ID.",
                      foreground='red').pack(pady=50)
    
    
    
    def play_pokemon_cry(self, pokemon):
        """Play Pokemon cry/sound using pygame (non-blocking)"""
        if not self.sound_enabled.get():
            return  # Don't play if sound is disabled
        
        # Use threading to prevent UI blocking
        thread = threading.Thread(target=self._play_cry_thread, args=(pokemon,))
        thread.daemon = True
        thread.start()
    
    def _play_cry_thread(self, pokemon):
        """Download and play Pokemon cry in background thread"""
        try:
            pokemon_id = pokemon['id']
            
            # Check cache first
            if pokemon_id in self.sound_cache:
                self.sound_cache[pokemon_id].play()
                print(f"Playing cached cry for {pokemon['name']}")
                return
            
            # Get the cry URL from Pokemon data
            cry_url = None
            if 'cries' in pokemon:
                cry_url = pokemon['cries'].get('latest') or pokemon['cries'].get('legacy')
            
            if not cry_url:
                print(f"No cry available for {pokemon['name']}")
                return
            
            # Download the audio file
            response = requests.get(cry_url, timeout=5)
            response.raise_for_status()
            
            # Load audio into memory
            audio_data = io.BytesIO(response.content)
            
            # Stop any currently playing sound
            if self.current_sound:
                pygame.mixer.Sound.stop(self.current_sound)
            
            # Load and play the sound
            self.current_sound = pygame.mixer.Sound(audio_data)
            
            # Cache the sound
            self.sound_cache[pokemon_id] = self.current_sound
            
            # Play with adjustable volume
            self.current_sound.set_volume(0.5)  
            self.current_sound.play()
            
            print(f"🔊 Playing cry for {pokemon['name'].title()}!")
            
        except Exception as e:
            print(f"Could not play Pokemon cry: {e}")
    
    
    
    def display_pokemon(self, pokemon, parent_frame):
        """Display Pokemon information with image and stats"""
        # Clear existing widgets
        for widget in parent_frame.winfo_children():
            widget.destroy()
        
        # Create scrollable canvas
        canvas = tk.Canvas(parent_frame)
        scrollbar = ttk.Scrollbar(parent_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Main container
        main_container = ttk.Frame(scrollable_frame, padding=20)
        main_container.pack(fill='both', expand=True)
        
        # Header with name and buttons
        header_frame = ttk.Frame(main_container)
        header_frame.pack(fill='x', pady=10)
        
        name_label = ttk.Label(header_frame, 
                               text=pokemon['name'].title(), 
                               font=('Arial', 24, 'bold'))
        name_label.pack(side='left')
        
        id_label = ttk.Label(header_frame, 
                             text=f"#{str(pokemon['id']).zfill(3)}", 
                             font=('Arial', 14))
        id_label.pack(side='left', padx=10)
        
        # Action buttons 
        btn_frame = ttk.Frame(header_frame)
        btn_frame.pack(side='right')
        
        # 🔊 Play Cry Button
        ttk.Button(btn_frame, text="🔊 Play Cry", 
                   command=lambda: self.play_pokemon_cry(pokemon)).pack(side='left', padx=5)
        
        ttk.Button(btn_frame, text="❤️ Favorite", 
                   command=lambda: self.add_to_favorites(pokemon)).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="⚖️ Compare", 
                   command=lambda: self.add_to_compare(pokemon)).pack(side='left', padx=5)
        
        # Content area 
        content_frame = ttk.Frame(main_container)
        content_frame.pack(fill='both', expand=True)
        
        # Lef Column - Image and the basic info
        left_frame = ttk.Frame(content_frame, padding=10)
        left_frame.grid(row=0, column=0, sticky='nsew', padx=10)
        
        # Pokemon sprite image
        self.load_and_display_image(pokemon, left_frame)
        
        # Types
        types_frame = ttk.Frame(left_frame)
        types_frame.pack(pady=10)
        
        for poke_type in pokemon['types']:
            type_name = poke_type['type']['name']
            type_label = tk.Label(types_frame, 
                                  text=type_name.upper(), 
                                  bg=self.get_type_color(type_name),
                                  fg='white',
                                  font=('Arial', 10, 'bold'),
                                  padx=10, pady=5)
            type_label.pack(side='left', padx=5)
        
        # Physical stats
        info_frame = ttk.LabelFrame(left_frame, text="Physical Info", padding=10)
        info_frame.pack(fill='x', pady=10)
        
        ttk.Label(info_frame, text=f"Height: {pokemon['height']/10} m").pack(anchor='w')
        ttk.Label(info_frame, text=f"Weight: {pokemon['weight']/10} kg").pack(anchor='w')
        
        # Abilities
        abilities_frame = ttk.LabelFrame(left_frame, text="Abilities", padding=10)
        abilities_frame.pack(fill='x', pady=10)
        
        for ability in pokemon['abilities']:
            ability_name = ability['ability']['name'].replace('-', ' ').title()
            ttk.Label(abilities_frame, text=f"• {ability_name}").pack(anchor='w')
        
        # Right Column - Stats chart
        right_frame = ttk.Frame(content_frame, padding=10)
        right_frame.grid(row=0, column=1, sticky='nsew', padx=10)
        
        self.display_stats_chart(pokemon, right_frame)
        
        # Configure grid weights
        content_frame.columnconfigure(0, weight=1)
        content_frame.columnconfigure(1, weight=1)
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def load_and_display_image(self, pokemon, parent):
        """Load Pokemon sprite from URL and display"""
        try:
            # Get sprite URL for pixelated sprites
            sprite_url = pokemon['sprites']['front_default']
            
            if sprite_url:
                # Download image
                response = requests.get(sprite_url)
                image_data = response.content
                
                # Open with PIL
                image = Image.open(io.BytesIO(image_data))
                
                # Resize to a much larger size 
                image = image.resize((200, 200), Image.NEAREST)
                
                # Convert it to PhotoImage
                photo = ImageTk.PhotoImage(image)
                
                # Display
                img_label = tk.Label(parent, image=photo, bg='#E8F4F8')
                img_label.image = photo  
                img_label.pack(pady=10)
        except Exception as e:
            ttk.Label(parent, text="[Image unavailable]").pack(pady=10)
    
    def display_stats_chart(self, pokemon, parent):
        """Create and display stats bar chart using matplotlib"""
        stats_frame = ttk.LabelFrame(parent, text="Base Stats", padding=10)
        stats_frame.pack(fill='both', expand=True)
        
        # Prepare data
        stat_names = []
        stat_values = []
        
        stat_name_map = {
            'hp': 'HP',
            'attack': 'ATK',
            'defense': 'DEF',
            'special-attack': 'SP.ATK',
            'special-defense': 'SP.DEF',
            'speed': 'SPD'
        }
        
        for stat in pokemon['stats']:
            name = stat['stat']['name']
            stat_names.append(stat_name_map.get(name, name))
            stat_values.append(stat['base_stat'])
        
        # Get type color for bars
        primary_type = pokemon['types'][0]['type']['name']
        bar_color = self.get_type_color_hex(primary_type)
        
        # Create matplotlib figure
        fig, ax = plt.subplots(figsize=(5, 4))
        bars = ax.barh(stat_names, stat_values, color=bar_color)
        
        # Add value labels on bars
        for i, (bar, value) in enumerate(zip(bars, stat_values)):
            ax.text(value + 5, i, str(value), va='center')
        
        ax.set_xlim(0, 260)
        ax.set_xlabel('Base Stat Value')
        ax.set_title('Pokemon Stats')
        ax.grid(axis='x', alpha=0.3)
        
        # Embed in tkinter
        canvas = FigureCanvasTkAgg(fig, master=stats_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)
    
    
    
    def build_compare_tab(self):
        """Build the comparison interface"""
        # Instructions
        info_label = ttk.Label(self.compare_frame, 
                               text="Add Pokemon from the Search tab to compare them here",
                               font=('Arial', 10))
        info_label.pack(pady=10)
        
        # Container for comparison
        self.compare_container = ttk.Frame(self.compare_frame)
        self.compare_container.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.update_compare_view()
    
    def add_to_compare(self, pokemon):
        """Add Pokemon to comparison list"""
        if len(self.compare_list) >= 2:
            messagebox.showwarning("Limit Reached", 
                                   "You can only compare 2 Pokemon at a time. Remove one first.")
            return
        
        # Check if already in list
        if any(p['id'] == pokemon['id'] for p in self.compare_list):
            messagebox.showinfo("Already Added", 
                                f"{pokemon['name'].title()} is already in the comparison list")
            return
        
        self.compare_list.append(pokemon)
        self.update_compare_view()
        
        # Switch to compare tab
        self.notebook.select(1)
        
        messagebox.showinfo("Added", 
                            f"{pokemon['name'].title()} added to comparison!")
    
    def update_compare_view(self):
        """Update the comparison display"""
        # Clear existing
        for widget in self.compare_container.winfo_children():
            widget.destroy()
        
        if len(self.compare_list) == 0:
            ttk.Label(self.compare_container, 
                      text="No Pokemon selected for comparison",
                      font=('Arial', 12)).pack(pady=50)
            return
        
        if len(self.compare_list) == 1:
            ttk.Label(self.compare_container, 
                      text="Add one more Pokemon to compare",
                      font=('Arial', 12)).pack(pady=20)
            # Show single Pokemon card with the remove button
          
        
        if len(self.compare_list) == 2:
            self.display_comparison()
    
    def display_comparison(self):
        """Display side-by-side comparison of 2 Pokemon"""
        poke1, poke2 = self.compare_list[0], self.compare_list[1]
        
        # Side by side frames
        comparison_frame = ttk.Frame(self.compare_container)
        comparison_frame.pack(fill='both', expand=True)
        
        # Pokemon 1
        left_frame = ttk.LabelFrame(comparison_frame, text=poke1['name'].title(), padding=10)
        left_frame.grid(row=0, column=0, sticky='nsew', padx=5, pady=5)
        
        # Pokemon 2
        right_frame = ttk.LabelFrame(comparison_frame, text=poke2['name'].title(), padding=10)
        right_frame.grid(row=0, column=1, sticky='nsew', padx=5, pady=5)
        
        # Configure grid
        comparison_frame.columnconfigure(0, weight=1)
        comparison_frame.columnconfigure(1, weight=1)
        
        # Displays basic info for each
        
        # Stats comparison table
        stats_frame = ttk.LabelFrame(self.compare_container, text="Stats Comparison", padding=10)
        stats_frame.pack(fill='x', padx=10, pady=10)
        
        # Create table
        tree = ttk.Treeview(stats_frame, columns=('Stat', 'Pokemon1', 'Pokemon2', 'Winner'), 
                            show='headings', height=7)
        
        tree.heading('Stat', text='Stat')
        tree.heading('Pokemon1', text=poke1['name'].title())
        tree.heading('Pokemon2', text=poke2['name'].title())
        tree.heading('Winner', text='Winner')
        
        # Populate table
        for i, stat in enumerate(poke1['stats']):
            stat_name = stat['stat']['name'].replace('-', ' ').title()
            val1 = poke1['stats'][i]['base_stat']
            val2 = poke2['stats'][i]['base_stat']
            winner = poke1['name'] if val1 > val2 else poke2['name'] if val2 > val1 else 'Tie'
            
            tree.insert('', 'end', values=(stat_name, val1, val2, winner.title()))
        
        tree.pack(fill='x')
        
        # Remove buttons
        btn_frame = ttk.Frame(self.compare_container)
        btn_frame.pack(pady=10)
        
        ttk.Button(btn_frame, text=f"Remove {poke1['name'].title()}", 
                   command=lambda: self.remove_from_compare(0)).pack(side='left', padx=5)
        ttk.Button(btn_frame, text=f"Remove {poke2['name'].title()}", 
                   command=lambda: self.remove_from_compare(1)).pack(side='left', padx=5)
    
    def remove_from_compare(self, index):
        """Remove Pokemon from comparison list"""
        if 0 <= index < len(self.compare_list):
            removed = self.compare_list.pop(index)
            self.update_compare_view()
            messagebox.showinfo("Removed", f"{removed['name'].title()} removed from comparison")
    
   
    
    def build_favorites_tab(self):
        """Build the favorites display"""
        # Create scrollable canvas for grid
        canvas = tk.Canvas(self.favorites_frame)
        scrollbar = ttk.Scrollbar(self.favorites_frame, orient="vertical", command=canvas.yview)
        
        self.favorites_container = ttk.Frame(canvas)
        
        self.favorites_container.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.favorites_container, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.update_favorites_view()
    
    def add_to_favorites(self, pokemon):
        """Add or remove Pokemon from favorites"""
        # Check if already in favorites
        for i, fav in enumerate(self.favorites):
            if fav['id'] == pokemon['id']:
                # Remove from the favorites
                self.favorites.pop(i)
                self.save_favorites()
                self.update_favorites_view()
                self.update_tab_label()
                messagebox.showinfo("Removed", 
                                    f"{pokemon['name'].title()} removed from favorites")
                return
        
        # Add to the favorites
        self.favorites.append(pokemon)
        self.save_favorites()
        self.update_favorites_view()
        self.update_tab_label()
        messagebox.showinfo("Added", 
                            f"{pokemon['name'].title()} added to favorites!")
    
    def update_favorites_view(self):
        """Update favorites grid display"""
        # Clear existing
        for widget in self.favorites_container.winfo_children():
            widget.destroy()
        
        if len(self.favorites) == 0:
            ttk.Label(self.favorites_container, 
                      text="No favorites yet. Add Pokemon from the Search tab!",
                      font=('Arial', 12)).pack(pady=50)
            return
        
        # Create grid of favorite cards (4 per row)
        for i, pokemon in enumerate(self.favorites):
            row = i // 4
            col = i % 4
            
            card = self.create_favorite_card(pokemon)
            card.grid(row=row, column=col, padx=10, pady=10, sticky='nsew')
    
    def create_favorite_card(self, pokemon):
        """Create a small card for favorites grid"""
        card_frame = ttk.Frame(self.favorites_container, relief='raised', borderwidth=2)
        
        # Pokemon name
        name_label = ttk.Label(card_frame, 
                               text=pokemon['name'].title(), 
                               font=('Arial', 10, 'bold'))
        name_label.pack(pady=5)
        
        # ID
        ttk.Label(card_frame, text=f"#{str(pokemon['id']).zfill(3)}").pack()
        
        # Small sprites
        try:
            sprite_url = pokemon['sprites']['front_default']
            response = requests.get(sprite_url)
            image = Image.open(io.BytesIO(response.content))
            image = image.resize((96, 96), Image.NEAREST)
            photo = ImageTk.PhotoImage(image)
            
            img_label = tk.Label(card_frame, image=photo)
            img_label.image = photo
            img_label.pack()
        except:
            ttk.Label(card_frame, text="[No Image]").pack()
        
        # Pokemon Types
        types_text = " / ".join([t['type']['name'].title() for t in pokemon['types']])
        ttk.Label(card_frame, text=types_text, font=('Arial', 8)).pack(pady=5)
        
        # Buttons
        btn_frame = ttk.Frame(card_frame)
        btn_frame.pack(pady=5)
        
        ttk.Button(btn_frame, text="View", 
                   command=lambda: self.view_favorite(pokemon)).pack(side='left', padx=2)
        ttk.Button(btn_frame, text="🔊", 
                   command=lambda: self.play_pokemon_cry(pokemon), 
                   width=3).pack(side='left', padx=2)
        ttk.Button(btn_frame, text="Remove", 
                   command=lambda: self.add_to_favorites(pokemon)).pack(side='left', padx=2)
        
        return card_frame
    
    def view_favorite(self, pokemon):
        """View favorite Pokemon in search tab"""
        self.current_pokemon = pokemon
        self.display_pokemon(pokemon, self.pokemon_display_frame)
        self.notebook.select(0)  # Switch to the search tab
        
        # 🔊 Play cry when viewing favorite
        self.play_pokemon_cry(pokemon)
    
    def update_tab_label(self):
        """Update the favorites tab label with count"""
        self.notebook.tab(2, text=f"❤️ Favorites ({len(self.favorites)})")
    
    
    
    def save_favorites(self):
        """Save favorites to JSON file"""
        try:
            with open('data/favorites.json', 'w') as f:
                json.dump(self.favorites, f, indent=2)
        except Exception as e:
            print(f"Error saving favorites: {e}")
    
    def load_favorites(self):
        """Load favorites from JSON file"""
        try:
            with open('data/favorites.json', 'r') as f:
                self.favorites = json.load(f)
        except FileNotFoundError:
            self.favorites = []
            # Create data directory if it doesn't exist
            import os
            os.makedirs('data', exist_ok=True)
        except Exception as e:
            print(f"Error loading favorites: {e}")
            self.favorites = []
    
    
    
    def get_type_color(self, pokemon_type):
        """Get background color for Pokemon type"""
        colors = {
            'normal': '#A8A878',
            'fire': '#F08030',
            'water': '#6890F0',
            'electric': '#F8D030',
            'grass': '#78C850',
            'ice': '#98D8D8',
            'fighting': '#C03028',
            'poison': '#A040A0',
            'ground': '#E0C068',
            'flying': '#A890F0',
            'psychic': '#F85888',
            'bug': '#A8B820',
            'rock': '#B8A038',
            'ghost': '#705898',
            'dragon': '#7038F8',
            'dark': '#705848',
            'steel': '#B8B8D0',
            'fairy': '#EE99AC'
        }
        return colors.get(pokemon_type, '#777777')
    
    def get_type_color_hex(self, pokemon_type):
        """Get hex color for matplotlib charts"""
        return self.get_type_color(pokemon_type)
    
    def check_first_run(self):
        """Show instructions on first run"""
        try:
            with open('data/first_run.txt', 'r') as f:
                pass
        except FileNotFoundError:
            self.show_instructions()
            import os
            os.makedirs('data', exist_ok=True)
            with open('data/first_run.txt', 'w') as f:
                f.write('visited')
    
    def show_instructions(self):
        """Show instructions dialog"""
        instructions = """
        POKEMON EXPLORER - INSTRUCTIONS
        
        SEARCH TAB:
        • Enter a Pokemon name or ID number and click Search
        • Select a type from dropdown to find Pokemon of that type
        • Click Random to discover a random Pokemon
        • Click 🔊 to replay the Pokemon's cry/sound
        • Click ❤️ to add to favorites
        • Click ⚖️ to add to comparison
        
        COMPARE TAB:
        • Add up to 2 Pokemon to compare them side-by-side
        • View detailed stat comparisons
        • See which Pokemon wins in each category
        
        FAVORITES TAB:
        • View all your saved Pokemon
        • Click View to see details
        • Click 🔊 to hear the cry
        • Click Remove to remove from favorites
        • Favorites are saved automatically
        
        SOUND SETTINGS:
        • Use Settings > Sound Effects to toggle sounds on/off
        • Pokemon cries play automatically when searched
        • Click the 🔊 button to replay anytime
        
        TIPS:
        • Try searching for: pikachu, charizard, mewtwo
        • Type names are case-insensitive
        • Use Pokemon ID numbers (1-1010)
        • Stats are color-coded by Pokemon type
        • Sounds are cached for faster replay
        """
        
        messagebox.showinfo("How to Use Pokemon Explorer", instructions)
    
    def show_about(self):
        """Show about dialog"""
        about_text = """
        Pokemon Explorer v1.0
        
        A comprehensive Pokemon database application
        using the PokeAPI (https://pokeapi.co)
        
        Features:
        • Search by name, ID, or type
        • Pokemon cry sound effects 🔊
        • Compare Pokemon stats
        • Save favorites
        • View detailed Pokemon information
        • Type-based stat chart colors
        
        Built with Python and Tkinter
        Sound: pygame mixer
        Charts: matplotlib
        """
        messagebox.showinfo("About", about_text)




if __name__ == "__main__":
    root = tk.Tk()
    app = PokemonExplorerApp(root)
    root.mainloop()