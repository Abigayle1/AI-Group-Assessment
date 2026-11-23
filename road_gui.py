"""Tkinter interface for finding routes and maintaining the Prolog roads."""
import tkinter as tk
from tkinter import messagebox, ttk

from integration import CONDITIONS, OPTIONS, IntegrationError, PrologClient


class RoadNetworkApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Rural Road Pathfinder")
        self.geometry("1050x700")
        self.client = PrologClient()
        self.roads = self.client.list_roads()

        tabs = ttk.Notebook(self)
        tabs.pack(fill="both", expand=True, padx=10, pady=10)
        route_tab = ttk.Frame(tabs)
        admin_tab = ttk.Frame(tabs)
        time_tab = ttk.Frame(tabs)
        tabs.add(route_tab, text="Find Route")
        tabs.add(admin_tab, text="Manage Roads")
        tabs.add(time_tab, text="Travel Time")
        self.build_route_tab(route_tab)
        self.build_admin_tab(admin_tab)
        self.build_time_tab(time_tab)

    def build_route_tab(self, parent):
        controls = ttk.LabelFrame(parent, text="Route choices")
        controls.pack(side="left", fill="y", padx=10, pady=10)
        results = ttk.LabelFrame(parent, text="Result")
        results.pack(side="left", fill="both", expand=True, padx=10, pady=10)

        ttk.Label(controls, text="Source").pack(anchor="w", padx=10, pady=(10, 0))
        self.source_entry = ttk.Entry(controls, width=25)
        self.source_entry.insert(0, "kingston")
        self.source_entry.pack(padx=10, pady=5)
        ttk.Label(controls, text="Destination").pack(anchor="w", padx=10)
        self.destination_entry = ttk.Entry(controls, width=25)
        self.destination_entry.insert(0, "old_harbour")
        self.destination_entry.pack(padx=10, pady=5)

        ttk.Label(controls, text="Choose route by").pack(anchor="w", padx=10)
        self.criterion = ttk.Combobox(controls, state="readonly",
                                      values=["shortest", "fastest"], width=22)
        self.criterion.set("shortest")
        self.criterion.pack(padx=10, pady=5)
        self.option_vars = {}
        for option in sorted(OPTIONS):
            variable = tk.BooleanVar()
            self.option_vars[option] = variable
            ttk.Checkbutton(controls, text=option.replace("_", " ").title(),
                            variable=variable).pack(anchor="w", padx=10, pady=3)
        ttk.Label(controls, text="Closed roads are always avoided.").pack(
            anchor="w", padx=10, pady=10)
        ttk.Button(controls, text="Find Route", command=self.find_route).pack(
            fill="x", padx=10, pady=10)

        self.path_label = ttk.Label(results, text="Choose a route.", wraplength=550)
        self.path_label.pack(anchor="w", padx=15, pady=20)
        self.distance_label = ttk.Label(results, text="Total distance: -")
        self.distance_label.pack(anchor="w", padx=15, pady=5)
        self.time_label = ttk.Label(results, text="Estimated travel time: -")
        self.time_label.pack(anchor="w", padx=15, pady=5)

    def find_route(self):
        try:
            options = [name for name, variable in self.option_vars.items()
                       if variable.get()]
            result = self.client.find_route(
                self.source_entry.get(), self.destination_entry.get(),
                self.criterion.get(), options)
            if result["found"]:
                self.path_label.config(text=" -> ".join(result["path"]))
                self.distance_label.config(
                    text=f"Total distance: {result['distance']} km")
                self.time_label.config(
                    text=f"Estimated travel time: {result['time']} minutes")
            else:
                self.path_label.config(text="No route is available for these choices.")
                self.distance_label.config(text="Total distance: -")
                self.time_label.config(text="Estimated travel time: -")
        except (ValueError, IntegrationError) as error:
            messagebox.showerror("Route error", str(error))

    def build_admin_tab(self, parent):
        buttons = ttk.Frame(parent)
        buttons.pack(fill="x", padx=10, pady=10)
        ttk.Button(buttons, text="Add Road",
                   command=lambda: self.open_road_form()).pack(side="left", padx=5)
        ttk.Button(buttons, text="Update Selected",
                   command=self.edit_selected).pack(side="left", padx=5)
        ttk.Button(buttons, text="Remove Selected",
                   command=self.remove_selected).pack(side="left", padx=5)
        ttk.Button(buttons, text="Refresh",
                   command=self.refresh_roads).pack(side="right", padx=5)

        columns = ("id", "source", "destination", "distance", "time",
                   "type", "conditions", "status", "direction")
        self.road_tree = ttk.Treeview(parent, columns=columns, show="headings")
        for column in columns:
            self.road_tree.heading(column, text=column.replace("_", " ").title())
            self.road_tree.column(column, width=120 if column == "conditions" else 95)
        self.road_tree.pack(fill="both", expand=True, padx=10, pady=5)
        self.show_roads()

    def show_roads(self):
        for item in self.road_tree.get_children():
            self.road_tree.delete(item)
        for road in self.roads:
            values = [", ".join(road[name]) if name == "conditions" else road[name]
                      for name in self.road_tree["columns"]]
            self.road_tree.insert("", "end", values=values)

    def refresh_roads(self):
        try:
            self.roads = self.client.list_roads()
            self.show_roads()
        except IntegrationError as error:
            messagebox.showerror("Road database error", str(error))

    def selected_road(self):
        selection = self.road_tree.selection()
        if not selection:
            messagebox.showerror("Select a road", "Select a road in the table first.")
            return None
        road_id = self.road_tree.item(selection[0], "values")[0]
        return next(road for road in self.roads if road["id"] == road_id)

    def edit_selected(self):
        road = self.selected_road()
        if road:
            self.open_road_form(road)

    def remove_selected(self):
        road = self.selected_road()
        if road and messagebox.askyesno("Remove road", f"Remove {road['id']}?"):
            try:
                self.client.remove_road(road["id"])
                self.refresh_roads()
            except (ValueError, IntegrationError) as error:
                messagebox.showerror("Road error", str(error))

    def open_road_form(self, existing=None):
        dialog = tk.Toplevel(self)
        dialog.title("Update Road" if existing else "Add Road")
        dialog.transient(self)
        dialog.grab_set()
        entries = {}
        fields = ("id", "source", "destination", "distance", "time")
        for row, name in enumerate(fields):
            ttk.Label(dialog, text=name.title()).grid(
                row=row, column=0, sticky="w", padx=10, pady=5)
            entry = ttk.Entry(dialog, width=28)
            entry.insert(0, str(existing[name]) if existing else "")
            if existing and name == "id":
                entry.config(state="readonly")
            entry.grid(row=row, column=1, padx=10, pady=5)
            entries[name] = entry

        choices = {}
        for row, (name, values) in enumerate(
                (("type", ("paved", "unpaved")),
                 ("status", ("open", "closed")),
                 ("direction", ("two_way", "one_way"))), start=5):
            ttk.Label(dialog, text=name.title()).grid(
                row=row, column=0, sticky="w", padx=10, pady=5)
            choice = ttk.Combobox(dialog, state="readonly", values=values, width=25)
            choice.set(existing[name] if existing else values[0])
            choice.grid(row=row, column=1, padx=10, pady=5)
            choices[name] = choice

        ttk.Label(dialog, text="Conditions").grid(
            row=8, column=0, sticky="nw", padx=10, pady=5)
        condition_frame = ttk.Frame(dialog)
        condition_frame.grid(row=8, column=1, sticky="w")
        condition_vars = {}
        for name in sorted(CONDITIONS):
            variable = tk.BooleanVar(value=existing is not None and
                                       name in existing["conditions"])
            condition_vars[name] = variable
            ttk.Checkbutton(condition_frame, text=name.replace("_", " ").title(),
                            variable=variable).pack(anchor="w")

        def save():
            try:
                road = {name: entry.get().strip() for name, entry in entries.items()}
                road["distance"] = float(road["distance"])
                road["time"] = float(road["time"])
                road.update({name: choice.get() for name, choice in choices.items()})
                road["conditions"] = [name for name, variable in condition_vars.items()
                                      if variable.get()]
                if existing:
                    self.client.update_road(road)
                else:
                    self.client.add_road(road)
                self.refresh_roads()
                dialog.destroy()
            except (ValueError, IntegrationError) as error:
                messagebox.showerror("Road error", str(error), parent=dialog)

        ttk.Button(dialog, text="Save Road", command=save).grid(
            row=9, column=0, columnspan=2, pady=15)

    def build_time_tab(self, parent):
        frame = ttk.LabelFrame(parent, text="Damage adjustment")
        frame.pack(padx=20, pady=20)
        ttk.Label(frame, text="Base time (minutes)").grid(
            row=0, column=0, padx=10, pady=10)
        self.base_time_entry = ttk.Entry(frame)
        self.base_time_entry.grid(row=0, column=1, padx=10, pady=10)
        self.time_conditions = {}
        for row, name in enumerate(("broken_cistern", "deep_pothole"), start=1):
            variable = tk.BooleanVar()
            self.time_conditions[name] = variable
            ttk.Checkbutton(frame, text=name.replace("_", " ").title(),
                            variable=variable).grid(
                row=row, column=0, columnspan=2, sticky="w", padx=10)
        ttk.Button(frame, text="Calculate", command=self.calculate_time).grid(
            row=3, column=0, columnspan=2, pady=10)
        self.adjusted_time_label = ttk.Label(frame, text="Adjusted time: -")
        self.adjusted_time_label.grid(row=4, column=0, columnspan=2, pady=10)

    def calculate_time(self):
        try:
            conditions = [name for name, variable in self.time_conditions.items()
                          if variable.get()]
            time = self.client.condition_time(
                float(self.base_time_entry.get()), conditions)
            self.adjusted_time_label.config(text=f"Adjusted time: {time} minutes")
        except (ValueError, IntegrationError) as error:
            messagebox.showerror("Time error", str(error))


if __name__ == "__main__":
    try:
        RoadNetworkApp().mainloop()
    except IntegrationError as error:
        messagebox.showerror("Prolog error", str(error))
