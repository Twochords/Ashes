"""
Violence - Ashes of Creation Gear Planner
No Peace, Know Violence
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import json
import os

class ViolencePlanner:
    def __init__(self, root):
        self.root = root
        self.root.title("Violence - Ashes of Creation Gear Planner")
        self.root.geometry("1200x800")
        
        # Data storage
        self.data_file = "violence_data.json"
        self.items = []
        self.inventory = {}
        self.roadmap_items = []
        self.selected_calculator_items = []
        
        # Load data
        self.load_data()
        
        # Configure dark theme colors
        self.bg_color = "#0a0a0a"
        self.fg_color = "#e0e0e0"
        self.accent_color = "#c41e3a"
        self.accent_light = "#ff2d55"
        self.bg_dark = "#140505"
        
        self.setup_styles()
        self.create_widgets()
        
        # Auto-import recipes if none exist
        if len(self.items) == 0:
            self.auto_import_csv()
    
    def setup_styles(self):
        """Configure ttk styles for dark theme"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure colors
        style.configure('TFrame', background=self.bg_color)
        style.configure('TLabel', background=self.bg_color, foreground=self.fg_color)
        style.configure('TButton', background=self.bg_dark, foreground=self.fg_color,
                       bordercolor=self.accent_color, borderwidth=1)
        style.map('TButton', background=[('active', self.accent_color)])
        
        style.configure('Accent.TButton', background=self.accent_color, foreground='white',
                       font=('Arial', 10, 'bold'))
        style.map('Accent.TButton', background=[('active', self.accent_light)])
        
        style.configure('TNotebook', background=self.bg_color, borderwidth=0)
        style.configure('TNotebook.Tab', background=self.bg_dark, foreground=self.fg_color,
                       padding=[20, 10])
        style.map('TNotebook.Tab', background=[('selected', self.accent_color)],
                 foreground=[('selected', 'white')])
        
        self.root.configure(bg=self.bg_color)
    
    def create_widgets(self):
        """Create main UI elements"""
        # Header
        header_frame = tk.Frame(self.root, bg=self.bg_color)
        header_frame.pack(fill=tk.X, padx=20, pady=10)
        
        title_label = tk.Label(header_frame, text="Violence", 
                               font=('Arial', 32, 'bold'),
                               bg=self.bg_color, fg=self.accent_light)
        title_label.pack()
        
        subtitle_label = tk.Label(header_frame, text="No Peace, Know Violence",
                                 font=('Arial', 14),
                                 bg=self.bg_color, fg=self.fg_color)
        subtitle_label.pack()
        
        # Notebook (tabs)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Create tabs
        self.create_item_planner_tab()
        self.create_calculator_tab()
        self.create_import_tab()
    
    def create_item_planner_tab(self):
        """Create Item Planner tab"""
        tab = tk.Frame(self.notebook, bg=self.bg_color)
        self.notebook.add(tab, text="Item Planner")
        
        # Left side - Add recipe form
        left_frame = tk.Frame(tab, bg=self.bg_dark, relief=tk.RIDGE, bd=2)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        tk.Label(left_frame, text="Add Crafting Recipe", font=('Arial', 16, 'bold'),
                bg=self.bg_dark, fg=self.accent_light).pack(pady=10)
        
        # Item name
        tk.Label(left_frame, text="Item Name:", bg=self.bg_dark, fg=self.fg_color).pack(anchor=tk.W, padx=10)
        self.item_name_entry = tk.Entry(left_frame, bg=self.bg_color, fg=self.fg_color,
                                        insertbackground=self.fg_color, relief=tk.FLAT, bd=5)
        self.item_name_entry.pack(fill=tk.X, padx=10, pady=5)
        
        # Materials section
        tk.Label(left_frame, text="Required Materials:", font=('Arial', 12, 'bold'),
                bg=self.bg_dark, fg=self.fg_color).pack(anchor=tk.W, padx=10, pady=(10, 5))
        
        # Scrollable materials frame
        materials_canvas = tk.Canvas(left_frame, bg=self.bg_dark, highlightthickness=0, height=200)
        materials_scrollbar = ttk.Scrollbar(left_frame, orient=tk.VERTICAL, command=materials_canvas.yview)
        self.materials_frame = tk.Frame(materials_canvas, bg=self.bg_dark)
        
        materials_canvas.configure(yscrollcommand=materials_scrollbar.set)
        materials_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        materials_canvas.pack(fill=tk.BOTH, expand=True, padx=10)
        
        materials_canvas.create_window((0, 0), window=self.materials_frame, anchor=tk.NW)
        self.materials_frame.bind('<Configure>', lambda e: materials_canvas.configure(scrollregion=materials_canvas.bbox('all')))
        
        self.material_entries = []
        self.add_material_row()
        
        # Buttons
        btn_frame = tk.Frame(left_frame, bg=self.bg_dark)
        btn_frame.pack(pady=10)
        
        ttk.Button(btn_frame, text="+ Add Material", command=self.add_material_row).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Save Recipe", style='Accent.TButton',
                  command=self.save_recipe).pack(side=tk.LEFT, padx=5)
        
        # Right side - Roadmap
        right_frame = tk.Frame(tab, bg=self.bg_dark, relief=tk.RIDGE, bd=2)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        tk.Label(right_frame, text="Planned Items (Roadmap)", font=('Arial', 16, 'bold'),
                bg=self.bg_dark, fg=self.accent_light).pack(pady=10)
        
        # Dropdown to add to roadmap
        roadmap_add_frame = tk.Frame(right_frame, bg=self.bg_dark)
        roadmap_add_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(roadmap_add_frame, text="Add to Roadmap:", bg=self.bg_dark, fg=self.fg_color).pack(side=tk.LEFT)
        self.roadmap_dropdown = ttk.Combobox(roadmap_add_frame, state='readonly')
        self.roadmap_dropdown.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        ttk.Button(roadmap_add_frame, text="Add", command=self.add_to_roadmap).pack(side=tk.LEFT)
        
        # Roadmap list
        roadmap_canvas = tk.Canvas(right_frame, bg=self.bg_dark, highlightthickness=0)
        roadmap_scrollbar = ttk.Scrollbar(right_frame, orient=tk.VERTICAL, command=roadmap_canvas.yview)
        self.roadmap_frame = tk.Frame(roadmap_canvas, bg=self.bg_dark)
        
        roadmap_canvas.configure(yscrollcommand=roadmap_scrollbar.set)
        roadmap_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        roadmap_canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        roadmap_canvas.create_window((0, 0), window=self.roadmap_frame, anchor=tk.NW)
        self.roadmap_frame.bind('<Configure>', lambda e: roadmap_canvas.configure(scrollregion=roadmap_canvas.bbox('all')))
        
        self.refresh_roadmap()
    
    def create_calculator_tab(self):
        """Create Material Calculator tab"""
        tab = tk.Frame(self.notebook, bg=self.bg_color)
        self.notebook.add(tab, text="Resource Calculator")
        
        # Left side - Recipe selection
        left_frame = tk.Frame(tab, bg=self.bg_dark, relief=tk.RIDGE, bd=2)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, padx=5, pady=5)
        left_frame.config(width=300)
        
        tk.Label(left_frame, text="Select Items for Gear Set", font=('Arial', 14, 'bold'),
                bg=self.bg_dark, fg=self.accent_light).pack(pady=10)
        
        # Scrollable checkbox list
        checkbox_canvas = tk.Canvas(left_frame, bg=self.bg_dark, highlightthickness=0)
        checkbox_scrollbar = ttk.Scrollbar(left_frame, orient=tk.VERTICAL, command=checkbox_canvas.yview)
        self.checkbox_frame = tk.Frame(checkbox_canvas, bg=self.bg_dark)
        
        checkbox_canvas.configure(yscrollcommand=checkbox_scrollbar.set)
        checkbox_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        checkbox_canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        checkbox_canvas.create_window((0, 0), window=self.checkbox_frame, anchor=tk.NW)
        self.checkbox_frame.bind('<Configure>', lambda e: checkbox_canvas.configure(scrollregion=checkbox_canvas.bbox('all')))
        
        # Right side - Material display
        self.right_frame = tk.Frame(tab, bg=self.bg_color)
        self.right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.refresh_calculator_checkboxes()
    
    def create_import_tab(self):
        """Create Bulk Import tab"""
        tab = tk.Frame(self.notebook, bg=self.bg_color)
        self.notebook.add(tab, text="Bulk Import")
        
        tk.Label(tab, text="Bulk Import Recipes", font=('Arial', 18, 'bold'),
                bg=self.bg_color, fg=self.accent_light).pack(pady=20)
        
        tk.Label(tab, text="Click the button below to import all 30 recipes from the CSV file.",
                bg=self.bg_color, fg=self.fg_color).pack(pady=10)
        
        ttk.Button(tab, text="Import All 30 Recipes from CSV", style='Accent.TButton',
                  command=self.auto_import_csv).pack(pady=10)
        
        self.import_result_label = tk.Label(tab, text="", bg=self.bg_color, fg=self.accent_light,
                                           font=('Arial', 12))
        self.import_result_label.pack(pady=10)
    
    def add_material_row(self):
        """Add a material input row"""
        row_frame = tk.Frame(self.materials_frame, bg=self.bg_dark)
        row_frame.pack(fill=tk.X, pady=2)
        
        name_entry = tk.Entry(row_frame, bg=self.bg_color, fg=self.fg_color,
                             insertbackground=self.fg_color, relief=tk.FLAT, bd=3)
        name_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        name_entry.insert(0, "Material name")
        
        qty_entry = tk.Entry(row_frame, bg=self.bg_color, fg=self.fg_color,
                            insertbackground=self.fg_color, relief=tk.FLAT, bd=3, width=10)
        qty_entry.pack(side=tk.LEFT, padx=2)
        qty_entry.insert(0, "1")
        
        remove_btn = tk.Button(row_frame, text="×", bg=self.accent_color, fg='white',
                              relief=tk.FLAT, bd=0, command=lambda: self.remove_material_row(row_frame))
        remove_btn.pack(side=tk.LEFT, padx=2)
        
        self.material_entries.append((row_frame, name_entry, qty_entry))
    
    def remove_material_row(self, row_frame):
        """Remove a material row"""
        if len(self.material_entries) > 1:
            self.material_entries = [(f, n, q) for f, n, q in self.material_entries if f != row_frame]
            row_frame.destroy()
        else:
            messagebox.showwarning("Warning", "You must have at least one material")
    
    def save_recipe(self):
        """Save a new recipe"""
        item_name = self.item_name_entry.get().strip()
        
        if not item_name or item_name == "":
            messagebox.showerror("Error", "Please enter an item name")
            return
        
        materials = []
        for _, name_entry, qty_entry in self.material_entries:
            mat_name = name_entry.get().strip()
            mat_qty = qty_entry.get().strip()
            
            if mat_name and mat_name != "Material name":
                try:
                    qty = int(mat_qty)
                    materials.append({"name": mat_name, "quantity": qty})
                except ValueError:
                    continue
        
        if len(materials) == 0:
            messagebox.showerror("Error", "Please add at least one material")
            return
        
        new_item = {
            "id": int(len(self.items) * 1000 + hash(item_name) % 1000),
            "name": item_name,
            "materials": materials
        }
        
        self.items.append(new_item)
        self.save_data()
        
        # Clear form
        self.item_name_entry.delete(0, tk.END)
        for frame, _, _ in self.material_entries[1:]:
            frame.destroy()
        self.material_entries = [self.material_entries[0]]
        self.material_entries[0][1].delete(0, tk.END)
        self.material_entries[0][1].insert(0, "Material name")
        self.material_entries[0][2].delete(0, tk.END)
        self.material_entries[0][2].insert(0, "1")
        
        self.refresh_roadmap_dropdown()
        self.refresh_calculator_checkboxes()
        messagebox.showinfo("Success", f"{item_name} added successfully!")
    
    def refresh_roadmap_dropdown(self):
        """Refresh the roadmap dropdown with available items"""
        if hasattr(self, 'roadmap_dropdown'):
            values = [item['name'] for item in self.items]
            self.roadmap_dropdown['values'] = values
    
    def add_to_roadmap(self):
        """Add selected item to roadmap"""
        selected = self.roadmap_dropdown.get()
        if not selected:
            return
        
        item = next((i for i in self.items if i['name'] == selected), None)
        if item and item['id'] not in self.roadmap_items:
            self.roadmap_items.append(item['id'])
            self.save_data()
            self.refresh_roadmap()
    
    def refresh_roadmap(self):
        """Refresh the roadmap display"""
        # Clear existing
        for widget in self.roadmap_frame.winfo_children():
            widget.destroy()
        
        self.refresh_roadmap_dropdown()
        
        if len(self.roadmap_items) == 0:
            tk.Label(self.roadmap_frame, text="No items in roadmap yet",
                    bg=self.bg_dark, fg=self.fg_color).pack(pady=20)
            return
        
        for item_id in self.roadmap_items:
            item = next((i for i in self.items if i['id'] == item_id), None)
            if not item:
                continue
            
            item_frame = tk.Frame(self.roadmap_frame, bg="#1a0000", relief=tk.RIDGE, bd=1)
            item_frame.pack(fill=tk.X, pady=5, padx=5)
            
            # Header
            header_frame = tk.Frame(item_frame, bg="#1a0000")
            header_frame.pack(fill=tk.X, padx=5, pady=5)
            
            tk.Label(header_frame, text=item['name'], font=('Arial', 12, 'bold'),
                    bg="#1a0000", fg=self.accent_light).pack(side=tk.LEFT)
            
            tk.Button(header_frame, text="Remove", bg=self.accent_color, fg='white',
                     relief=tk.FLAT, command=lambda i=item_id: self.remove_from_roadmap(i)).pack(side=tk.RIGHT)
            
            # Materials
            for mat in item['materials']:
                have = self.inventory.get(mat['name'], 0)
                needed = mat['quantity'] - have
                
                mat_frame = tk.Frame(item_frame, bg="#0f0000")
                mat_frame.pack(fill=tk.X, padx=5, pady=2)
                
                tk.Label(mat_frame, text=mat['name'], bg="#0f0000", fg=self.fg_color).pack(side=tk.LEFT)
                tk.Label(mat_frame, text=f"Need: {mat['quantity']}", bg="#0f0000", fg="#888888").pack(side=tk.LEFT, padx=10)
                
                if needed <= 0:
                    tk.Label(mat_frame, text="✓ Complete", bg="#0f0000", fg="#81c784").pack(side=tk.RIGHT)
                else:
                    tk.Label(mat_frame, text=f"Need {needed}", bg="#0f0000", fg="#ff6b7a").pack(side=tk.RIGHT)
    
    def remove_from_roadmap(self, item_id):
        """Remove item from roadmap"""
        self.roadmap_items = [i for i in self.roadmap_items if i != item_id]
        self.save_data()
        self.refresh_roadmap()
    
    def refresh_calculator_checkboxes(self):
        """Refresh calculator checkboxes"""
        for widget in self.checkbox_frame.winfo_children():
            widget.destroy()
        
        self.checkbox_vars = {}
        
        for item in self.items:
            var = tk.BooleanVar(value=item['id'] in self.selected_calculator_items)
            self.checkbox_vars[item['id']] = var
            
            cb = tk.Checkbutton(self.checkbox_frame, text=item['name'], variable=var,
                               bg=self.bg_dark, fg=self.fg_color, selectcolor=self.bg_color,
                               activebackground=self.bg_dark, activeforeground=self.accent_light,
                               command=self.update_calculator_display)
            cb.pack(anchor=tk.W, pady=2, padx=5)
        
        self.update_calculator_display()
    
    def update_calculator_display(self):
        """Update the calculator materials display"""
        # Update selected items list
        self.selected_calculator_items = [item_id for item_id, var in self.checkbox_vars.items() if var.get()]
        
        # Clear right frame
        for widget in self.right_frame.winfo_children():
            widget.destroy()
        
        if len(self.selected_calculator_items) == 0:
            tk.Label(self.right_frame, text="Select items above to see combined materials",
                    font=('Arial', 12), bg=self.bg_color, fg=self.fg_color).pack(pady=50)
            return
        
        # Create canvas for scrolling
        canvas = tk.Canvas(self.right_frame, bg=self.bg_color, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.right_frame, orient=tk.VERTICAL, command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg=self.bg_color)
        
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        canvas.create_window((0, 0), window=scroll_frame, anchor=tk.NW)
        scroll_frame.bind('<Configure>', lambda e: canvas.configure(scrollregion=canvas.bbox('all')))
        
        # Display each item separately
        for item_id in self.selected_calculator_items:
            item = next((i for i in self.items if i['id'] == item_id), None)
            if not item:
                continue
            
            self.display_item_materials(scroll_frame, item)
        
        # Display totals if multiple items
        if len(self.selected_calculator_items) > 1:
            self.display_total_materials(scroll_frame)
    
    def display_item_materials(self, parent, item):
        """Display materials for a single item"""
        item_frame = tk.Frame(parent, bg="#1a0000", relief=tk.RIDGE, bd=2)
        item_frame.pack(fill=tk.X, pady=10, padx=10)
        
        tk.Label(item_frame, text=item['name'], font=('Arial', 14, 'bold'),
                bg="#1a0000", fg=self.accent_light).pack(pady=10)
        
        # Header
        header = tk.Frame(item_frame, bg="#0a0000")
        header.pack(fill=tk.X, padx=5)
        
        tk.Label(header, text="Material", width=30, bg="#0a0000", fg=self.fg_color, anchor=tk.W).pack(side=tk.LEFT)
        tk.Label(header, text="Required", width=10, bg="#0a0000", fg=self.fg_color).pack(side=tk.LEFT)
        tk.Label(header, text="You Have", width=10, bg="#0a0000", fg=self.fg_color).pack(side=tk.LEFT)
        tk.Label(header, text="Still Need", width=10, bg="#0a0000", fg=self.fg_color).pack(side=tk.LEFT)
        
        # Materials
        for mat in item['materials']:
            self.create_material_row(item_frame, mat)
    
    def create_material_row(self, parent, material, is_total=False):
        """Create a material row with inventory input"""
        row = tk.Frame(parent, bg="#140505" if not is_total else "#321414")
        row.pack(fill=tk.X, padx=5, pady=2)
        
        font_weight = 'bold' if is_total else 'normal'
        
        tk.Label(row, text=material['name'], width=30, bg=row['bg'], fg=self.fg_color,
                anchor=tk.W, font=('Arial', 9, font_weight)).pack(side=tk.LEFT)
        tk.Label(row, text=str(material['quantity']), width=10, bg=row['bg'], fg=self.fg_color,
                font=('Arial', 9, font_weight)).pack(side=tk.LEFT)
        
        have = self.inventory.get(material['name'], 0)
        
        if not is_total:
            have_entry = tk.Entry(row, width=10, bg=self.bg_color, fg=self.fg_color,
                                 insertbackground=self.fg_color, relief=tk.FLAT, bd=3)
            have_entry.insert(0, str(have))
            have_entry.pack(side=tk.LEFT)
            have_entry.bind('<KeyRelease>', lambda e, m=material['name']: self.update_inventory(m, have_entry))
        else:
            tk.Label(row, text=str(have), width=10, bg=row['bg'], fg=self.fg_color,
                    font=('Arial', 9, font_weight)).pack(side=tk.LEFT)
        
        needed = max(0, material['quantity'] - have)
        color = "#81c784" if needed == 0 else "#ff6b7a"
        text = "✓" if needed == 0 else str(needed)
        
        tk.Label(row, text=text, width=10, bg=row['bg'], fg=color,
                font=('Arial', 9, font_weight)).pack(side=tk.LEFT)
    
    def display_total_materials(self, parent):
        """Display total combined materials"""
        # Calculate totals
        combined = {}
        for item_id in self.selected_calculator_items:
            item = next((i for i in self.items if i['id'] == item_id), None)
            if not item:
                continue
            
            for mat in item['materials']:
                if mat['name'] in combined:
                    combined[mat['name']] += mat['quantity']
                else:
                    combined[mat['name']] = mat['quantity']
        
        # Display
        total_frame = tk.Frame(parent, bg="#190000", relief=tk.RIDGE, bd=3)
        total_frame.pack(fill=tk.X, pady=20, padx=10)
        
        tk.Label(total_frame, text="TOTAL - All Selected Items", font=('Arial', 14, 'bold'),
                bg="#190000", fg=self.accent_light).pack(pady=10)
        
        # Header
        header = tk.Frame(total_frame, bg="#0a0000")
        header.pack(fill=tk.X, padx=5)
        
        tk.Label(header, text="Material", width=30, bg="#0a0000", fg=self.fg_color, anchor=tk.W,
                font=('Arial', 9, 'bold')).pack(side=tk.LEFT)
        tk.Label(header, text="Required", width=10, bg="#0a0000", fg=self.fg_color,
                font=('Arial', 9, 'bold')).pack(side=tk.LEFT)
        tk.Label(header, text="You Have", width=10, bg="#0a0000", fg=self.fg_color,
                font=('Arial', 9, 'bold')).pack(side=tk.LEFT)
        tk.Label(header, text="Still Need", width=10, bg="#0a0000", fg=self.fg_color,
                font=('Arial', 9, 'bold')).pack(side=tk.LEFT)
        
        # Materials
        for mat_name in sorted(combined.keys()):
            mat = {"name": mat_name, "quantity": combined[mat_name]}
            self.create_material_row(total_frame, mat, is_total=True)
    
    def update_inventory(self, material_name, entry):
        """Update inventory from entry field"""
        try:
            value = int(entry.get())
            self.inventory[material_name] = value
            self.save_data()
            self.refresh_roadmap()
            # Refresh the calculator display to update "Still Need" columns
            self.root.after(500, self.update_calculator_display)
        except ValueError:
            pass
    
    def auto_import_csv(self):
        """Auto-import the 30 recipes"""
        recipes = [
            {"name": "Sunfire Dawnflare Great sword", "materials": [{"name": "Dried Ashe board", "quantity": 25}, {"name": "Copper ingot", "quantity": 74}, {"name": "Sword's Final touches", "quantity": 60}]},
            {"name": "Sunfire Stonebind long bow", "materials": [{"name": "Dried Ashe board", "quantity": 40}, {"name": "Daffodil Prepared Yardage", "quantity": 22}, {"name": "longbows Final Touches", "quantity": 60}]},
            {"name": "Ars Incantaris (art of spell craft)", "materials": [{"name": "Dried Weeping Willow Board", "quantity": 4}, {"name": "Dried Oak Board", "quantity": 100}, {"name": "Carphin Embelem", "quantity": 15}, {"name": "Book's Final touches", "quantity": 50}, {"name": "Lumadon Powder", "quantity": 1}]},
            {"name": "Mirageborn Sandwrought Great Mace", "materials": [{"name": "Mace's Final Touches", "quantity": 35}, {"name": "Sandsquall Essense", "quantity": 45}, {"name": "Copper ingot", "quantity": 200}, {"name": "Lithium fragments", "quantity": 2}, {"name": "Joshua Tree Timber", "quantity": 7}]},
            {"name": "Sandbastion Cuirass", "materials": [{"name": "Sandsquall essence", "quantity": 31}, {"name": "Sandbastion Emblem", "quantity": 25}, {"name": "copper plating", "quantity": 93}, {"name": "lithium ingot(epic)", "quantity": 2}, {"name": "daystrider leather", "quantity": 8}, {"name": "Slate Armor mold(epic)", "quantity": 3}]},
            {"name": "Sandbastion Leggings", "materials": [{"name": "Sandsquall essence", "quantity": 31}, {"name": "Sandbastion Emblem", "quantity": 25}, {"name": "copper plating", "quantity": 93}, {"name": "lithium ingot(epic)", "quantity": 2}, {"name": "daystrider leather", "quantity": 8}, {"name": "Slate Armor mold(epic)", "quantity": 3}]},
            {"name": "Sandbastion Gauntlets", "materials": [{"name": "Sandsquall essence", "quantity": 25}, {"name": "Sandbastion Emblem", "quantity": 22}, {"name": "copper plating", "quantity": 70}, {"name": "lithium ingot(epic)", "quantity": 1}, {"name": "daystrider leather", "quantity": 7}, {"name": "Slate Armor mold(epic)", "quantity": 2}]},
            {"name": "Sandbastion Bracers", "materials": [{"name": "Sandsquall essence", "quantity": 22}, {"name": "Sandbastion Emblem", "quantity": 17}, {"name": "copper plating", "quantity": 70}, {"name": "lithium ingot(epic)", "quantity": 1}, {"name": "daystrider leather", "quantity": 5}, {"name": "Slate Armor mold(epic)", "quantity": 2}]},
            {"name": "Sandbastion Tassets", "materials": [{"name": "Sandsquall essence", "quantity": 11}, {"name": "Sandbastion Emblem", "quantity": 7}, {"name": "copper plating", "quantity": 35}, {"name": "lithium ingot(epic)", "quantity": 1}, {"name": "daystrider leather", "quantity": 3}, {"name": "Slate Armor mold(epic)", "quantity": 1}]},
            {"name": "Sandbastion Helm", "materials": [{"name": "Sandsquall essence", "quantity": 40}, {"name": "Sandbastion Emblem", "quantity": 25}, {"name": "copper plating", "quantity": 80}, {"name": "lithium ingot(epic)", "quantity": 1}, {"name": "daystrider leather", "quantity": 7}, {"name": "Slate Armor mold(epic)", "quantity": 3}]},
            {"name": "Sandbastion Boots", "materials": [{"name": "Sandsquall essence", "quantity": 25}, {"name": "Sandbastion Emblem", "quantity": 22}, {"name": "copper plating", "quantity": 70}, {"name": "lithium ingot(epic)", "quantity": 1}, {"name": "daystrider leather", "quantity": 7}, {"name": "Slate Armor mold(epic)", "quantity": 2}]},
            {"name": "Sandbastion Shoulders", "materials": [{"name": "Sandsquall essence", "quantity": 40}, {"name": "Sandbastion Emblem", "quantity": 25}, {"name": "copper plating", "quantity": 80}, {"name": "lithium ingot(epic)", "quantity": 1}, {"name": "daystrider leather", "quantity": 7}, {"name": "Slate Armor mold(epic)", "quantity": 3}]},
            {"name": "Cognoscente Chest", "materials": [{"name": "Riverland Ess", "quantity": 36}, {"name": "Carphin emblems", "quantity": 29}, {"name": "Daff. Yardages", "quantity": 75}, {"name": "Spindlehemp", "quantity": 5}, {"name": "Skinwalker leather", "quantity": 13}, {"name": "Raven Tanned Hide", "quantity": 27}]},
            {"name": "Cognoscente Hood", "materials": [{"name": "Riverland Ess", "quantity": 31}, {"name": "Carphin emblems", "quantity": 21}, {"name": "Daff. Yardages", "quantity": 53}, {"name": "Spindlehemp(legendary)", "quantity": 4}, {"name": "Skinwalker leather", "quantity": 10}, {"name": "Raven Tanned Hide", "quantity": 23}]},
            {"name": "Cognoscente Shoulders", "materials": [{"name": "Riverland Ess", "quantity": 21}, {"name": "Carphin emblems", "quantity": 18}, {"name": "Daff. Yardages", "quantity": 64}, {"name": "Spindlehemp(legendary)", "quantity": 4}, {"name": "Skinwalker leather", "quantity": 12}, {"name": "Raven Tanned Hide", "quantity": 27}]},
            {"name": "GravePlate Gauntlets", "materials": [{"name": "Zinc armor plating", "quantity": 23}, {"name": "Volcanic Armor mold", "quantity": 6}]},
            {"name": "Graveplate Faulds", "materials": [{"name": "Zinc armor plating", "quantity": 11}, {"name": "Volcanic Armor mold", "quantity": 4}]},
            {"name": "Graveplate Bracers", "materials": [{"name": "Zinc armor plating", "quantity": 19}, {"name": "Volcanic Armor mold", "quantity": 5}]},
            {"name": "Graveplate Boots", "materials": [{"name": "Zinc armor plating", "quantity": 23}, {"name": "Volcanic Armor mold", "quantity": 6}]},
            {"name": "Graveplate Shoulders", "materials": [{"name": "Zinc armor plating", "quantity": 23}, {"name": "Volcanic Armor mold", "quantity": 5}]},
            {"name": "GravePlate Chest", "materials": [{"name": "Zinc armor plating", "quantity": 30}, {"name": "Volcanic Armor mold", "quantity": 9}]},
            {"name": "GravePlate Pants", "materials": [{"name": "Zinc armor plating", "quantity": 30}, {"name": "Volcanic Armor mold", "quantity": 9}]},
            {"name": "GravePlate Helm", "materials": [{"name": "Zinc armor plating", "quantity": 27}, {"name": "Volcanic Armor mold", "quantity": 5}]},
            {"name": "Bloomwarden Chest", "materials": [{"name": "Snowdrop bolt", "quantity": 61}, {"name": "spindlehemp", "quantity": 1}, {"name": "otter leather", "quantity": 4}, {"name": "steel bloom emblems", "quantity": 10}]},
            {"name": "Bloomwarden Pants", "materials": [{"name": "Snowdrop bolt", "quantity": 61}, {"name": "spindlehemp", "quantity": 1}, {"name": "otter leather", "quantity": 4}, {"name": "steelbloom emblems", "quantity": 10}]},
            {"name": "Bloomwarden Hood", "materials": [{"name": "Snowdrop bolt", "quantity": 57}, {"name": "spindlehemp", "quantity": 1}, {"name": "otter leather", "quantity": 3}, {"name": "steelbloom emblems", "quantity": 8}]},
            {"name": "Petalshard Neckless", "materials": [{"name": "Epic Ruby", "quantity": 9}, {"name": "Epic Zinc", "quantity": 30}, {"name": "Heroic Zinc", "quantity": 60}, {"name": "Steelbloom emblem", "quantity": 1}, {"name": "Button push", "quantity": 1}]},
            {"name": "Petalshard Rings", "materials": [{"name": "Epic Ruby", "quantity": 9}, {"name": "Epic Zinc", "quantity": 18}, {"name": "Heroic Zinc", "quantity": 48}, {"name": "Steelbloom emblem", "quantity": 1}, {"name": "Button push", "quantity": 1}]},
            {"name": "Petalshard Earrings", "materials": [{"name": "Epic Ruby", "quantity": 9}, {"name": "Epic copper", "quantity": 18}, {"name": "Heroic copper", "quantity": 48}, {"name": "Steelbloom emblem", "quantity": 1}, {"name": "Button push", "quantity": 1}]}
        ]
        
        # Add IDs
        for i, recipe in enumerate(recipes):
            recipe['id'] = 1000 + i
        
        self.items = recipes
        self.save_data()
        self.refresh_roadmap_dropdown()
        self.refresh_calculator_checkboxes()
        self.import_result_label.config(text=f"Successfully imported {len(recipes)} recipes!")
    
    def load_data(self):
        """Load data from JSON file"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    self.items = data.get('items', [])
                    self.inventory = data.get('inventory', {})
                    self.roadmap_items = data.get('roadmap', [])
            except Exception as e:
                print(f"Error loading data: {e}")
    
    def save_data(self):
        """Save data to JSON file"""
        data = {
            'items': self.items,
            'inventory': self.inventory,
            'roadmap': self.roadmap_items
        }
        try:
            with open(self.data_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving data: {e}")

def main():
    root = tk.Tk()
    app = ViolencePlanner(root)
    root.mainloop()

if __name__ == "__main__":
    main()
