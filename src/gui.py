import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from storage import Storage, Plant, Area, Config
from open_plantbook_api import OpenPlantbookAPIClient
import os

class PlantApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Plant Manager")
        self.root.geometry("800x600")
        self.storage = Storage()
        self.area_storage = Storage(filename="areas.json", model_class=Area)
        
        # Load API config
        self.config = self.storage.load_config()
        self.api = OpenPlantbookAPIClient(client_id=self.config.client_id, client_secret=self.config.client_secret)
        
        self.setup_styles()
        self.create_widgets()
        self.create_main_content()
        self.refresh_plant_list()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        # Modern colors
        bg_color = "#f5f5f5"
        primary_color = "#2e7d32" # Dark green
        secondary_color = "#ffffff"
        
        self.root.configure(bg=bg_color)
        
        style.configure("TFrame", background=bg_color)
        style.configure("Header.TFrame", background=primary_color)
        style.configure("Header.TLabel", background=primary_color, foreground="white", font=("Helvetica", 18, "bold"))
        style.configure("TLabel", background=bg_color, font=("Helvetica", 10))
        style.configure("TButton", font=("Helvetica", 10))
        style.configure("Action.TButton", background=primary_color, foreground="white")
        style.map("Action.TButton", background=[('active', '#1b5e20')])
        
        # Style for the Cog button
        style.configure("Cog.TLabel", background=primary_color, foreground="white", font=("Helvetica", 18))

    def create_widgets(self):
        # Header
        header = ttk.Frame(self.root, style="Header.TFrame", height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        ttk.Label(header, text="My Plants", style="Header.TLabel").pack(side=tk.LEFT, padx=20)
        
        # Cog icon for settings
        cog_label = ttk.Label(header, text="⚙", style="Cog.TLabel", cursor="hand2")
        cog_label.pack(side=tk.RIGHT, padx=20)
        cog_label.bind("<Button-1>", self.show_settings_menu)
        
        self.settings_menu = tk.Menu(self.root, tearoff=0)
        self.settings_menu.add_command(label="Settings", command=self.open_settings)
        self.settings_menu.add_command(label="Areas", command=self.open_areas_dialog)

    def show_settings_menu(self, event):
        self.settings_menu.post(event.x_root, event.y_root)

    def open_settings(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("API Settings")
        dialog.geometry("400x250")
        dialog.transient(self.root)
        dialog.grab_set()

        frame = ttk.Frame(dialog, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="OpenPlantbook API Credentials", font=("Helvetica", 12, "bold")).grid(row=0, column=0, columnspan=2, pady=(0, 15))

        ttk.Label(frame, text="Client ID:").grid(row=1, column=0, sticky=tk.W, pady=5)
        client_id_var = tk.StringVar(value=self.config.client_id)
        ttk.Entry(frame, textvariable=client_id_var, width=30).grid(row=1, column=1, pady=5)

        ttk.Label(frame, text="Client Secret:").grid(row=2, column=0, sticky=tk.W, pady=5)
        client_secret_var = tk.StringVar(value=self.config.client_secret)
        ttk.Entry(frame, textvariable=client_secret_var, width=30, show="*").grid(row=2, column=1, pady=5)

        def save_settings():
            self.config.client_id = client_id_var.get().strip()
            self.config.client_secret = client_secret_var.get().strip()
            self.storage.save_config(self.config)
            
            # Update API client
            self.api.client_id = self.config.client_id
            self.api.client_secret = self.config.client_secret
            self.api.token = None # Clear old token
            
            messagebox.showinfo("Success", "Settings saved successfully!")
            dialog.destroy()

        ttk.Button(frame, text="Save", command=save_settings).grid(row=3, column=0, columnspan=2, pady=20)

    def open_areas_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Manage Areas")
        dialog.geometry("400x400")
        dialog.transient(self.root)
        dialog.grab_set()

        frame = ttk.Frame(dialog, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Area Name:").grid(row=0, column=0, sticky=tk.W, pady=5)
        area_name_var = tk.StringVar()
        ttk.Entry(frame, textvariable=area_name_var, width=20).grid(row=0, column=1, pady=5)
        
        def add_area():
            name = area_name_var.get().strip()
            if name:
                new_area = Area(None, name)
                self.area_storage.add_item(new_area)
                area_name_var.set("")
                refresh_area_list()
            else:
                messagebox.showerror("Error", "Area name cannot be empty")

        ttk.Button(frame, text="Add", command=add_area).grid(row=0, column=2, padx=5)

        # List of Areas
        list_frame = ttk.Frame(frame)
        list_frame.grid(row=1, column=0, columnspan=3, sticky="nsew", pady=10)
        frame.rowconfigure(1, weight=1)
        frame.columnconfigure(1, weight=1)

        columns = ("Name",)
        area_tree = ttk.Treeview(list_frame, columns=columns, show='headings')
        area_tree.heading("Name", text="Area Name")
        area_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=area_tree.yview)
        area_tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        def refresh_area_list():
            for i in area_tree.get_children():
                area_tree.delete(i)
            areas = self.area_storage.load_all()
            for area in areas:
                area_tree.insert("", tk.END, iid=area.id, values=(area.name,))

        def delete_area():
            selected = area_tree.selection()
            if not selected:
                messagebox.showwarning("Warning", "Select an area to delete")
                return
            for item_id in selected:
                self.area_storage.delete_item(item_id)
            refresh_area_list()

        ttk.Button(frame, text="Delete Selected", command=delete_area).grid(row=2, column=0, columnspan=3, pady=5)
        
        refresh_area_list()

    def create_main_content(self):
        # Main Content
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Sidebar / Actions
        actions_frame = ttk.Frame(main_frame)
        actions_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=(20, 0))
        
        ttk.Button(actions_frame, text="Add New Plant", command=self.open_add_dialog).pack(fill=tk.X, pady=5)
        ttk.Button(actions_frame, text="Edit Selected", command=self.open_edit_dialog).pack(fill=tk.X, pady=5)
        ttk.Button(actions_frame, text="Delete Selected", command=self.delete_selected_plant).pack(fill=tk.X, pady=5)
        ttk.Button(actions_frame, text="Refresh", command=self.refresh_plant_list).pack(fill=tk.X, pady=5)

        # List of Plants
        list_frame = ttk.Frame(main_frame)
        list_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        columns = ("Name", "Species", "Area")
        self.tree = ttk.Treeview(list_frame, columns=columns, show='headings')
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150)
        
        self.tree.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def refresh_plant_list(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        
        plants = self.storage.load_all()
        for plant in plants:
            self.tree.insert("", tk.END, iid=plant.id, values=(plant.name, plant.species, plant.area))

    def open_add_dialog(self):
        self._open_plant_dialog()

    def open_edit_dialog(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a plant to edit.")
            return
        
        plant_id = selected_item[0]
        plants = self.storage.load_all()
        plant = next((p for p in plants if p.id == plant_id), None)
        
        if plant:
            self._open_plant_dialog(plant)

    def _open_plant_dialog(self, plant_to_edit=None):
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit Plant" if plant_to_edit else "Add New Plant")
        dialog.geometry("500x450")
        dialog.transient(self.root)
        dialog.grab_set()

        # Shared data
        name_var = tk.StringVar(value=plant_to_edit.name if plant_to_edit else "")
        species_var = tk.StringVar(value=plant_to_edit.species if plant_to_edit else "")
        area_var = tk.StringVar(value=plant_to_edit.area if plant_to_edit else "")
        pic_url_var = tk.StringVar(value=plant_to_edit.picture if plant_to_edit else "")
        search_results = []
        selected_pid = tk.StringVar()

        pages = []
        
        container = ttk.Frame(dialog, padding=20)
        container.pack(fill=tk.BOTH, expand=True)

        def show_page(index):
            for i, p in enumerate(pages):
                if i == index:
                    p.pack(fill=tk.BOTH, expand=True)
                else:
                    p.pack_forget()

        # --- Page 1: Basic Info ---
        page1 = ttk.Frame(container)
        pages.append(page1)
        
        ttk.Label(page1, text="Step 1: Plant Name and Species", font=("Helvetica", 12, "bold")).pack(pady=(0, 10))
        
        form1 = ttk.Frame(page1)
        form1.pack(fill=tk.X)
        
        ttk.Label(form1, text="Name:").grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Entry(form1, textvariable=name_var, width=35).grid(row=0, column=1, pady=5)

        ttk.Label(form1, text="Species (Latin):").grid(row=1, column=0, sticky=tk.W, pady=5)
        ttk.Entry(form1, textvariable=species_var, width=35).grid(row=1, column=1, pady=5)
        
        def go_to_page2():
            if not name_var.get() or not species_var.get():
                messagebox.showerror("Error", "Name and Species are required!")
                return
            
            # Start search
            nonlocal search_results
            try:
                search_results = self.api.search(species_var.get())
            except Exception as e:
                messagebox.showerror("Search Error", f"Failed to search OpenPlantbook:\n{e}")
                return
            
            # Refresh tree in page 2
            for i in results_tree.get_children():
                results_tree.delete(i)
            
            for res in search_results:
                # Based on common OpenPlantbook response: pid, display_pid, common_names, etc.
                pid = res.get('pid', 'N/A')
                display_name = res.get('display_pid', pid)
                results_tree.insert("", tk.END, iid=pid, values=(display_name, pid))
            
            next_btn_p2.configure(state=tk.DISABLED)
            show_page(1)

        ttk.Button(page1, text="Next", command=go_to_page2).pack(pady=20)
        
        # Add Skip to Page 3 button if editing
        if plant_to_edit:
            ttk.Button(page1, text="Skip Search", command=lambda: show_page(2)).pack(pady=5)

        # --- Page 2: Search Results ---
        page2 = ttk.Frame(container)
        pages.append(page2)
        
        ttk.Label(page2, text="Step 2: Select Matching Plant", font=("Helvetica", 12, "bold")).pack(pady=(0, 10))
        
        results_frame = ttk.Frame(page2)
        results_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ("Display Name", "PID")
        results_tree = ttk.Treeview(results_frame, columns=columns, show='headings', height=8)
        results_tree.heading("Display Name", text="Plant Name")
        results_tree.heading("PID", text="ID")
        results_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(results_frame, orient=tk.VERTICAL, command=results_tree.yview)
        results_tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        def on_result_select(event):
            selected = results_tree.selection()
            if selected:
                next_btn_p2.configure(state=tk.NORMAL)
                selected_pid.set(selected[0])

        results_tree.bind("<<TreeviewSelect>>", on_result_select)
        
        btn_frame2 = ttk.Frame(page2)
        btn_frame2.pack(fill=tk.X, pady=20)
        
        ttk.Button(btn_frame2, text="Previous", command=lambda: show_page(0)).pack(side=tk.LEFT, padx=5)
        
        def go_to_page3():
            pid = selected_pid.get()
            try:
                details = self.api.get_details(pid)
                if details and 'image_url' in details:
                    pic_url_var.set(details['image_url'])
                elif details and 'img_url' in details: # Some API versions
                    pic_url_var.set(details['img_url'])
            except Exception as e:
                # We could show an error here too, but maybe it's less critical 
                # as the user can still manual enter the URL or proceed.
                # However, for consistency, let's inform the user.
                messagebox.showwarning("Details Error", f"Could not fetch plant details:\n{e}")
            
            show_page(2)

        next_btn_p2 = ttk.Button(btn_frame2, text="Next", command=go_to_page3, state=tk.DISABLED)
        next_btn_p2.pack(side=tk.RIGHT, padx=5)

        # --- Page 3: Area and Picture ---
        page3 = ttk.Frame(container)
        pages.append(page3)
        
        ttk.Label(page3, text="Step 3: Finalize Details", font=("Helvetica", 12, "bold")).pack(pady=(0, 10))
        
        form3 = ttk.Frame(page3)
        form3.pack(fill=tk.X)
        
        ttk.Label(form3, text="Area:").grid(row=0, column=0, sticky=tk.W, pady=5)
        areas = self.area_storage.load_all()
        area_names = [a.name for a in areas]
        area_cb = ttk.Combobox(form3, textvariable=area_var, values=area_names, width=33)
        area_cb.grid(row=0, column=1, pady=5)

        ttk.Label(form3, text="Picture URL:").grid(row=1, column=0, sticky=tk.W, pady=5)
        ttk.Entry(form3, textvariable=pic_url_var, width=35).grid(row=1, column=1, pady=5)

        btn_frame3 = ttk.Frame(page3)
        btn_frame3.pack(fill=tk.X, pady=20)
        
        ttk.Button(btn_frame3, text="Previous", command=lambda: show_page(1)).pack(side=tk.LEFT, padx=5)
        
        def finish():
            if plant_to_edit:
                plant_to_edit.name = name_var.get()
                plant_to_edit.species = species_var.get()
                plant_to_edit.picture = pic_url_var.get()
                plant_to_edit.area = area_var.get()
                self.storage.update_item(plant_to_edit)
            else:
                new_plant = Plant(None, name_var.get(), species_var.get(), pic_url_var.get(), area_var.get())
                self.storage.add_plant(new_plant)
            self.refresh_plant_list()
            dialog.destroy()

        ttk.Button(btn_frame3, text="Finish", command=finish).pack(side=tk.RIGHT, padx=5)

        # Initialize
        show_page(0)

    def delete_selected_plant(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a plant to delete.")
            return
        
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this plant?"):
            for item in selected_item:
                self.storage.delete_plant(item)
            self.refresh_plant_list()

if __name__ == "__main__":
    root = tk.Tk()
    app = PlantApp(root)
    root.mainloop()
